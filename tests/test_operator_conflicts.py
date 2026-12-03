"""Real competing SQLite connections retain one authoritative TEST decision."""
from concurrent.futures import ThreadPoolExecutor
import threading
import pytest
from test_missions import setup,assigned,act
from citybrain.live.graph import LiveError
from citybrain.live.missions import Missions
from citybrain.live.service import LiveService
from citybrain.live.store import Store


def connection(service):
    return Store(service.store.db.execute('PRAGMA database_list').fetchone()[2])


@pytest.mark.parametrize('same_mission',[False,True])
def test_competing_assignments_have_one_winner_across_connections(setup,same_mission):
    s,m,key,path,_=setup;act(m,key,'VERIFY')
    other=key
    if not same_mission:
        incident=s.submit(dict(test=True,confirmed=True,type='OTHER_TEST',coordinates=s.graph.point_at(path[10],.5)))
        other=m.create(incident)['id'];act(m,other,'VERIFY')
    fresh=connection(s);second=Missions(LiveService(store=fresh,clock=s.clock,graph=s.graph));barrier=threading.Barrier(2)
    try:
        def assign(item):
            engine,mission=item;barrier.wait(timeout=5)
            try:return act(engine,mission,'ASSIGN',ambulance_id='TEST-1',incident_edge=path[10])['id']
            except LiveError as error:return error.code
        with ThreadPoolExecutor(2) as pool:results=list(pool.map(assign,[(m,key),(second,other)]))
        assert sum(result in {key,other} for result in results)==1
        assert ('INVALID_MISSION_TRANSITION' if same_mission else 'AMBULANCE_UNAVAILABLE_OR_UNREACHABLE') in results
        assert sum(m.get(k)['ambulance_id']=='TEST-1' for k in {key,other})==1
        assert sum(e['action']=='ASSIGN' for k in {key,other} for e in m.get(k)['history'])==1
        assert s.store.get('fleet','TEST-1')['mission_id'] in {key,other}
        assert s.store.get('fleet','TEST-2')['available']
    finally:fresh.close()


def test_competing_approvals_have_one_atomic_winner(setup):
    s,m,key,path,_=assigned(setup);m.route(key,dict(incident_edge=path[10]));expected=m.get(key)['recommendation']['id']
    fresh=connection(s);second=Missions(LiveService(store=fresh,clock=s.clock,graph=s.graph));barrier=threading.Barrier(2)
    try:
        def approve(engine):
            barrier.wait(timeout=5)
            try:return act(engine,key,'APPROVE',recommendation_id=expected)['recommendation']['status']
            except LiveError as error:return error.code
        with ThreadPoolExecutor(2) as pool:results=list(pool.map(approve,[m,second]))
        assert sorted(results)==['APPROVED','INVALID_RECOMMENDATION_TRANSITION']
        assert sum(e['action']=='APPROVE' for e in m.get(key)['history'])==1
        assert m.get(key)['recommendation']['id']==expected
    finally:fresh.close()


@pytest.mark.parametrize('error_class',[LiveError,KeyboardInterrupt])
def test_failed_mission_collection_rolls_back_approval_and_engine_audit(setup,monkeypatch,error_class):
    s,m,key,path,_=assigned(setup);m.route(key,dict(incident_edge=path[10]));before=m.get(key);audit=s.store.rows('audit')
    def fail(*args):raise error_class('INJECTED_COLLECTION_FAILURE')
    monkeypatch.setattr(m,'collect',fail)
    with pytest.raises(error_class,match='INJECTED_COLLECTION_FAILURE'):act(m,key,'APPROVE',recommendation_id=before['recommendation']['id'])
    assert not s.store.db.in_transaction
    assert m.get(key)==before
    assert s.store.rows('audit')==audit
