import hashlib,json,shutil,time
import xml.etree.ElementTree as ET
from pathlib import Path
import pytest
from citybrain.chennai.network import ROOT,BOUNDS,PILOT
from citybrain.live.graph import LiveError
from citybrain.live.network_import import import_network
from citybrain.live.routing_profiles import select_graph,RoutingProfileError,EXPANDED_BOUNDS,GEOGRAPHY_SHA
from citybrain.live.test_launcher import DemoSession

@pytest.fixture(scope='module')
def bundle(tmp_path_factory):
    path=tmp_path_factory.mktemp('retained-profile')/'bundle'
    report=import_network(ROOT/'simulation/chennai/network/chennai.osm.xml',path,EXPANDED_BOUNDS,license_confirmed=True)
    assert report['eligible_for_separate_review']
    return path

def test_explicit_profile_default_and_reviewed_geographical_routes(bundle):
    pilot=select_graph();wide=select_graph('retained-expanded-test',bundle)
    assert len(pilot.edges)==781 and pilot.geography()['bounds']==list(BOUNDS)
    assert len(wide.edges)==4672 and wide.geography()['bounds']==list(EXPANDED_BOUNDS)
    assert wide.profile['geography_sha256']==GEOGRAPHY_SHA and not wide.profile['field_validated']
    report=json.loads((bundle/'validation.json').read_text());timings=[]
    for pair in report['sampled_route_pairs']:
        start=wide.snap(wide.point_at(pair['start'],.2),pair['start']);end=wide.snap(wide.point_at(pair['end'],.8),pair['end'])
        before=time.perf_counter();route=wide.route(start,end);timings.append(time.perf_counter()-before)
        assert route['geometry'][0]['coordinates'][0]==start['coordinates']
        assert route['geometry'][-1]['coordinates'][-1]==end['coordinates']
        assert all(b in wide.next[a] for a,b in zip(route['route'],route['route'][1:]))
        assert route['eta_provenance']['observed_fraction']==0
    assert max(timings)<2  # Coarse regression budget, not a field/concurrency benchmark.
    edge=next(key for key,row in wide.edges.items() if not pilot.in_bounds(wide.point_at(key,.5)))
    point=wide.point_at(edge,.5);assert wide.snap(point,edge)['edge']==edge
    with pytest.raises(LiveError,match='OUTSIDE_ROUTING_PILOT'):pilot.snap(point,edge)
    assert len(select_graph().edges)==781  # No global bounds/network mutation.

@pytest.mark.parametrize('change',['not_reviewed','license','unresolved','source','bounds','schema','wrong_network','changed_semantics','renamed_road','misalignment','doctype','symlink'])
def test_profile_rejects_changed_unreviewed_or_unsafe_bundle(bundle,tmp_path,change):
    target=tmp_path/'candidate';target.mkdir();shutil.copyfile(bundle/'network.net.xml',target/'network.net.xml')
    report=json.loads((bundle/'validation.json').read_text())
    if change=='not_reviewed':report['eligible_for_separate_review']=False
    elif change=='license':report['license_confirmed']=False
    elif change=='unresolved':report['source_restrictions']['unresolved_turn_relations']=['unreviewed']
    elif change=='source':report['source_sha256']='0'*64
    elif change=='bounds':report['requested_selection_bounds'][0]-=.01
    elif change=='schema':report['schema']=True
    elif change=='wrong_network':(target/'network.net.xml').write_text('<net/>')
    elif change in {'changed_semantics','renamed_road','misalignment','doctype'}:
        raw=(target/'network.net.xml').read_bytes()
        if change=='changed_semantics':
            root=ET.fromstring(raw);key=report['sampled_route_pairs'][0]['start'];edge=next(e for e in root.findall('edge') if e.get('id')==key)
            for lane in edge.findall('lane'):lane.set('speed','1.0')
            raw=ET.tostring(root)
        elif change=='renamed_road':
            root=ET.fromstring(raw);key=report['sampled_route_pairs'][0]['start'];edge=next(e for e in root.findall('edge') if e.get('id')==key);edge.set('name','Invented road name');raw=ET.tostring(root)
        elif change=='misalignment':
            root=ET.fromstring(raw);location=root.find('location');x,y=map(float,location.get('netOffset').split(','));location.set('netOffset',str(x+1)+','+str(y));raw=ET.tostring(root)
        else:raw=b'<!DOCTYPE net [<!ENTITY read SYSTEM "file:///must-not-read">]>'+raw
        (target/'network.net.xml').write_bytes(raw);report['network_sha256']=hashlib.sha256(raw).hexdigest()
    else:(target/'network.net.xml').unlink();(target/'network.net.xml').symlink_to(bundle/'network.net.xml')
    (target/'validation.json').write_text(json.dumps(report))
    with pytest.raises(RoutingProfileError):select_graph('retained-expanded-test',target)

@pytest.mark.parametrize('profile,bundle_path',[('unknown',None),('pilot','ignored'),('retained-expanded-test',None)])
def test_profile_selection_cannot_silently_change_default(profile,bundle_path):
    with pytest.raises(RoutingProfileError):select_graph(profile,bundle_path)

def test_disposable_profile_sessions_match_facilities_and_remain_isolated(bundle,tmp_path):
    with DemoSession(0,parent=tmp_path) as pilot,DemoSession(0,parent=tmp_path,routing_profile='retained-expanded-test',routing_bundle=bundle) as wide:
        assert pilot.directory!=wide.directory
        assert len(pilot.service.graph.edges)==781 and len(wide.service.graph.edges)==4672
        access=json.loads(wide.credentials_file.read_text());hid=access['hospital']['facility_id']
        assert hid!='osm_7257289060' and wide.service.graph.profile['unmatched_facility_ids']==['osm_7257289060']
        assert next(h for h in wide.service.hospitals() if h['id']=='osm_7257289060')['routing_eligible'] is False
        assert next(h for h in wide.service.hospitals() if h['id']==hid)['routing_eligible'] is True
        assert access['demonstration']['provider_requests']=='DISABLED'
        incident=wide.service.graph.snap(access['demonstration']['incident_coordinates'],access['demonstration']['incident_edge'])
        for h in wide.service.directory:
            if h['routing_eligible']:
                assert wide.service.graph.route(incident,wide.service.graph.snap(h['coordinates'],h['destination_edge']))['route']
        assert wide.service.store.rows('incidents')==pilot.service.store.rows('incidents')==[]
    assert list(tmp_path.iterdir())==[]


@pytest.mark.parametrize('profile',['pilot','retained-expanded-test'])
def test_in_bounds_unreachable_destinations_are_not_ranked_or_assigned(bundle,profile):
    """Display coverage cannot make a directed disconnected destination reachable."""
    from citybrain.live.network_import import components
    from citybrain.live.service import LiveService
    from citybrain.live.missions import Missions
    graph=select_graph(profile,bundle if profile!='pilot' else None)
    start=components(graph.next)[0][0]
    # Independent unweighted reachability oracle on the retained directed graph.
    reached=set();pending=[start]
    while pending:
        edge=pending.pop()
        if edge in reached:continue
        reached.add(edge);pending.extend(graph.next[edge])
    unreachable=sorted(set(graph.edges)-reached)
    assert unreachable, 'Retained fixture must exercise actual disconnected coverage'
    end=unreachable[0]
    origin=graph.snap(graph.point_at(start,.2),start)
    destination=graph.snap(graph.point_at(end,.8),end)
    assert graph.in_bounds(origin['coordinates']) and graph.in_bounds(destination['coordinates'])
    with pytest.raises(LiveError,match='^UNREACHABLE$'):graph.route(origin,destination)
    service=LiveService(graph=graph);missions=Missions(service)
    try:
        missions.fleet(dict(id='TEST-DISCONNECTED',available=True,edge=start,coordinates=origin['coordinates']))
        missions.fleet(dict(id='TEST-REACHABLE',available=True,edge=end,coordinates=graph.point_at(end,.2)))
        incident=service.submit(dict(test=True,confirmed=True,type='OTHER_TEST',coordinates=destination['coordinates']))
        key=missions.create(incident)['id'];missions.action(key,dict(action='VERIFY'))
        assert [r['id'] for r in missions.rank(key,end)]==['TEST-REACHABLE']
        before=list(service.store.db.execute('SELECT * FROM records ORDER BY kind,id'))
        with pytest.raises(LiveError,match='^AMBULANCE_UNAVAILABLE_OR_UNREACHABLE$'):
            missions.action(key,dict(action='ASSIGN',ambulance_id='TEST-DISCONNECTED',incident_edge=end))
        assert list(service.store.db.execute('SELECT * FROM records ORDER BY kind,id'))==before
        assert missions.get(key)['state']=='VERIFIED'
        assert service.store.get('fleet','TEST-DISCONNECTED')['available']
        assert service.store.get('fleet','TEST-REACHABLE')['mission_id'] is None
    finally:service.store.close()
