"""Transactional synthetic dispatch; one state, durable versioned events, no clinical decisions."""
from contextlib import contextmanager
from copy import deepcopy
import json,math,re,secrets,sqlite3,threading
from citybrain.live.graph import LiveError
from citybrain.chennai.network import PILOT
from . import transport
from .assessment import propose, confirmed_requirements, seed_facilities, rank_facilities, RESOURCES, LABELS

class Coordinator:
    def __init__(self,graph,path,offer_seconds=120,costs=None):
        if not 10<=offer_seconds<=600:raise ValueError('Offer duration must be10–600 simulated seconds')
        self.graph=graph;self.costs=costs or (lambda:{});self.offer_seconds=offer_seconds
        self.lock=threading.RLock();self.changed=threading.Condition(self.lock)
        self.db=sqlite3.connect(path,check_same_thread=False,isolation_level=None)
        if self.db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchone():
            self.db.close();raise ValueError('V6 requires a new disposable database; existing data preserved')
        self.db.executescript('CREATE TABLE state(body TEXT);CREATE TABLE events(id INTEGER PRIMARY KEY AUTOINCREMENT,clock REAL,type TEXT,payload TEXT);')
        roads=next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()))
        self.example=graph.point_at(roads[10],.8)
        fleet={}
        for number,fraction in [(1,.5),(2,.1)]:
            key=f'TEST-{number}';fleet[key]=dict(id=key,name=f'Ambulance {number}',available=True,offer=None,mission=None,position=graph.snap(graph.point_at(roads[0],fraction),roads[0]),source='STAGED_SYNTHETIC_TEST')
        self.state=dict(session_id=secrets.token_hex(12),version=0,time=0.,simulation='STARTING',failure=None,fleet=fleet,missions={},commands={},facilities=seed_facilities(graph,roads))
        self.db.execute('INSERT INTO state VALUES (?)',(json.dumps(self.state),))
    @contextmanager
    def change(self):
        with self.changed:
            before=deepcopy(self.state);self.db.execute('BEGIN IMMEDIATE')
            try:
                yield
                self.db.execute('UPDATE state SET body=?',(json.dumps(self.state,allow_nan=False),));self.db.execute('COMMIT');self.changed.notify_all()
            except BaseException:
                self.db.execute('ROLLBACK');self.state=before;raise
    def emit(self,kind,**payload):
        row=self.db.execute('INSERT INTO events(clock,type,payload) VALUES (?,?,?)',(self.state['time'],kind,json.dumps(payload)))
        self.state['version']=row.lastrowid
        self.db.execute('DELETE FROM events WHERE id<?',(max(0,row.lastrowid-2000),))
    def snapshot(self,workspace=None,ambulance=None,facility=None,*,report_command=None):
        with self.lock:
            result=deepcopy(self.state);result.pop('commands');result['events']=[dict(id=i,time=t,type=k,**json.loads(p)) for i,t,k,p in self.db.execute('SELECT * FROM events ORDER BY id DESC LIMIT 20')][::-1]
            result.update(test=True,position_source='ACTUAL_SUMO for moving vehicles; synthetic staging otherwise',example=self.example)
            result['assessment_options']=dict(resources=RESOURCES,observations=LABELS)
            # A duplicate may share a mission with a different original command.
            # Resolve only the supplied key in the same transaction view as the mission.
            if workspace == 'citizen' and report_command is not None:
                result['report_mission_id'] = self.state['commands'].get(report_command)
            if workspace is not None:
                for m in list(result['missions'].values()):
                    assigned = (workspace == 'crew' and m['ambulance'] == ambulance
                                and m['state'] not in ('COMPLETED', 'FAILED')
                                and result['fleet'].get(ambulance, {}).get('mission') == m['id'])
                    t = m.get('transport')
                    receiving = workspace=='hospital' and t and t['facility']==facility
                    if receiving and m['state'] not in ('COMPLETED','FAILED'):
                        m['summary'] = [p['observations'] for p in m['assessment']['patients']]
                    if not assigned:
                        m.pop('assessment',None)
                    if not assigned and not receiving:
                        m.pop('transport',None)
                        m.pop('attempted',None)
                    if workspace=='hospital' and not receiving:
                        del result['missions'][m['id']]
                if workspace=='hospital':
                    visible={v['ambulance'] for v in result['missions'].values() if v['state']!='COMPLETED'}
                    result['fleet']={k:v for k,v in result['fleet'].items() if k in visible}
                    result['events']=[]
            return result
    def destinations(self,point):
        try:return [self.graph.snap(point)]
        except LiveError as error:
            if error.code!='AMBIGUOUS_DIRECTION_SELECT_EDGE':raise
            nearest=min(x['distance_m'] for x in error.detail)
            return [self.graph.snap(point,x['edge']) for x in error.detail if x['distance_m']<=nearest+.5]
    def offer(self,m):
        choices=[]
        for a in self.state['fleet'].values():
            if not a['available'] or a['offer'] or a['id'] in m['excluded']:continue
            for end in self.destinations(m['coordinates']):
                try:r=self.graph.route(a['position'],end,self.costs())
                except LiveError:continue
                if sum(x['distance_m'] for x in r['components'])<10:continue
                choices.append((r['eta_seconds'],a['id'],r,end))
        if not choices:
            if any(a['id'] not in m['excluded'] and (a['offer'] or not a['available'])
                   for a in self.state['fleet'].values()):
                m.update(state='QUEUED',offer=None,reason='Waiting for an available TEST ambulance.')
                self.emit('DISPATCH_QUEUED',mission=m['id'])
                return
            m['retry_revision']=m.get('retry_revision',0)+1
            m.update(state='UNAVAILABLE',offer=None,reason='No available ambulance with a legal supported route.');self.emit('DISPATCH_UNAVAILABLE',mission=m['id']);return
        _,key,route,end=min(choices,key=lambda x:(x[0],x[1]))
        offer=dict(id=secrets.token_hex(12),ambulance=key,expires=self.state['time']+self.offer_seconds,route=route,end=end)
        m.update(state='OFFERED',offer=offer,reason='Selected by estimated travel time over legal directed TEST roads.')
        self.state['fleet'][key].pop('offer_route_lost',None)
        self.state['fleet'][key]['offer']=offer['id'];self.emit('AMBULANCE_OFFERED',mission=m['id'],ambulance=key,reason=m['reason'])
    def resume_waiters(self):
        # Dict insertion order is report order. Never clear a prior decline.
        for m in self.state['missions'].values():
            if m['state']=='QUEUED' and any(a['available'] and not a['offer'] and
                    a['id'] not in m['excluded'] for a in self.state['fleet'].values()):
                self.offer(m)

    def report(self,body):
        command=body.get('command');point=body.get('coordinates')
        if body.get('confirmed') is not True:raise LiveError('CONFIRM_TEST_LOCATION')
        if not isinstance(command,str) or not re.fullmatch(r'[a-zA-Z0-9_-]{8,80}',command):raise LiveError('VALID_COMMAND_REQUIRED')
        if not isinstance(point,list) or len(point)!=2 or any(type(v) not in (int,float) or not math.isfinite(v) for v in point):raise LiveError('INVALID_COORDINATES')
        self.destinations(point)
        with self.change():
            if command in self.state['commands']:return deepcopy(self.state['missions'][self.state['commands'][command]])
            if self.state['simulation']!='RUNNING':raise LiveError('SIMULATION_NOT_READY')
            for m in self.state['missions'].values():
                if m['state']!='COMPLETED' and self.state['time']-m['created']<300 and sum((a-b)**2 for a,b in zip(point,m['coordinates']))<1e-10:
                    self.state['commands'][command]=m['id'];return deepcopy(m)
            if len(self.state['missions'])>=100:raise LiveError('TEST_SESSION_FULL')
            key=secrets.token_hex(12);m=dict(id=key,command=command,coordinates=point,created=self.state['time'],state='REPORTED',excluded=[],offer=None,ambulance=None,route=None,arrival=None)
            self.state['missions'][key]=m;self.state['commands'][command]=key
            self.emit('INCIDENT_REPORTED',mission=key);self.offer(m);return deepcopy(m)
    def action(self,key,body):
        with self.change():
            m=self.state['missions'].get(key)
            if not m:raise LiveError('MISSION_NOT_FOUND')
            if self.state['simulation']!='RUNNING':raise LiveError('SIMULATION_NOT_READY')
            action=body.get('action')
            if action=='RECHECK':
                if (m['state']!='UNAVAILABLE' or type(body.get('revision')) is not int
                        or m['retry_revision']!=body['revision']):
                    raise LiveError('REQUEST_CHANGED')
                self.offer(m)
                return deepcopy(m)
            if action=='CONFIRM_ARRIVAL':
                if m.get('leg')=='hospital':raise LiveError('HOSPITAL_CONFIRMATION_REQUIRED')
                if m['state']!='ARRIVAL_DETECTED' or not m['arrival']:raise LiveError('ACTUAL_ARRIVAL_REQUIRED')
                m['state']='AT_INCIDENT';self.emit('INCIDENT_ARRIVAL_CONFIRMED',mission=key);return deepcopy(m)
            offer=m.get('offer')
            if m['state']!='OFFERED' or not offer or body.get('offer')!=offer['id'] or body.get('ambulance')!=offer['ambulance'] or self.state['time']>=offer['expires']:raise LiveError('OFFER_CHANGED')
            if action not in {'ACCEPT','DECLINE'}:raise LiveError('INVALID_ACTION')
            a=self.state['fleet'][offer['ambulance']]
            if not a['available'] or a['offer']!=offer['id']:raise LiveError('RESOURCE_CHANGED')
            a['offer']=None
            if action=='DECLINE':
                m['excluded'].append(a['id']);self.emit('AMBULANCE_DECLINED',mission=key,ambulance=a['id']);self.offer(m);self.resume_waiters()
            else:
                # Recheck the offered endpoint under the same lock as assignment.
                try:
                    route=self.graph.route(a['position'],offer['end'],self.costs())
                except LiveError:
                    a['offer_route_lost']=True
                    self.emit('OFFER_ROUTE_LOST',mission=key,ambulance=a['id'])
                    self.offer(m)
                    self.resume_waiters()
                    return deepcopy(m)
                a.update(available=False,mission=key);m.update(state='STARTING',ambulance=a['id'],route=route,end=offer['end'],offer=None,route_verified=False)
                self.emit('AMBULANCE_ACCEPTED',mission=key,ambulance=a['id'])
            return deepcopy(m)
    def expire(self):
        for m in self.state['missions'].values():
            if m['state']=='REQUESTED':transport.expire(self,m)
            o=m.get('offer')
            if m['state']=='OFFERED' and self.state['time']>=o['expires']:
                self.state['fleet'][o['ambulance']]['offer']=None;m['excluded'].append(o['ambulance']);self.emit('OFFER_EXPIRED',mission=m['id']);self.offer(m);self.resume_waiters()
    def fail(self):
        with self.change():
            if 'corridor' in self.state:
                self.state['corridor'].update(mode='FAILED_SAFE', signals=None, pending=0)
            self.state.update(simulation='FAILED_SAFE',failure='Simulator stopped. No further movement/arrival is inferred. Restart a fresh TEST session.')
            for m in self.state['missions'].values():
                if m['state'] == 'REQUESTED':
                    transport.release(self, m, 'SIMULATION_FAILED')
                # Preserve measured history and the last pose, but withdraw live
                # priority, diversion and navigation cues on every stopped leg.
                for field in ('junction', 'route_notice', 'instruction'):
                    m.pop(field, None)
                if m['state'] not in {'AT_INCIDENT','UNAVAILABLE','COMPLETED'}:
                    m.update(state='FAILED', offer=None)
            self.emit('MISSION_FAILED',reason='SUMO_CONNECTION_OR_EXECUTION_FAILURE')

    def assess(self,key,body):
        with self.change():
            m=self.state['missions'].get(key)
            if not m:raise LiveError('MISSION_NOT_FOUND')
            if self.state['simulation']!='RUNNING':raise LiveError('SIMULATION_NOT_READY')
            if m['state'] not in ('AT_INCIDENT','NO_CAPACITY') or not m.get('arrival') or not m['arrival'].get('route_verified'):
                raise LiveError('CONFIRMED_INCIDENT_ARRIVAL_REQUIRED')
            if body.get('ambulance')!=m['ambulance']:raise LiveError('ASSIGNED_TEST_CREW_REQUIRED')
            previous=m.get('assessment') or dict(revision=0)
            if type(body.get('revision')) is not int or body['revision']!=previous['revision']:
                raise LiveError('ASSESSMENT_CHANGED')
            kind=body.get('action')
            if kind=='PROPOSE':
                a=dict(revision=previous['revision']+1,phase='REVIEW',patients=propose(body.get('patients')),confirmed=None,recommendations=None,selected=None)
            else:
                if not m.get('assessment'):raise LiveError('ASSESSMENT_REQUIRED')
                a=deepcopy(previous);a['revision']+=1
                if kind=='EDIT':a.update(phase='DRAFT',confirmed=None,recommendations=None,selected=None)
                elif kind=='CONFIRM':
                    if a['phase']!='REVIEW':raise LiveError('REVIEW_PROPOSAL_REQUIRED')
                    a['confirmed']=confirmed_requirements(a['patients'],body.get('requirements'),body.get('reviewed'))
                    a.update(phase='MATCHED',selected=None)
                    a['recommendations']=rank_facilities(self.graph,m['end'],self.state['facilities'],a['confirmed'],self.state['time'],self.costs())
                elif kind in {'RANK','SELECT'}:
                    if not a.get('confirmed'):raise LiveError('CREW_REVIEW_REQUIRED')
                    ranking=rank_facilities(self.graph,m['end'],self.state['facilities'],a['confirmed'],self.state['time'],self.costs())
                    if kind=='SELECT':
                        candidate=next((f for f in ranking['candidates'] if f['id']==body.get('facility')),None)
                        if candidate is None:raise LiveError('FACILITY_CHANGED_REVIEW_AGAIN')
                        a['selected']=dict(id=candidate['id'],name=candidate['name'],selected_at=self.state['time'],advisory_only=True)
                    else:a['selected']=None
                    a['recommendations']=ranking
                else:raise LiveError('INVALID_ASSESSMENT_ACTION')
            m['assessment']=a
            m['state']='AT_INCIDENT'
            if kind in ('CONFIRM','RANK') and body.get('transport') is True:
                if m['arrival'].get('source')!='SUMO_ARRIVED_ID':
                    raise LiveError('ACTUAL_ARRIVAL_REQUIRED')
                m['attempted']=[]
                m.pop('last_outcome',None)
                transport.allocate(self,m)
            self.emit('TEST_ASSESSMENT_'+kind,mission=key,revision=a['revision'])
            return deepcopy(m)

    def hospital(self, body):
        with self.change():
            if self.state['simulation']!='RUNNING':
                raise LiveError('SIMULATION_NOT_READY')
            failure = transport.decide(self, body)
            if failure:
                # Commit the release and any alternative booking. Raising here
                # would roll them back and strand the original hold.
                return dict(applied=False, error=failure, action=body['action'], version=self.state['version'])
            if body['action']=='HANDOVER':
                self.resume_waiters()
            elif body['action']=='REPORT' and body['accepting']:
                for m in self.state['missions'].values():
                    if m['state']=='NO_CAPACITY' and body['facility'] not in m.get('attempted',[]):
                        m['assessment']['revision']+=1
                        transport.allocate(self,m)
            return dict(applied=True, version=self.state['version'], action=body['action'])
