"""Actual graph/store isolation, both-leg restart, first-binding races and wider traffic."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timedelta,timezone
from copy import deepcopy
import json,threading,time
import pytest
from test_routing_profiles import bundle
from citybrain.chennai.network import PILOT
from citybrain.live.graph import PilotGraph,LiveError
from citybrain.live.routing_profiles import select_graph
from citybrain.live.service import LiveService
from citybrain.live.store import Store
from citybrain.live.missions import Missions
from citybrain.live.traffic import OfflineTraffic
from citybrain.live.transport import Transport


def graph_for(profile,bundle):return select_graph(profile,bundle if profile!='pilot' else None)

def assigned(path,graph):
    s=LiveService(store=Store(path),graph=graph,clock=lambda:datetime(2026,12,6,tzinfo=timezone.utc));m=Missions(s)
    roads=next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()))
    m.fleet(dict(id='TEST-NETWORK',available=True,edge=roads[0],coordinates=graph.point_at(roads[0],.5)))
    incident=s.submit(dict(test=True,confirmed=True,type='OTHER_TEST',coordinates=graph.point_at(roads[10],.5)))
    key=m.create(incident)['id'];m.action(key,dict(action='VERIFY'));m.action(key,dict(action='ASSIGN',ambulance_id='TEST-NETWORK',incident_edge=roads[10]));m.route(key,dict(incident_edge=roads[10]));m.action(key,dict(action='APPROVE',recommendation_id=m.get(key)['recommendation']['id']))
    return s,m,key,roads

@pytest.mark.parametrize('profile',['pilot','retained-expanded-test'])
@pytest.mark.parametrize('leg',['incident','hospital'])
def test_current_approved_mission_survives_same_graph_new_connection(tmp_path,bundle,profile,leg):
    path=tmp_path/'state.sqlite';s,m,key,roads=assigned(path,graph_for(profile,bundle))
    try:
        m.action(key,dict(action='START',recommendation_id=m.get(key)['recommendation']['id']))
        if leg=='hospital':
            end=m.get(key)['recommendation']['geometry'][-1];m.position(key,dict(edge=end['edge'],coordinates=end['coordinates'][-1]));m.action(key,dict(action='ARRIVE',confirmed=True));m.action(key,dict(action='ASSESS',assessment=dict(patient_count=1,icu=False,trauma=False,qualified=True)))
            incident=s.graph.snap(s.store.get('incidents',m.get(key)['incident_id'])['coordinates'],roads[10]);facility=None
            for candidate in s.directory:
                if candidate.get('routing_eligible') is False:continue
                try:s.graph.route(incident,s.graph.snap(candidate['coordinates'],candidate['destination_edge']))
                except LiveError:continue
                facility=candidate;break
            assert facility is not None
            hid=facility['id'];s.hospital_update(hid,dict(accepting=True,beds=2),'TEST');m.action(key,dict(action='REQUEST_TRANSPORT',hospital_id=hid));rid=m.get(key)['transport_request_id'];Transport(m).decide(rid,hid,dict(decision='ACCEPTED',qualified=True));m.action(key,dict(action='CONFIRM_HOSPITAL',hospital_id=hid,qualified=True));m.route(key,dict(incident_edge=roads[10]));m.action(key,dict(action='APPROVE',recommendation_id=m.get(key)['recommendation']['id']));m.action(key,dict(action='START',recommendation_id=m.get(key)['recommendation']['id']))
        before=m.get(key);fresh=Store(path)
        try:
            restored=LiveService(store=fresh,graph=graph_for(profile,bundle),clock=s.clock);after=Missions(restored).refresh(key)
            assert restored.routing_context==s.routing_context and after['state']==before['state']
            assert after['recommendation']['id']==before['recommendation']['id'] and after['recommendation']['status']=='ACKNOWLEDGED'
            assert after['recommendation']['geometry']==before['recommendation']['geometry'] and after['hospital_id']==before['hospital_id']
            if leg=='hospital':assert after['transport_requests'][0]['state']=='ACCEPTED'
        finally:fresh.close()
    finally:s.store.close()

@pytest.mark.parametrize('profile',['pilot','retained-expanded-test'])
def test_foreign_profile_cannot_reuse_approved_decisions_or_mutate_records(tmp_path,bundle,profile):
    path=tmp_path/'state.sqlite';s,m,key,_=assigned(path,graph_for(profile,bundle));before=list(s.store.db.execute('SELECT * FROM records ORDER BY kind,id'));binding=s.store.db.execute('SELECT * FROM routing_context').fetchall();fresh=Store(path)
    try:
        with pytest.raises(LiveError,match='ROUTING_STORE_NETWORK_MISMATCH'):LiveService(store=fresh,graph=graph_for('retained-expanded-test' if profile=='pilot' else 'pilot',bundle))
        assert list(fresh.db.execute('SELECT * FROM records ORDER BY kind,id'))==before and fresh.db.execute('SELECT * FROM routing_context').fetchall()==binding
        assert m.get(key)['recommendation']['status']=='APPROVED'
    finally:fresh.close();s.store.close()

@pytest.mark.parametrize('change',['coordinates','speed','name','successors','bounds'])
def test_same_profile_label_does_not_authorize_changed_semantics(tmp_path,change):
    first=LiveService(store=Store(tmp_path/'state.sqlite'));other=PilotGraph();edge=next(k for k in other.edges if other.next[k])
    if change=='successors':other.next[edge]=[]
    elif change=='bounds':other.bounds=tuple([other.bounds[0]-.00001,*other.bounds[1:]])
    elif change=='coordinates':other.edges[edge]['coordinates'][0][0]+=.000001
    elif change=='speed':other.edges[edge]['speed']+=.1
    else:other.edges[edge]['name']='Unreviewed TEST name'
    try:
        with pytest.raises(LiveError,match='ROUTING_STORE_NETWORK_MISMATCH'):LiveService(store=first.store,graph=other)
    finally:first.store.close()

def test_legacy_unbound_records_are_not_adopted_or_deleted(tmp_path):
    store=Store(tmp_path/'legacy.sqlite');store.put('audit','legacy',dict(id='legacy',reason='preserve'),0)
    try:
        with pytest.raises(LiveError,match='ROUTING_STORE_UNBOUND_DATA_REQUIRES_REVIEW'):LiveService(store=store)
        assert store.get('audit','legacy')['reason']=='preserve'
        assert not store.db.execute("SELECT 1 FROM sqlite_master WHERE name='routing_context'").fetchone()
    finally:store.close()

def test_retention_preserves_binding_and_corrupt_metadata_fails_closed(tmp_path,bundle):
    s=LiveService(store=Store(tmp_path/'state.sqlite'));s.store.put('audit','old',dict(id='old'),0);s.store.prune(1000000)
    try:
        assert s.store.rows('audit')==[]
        with pytest.raises(LiveError,match='ROUTING_STORE_NETWORK_MISMATCH'):LiveService(store=s.store,graph=graph_for('retained-expanded-test',bundle))
        s.store.db.execute("UPDATE routing_context SET body='invalid-json'");s.store.db.commit()
        with pytest.raises(LiveError,match='ROUTING_STORE_IDENTITY_INVALID'):LiveService(store=s.store)
        assert s.store.db.execute('SELECT body FROM routing_context').fetchone()[0]=='invalid-json'
    finally:s.store.close()

def test_mission_engine_validation_never_commits_the_callers_transaction(tmp_path):
    s=LiveService(store=Store(tmp_path/'state.sqlite'))
    try:
        s.store.db.execute('BEGIN IMMEDIATE');s.store.put('audit','uncommitted',dict(id='uncommitted'),0)
        LiveService(store=s.store,graph=s.graph)
        assert s.store.db.in_transaction
        s.store.db.rollback();assert s.store.get('audit','uncommitted') is None
    finally:s.store.close()

@pytest.mark.parametrize('same',[False,True])
def test_competing_first_bindings_are_serialized(tmp_path,bundle,same):
    path=tmp_path/'shared.sqlite';stores=[Store(path),Store(path)];graphs=[PilotGraph(),PilotGraph() if same else graph_for('retained-expanded-test',bundle)];barrier=threading.Barrier(2)
    try:
        def bind(index):
            barrier.wait(timeout=5)
            try:return LiveService(store=stores[index],graph=graphs[index]).routing_context['profile']
            except LiveError as error:return error.code
        with ThreadPoolExecutor(2) as pool:results=list(pool.map(bind,[0,1]))
        assert results.count('ROUTING_STORE_NETWORK_MISMATCH')==(0 if same else 1)
        assert len(stores[0].db.execute('SELECT * FROM routing_context').fetchall())==1
        assert stores[0].db.execute('SELECT * FROM routing_context').fetchall()==stores[1].db.execute('SELECT * FROM routing_context').fetchall()
    finally:
        for store in stores:store.close()

def test_expanded_concurrent_routes_and_network_specific_closure_reopening(bundle,monkeypatch):
    import socket
    monkeypatch.setattr(socket,'create_connection',lambda *a,**k:pytest.fail('Network request prohibited'))
    graph=graph_for('retained-expanded-test',bundle);pilot=PilotGraph();report=json.loads((bundle/'validation.json').read_text());pairs=report['sampled_route_pairs'];start=time.perf_counter()
    def route(pair):
        result=graph.route(graph.snap(graph.point_at(pair['start'],.5),pair['start']),graph.snap(graph.point_at(pair['end'],.5),pair['end']))
        assert all(b in graph.next[a] for a,b in zip(result['route'],result['route'][1:]));return result['route']
    with ThreadPoolExecutor(4) as pool:routes=list(pool.map(route,pairs*4))
    assert len(routes)==12 and time.perf_counter()-start<5
    now=[datetime(2026,12,6,tzinfo=timezone.utc)];traffic=OfflineTraffic(graph,lambda:now[0])
    try:
        edge=next(key for key,row in graph.edges.items() if key not in pilot.edges and row['length']>50 and key in traffic.inject(dict(edge=key,condition='CLOSURE'))['costs'])
        snap=traffic.snapshot();assert snap['costs'][edge]['blocked'] and snap['active_closures'] and snap['live_verified'] is False
        assert any(edge in row['matched_sumo_edges'] and row['edge_coverages'].get(edge,0)>=.95 for row in snap['observations'])
        now[0]+=timedelta(seconds=1);opened=traffic.inject(dict(edge=edge,condition='REOPEN'));assert not opened['costs'].get(edge,{}).get('blocked') and not opened['active_closures']
    finally:traffic.close()
