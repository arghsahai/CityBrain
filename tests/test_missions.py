from datetime import datetime,timezone,timedelta
import json
import pytest
from citybrain.live.service import LiveService
from citybrain.live.store import Store
from citybrain.live.missions import Missions
from citybrain.live.graph import LiveError
from citybrain.chennai.network import PILOT

@pytest.fixture
def setup(tmp_path):
    clock=[datetime(2026,12,1,tzinfo=timezone.utc)]
    s=LiveService(store=Store(str(tmp_path/'state.sqlite')),clock=lambda:clock[0]);m=Missions(s)
    path=next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()))
    incident=s.submit(dict(test=True,confirmed=True,type='ROAD_COLLISION',coordinates=s.graph.point_at(path[10],.5)))
    mission=m.create(incident)
    for i in (1,2):m.fleet(dict(id=f'TEST-{i}',available=True,edge=path[0],coordinates=s.graph.point_at(path[0],.5)))
    yield s,m,mission['id'],path,clock
    s.store.close()

def act(m,key,action,**kw):return m.action(key,dict(action=action,**kw))

def depart(m,key,path):
    m.route(key,dict(incident_edge=path[10]));r=m.get(key)['recommendation'];act(m,key,'APPROVE',recommendation_id=r['id']);act(m,key,'START',recommendation_id=m.get(key)['recommendation']['id'])

def assigned(setup):
    s,m,key,path,clock=setup;act(m,key,'VERIFY');act(m,key,'ASSIGN',ambulance_id='TEST-1',incident_edge=path[10]);return s,m,key,path,clock

def hospital_leg(setup):
    s,m,key,path,clock=assigned(setup);depart(m,key,path)
    end=m.get(key)['recommendation']['geometry'][-1]
    m.position(key,dict(edge=end['edge'],coordinates=end['coordinates'][-1]))
    act(m,key,'ARRIVE',confirmed=True)
    act(m,key,'ASSESS',assessment=dict(patient_count=1,icu=False,trauma=False,qualified=True))
    hid=s.directory[0]['id'];s.hospital_update(hid,dict(accepting=True,beds=2),'qualified-test-staff')
    accept_transport(m,key,hid)
    act(m,key,'CONFIRM_HOSPITAL',hospital_id=hid,qualified=True)
    m.route(key,dict(incident_edge=path[10]));r=m.get(key)['recommendation'];act(m,key,'APPROVE',recommendation_id=r['id']);act(m,key,'START',recommendation_id=m.get(key)['recommendation']['id'])
    return s,m,key,path,clock

def test_full_mission_and_persistence(setup):
    s,m,key,path,clock=hospital_leg(setup)
    e=m.get(key)['recommendation']['geometry'][4];m.position(key,dict(edge=e['edge'],coordinates=e['coordinates'][-1]))
    assert m.refresh(key)['recommendation']['status']!='UNAVAILABLE'
    assert m.get(key)['hospital_id']==s.directory[0]['id']
    end=m.get(key)['recommendation']['geometry'][-1]
    m.position(key,dict(edge=end['edge'],coordinates=end['coordinates'][-1]));act(m,key,'ARRIVE',confirmed=True)
    assert m.get(key)['state']=='COMPLETED'
    assert s.store.get('fleet','TEST-1')['available']
    restored=Missions(LiveService(store=s.store,clock=s.clock,graph=s.graph));assert restored.get(key)['arrival_confirmations']['hospital']
    with pytest.raises(LiveError):act(m,key,'CANCEL')

def test_duplicate_assignment_invalid_transition_and_cancel(setup):
    s,m,key,path,_=assigned(setup)
    with pytest.raises(LiveError):act(m,key,'ASSESS',assessment={})
    other=s.submit(dict(test=True,confirmed=True,type='OTHER_TEST',coordinates=s.graph.point_at(path[11],.5)))
    second=m.create(other)['id'];act(m,second,'VERIFY')
    with pytest.raises(LiveError):act(m,second,'ASSIGN',ambulance_id='TEST-1',incident_edge=path[11])
    assert m.rank(second,path[11])[0]['id']=='TEST-2'
    act(m,key,'CANCEL');assert s.store.get('fleet','TEST-1')['available']
    assert 'assessment' not in m.public(key)

def test_explicit_arrival_and_assessment_validation(setup):
    s,m,key,path,_=assigned(setup);depart(m,key,path)
    with pytest.raises(LiveError):act(m,key,'ARRIVE',confirmed=True)
    end=m.get(key)['recommendation']['geometry'][-1];m.position(key,dict(edge=end['edge'],coordinates=end['coordinates'][-1]))
    with pytest.raises(LiveError):act(m,key,'ARRIVE')
    act(m,key,'ARRIVE',confirmed=True)
    for a in [dict(patient_count=0,icu=False,trauma=False,qualified=True),dict(patient_count=1,icu=False,trauma=False,qualified=False),dict(patient_count=1,icu=False,trauma=False,qualified=True,name='identifier')]:
        with pytest.raises(LiveError):act(m,key,'ASSESS',assessment=a)

def test_stale_confirmed_hospital_is_not_silently_changed(setup):
    s,m,key,path,clock=hospital_leg(setup);hid=m.get(key)['hospital_id'];clock[0]+=timedelta(seconds=901)
    with pytest.raises(LiveError):act(m,key,'ARRIVE',confirmed=True)
    result=m.refresh(key);assert result['hospital_id']==hid
    assert result['recommendation']['status']=='UNAVAILABLE'
    with pytest.raises(LiveError):act(m,key,'ARRIVE',confirmed=True)


def test_new_database_connection_recovers_mission_and_fleet(setup):
    s,m,key,path,_=assigned(setup)
    dbpath=s.store.db.execute('PRAGMA database_list').fetchone()[2]
    fresh=Store(dbpath)
    try:
        recovered=Missions(LiveService(store=fresh,clock=s.clock,graph=s.graph))
        assert recovered.get(key)['state']=='ASSIGNED'
        assert fresh.get('fleet','TEST-1')['mission_id']==key
    finally:fresh.close()


def test_rank_hospitals_uses_fresh_capacity_and_preserves_confirmation(setup):
    s,m,key,path,clock=assigned(setup);depart(m,key,path)
    end=m.get(key)['recommendation']['geometry'][-1]
    m.position(key,dict(edge=end['edge'],coordinates=end['coordinates'][-1]))
    act(m,key,'ARRIVE',confirmed=True)
    act(m,key,'ASSESS',assessment=dict(patient_count=1,icu=False,trauma=False,qualified=True))
    for h in s.directory:s.hospital_update(h['id'],dict(accepting=True,beds=2),'test-staff')
    ranked=m.hospitals(key)
    assert ranked and ranked==sorted(ranked,key=lambda r:(r['eta_seconds'],r['id']))
    assert all(r['eta_provenance']['field_validated'] is False for r in ranked)
    assert m.get(key)['hospital_id'] is None
    for h in s.directory:s.hospital_update(h['id'],dict(accepting=True,beds=0),'test-staff')
    assert m.hospitals(key)==[]
    for h in s.directory:s.hospital_update(h['id'],dict(accepting=True,beds=2),'test-staff')
    clock[0]+=timedelta(seconds=901)
    assert m.hospitals(key)==[]


def test_guidance_reassesses_manual_off_route_and_retains_hospital(setup):
    s,m,key,path,_=hospital_leg(setup)
    old=m.get(key)['recommendation']['route']
    edge=next(e for e in path if e not in old)
    m.position(key,dict(edge=edge,coordinates=s.graph.point_at(edge,.5)))
    row=m.refresh(key,force=True)
    assert row['guidance']['off_route_event']['detected']
    assert row['hospital_id']==s.directory[0]['id']
    assert row['guidance']['position_source']=='MANUAL_TEST'
    assert row['guidance']['position']['edge']==edge
    assert not row['guidance']['field_validated']
    assert 'guidance' not in m.public(key)


def assessed(setup,**changes):
    s,m,key,path,clock=assigned(setup);depart(m,key,path)
    end=m.get(key)['recommendation']['geometry'][-1]
    m.position(key,dict(edge=end['edge'],coordinates=end['coordinates'][-1]));act(m,key,'ARRIVE',confirmed=True)
    act(m,key,'ASSESS',assessment=dict(dict(patient_count=1,icu=False,trauma=False,qualified=True),**changes))
    return s,m,key,path,clock


def test_structured_requirements_drive_hospital_candidates_and_confirmation(setup):
    s,m,key,path,_=assessed(setup,urgency='URGENT',required_capabilities=['OXYGEN'],logistics=['STRETCHER'])
    hid=s.directory[0]['id'];s.hospital_update(hid,dict(accepting=True,beds=2),'staff')
    assert m.hospitals(key)==[]
    with pytest.raises(LiveError,match='FRESH_SUITABLE_HOSPITAL_REQUIRED'):act(m,key,'CONFIRM_HOSPITAL',hospital_id=hid,qualified=True)
    s.hospital_update(hid,dict(accepting=True,beds=2,capabilities=['OXYGEN']),'staff')
    assert m.hospitals(key)[0]['id']==hid
    assert m.get(key)['assessment']['assessed_at']
    accept_transport(m,key,hid)
    act(m,key,'CONFIRM_HOSPITAL',hospital_id=hid,qualified=True)
    m.route(key,dict(incident_edge=path[10]))
    assert m.get(key)['recommendation']['hospital']['id']==hid


def test_no_transport_requires_separate_confirmation_and_releases_resource(setup):
    s,m,key,path,_=assessed(setup,transport_required=False)
    assert m.hospitals(key)==[]
    with pytest.raises(LiveError):act(m,key,'COMPLETE_NO_TRANSPORT',qualified=True)
    act(m,key,'COMPLETE_NO_TRANSPORT',qualified=True,confirmed=True)
    assert m.get(key)['state']=='COMPLETED'
    assert m.get(key)['completion_reason']=='QUALIFIED_TEST_NO_TRANSPORT'
    assert 'hospital' not in m.get(key)['arrival_confirmations']
    assert s.store.get('fleet','TEST-1')['available']


def accept_transport(m,key,hid):
    from citybrain.live.transport import Transport
    act(m,key,'REQUEST_TRANSPORT',hospital_id=hid)
    Transport(m).decide(m.get(key)['transport_request_id'],hid,dict(decision='ACCEPTED',qualified=True))


def test_public_timeline_reports_only_recorded_states_and_no_private_data(setup):
    s,m,key,path,_=assessed(setup,transport_required=False)
    act(m,key,'COMPLETE_NO_TRANSPORT',qualified=True,confirmed=True)
    public=m.public_timeline(key)
    states=[e['state'] for e in public['events']]
    assert states==['REPORTED','VERIFIED','ASSIGNED','EN_ROUTE_TO_INCIDENT','AT_INCIDENT','ASSESSED','COMPLETED']
    assert all(set(e)=={'state','at'} for e in public['events'])
    assert set(public)=={'id','state','test','updated_at','events','partial'}
    assert not public['partial']
    # Older records have no state-at-transition; do not reconstruct guessed history.
    old=m.get(key);old['history']=[dict(action='REPORTED',at=old['updated_at'])]
    with m.transaction():m.save('missions',old)
    assert m.public_timeline(key)['partial'] and m.public_timeline(key)['events']==[]


def test_resource_cards_use_actual_position_distance_and_provenance(setup):
    s,m,key,path,_=setup
    act(m,key,'VERIFY')
    rows=m.rank(key,path[10])
    assert {r['id'] for r in rows}=={'TEST-1','TEST-2'}
    for row in rows:
        fleet=s.store.get('fleet',row['id'])
        route=s.graph.route(fleet['position'],s.graph.snap(s.store.get('incidents',m.get(key)['incident_id'])['coordinates'],path[10]),{})
        assert row['coordinates']==fleet['position']['coordinates']
        assert row['source']==fleet['source']=='MANUAL_TEST'
        assert row['distance_m']==pytest.approx(sum(c['distance_m'] for c in route['components']))
        assert row['eta_provenance']['field_validated'] is False
    assert m.get(key)['state']=='VERIFIED'  # Ranking is not assignment.


@pytest.mark.parametrize('leg',['incident','hospital'])
def test_arrival_cannot_bypass_review_after_actual_traffic_change(setup,leg):
    from citybrain.live.traffic import OfflineTraffic
    if leg=='hospital':s,m,key,path,clock=hospital_leg(setup)
    else:
        s,m,key,path,clock=assigned(setup);depart(m,key,path)
    s.traffic=OfflineTraffic(s.graph,s.clock)
    try:
        end=m.get(key)['recommendation']['geometry'][-1]
        m.position(key,dict(edge=end['edge'],coordinates=end['coordinates'][-1]))
        s.traffic.inject(dict(edge=end['edge'],condition='FLOW'))
        current=m.refresh(key);pending=current['recommendation']
        assert pending['status']=='PENDING_OPERATOR_REVIEW'
        with pytest.raises(LiveError,match='APPROVED_ROUTE_REQUIRED'):
            act(m,key,'ARRIVE',confirmed=True,recommendation_id=pending['id'])
        assert leg not in m.get(key)['arrival_confirmations']
        assert m.get(key)['state']=='EN_ROUTE_TO_'+leg.upper()
        act(m,key,'APPROVE',recommendation_id=pending['id'])
        act(m,key,'ARRIVE',confirmed=True,recommendation_id=m.get(key)['recommendation']['id'])
        assert m.get(key)['state']==('AT_INCIDENT' if leg=='incident' else 'COMPLETED')
    finally:s.traffic.close()


def test_arrival_rejects_stale_supplied_route_id_even_after_new_route_approved(setup):
    s,m,key,path,clock=assigned(setup);depart(m,key,path)
    old=m.get(key)['recommendation']['id'];end=m.get(key)['recommendation']['geometry'][-1]
    m.position(key,dict(edge=end['edge'],coordinates=end['coordinates'][-1]))
    current=m.refresh(key,force=True)['recommendation'];assert current['id']!=old
    act(m,key,'APPROVE',recommendation_id=current['id'])
    with pytest.raises(LiveError,match='RECOMMENDATION_CHANGED_REVIEW_AGAIN'):
        act(m,key,'ARRIVE',confirmed=True,recommendation_id=old)
    assert m.get(key)['state']=='EN_ROUTE_TO_INCIDENT'
    act(m,key,'ARRIVE',confirmed=True,recommendation_id=current['id'])
    assert m.get(key)['state']=='AT_INCIDENT'


@pytest.mark.parametrize('leg',['incident','hospital'])
def test_forward_progress_keeps_exact_reviewed_route_and_updates_remaining_guidance(setup,leg):
    from copy import deepcopy
    if leg=='hospital':s,m,key,path,clock=hospital_leg(setup)
    else:
        s,m,key,path,clock=assigned(setup);depart(m,key,path)
    approved=deepcopy(m.get(key)['recommendation']);before=m.describe(m.get(key))['guidance']['distance_m']
    edge=approved['geometry'][1];point=s.graph.point_at(edge['edge'],.5)
    moved=m.position(key,dict(edge=edge['edge'],coordinates=point))
    assert moved['recommendation']==approved  # Never mutate exact reviewed geometry/ID.
    g=m.describe(moved)['guidance'];assert 0<=g['distance_m']<before
    assert g['eta_provenance']['estimated_distance_m']==pytest.approx(g['distance_m'])
    assert g['eta_provenance']['field_validated'] is False
    clock[0]+=timedelta(seconds=70)
    current=m.refresh(key)
    assert current['recommendation']==approved and current['guidance']['distance_m']==g['distance_m']
    recovered=Missions(LiveService(store=s.store,clock=s.clock,graph=s.graph))
    assert recovered.refresh(key)['guidance']['distance_m']==g['distance_m']


def test_backward_motion_requires_review_even_within_original_approved_edge(setup):
    s,m,key,path,_=assigned(setup);depart(m,key,path);approved=m.get(key)['recommendation']['id']
    m.position(key,dict(edge=path[0],coordinates=s.graph.point_at(path[0],.8)))
    assert m.get(key)['recommendation']['id']==approved
    m.position(key,dict(edge=path[0],coordinates=s.graph.point_at(path[0],.6)))
    assert m.get(key)['recommendation']['id']!=approved
    assert m.get(key)['recommendation']['status']=='PENDING_OPERATOR_REVIEW'


def test_same_flow_speed_with_new_observation_still_invalidates_review(setup):
    from citybrain.live.traffic import OfflineTraffic
    s,m,key,path,_=assigned(setup);s.traffic=OfflineTraffic(s.graph,s.clock)
    try:
        s.traffic.inject(dict(edge=path[0],condition='FLOW'));depart(m,key,path)
        approved=m.get(key)['recommendation']['id']
        m.position(key,dict(edge=path[0],coordinates=s.graph.point_at(path[0],.7)))
        assert m.get(key)['recommendation']['id']==approved
        s.traffic.inject(dict(edge=path[0],condition='FLOW'));new=m.refresh(key)['recommendation']
        assert new['id']!=approved and new['status']=='PENDING_OPERATOR_REVIEW'
    finally:s.traffic.close()
