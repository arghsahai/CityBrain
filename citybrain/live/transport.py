"""Transactional TEST transport requests. Acceptance is never clinical admission."""
import secrets
from .graph import LiveError
from .assessment import suitable


class Transport:
    def __init__(self,missions):
        self.m=missions
        self.s=missions.service
        self.store=missions.store

    def event(self,row,state,actor,reason):
        row.update(state=state,updated_at=self.s.iso())
        row['history']=(row.get('history',[])+[dict(state=state,at=self.s.iso(),actor=actor,reason=reason)])[-20:]
        self.m.save('transports',row)
        return row

    def refresh(self,row):
        if not row.get('closed') and row['state'] in {'REQUESTED','ACCEPTED'} and self.s.now()>=row['expires_at']:
            self.event(row,'EXPIRED','system','REQUEST_OR_ACCEPTANCE_EXPIRED')
        return row

    def rows(self,mission_id=None):
        return [self.refresh(row) for row in self.store.rows('transports') if mission_id is None or row['mission_id']==mission_id]

    def request(self,m,hospital_id,actor):
        if m['state']!='ASSESSED':raise LiveError('ASSESSED_MISSION_REQUIRED')
        if not isinstance(hospital_id,str):raise LiveError('HOSPITAL_ID_REQUIRED')
        current=[r for r in self.rows(m['id']) if r['state'] in {'REQUESTED','ACCEPTED'} and not r.get('closed')]
        if current:
            if current[0]['hospital_id']!=hospital_id:raise LiveError('CANCEL_CURRENT_TRANSPORT_REQUEST_FIRST')
            m['transport_request_id']=current[0]['id'];return
        candidate=next((r for r in self.m.hospital_candidates(m) if r['id']==hospital_id),None)
        if not candidate:raise LiveError('FRESH_SUITABLE_REACHABLE_HOSPITAL_REQUIRED')
        if len(self.store.rows('transports'))>=1000:raise LiveError('TRANSPORT_REQUEST_LIMIT')
        row=dict(id=secrets.token_hex(16),mission_id=m['id'],hospital_id=hospital_id,
            assessment_id=m.get('assessment_id'),assessment=m['assessment'],state='REQUESTED',test=True,
            created_at=self.s.iso(),expires_at=self.s.now()+300,closed=False,
            eta_seconds=candidate['eta_seconds'],eta_label=candidate['eta_label'],eta_provenance=candidate['eta_provenance'],history=[])
        self.event(row,'REQUESTED',actor,'QUALIFIED_TEST_TRANSPORT_REQUEST')
        m['transport_request_id']=row['id']

    def facility(self,hospital_id):
        return next((h['status'] for h in self.s.hospitals() if h['id']==hospital_id),None)

    def available(self,hospital_id,exclude=None):
        status=self.facility(hospital_id)
        if not status:return None
        reserved=sum(r['assessment']['patient_count'] for r in self.rows()
            if r['id']!=exclude and r['hospital_id']==hospital_id and r['state']=='ACCEPTED' and not r.get('closed'))
        return dict(status,beds=max(0,(status.get('beds') or 0)-reserved))

    def require(self,m,hospital_id):
        if not m.get('acceptance_required'):return None  # Preserved legacy confirmed missions; no new acceptance claim.
        row=self.store.get('transports',m.get('transport_request_id',''))
        if not row or self.refresh(row)['state']!='ACCEPTED' or row.get('closed') or row['mission_id']!=m['id'] or row['hospital_id']!=hospital_id or row['assessment_id']!=m.get('assessment_id'):
            raise LiveError('MISSION_HOSPITAL_ACCEPTANCE_REQUIRED')
        if not suitable(self.available(hospital_id,exclude=row['id']),m['assessment']):
            raise LiveError('ACCEPTED_FACILITY_NO_LONGER_SUITABLE')
        return row

    def decide(self,key,hospital_id,body):
        if not isinstance(key,str):raise LiveError('TRANSPORT_REQUEST_ID_REQUIRED')
        decision=body.get('decision')
        if decision not in {'ACCEPTED','DECLINED'} or body.get('qualified') is not True:raise LiveError('QUALIFIED_TRANSPORT_DECISION_REQUIRED')
        with self.m.transaction():
            row=self.store.get('transports',key)
            if not row or row['hospital_id']!=hospital_id:raise LiveError('FACILITY_TRANSPORT_SCOPE_REQUIRED')
            self.refresh(row);m=self.m.get(row['mission_id'])
            if row['state']!='REQUESTED' or m['state']!='ASSESSED' or m.get('transport_request_id')!=key or row['assessment_id']!=m.get('assessment_id'):
                raise LiveError('TRANSPORT_REQUEST_NOT_PENDING')
            if decision=='ACCEPTED':
                if not suitable(self.available(hospital_id),m['assessment']):raise LiveError('FRESH_CAPACITY_AND_CAPABILITIES_REQUIRED')
                row['expires_at']=min(self.s.now()+900,self.facility(hospital_id)['updated_epoch']+900)
            self.event(row,decision,'facility:'+hospital_id,'QUALIFIED_TEST_FACILITY_DECISION')
            self.m.record(m,'TRANSPORT_'+decision);m['history'][-1]['actor']='facility:'+hospital_id;self.m.save('missions',m)
            return row

    def cancel(self,m,actor,reason='MISSION_OR_DESTINATION_CHANGED'):
        for row in self.rows(m['id']):
            if row['state'] in {'REQUESTED','ACCEPTED'} and not row.get('closed'):
                self.event(row,'CANCELLED',actor,reason)

    def complete(self,m):
        for row in self.rows(m['id']):
            if row['state']=='ACCEPTED':
                row['closed']=True;self.event(row,'ACCEPTED','system','TEST_TRANSPORT_COMPLETED_NOT_CLINICAL_ADMISSION')

    def inbox(self,hospital_id):
        with self.m.transaction():
            rows=[]
            for row in self.rows():
                if row['hospital_id']!=hospital_id:continue
                m=self.store.get('missions',row['mission_id'])
                if not m:
                    if row['state'] in {'REQUESTED','ACCEPTED'}:self.event(row,'CANCELLED','system','MISSION_RETAINED_DATA_UNAVAILABLE')
                    rows.append(row);continue
                route=m.get('recommendation') or {}
                latest=route if m.get('hospital_id')==hospital_id and route.get('status')!='UNAVAILABLE' else None
                progress=m.get('route_progress') or {}
                remaining=progress if latest and route.get('id') and progress.get('recommendation_id')==route['id'] and route.get('status') in {'APPROVED','ACKNOWLEDGED'} else latest
                rows.append(dict(row,mission_state=m['state'],current_eta_seconds=remaining.get('eta_seconds') if remaining else None,
                    current_eta_provenance=remaining.get('eta_provenance') if remaining else None,
                    current_route_status=latest.get('status') if latest else None))
            return sorted(rows,key=lambda row:(row['updated_at'],row['id']),reverse=True)
