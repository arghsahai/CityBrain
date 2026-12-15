"""Bounded M2 rules/resources/state safety; unit arrival fixtures are not SUMO evidence."""
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
import pytest
from citybrain.live.graph import LiveError,PilotGraph
from citybrain.v6.coordinator import Coordinator
from citybrain.v6.assessment import extract_patient,propose,confirmed_requirements,rank_facilities

@pytest.mark.parametrize('text,code,status,resource',[
 ('heavy bleeding','bleeding','present','trauma'),('no bleeding','bleeding','absent',None),
 ('possible fracture','fracture','uncertain',None),('not unconscious','unconscious','absent',None),
 ('shortness of breath','breathing','present','oxygen'),('no difficulty breathing','breathing','absent',None),
 ('suspected fracture','fracture','uncertain',None),('fracture; no fracture','fracture','conflicting',None),
 ('no bleeding and possible fracture','fracture','uncertain',None),('no bleeding, head injury','head','present','imaging'),
 ('unknown head injury','head','uncertain',None),('broken arm','fracture','present','orthopaedics'),('fracture?','fracture','uncertain',None),
])
def test_bounded_negation_uncertainty(text,code,status,resource):
 p=extract_patient(dict(text=text));o=next(x for x in p['observations'] if x['code']==code);assert o['status']==status
 if resource:assert resource in p['proposed']
 else:assert p['proposed']==['bed']
 assert 'functional_ventilator' not in p['proposed']

def test_chips_and_language_share_model_no_generic_inference():
 assert extract_patient(dict(chips=['fracture']))['proposed']==extract_patient(dict(text='fracture'))['proposed']
 p=extract_patient(dict(text='no bleeding',chips=['bleeding']));assert p['observations'][0]['status']=='conflicting' and p['proposed']==['bed']
 p=extract_patient(dict(text='heartburn'));assert not p['observations'] and p['proposed']==['bed']
 p=extract_patient(dict(text='injury and dizziness'));assert p['warnings'] and p['proposed']==['bed']
 p=propose([dict(text='no bleeding'),dict(text='bleeding')]);assert p[0]['proposed']==['bed'] and 'trauma' in p[1]['proposed']

@pytest.mark.parametrize('patients',[[],[{}]*5,True,{},[{'text':'x'*401}],[{'chips':[{}]}],[{'text':3}],[{'name':'not allowed'}]])
def test_invalid_patient_structure(patients):
 with pytest.raises(LiveError):propose(patients)

@pytest.fixture
def scene(tmp_path):
 c=Coordinator(PilotGraph(),tmp_path/'m2.sqlite')
 with c.change():c.state['simulation']='RUNNING';c.emit('UNIT_SIM_READY')
 m=c.report(dict(command='m2_unit_request',coordinates=c.example,confirmed=True));o=m['offer']
 c.action(m['id'],dict(action='ACCEPT',offer=o['id'],ambulance=o['ambulance']))
 with c.change():
  c.state['missions'][m['id']].update(state='AT_INCIDENT',arrival=dict(source='UNIT_ARRIVAL_FIXTURE',route_verified=True))
 yield c,c.state['missions'][m['id']]
 c.db.close()

def call(c,m,kind,**extra):
 return c.assess(m['id'],dict(ambulance=m['ambulance'],revision=m.get('assessment',{}).get('revision',0),action=kind,**extra))

def prepared(c,m):
 call(c,m,'PROPOSE',patients=[dict(text='heavy bleeding')]);m=c.state['missions'][m['id']]
 call(c,m,'CONFIRM',requirements=[['bed','trauma','supplies']],reviewed=True)
 return c.state['missions'][m['id']]

def test_arrival_crew_review_and_version_gates(scene):
 c,m=scene
 for state,arrival in [('EN_ROUTE',None),('ARRIVAL_DETECTED',dict(route_verified=True)),('AT_INCIDENT',None)]:
  with c.change():c.state['missions'][m['id']].update(state=state,arrival=arrival)
  with pytest.raises(LiveError,match='CONFIRMED_INCIDENT'):call(c,m,'PROPOSE',patients=[{}])
 with c.change():c.state['missions'][m['id']].update(state='AT_INCIDENT',arrival=dict(route_verified=True))
 with pytest.raises(LiveError,match='ASSIGNED_TEST_CREW'):c.assess(m['id'],dict(ambulance='wrong',revision=0,action='PROPOSE',patients=[{}]))
 call(c,m,'PROPOSE',patients=[dict(text='possible fracture')]);m=c.state['missions'][m['id']]
 with pytest.raises(LiveError,match='CREW_REVIEW_REQUIRED'):call(c,m,'CONFIRM',requirements=[['bed']],reviewed=False)
 for requirements in [[],[['unknown']],[['trauma']]]:
  with pytest.raises(LiveError):call(c,m,'CONFIRM',requirements=requirements,reviewed=True)
 with pytest.raises(LiveError,match='ASSESSMENT_CHANGED'):c.assess(m['id'],dict(ambulance=m['ambulance'],revision=0,action='CONFIRM',requirements=[['bed']],reviewed=True))
 assert c.state['missions'][m['id']]['assessment']['confirmed'] is None

def test_atomic_confirmation_edit_invalidates_selection_no_reservation(scene):
 c,m=scene;before=deepcopy(c.state['facilities']);call(c,m,'PROPOSE',patients=[dict(text='bleeding')]);m=c.state['missions'][m['id']];revision=m['assessment']['revision']
 def attempt(_):
  try:return c.assess(m['id'],dict(action='CONFIRM',ambulance=m['ambulance'],revision=revision,reviewed=True,requirements=[['bed','trauma']]))['assessment']['phase']
  except LiveError as e:return e.code
 with ThreadPoolExecutor(2) as pool:assert sorted(pool.map(attempt,range(2)))==['ASSESSMENT_CHANGED','MATCHED']
 m=c.state['missions'][m['id']];r=m['assessment']['recommendations'];assert len(r['candidates'])==2 and r['excluded'][0]['id']=='F-1'
 call(c,m,'SELECT',facility=r['candidates'][0]['id']);m=c.state['missions'][m['id']];assert m['assessment']['selected']['advisory_only']
 assert c.state['facilities']==before and m['state']=='AT_INCIDENT' and not c.state['fleet'][m['ambulance']]['available']
 call(c,m,'EDIT');a=c.state['missions'][m['id']]['assessment'];assert a['confirmed'] is None and a['selected'] is None and a['recommendations'] is None
 with pytest.raises(LiveError,match='CREW_REVIEW_REQUIRED'):call(c,c.state['missions'][m['id']],'SELECT',facility='F-2')

def test_resource_freshness_functionality_multi_patient_and_routes(scene):
 c,m=scene;facilities=deepcopy(c.state['facilities']);req=[['bed','functional_ventilator']]*2
 r=rank_facilities(c.graph,m['end'],facilities,req,0,{})
 assert [f['id'] for f in r['candidates']]==['F-3'];assert r['demand']['functional_ventilator']==2
 facilities['F-3']['resources']['functional_ventilator']['functional']=False
 assert not rank_facilities(c.graph,m['end'],facilities,req,0,{})['candidates']
 for f in facilities.values():f['resources']['bed']['available']=None
 assert not rank_facilities(c.graph,m['end'],facilities,[['bed']],0,{})['candidates']
 assert not rank_facilities(c.graph,m['end'],c.state['facilities'],[['bed']],1800,{})['candidates']
 blocked={edge:dict(blocked=True) for edge in c.graph.edges}
 assert not rank_facilities(c.graph,m['end'],c.state['facilities'],[['bed']],0,blocked)['candidates']
 r=rank_facilities(c.graph,m['end'],c.state['facilities'],[['bed']],0,{})
 assert len(r['candidates'])==3 and all(not x['provenance']['field_validated'] for x in r['candidates'])
 assert r==rank_facilities(c.graph,m['end'],c.state['facilities'],[['bed']],0,{})

def test_selection_revalidates_capacity_and_privacy(scene):
 c,m=scene;m=prepared(c,m);r=m['assessment']['recommendations'];key=r['candidates'][0]['id']
 with c.change():c.state['facilities'][key]['resources']['bed']['available']=0
 with pytest.raises(LiveError,match='FACILITY_CHANGED'):call(c,m,'SELECT',facility=key)
 assert c.state['missions'][m['id']]['assessment']['selected'] is None
 assert 'assessment' not in c.snapshot('citizen')['missions'][m['id']]
 assert 'assessment' not in c.snapshot('control')['missions'][m['id']]
 assert 'assessment' not in c.snapshot('crew','not_assigned')['missions'][m['id']]
 assert 'assessment' in c.snapshot('crew',m['ambulance'])['missions'][m['id']]
 assert all('patients' not in event for event in c.snapshot()['events'])
 c.fail()
 with pytest.raises(LiveError,match='SIMULATION_NOT_READY'):call(c,c.state['missions'][m['id']],'RANK')

def test_ranking_consumes_offline_costs_and_preserves_provenance(scene):
 c,m=scene;baseline=rank_facilities(c.graph,m['end'],c.state['facilities'],[['bed']],0,{})
 costs={k:dict(seconds=3*e['length']/e['speed'],source='OFFLINE_TEST_REPLAY',source_time='TEST_CLOCK_0') for k,e in c.graph.edges.items()}
 changed=rank_facilities(c.graph,m['end'],c.state['facilities'],[['bed']],0,costs)
 first={f['id']:f for f in baseline['candidates']}
 for f in changed['candidates']:
  assert f['eta_seconds']==pytest.approx(first[f['id']]['eta_seconds']*3)
  assert f['provenance']['label']=='TRAFFIC_ASSISTED_ESTIMATE' and f['provenance']['sources']==['OFFLINE_TEST_REPLAY']
 assert not changed['field_validated'] and changed['advisory_only']
