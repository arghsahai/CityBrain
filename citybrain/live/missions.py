"""Persistent local TEST missions. No dispatch, diagnosis or inferred arrival."""
from contextlib import contextmanager
from copy import deepcopy
import json
import math
import secrets
from .graph import LiveError
from .service import LiveService

STATES=('REPORTED','VERIFIED','ASSIGNED','EN_ROUTE_TO_INCIDENT','AT_INCIDENT','ASSESSED','HOSPITAL_CONFIRMED','EN_ROUTE_TO_HOSPITAL','COMPLETED','CANCELLED')
NEXT=dict(zip(STATES[:-2],STATES[1:-1]))
TERMINAL={'COMPLETED','CANCELLED'}


class Missions:
    def __init__(self,service):
        self.service=service
        self.store=service.store
        from .crew import CrewAccess
        self.crew=CrewAccess(self)

    @contextmanager
    def transaction(self):
        # SQLite serializes competing assignment attempts, including other connections.
        with self.service.lock,self.store.lock:
            self.store.db.execute('BEGIN IMMEDIATE')
            try:
                yield
                self.store.db.commit()
            except BaseException:
                self.store.db.rollback();raise

    def save(self,kind,row):
        self.store.db.execute('INSERT OR REPLACE INTO records VALUES (?,?,?,?)',
            (kind,row['id'],self.service.now(),json.dumps(row,allow_nan=False)))

    def report(self,body):
        """Commit one public incident, mission and audit together, or preserve none."""
        with self.transaction():
            incident=self.service.submit(body)
            mission=self._create(incident)
            return dict(incident,mission_id=mission['id'])

    def create(self,incident):
        with self.transaction():return self._create(incident)

    def _create(self,incident):
        if len(self.store.rows('missions'))>=1000:raise LiveError('MISSION_LIMIT')
        row=dict(id=secrets.token_hex(16),incident_id=incident['id'],state='REPORTED',test=True,
            ambulance_id=None,assessment=None,hospital_id=None,arrival_confirmations={},
            recommendation=None,request=None,transport_context=None,history=[],acceptance_required=True)
        self.record(row,'REPORTED');self.save('missions',row)
        return row

    def record(self,m,action):
        m['updated_at']=self.service.iso()
        m['history']=(m['history']+[dict(action=action,state=m['state'],at=m['updated_at'])])[-100:]

    def get(self,key):
        if not isinstance(key,str):raise LiveError('MISSION_ID_REQUIRED')
        row=self.store.get('missions',key)
        if not row:raise LiveError('MISSION_NOT_FOUND')
        return row

    def reference_error(self,m):
        if m['state'] in TERMINAL:return None
        if m.get('recovery'):return m['recovery']['reason']
        if not self.store.get('incidents',m['incident_id']):return 'INCIDENT_RETAINED_DATA_UNAVAILABLE'
        if m['ambulance_id']:
            a=self.store.get('fleet',m['ambulance_id'])
            if not a:return 'AMBULANCE_RETAINED_DATA_UNAVAILABLE'
            if a.get('mission_id')!=m['id']:return 'ASSIGNMENT_RETAINED_DATA_MISMATCH'
        return None

    def require_references(self,m):
        error=self.reference_error(m)
        if error:raise LiveError(error)

    def mark_reference_unavailable(self,m):
        error=self.reference_error(m)
        if not error:return False
        if not m.get('recovery'):
            m['recovery']=dict(reason=error,at=self.service.iso(),manual_recovery_required=True)
            m['recommendation']=dict(id=secrets.token_hex(12),status='UNAVAILABLE',reason=error,geometry=[],route=[],components=[])
            for consent in self.store.rows('gps'):
                if consent['mission_id']==m['id']:
                    consent['active']=False;self.save('gps',consent)
            self.record(m,'RETAINED_DATA_RECOVERY_REQUIRED');m['history'][-1]['actor']='system';self.save('missions',m)
        return True

    def repair_orphan_assignments(self,ambulance_id=None):
        # Caller holds the decision transaction. Never infer fresh availability.
        from .transport import Transport
        for a in self.store.rows('fleet'):
            if ambulance_id is not None and a['id']!=ambulance_id:continue
            key=a.get('mission_id')
            if not key:continue
            m=self.store.get('missions',key)
            if m and m['state'] not in TERMINAL:continue
            a.update(mission_id=None,available=False,recovery=dict(reason='ASSIGNMENT_RETAINED_DATA_UNAVAILABLE',at=self.service.iso(),manual_recovery_required=True))
            self.save('fleet',a)  # Keep the old position timestamp/source truthful.
            for consent in self.store.rows('gps'):
                if consent['mission_id']==key:
                    consent['active']=False;self.save('gps',consent)
            if m and m['state']=='COMPLETED':Transport(self).complete(m)
            else:Transport(self).cancel(dict(id=key),'system','RETAINED_ASSIGNMENT_UNAVAILABLE')

    def operator_view(self):
        with self.transaction():
            self.repair_orphan_assignments();rows=[]
            for m in self.store.rows('missions'):
                self.reassess(m);rows.append(self.describe(m))
            return dict(missions=rows,fleet=self.store.rows('fleet'),crew=[self.crew.public(r) for r in self.store.rows('crew')])

    def public(self,key):
        m=self.get(key)
        return dict(id=m['id'],state=m['state'],test=True,updated_at=m['updated_at'])

    def public_timeline(self,key):
        m=self.get(key);events=[]
        for entry in m['history']:
            state=entry.get('state')
            if state in STATES and (not events or events[-1]['state']!=state):
                events.append(dict(state=state,at=entry['at']))
        return dict(self.public(key),events=events,partial=len(m['history'])>=100 or any('state' not in e for e in m['history']))

    def fleet(self,body,crew_id=None):
        key=body.get('id')
        if not isinstance(key,str) or not key.startswith('TEST-') or len(key)>64:raise LiveError('TEST_AMBULANCE_ID_REQUIRED')
        if type(body.get('available')) is not bool:raise LiveError('AVAILABILITY_REQUIRED')
        position=self.service.graph.snap(body.get('coordinates'),body.get('edge'))
        with self.transaction():
            if crew_id is not None and self.crew.active(crew_id)['ambulance_id']!=key:
                raise LiveError('CREW_FLEET_SCOPE_REQUIRED')
            old=self.store.get('fleet',key)
            if crew_id is not None and not old:raise LiveError('AMBULANCE_NOT_FOUND')
            if old and old.get('mission_id'):raise LiveError('ASSIGNED_USE_MISSION_POSITION')
            if not old and len(self.store.rows('fleet'))>=100:raise LiveError('FLEET_LIMIT')
            row=dict(id=key,available=body['available'],position=position,source='MANUAL_TEST',mission_id=None,updated_at=self.service.iso())
            self.save('fleet',row);return row

    def engine(self,m):
        e=LiveService(store=self.store,clock=self.service.clock,graph=self.service.graph,traffic=self.service.traffic)
        e.ambulance=deepcopy(self.store.get('fleet',m['ambulance_id']))
        if e.ambulance is None:raise LiveError('AMBULANCE_NOT_FOUND')
        if e.ambulance.get('mission_id')!=m['id']:raise LiveError('ASSIGNMENT_MISMATCH')
        e.ambulance['available']=True  # Available to its owning mission only, not fleet selection.
        e.current=deepcopy(m['recommendation']);e.route_request=m['request'];e.transport_context=m['transport_context']
        e.required_patient_count=(m['assessment'] or {}).get('patient_count',1)
        e.required_capabilities=(m['assessment'] or {}).get('required_capabilities',[])
        e.transport_required=(m['assessment'] or {}).get('transport_required',True)
        e.last_change=m.get('last_change');e.history=m.get('route_history',[])
        return e

    def collect(self,m,e):
        m.update(recommendation=e.current,request=e.route_request,transport_context=e.transport_context,
            last_change=e.last_change,route_history=e.history)

    def update_route(self,m,e,trigger,force=False,allow_progress=True):
        """Keep the exact approved route immutable during validated forward progress.

        Only remaining guidance is trimmed. New costs/provenance, a different
        directed path/destination, backwards motion or explicit reassessment
        still produce a new recommendation requiring human approval.
        """
        old=e.current or {};progress=m.get('route_progress') or {}
        if allow_progress and old.get('status') in {'APPROVED','ACKNOWLEDGED'}:
            try:
                candidate=e._compute(m['request']);path=old['route'];remaining=candidate['route']
                prior=progress.get('position') if progress.get('recommendation_id')==old['id'] else old.get('position')
                current=e.ambulance['position']
                safe=bool(prior and remaining and len(set(path))==len(path) and len(remaining)<=len(path)
                    and path[-len(remaining):]==remaining and prior['edge'] in path and current['edge'] in path
                    and path.index(current['edge'])>=path.index(prior['edge'])
                    and (current['edge']!=prior['edge'] or current['fraction']+1e-8>=prior['fraction'])
                    and candidate.get('hospital')==old.get('hospital') and candidate['leg']==old['leg']
                    and candidate['incident_id']==old['incident_id']
                    and math.dist(candidate['geometry'][-1]['coordinates'][-1],old['geometry'][-1]['coordinates'][-1])<1e-9)
                components={row['edge']:row for row in old.get('components',[])};costs=e._traffic().get('costs',{})
                for row in candidate.get('components',[]):
                    before=components.get(row['edge']);cost=costs.get(row['edge'],{}).get('seconds',e.graph.edges[row['edge']]['length']/e.graph.edges[row['edge']]['speed'])
                    safe=safe and bool(before) and row['fraction']<=before['fraction']+1e-8
                    if before:
                        safe=safe and all(row.get(k)==before.get(k) for k in ('source','freshness','source_time','observation_id','coverage'))
                        if before['fraction']>1e-8:safe=safe and math.isclose(cost,before['seconds']/before['fraction'],rel_tol=1e-9,abs_tol=1e-8)
                if safe:
                    m['route_progress']=dict(recommendation_id=old['id'],position=current,geometry=candidate['geometry'],
                        components=candidate['components'],eta_seconds=candidate['eta_seconds'],eta_provenance=candidate['eta_provenance'],updated_at=e.iso(),source='VALIDATED_APPROVED_FORWARD_SUBPATH')
                    return
            except (LiveError,KeyError,ValueError):
                pass  # Recompute through the existing unavailable/review path.
        m.pop('route_progress',None)
        e.reassess(trigger,force=force)

    def rank(self,key,incident_edge=None):
        m=self.get(key);incident=self.store.get('incidents',m['incident_id'])
        if not incident or incident['status']!='VERIFIED_FOR_TESTING':raise LiveError('VERIFIED_TEST_INCIDENT_REQUIRED')
        end=self.service.graph.snap(incident['coordinates'],incident_edge)
        costs=self.service._traffic().get('costs',{});rows=[]
        for a in self.store.rows('fleet'):
            if not a['available'] or a.get('mission_id'):continue
            try:r=self.service.graph.route(a['position'],end,costs)
            except LiveError:continue
            rows.append(dict(id=a['id'],eta_seconds=r['eta_seconds'],eta_label=r['eta_label'],eta_provenance=r['eta_provenance'],distance_m=sum(c['distance_m'] for c in r['components']),coordinates=a['position']['coordinates'],source=a['source'],reason='AVAILABLE_REACHABLE_TRAFFIC_AWARE_ESTIMATE'))
        return sorted(rows,key=lambda r:(r['eta_seconds'],r['id']))

    def position(self,key,body,crew_id=None,device=False):
        snap=self.service.graph.snap(body.get('coordinates'),body.get('edge'))
        with self.transaction():
            m=self.get(key)
            if crew_id is not None:self.crew.authorize(crew_id,m)
            self.require_references(m)
            if m['state'] in TERMINAL or not m['ambulance_id']:raise LiveError('ACTIVE_ASSIGNMENT_REQUIRED')
            metadata=None
            if device:
                if crew_id is None:raise LiveError('CREW_AUTHORIZATION_REQUIRED')
                from .gps import DeviceGPS
                metadata=DeviceGPS(self).validate(key,crew_id,body)
            previous=m.get('recommendation') or {}
            if m['state'].startswith('EN_ROUTE') and previous.get('route'):
                m['off_route_event']=dict(at=self.service.iso(),detected=snap['edge'] not in previous['route'],
                    reason=('DEVICE_GPS_TEST_EDGE_OUTSIDE_PREVIOUS_ROUTE' if device else 'MANUAL_TEST_EDGE_OUTSIDE_PREVIOUS_ROUTE') if snap['edge'] not in previous['route'] else 'ON_PREVIOUS_ROUTE')
            a=self.store.get('fleet',m['ambulance_id']);a.update(position=snap,source='MANUAL_TEST',updated_at=self.service.iso())
            a.pop('device',None)
            if metadata:a.update(source='DEVICE_GPS_TEST',device=metadata)
            self.save('fleet',a)
            if m['request']:
                e=self.engine(m);self.update_route(m,e,'DEVICE_GPS_TEST_POSITION' if device else 'MANUAL_TEST_POSITION',force=True);self.collect(m,e)
            self.record(m,'DEVICE_GPS_TEST_POSITION' if device else 'MANUAL_TEST_POSITION')
            if crew_id is not None:m['history'][-1]['actor']=crew_id
            self.save('missions',m);return m

    def route(self,key,body,crew_id=None):
        with self.transaction():
            m=self.get(key)
            if crew_id is not None:self.crew.authorize(crew_id,m)
            self.require_references(m)
            if m['state'] not in {'ASSIGNED','HOSPITAL_CONFIRMED'}:raise LiveError('ROUTE_INITIATION_STATE_REQUIRED')
            second=m['state']=='HOSPITAL_CONFIRMED'
            if second:
                from .transport import Transport
                Transport(self).require(m,m['hospital_id'])
            request=dict(leg='INCIDENT_TO_HOSPITAL' if second else 'AMBULANCE_TO_INCIDENT',incident_id=m['incident_id'],
                incident_edge=body.get('incident_edge'),incident_arrival_confirmed=bool(m['arrival_confirmations'].get('incident')),
                hospital_id=m['hospital_id'],require_icu=bool((m['assessment'] or {}).get('icu')),require_trauma=bool((m['assessment'] or {}).get('trauma')))
            e=self.engine(m)
            context=dict(incident_id=m['incident_id'],hospital_id=m['hospital_id']) if second and m.get('reselecting') else None
            e.recommend(request,transport_context=context);self.collect(m,e)
            if not second:m['incident_edge']=e.current['geometry'][-1]['edge']
            self.record(m,'ROUTE_RECOMMENDED')
            if crew_id is not None:m['history'][-1]['actor']=crew_id
            self.save('missions',m);return m

    def refresh(self,key,crew_id=None,force=False):
        with self.transaction():
            m=self.get(key)
            if crew_id is not None:self.crew.authorize(crew_id,m)
            if self.mark_reference_unavailable(m):return self.describe(m)
            if force and m['request'] and m['state'] not in TERMINAL:
                e=self.engine(m);self.update_route(m,e,'EXPLICIT_TEST_REASSESSMENT',force=True,allow_progress=False);self.collect(m,e);self.save('missions',m)
            self.reassess(m)
            return self.describe(m)

    def describe(self,m):
        from .guidance import guidance
        from .transport import Transport
        return dict(m,transport_requests=Transport(self).rows(m['id']),guidance=guidance(m,self.store.get('fleet',m['ambulance_id']) if m['ambulance_id'] else None,self.service.graph,self.service.now()))

    def hospitals(self,key,crew_id=None):
        """Rank fresh suitable TEST facilities without choosing a destination."""
        with self.transaction():
            m=self.get(key)
            if crew_id is not None:self.crew.authorize(crew_id,m)
            self.require_references(m)
            if m['state']!='ASSESSED':raise LiveError('ASSESSED_MISSION_REQUIRED')
            return self.hospital_candidates(m)

    def hospital_candidates(self,m):
        e=self.engine(m);a=m['assessment'];rows=[]
        from .transport import Transport
        from .assessment import suitable
        for h in self.service.directory:
            if not suitable(Transport(self).available(h['id'],exclude=m.get('transport_request_id')),a):continue
            if m.get('reselecting'):e.transport_context=dict(incident_id=m['incident_id'],hospital_id=h['id'])
            try:
                route=e._compute(dict(leg='INCIDENT_TO_HOSPITAL',incident_id=m['incident_id'],
                    incident_edge=m.get('incident_edge') or m['recommendation']['geometry'][-1]['edge'],
                    incident_arrival_confirmed=True,hospital_id=h['id'],
                    require_icu=a['icu'],require_trauma=a['trauma']))
            except LiveError as error:
                if error.code=='NO_RECENT_SUITABLE_REACHABLE_HOSPITAL':continue
                raise
            rows.append(dict(id=h['id'],name=h['name'],eta_seconds=route['eta_seconds'],
                eta_label=route['eta_label'],eta_provenance=route['eta_provenance'],
                distance_m=sum(c['distance_m'] for c in route['components']),
                status_updated_at=route['hospital']['status']['updated_at'],
                reason='FRESH_STAFF_REPORTED_SUITABLE_REACHABLE_TEST_FACILITY'))
        return sorted(rows,key=lambda row:(row['eta_seconds'],row['id']))

    def reassess(self,m):
        if self.mark_reference_unavailable(m):return
        if m['request'] and m['state'] not in TERMINAL:
            if m.get('hospital_id'):
                from .transport import Transport
                try:Transport(self).require(m,m['hospital_id'])
                except LiveError as error:
                    m['recommendation']=dict(id=secrets.token_hex(12),status='UNAVAILABLE',reason=error.code,geometry=[],route=[],components=[])
                    self.save('missions',m);return
            e=self.engine(m);self.update_route(m,e,'MISSION_TRAFFIC_REASSESSMENT');self.collect(m,e);self.save('missions',m)

    def action(self,key,body,crew_id=None):
        action=body.get('action')
        with self.transaction():
            m=self.get(key);state=m['state']
            if crew_id is not None:
                self.crew.authorize(crew_id,m)
                if action not in {'START','ARRIVE','ASSESS','CONFIRM_HOSPITAL','COMPLETE_NO_TRANSPORT','REQUEST_TRANSPORT','CANCEL_TRANSPORT','RESELECT_HOSPITAL'}:
                    raise LiveError('CREW_ACTION_FORBIDDEN')
            if state in TERMINAL:raise LiveError('MISSION_TERMINAL')
            if action!='CANCEL':self.require_references(m)
            if action in {'START','ARRIVE'} and m['ambulance_id']:
                a=self.store.get('fleet',m['ambulance_id'])
                if a.get('source')=='DEVICE_GPS_TEST' and self.service.now()-a['device']['measured_epoch']>30:
                    raise LiveError('POSITION_STALE_UPDATE_REQUIRED')
            if action in {'START','ARRIVE','APPROVE'} and m.get('hospital_id'):
                from .transport import Transport
                Transport(self).require(m,m['hospital_id'])
            if action=='VERIFY':
                if state!='REPORTED':raise LiveError('INVALID_MISSION_TRANSITION')
                i=self.store.get('incidents',m['incident_id'])
                if not i or i['status'] not in {'PENDING_VERIFICATION','VERIFIED_FOR_TESTING'}:raise LiveError('INCIDENT_UNAVAILABLE')
                i['status']='VERIFIED_FOR_TESTING';self.save('incidents',i);m['state']='VERIFIED'
            elif action=='ASSIGN':
                if state!='VERIFIED':raise LiveError('INVALID_MISSION_TRANSITION')
                ranked=self.rank(key,body.get('incident_edge'));choice=body.get('ambulance_id')
                if choice not in {r['id'] for r in ranked}:raise LiveError('AMBULANCE_UNAVAILABLE_OR_UNREACHABLE')
                a=self.store.get('fleet',choice);a.update(mission_id=key,available=False);self.save('fleet',a)
                m.update(ambulance_id=choice,state='ASSIGNED',assignment_explanation=ranked,incident_edge=body.get('incident_edge'))
            elif action=='ASSESS':
                if state!='AT_INCIDENT' or not m['arrival_confirmations'].get('incident'):raise LiveError('CONFIRMED_INCIDENT_ARRIVAL_REQUIRED')
                a=body.get('assessment',{})
                from .assessment import assessment
                m.update(assessment=assessment(a,self.service.iso()),assessment_id=secrets.token_hex(12),state='ASSESSED')
            elif action=='COMPLETE_NO_TRANSPORT':
                if state!='ASSESSED' or m['assessment'].get('transport_required',True) or body.get('qualified') is not True or body.get('confirmed') is not True:
                    raise LiveError('QUALIFIED_NO_TRANSPORT_CONFIRMATION_REQUIRED')
                m.update(state='COMPLETED',request=None,completion_reason='QUALIFIED_TEST_NO_TRANSPORT')
            elif action=='REQUEST_TRANSPORT':
                from .transport import Transport
                Transport(self).request(m,body.get('hospital_id'),crew_id or 'operator')
            elif action in {'CANCEL_TRANSPORT','RESELECT_HOSPITAL'}:
                if state not in {'ASSESSED','HOSPITAL_CONFIRMED','EN_ROUTE_TO_HOSPITAL'} or body.get('qualified') is not True:raise LiveError('QUALIFIED_TRANSPORT_CHANGE_REQUIRED')
                from .transport import Transport
                Transport(self).cancel(m,crew_id or 'operator')
                m.update(transport_request_id=None)
                if state!='ASSESSED':m.update(state='ASSESSED',hospital_id=None,request=None,recommendation=None,transport_context=None,reselecting=True)
            elif action=='CONFIRM_HOSPITAL':
                if state!='ASSESSED' or body.get('qualified') is not True:raise LiveError('QUALIFIED_HOSPITAL_CONFIRMATION_REQUIRED')
                hid=body.get('hospital_id');h=next((h for h in self.service.hospitals() if h['id']==hid),None)
                status=h and h['status']
                from .assessment import suitable
                if not suitable(status,m['assessment']):raise LiveError('FRESH_SUITABLE_HOSPITAL_REQUIRED')
                from .transport import Transport
                Transport(self).require(m,hid)
                m.update(hospital_id=hid,state='HOSPITAL_CONFIRMED',hospital_confirmation_at=self.service.iso())
            elif action=='START':
                if state not in {'ASSIGNED','HOSPITAL_CONFIRMED'}:raise LiveError('INVALID_MISSION_TRANSITION')
                e=self.engine(m)
                if not e.current or e.current['status']!='APPROVED':raise LiveError('APPROVED_ROUTE_REQUIRED')
                e.transition('ACKNOWLEDGED',body.get('recommendation_id'));self.collect(m,e)
                m['state']='EN_ROUTE_TO_HOSPITAL' if state=='HOSPITAL_CONFIRMED' else 'EN_ROUTE_TO_INCIDENT'
            elif action=='APPROVE':
                e=self.engine(m);e.transition('APPROVED',body.get('recommendation_id'));self.collect(m,e)
            elif action=='ARRIVE':
                if state not in {'EN_ROUTE_TO_INCIDENT','EN_ROUTE_TO_HOSPITAL'} or body.get('confirmed') is not True:raise LiveError('EXPLICIT_ARRIVAL_REQUIRED')
                e=self.engine(m)
                if m['request']:
                    self.update_route(m,e,'PRE_ARRIVAL_VALIDATION');self.collect(m,e)
                if not e.current or e.current['status']=='UNAVAILABLE':raise LiveError('VALID_ROUTE_REQUIRED')
                if e.current['status'] not in {'APPROVED','ACKNOWLEDGED'}:raise LiveError('APPROVED_ROUTE_REQUIRED')
                if body.get('recommendation_id') is not None and body['recommendation_id']!=e.current['id']:raise LiveError('RECOMMENDATION_CHANGED_REVIEW_AGAIN')
                end=e.current['geometry'][-1]['coordinates'][-1];p=e.ambulance['position']['coordinates']
                if math.hypot((p[0]-end[0])*108500,(p[1]-end[1])*111320)>50:raise LiveError('ARRIVAL_POSITION_NOT_NEAR_DESTINATION')
                leg='hospital' if state=='EN_ROUTE_TO_HOSPITAL' else 'incident'
                m['arrival_confirmations'][leg]=dict(at=self.service.iso(),source='QUALIFIED_MANUAL_TEST_CONFIRMATION')
                m['state']='COMPLETED' if leg=='hospital' else 'AT_INCIDENT';m['request']=None
            elif action=='CANCEL':m.update(state='CANCELLED',request=None)
            else:raise LiveError('UNKNOWN_MISSION_ACTION')
            if m['state'] in TERMINAL:
                from .transport import Transport
                if m['state']=='CANCELLED':Transport(self).cancel(m,crew_id or 'operator','MISSION_CANCELLED')
                else:Transport(self).complete(m)
                for consent in self.store.rows('gps'):
                    if consent['mission_id']==key:
                        consent['active']=False;self.save('gps',consent)
            if m['state'] in TERMINAL and m['ambulance_id']:
                a=self.store.get('fleet',m['ambulance_id'])
                if a and a.get('mission_id')==key:
                    a.update(mission_id=None,available=True);self.save('fleet',a)
            self.record(m,action)
            if crew_id is not None:m['history'][-1]['actor']=crew_id
            self.save('missions',m);return m
