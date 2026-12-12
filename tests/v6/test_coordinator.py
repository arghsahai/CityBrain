from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import pytest
from citybrain.live.graph import PilotGraph,LiveError
from citybrain.v6.coordinator import Coordinator
from citybrain.v6.simulation import Simulation

@pytest.fixture
def coordinator(tmp_path):
 c=Coordinator(PilotGraph(),tmp_path/'v6.sqlite');
 with c.change():c.state['simulation']='RUNNING';c.emit('SIMULATION_STARTED')
 yield c
 c.db.close()
def body(c,key='request_0001'):return dict(command=key,coordinates=c.example,confirmed=True)

def test_disposable_session_identity_is_stable_and_changes_on_replacement(coordinator,tmp_path):
 c=coordinator;identity=c.snapshot()['session_id']
 assert len(identity)==24
 with c.change():c.emit('TEST_ACTIVITY')
 assert c.snapshot()['session_id']==identity
 replacement=Coordinator(c.graph,tmp_path/'replacement.sqlite')
 try:
  assert replacement.snapshot()['session_id']!=identity
  assert replacement.snapshot()['version']<c.snapshot()['version']
 finally:replacement.db.close()

def accept(c,m):
 o=m['offer'];return c.action(m['id'],dict(action='ACCEPT',offer=o['id'],ambulance=o['ambulance']))
def test_idempotent_report_and_transactional_accept(coordinator):
 c=coordinator;m=c.report(body(c));assert m['state']=='OFFERED';assert c.report(body(c))['id']==m['id'];assert c.report(body(c,'request_0002'))['id']==m['id']
 o=m['offer'];
 def attempt(_):
  try:return accept(c,m)['state']
  except LiveError:return 'REJECTED'
 with ThreadPoolExecutor(2) as p:r=list(p.map(attempt,range(2)))
 assert sorted(r)==['REJECTED','STARTING'];assert len([a for a in c.state['fleet'].values() if not a['available']])==1
 assert len([e for e in c.snapshot()['events'] if e['type']=='AMBULANCE_ACCEPTED'])==1
 with pytest.raises(LiveError):c.action(m['id'],dict(action='CONFIRM_ARRIVAL'))
def test_decline_and_actual_clock_timeout_fallback(coordinator):
 c=coordinator;m=c.report(body(c));first=m['offer'];changed=c.action(m['id'],dict(action='DECLINE',offer=first['id'],ambulance=first['ambulance']))
 assert changed['offer']['ambulance']!=first['ambulance']
 with c.change():c.state['time']=changed['offer']['expires'];c.expire()
 assert c.state['missions'][m['id']]['state']=='UNAVAILABLE'
 with pytest.raises(LiveError):accept(c,m)
@pytest.mark.parametrize('point',[[0,0],[80.167,float('nan')],[True,12.83]])
def test_unsupported_invalid_no_incident(coordinator,point):
 c=coordinator;b=body(c);b['coordinates']=point
 with pytest.raises(LiveError):c.report(b)
 assert not c.state['missions']
def test_unavailable_routes_and_failure_stop(coordinator):
 c=coordinator;c.costs=lambda:{e:{'blocked':True} for e in c.graph.edges};m=c.report(body(c));assert m['state']=='UNAVAILABLE'
 c.fail()
 with pytest.raises(LiveError):c.report(body(c,'another_0001'))
 assert c.snapshot()['simulation']=='FAILED_SAFE'
def test_offer_exclusion_and_rollback(coordinator):
 c=coordinator;m=c.report(body(c));other=[c.example[0]+.00003,c.example[1]];b=body(c,'other_0001');b['coordinates']=other;n=c.report(b)
 assert m['offer']['ambulance']!=n['offer']['ambulance']
 before=c.snapshot()
 with pytest.raises(RuntimeError):
  with c.change():c.state['simulation']='CORRUPTED';c.emit('BAD');raise RuntimeError()
 assert c.snapshot()==before

def test_actual_sumo_route_motion_arrival_and_terminal_failure(tmp_path):
 c=Coordinator(PilotGraph(),tmp_path/'test.sqlite');sim=Simulation(c,tmp_path);sim.start(background=False)
 try:
  m=c.report(body(c));m=accept(c,m);poses=[]
  for _ in range(1500):
   sim.tick();m=c.state['missions'][m['id']]
   assert not sim.terminal,c.snapshot()['failure']
   if m['route_verified']:poses.append(deepcopy(c.state['fleet'][m['ambulance']]['position']['coordinates']))
   if m['state']=='ARRIVAL_DETECTED':break
  assert m['state']=='ARRIVAL_DETECTED' and m['arrival']['source']=='SUMO_ARRIVED_ID';assert len({tuple(p) for p in poses})>5
  assert c.action(m['id'],dict(action='CONFIRM_ARRIVAL'))['state']=='AT_INCIDENT'
  sim.connection.close();sim.tick();assert sim.terminal and c.state['simulation']=='FAILED_SAFE'
  before=c.state['time'];sim.tick();assert c.state['time']==before
 finally:sim.close();c.db.close()
