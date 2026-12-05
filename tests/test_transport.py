from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import pytest
from test_missions import setup,assessed,act,depart
from test_crew import crew_api
from citybrain.live.graph import LiveError
from citybrain.live.missions import Missions
from citybrain.live.service import LiveService
from citybrain.live.store import Store
from citybrain.live.transport import Transport


def request(m,key,hid):
    act(m,key,'REQUEST_TRANSPORT',hospital_id=hid)
    return m.get(key)['transport_request_id']


def test_transport_scope_duplicates_decline_expiry_and_cancellation(setup):
    s,m,key,path,clock=assessed(setup)
    hid=s.directory[0]['id'];s.hospital_update(hid,dict(accepting=True,beds=2),'staff');t=Transport(m)
    with pytest.raises(LiveError,match='MISSION_HOSPITAL_ACCEPTANCE_REQUIRED'):act(m,key,'CONFIRM_HOSPITAL',hospital_id=hid,qualified=True)
    rid=request(m,key,hid);assert request(m,key,hid)==rid
    assert len(s.store.rows('transports'))==1
    with pytest.raises(LiveError,match='FACILITY_TRANSPORT_SCOPE_REQUIRED'):t.decide(rid,s.directory[1]['id'],dict(decision='ACCEPTED',qualified=True))
    with pytest.raises(LiveError):t.decide(rid,hid,dict(decision='ACCEPTED',qualified=False))
    t.decide(rid,hid,dict(decision='DECLINED',qualified=True))
    assert t.inbox(hid)[0]['state']=='DECLINED'
    next_id=request(m,key,hid);assert next_id!=rid
    clock[0]+=timedelta(seconds=301)
    assert next(r for r in t.inbox(hid) if r['id']==next_id)['state']=='EXPIRED'
    with pytest.raises(LiveError):t.decide(next_id,hid,dict(decision='ACCEPTED',qualified=True))
    third=request(m,key,hid);act(m,key,'CANCEL')
    assert s.store.get('transports',third)['state']=='CANCELLED'


def test_accepted_request_recovery_revalidation_and_explicit_reselection(setup):
    s,m,key,path,clock=assessed(setup);hid=s.directory[0]['id'];t=Transport(m)
    s.hospital_update(hid,dict(accepting=True,beds=2),'staff');rid=request(m,key,hid)
    t.decide(rid,hid,dict(decision='ACCEPTED',qualified=True));act(m,key,'CONFIRM_HOSPITAL',hospital_id=hid,qualified=True)
    depart(m,key,path)
    segment=m.get(key)['recommendation']['geometry'][3]
    m.position(key,dict(edge=segment['edge'],coordinates=segment['coordinates'][-1]))
    fresh=Store(s.store.db.execute('PRAGMA database_list').fetchone()[2])
    try:
        restored=Missions(LiveService(store=fresh,clock=s.clock,graph=s.graph))
        assert restored.refresh(key)['transport_requests'][0]['state']=='ACCEPTED'
    finally:fresh.close()
    clock[0]+=timedelta(seconds=901)
    row=m.refresh(key);assert row['recommendation']['status']=='UNAVAILABLE' and row['hospital_id']==hid
    with pytest.raises(LiveError):act(m,key,'ARRIVE',confirmed=True)
    act(m,key,'RESELECT_HOSPITAL',qualified=True)
    assert m.get(key)['hospital_id'] is None and m.get(key)['state']=='ASSESSED'
    s.hospital_update(hid,dict(accepting=True,beds=2),'staff')
    assert m.hospitals(key)
    renewed=request(m,key,hid);t.decide(renewed,hid,dict(decision='ACCEPTED',qualified=True))
    act(m,key,'CONFIRM_HOSPITAL',hospital_id=hid,qualified=True)
    m.route(key,dict(incident_edge=path[10]))
    assert m.get(key)['recommendation']['hospital']['id']==hid


def test_competing_facility_acceptances_reserve_capacity_across_connections(setup):
    s,m,key,path,_=assessed(setup);hid=s.directory[0]['id']
    incident=s.submit(dict(test=True,confirmed=True,type='OTHER_TEST',coordinates=s.graph.point_at(path[10],.5)))
    other=m.create(incident)['id'];act(m,other,'VERIFY');act(m,other,'ASSIGN',ambulance_id='TEST-2',incident_edge=path[10]);depart(m,other,path)
    end=m.get(other)['recommendation']['geometry'][-1];m.position(other,dict(edge=end['edge'],coordinates=end['coordinates'][-1]));act(m,other,'ARRIVE',confirmed=True)
    act(m,other,'ASSESS',assessment=dict(patient_count=1,icu=False,trauma=False,qualified=True))
    s.hospital_update(hid,dict(accepting=True,beds=1),'staff')
    ids=[request(m,k,hid) for k in (key,other)]
    fresh=Store(s.store.db.execute('PRAGMA database_list').fetchone()[2]);second=Missions(LiveService(store=fresh,clock=s.clock,graph=s.graph))
    try:
        def accept(pair):
            instance,rid=pair
            try:return Transport(instance).decide(rid,hid,dict(decision='ACCEPTED',qualified=True))['state']
            except LiveError as error:return error.code
        with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(accept,[(m,ids[0]),(second,ids[1])]))
        assert sorted(results)==['ACCEPTED','FRESH_CAPACITY_AND_CAPABILITIES_REQUIRED']
        accepted=next(r for r in s.store.rows('transports') if r['state']=='ACCEPTED')
        loser=next(r['mission_id'] for r in s.store.rows('transports') if r['state']=='REQUESTED')
        assert m.hospitals(loser)==[]
        act(m,accepted['mission_id'],'CANCEL')
        pending=next(r for r in s.store.rows('transports') if r['state']=='REQUESTED')
        assert Transport(m).decide(pending['id'],hid,dict(decision='ACCEPTED',qualified=True))['state']=='ACCEPTED'
    finally:fresh.close()


def test_transport_http_authorization_and_facility_scope(crew_api):
    from test_crew import enroll,OP,HOSP
    call,s,m,keys,path,_=crew_api;token=enroll(call)
    assert call('transport-requests',token=None)[0]==403
    assert call('transport-requests',token=OP)[0]==403
    assert call('transport-requests',token=token)[0]==403
    assert call('transport-decision',dict(id='unknown',decision='ACCEPTED',qualified=True),OP)[0]==403
    assert call('transport-decision',dict(id='unknown',decision='ACCEPTED',qualified=True),token)[0]==403
    assert call('transport-decision',dict(id='unknown',decision='ACCEPTED',qualified=True),HOSP)[1]['error']=='FACILITY_TRANSPORT_SCOPE_REQUIRED'
    assert call('transport-requests',token=HOSP)==(200,[])


def test_facility_eta_tracks_approved_remaining_progress_not_frozen_full_route(setup):
    s,m,key,path,_=assessed(setup);hid=s.directory[0]['id'];t=Transport(m)
    s.hospital_update(hid,dict(accepting=True,beds=2),'staff');rid=request(m,key,hid)
    t.decide(rid,hid,dict(decision='ACCEPTED',qualified=True));act(m,key,'CONFIRM_HOSPITAL',hospital_id=hid,qualified=True);depart(m,key,path)
    approved=m.get(key)['recommendation'];segment=approved['geometry'][1]
    m.position(key,dict(edge=segment['edge'],coordinates=s.graph.point_at(segment['edge'],.5)))
    mission=m.get(key);progress=mission['route_progress']
    assert mission['recommendation']['id']==approved['id']
    assert progress['eta_seconds']<approved['eta_seconds']
    row=t.inbox(hid)[0]
    assert row['current_eta_seconds']==progress['eta_seconds']
    assert row['current_eta_provenance']==progress['eta_provenance']
    # Unrelated progress must never be attached to the currently reviewed route.
    mission['recommendation']['status']='PENDING_OPERATOR_REVIEW'
    with m.transaction():m.save('missions',mission)
    assert t.inbox(hid)[0]['current_eta_seconds']==approved['eta_seconds']
    mission['recommendation']['status']='ACKNOWLEDGED';mission['route_progress']['recommendation_id']='obsolete'
    with m.transaction():m.save('missions',mission)
    assert t.inbox(hid)[0]['current_eta_seconds']==approved['eta_seconds']
