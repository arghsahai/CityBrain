"""Missing retained TEST references fail closed without blocking healthy missions."""
from datetime import timedelta
from copy import deepcopy
import pytest
from test_missions import setup,assigned,act
from test_crew import crew_api,enroll
from citybrain.live.graph import LiveError


def test_missing_fleet_marks_read_unavailable_and_operator_can_cancel(setup):
    s,m,key,path,_=assigned(setup);m.route(key,dict(incident_edge=path[10]));s.store.delete('fleet','TEST-1')
    view=m.refresh(key)
    assert view['recommendation']['status']=='UNAVAILABLE' and not view['guidance']['usable']
    assert view['recovery']['reason']=='AMBULANCE_RETAINED_DATA_UNAVAILABLE'
    with pytest.raises(LiveError):act(m,key,'START',recommendation_id=view['recommendation']['id'])
    act(m,key,'CANCEL');assert m.get(key)['state']=='CANCELLED'
    assert s.store.get('fleet','TEST-1') is None


@pytest.mark.parametrize('reassigned',[False,True])
def test_cancel_does_not_release_a_recreated_resource(setup,reassigned):
    s,m,key,path,_=assigned(setup);s.store.delete('fleet','TEST-1')
    m.fleet(dict(id='TEST-1',available=False,edge=path[0],coordinates=s.graph.point_at(path[0],.5)))
    if reassigned:
        m.fleet(dict(id='TEST-1',available=True,edge=path[0],coordinates=s.graph.point_at(path[0],.5)))
        incident=s.submit(dict(test=True,confirmed=True,type='OTHER_TEST',coordinates=s.graph.point_at(path[11],.5)))
        other=m.create(incident)['id'];act(m,other,'VERIFY');act(m,other,'ASSIGN',ambulance_id='TEST-1',incident_edge=path[11])
    before=deepcopy(s.store.get('fleet','TEST-1'));act(m,key,'CANCEL')
    assert s.store.get('fleet','TEST-1')==before


def test_actual_retention_pruning_leaves_explicit_recovery_not_fake_arrival(setup):
    s,m,key,path,clock=assigned(setup)
    clock[0]+=timedelta(hours=23);m.route(key,dict(incident_edge=path[10]))
    clock[0]+=timedelta(hours=1,seconds=1);s.state()
    assert m.get(key) and s.store.get('fleet','TEST-1') is None
    view=m.refresh(key);assert view['recovery'] and view['recommendation']['status']=='UNAVAILABLE'
    assert not view['arrival_confirmations'] and view['state']=='ASSIGNED'
    act(m,key,'CANCEL');assert m.public(key)['state']=='CANCELLED'


def test_missing_mission_releases_orphan_as_unavailable_and_stops_gps(crew_api):
    call,s,m,keys,path,_=crew_api;token=enroll(call)
    call('gps-start',dict(id=keys[0],confirmed=True),token)
    s.store.delete('missions',keys[0]);code,view=call('missions',token=token)
    assert code==200 and view['missions']==[] and view['recovery']
    fleet=s.store.get('fleet','TEST-1');assert fleet['mission_id'] is None and fleet['available'] is False
    assert not s.store.get('gps','TEST-CREW-1')['active']
    assert s.store.get('fleet','TEST-2')['mission_id']==keys[1]
    assert call('fleet',dict(id='TEST-1',available=True,edge=path[0],coordinates=s.graph.point_at(path[0],.5)),token)[0]==200
    assert s.store.get('fleet','TEST-1')['available']


def test_broken_assignment_does_not_hide_healthy_operator_queue(crew_api):
    call,s,m,keys,path,_=crew_api;m.route(keys[0],dict(incident_edge=path[11]));s.store.delete('fleet','TEST-1')
    code,view=call('missions');assert code==200
    rows={row['id']:row for row in view['missions']}
    assert rows[keys[0]]['recovery'] and rows[keys[0]]['recommendation']['status']=='UNAVAILABLE'
    assert rows[keys[1]]['state']=='ASSIGNED' and not rows[keys[1]].get('recovery')
    assert set(m.public(keys[0]))=={'id','state','test','updated_at'}


def test_missing_incident_stops_consent_and_blocks_navigation(crew_api):
    call,s,m,keys,path,_=crew_api;token=enroll(call);key=keys[0]
    call('gps-start',dict(id=key,confirmed=True),token)
    s.store.delete('incidents',m.get(key)['incident_id'])
    view=m.refresh(key)
    assert view['recovery']['reason']=='INCIDENT_RETAINED_DATA_UNAVAILABLE'
    assert not s.store.get('gps','TEST-CREW-1')['active']
    assert call('mission-action',dict(id=key,action='START'),token)[0]!=200
    assert m.get(key)['state']=='ASSIGNED' and not m.get(key)['arrival_confirmations']


def test_orphan_cleanup_releases_only_its_test_transport_reservation(setup):
    from test_missions import assessed
    from citybrain.live.transport import Transport
    s,m,key,path,_=assessed(setup);hid=s.directory[0]['id']
    s.hospital_update(hid,dict(accepting=True,beds=1),'qualified-test-staff')
    act(m,key,'REQUEST_TRANSPORT',hospital_id=hid);rid=m.get(key)['transport_request_id']
    Transport(m).decide(rid,hid,dict(decision='ACCEPTED',qualified=True))
    assert Transport(m).available(hid)['beds']==0
    s.store.delete('missions',key);m.operator_view()
    assert s.store.get('transports',rid)['state']=='CANCELLED'
    assert Transport(m).available(hid)['beds']==1
    assert not s.store.get('fleet','TEST-1')['available']
