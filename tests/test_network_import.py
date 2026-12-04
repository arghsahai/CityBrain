import hashlib
from pathlib import Path
from types import SimpleNamespace
import pytest
from citybrain.live.network_import import bounds_value,components,import_network,SpatialIndex
from citybrain.chennai.network import ROOT,NET


@pytest.mark.parametrize('bounds',[(float('nan'),1,2,3),(1,3,2,1),(-181,0,2,3),(1,1,float('inf'),3)])
def test_import_rejects_invalid_geography(bounds):
    with pytest.raises(ValueError):bounds_value(bounds)


def test_components_distinguish_oneway_reachability():
    groups=components({'a':['b'],'b':['a','c'],'c':['d'],'d':['c'],'isolated':[]})
    assert groups==[['a','b'],['c','d'],['isolated']]


def test_index_covers_full_long_segment_not_just_centroid():
    edge=SimpleNamespace(getShape=lambda:[(0,0),(2500,0)])
    index=SpatialIndex({'directed-road':edge})
    assert index.match((2490,3))==(3,'directed-road')
    assert index.match((10,4))==(4,'directed-road')
    assert index.match((10,200)) is None


def test_import_refuses_existing_and_repository_outputs(tmp_path):
    with pytest.raises(ValueError,match='outside the repository'):import_network('unused',ROOT/'simulation/chennai/new-network',(80,12,81,13),license_confirmed=True)
    with pytest.raises(ValueError,match='new directory'):import_network('unused',tmp_path,(80,12,81,13),license_confirmed=True)
    with pytest.raises(ValueError,match='licensed-input'):import_network('unused',tmp_path/'out',(80,12,81,13))


def test_actual_osm_import_enforces_oneway_access_turns_and_reproducibility(tmp_path):
    source=tmp_path/'fixture.osm.xml'
    source.write_text('''<osm version="0.6"><node id="1" lon="80" lat="13"/><node id="2" lon="79.999" lat="13"/><node id="3" lon="80.001" lat="13"/><node id="4" lon="80" lat="13.001"/><node id="5" lon="80" lat="12.999"/><node id="6" lon="80.0005" lat="12.999"/>
    <way id="10"><nd ref="2"/><nd ref="1"/><tag k="highway" v="residential"/><tag k="oneway" v="yes"/></way>
    <way id="11"><nd ref="1"/><nd ref="3"/><tag k="highway" v="residential"/></way>
    <way id="20"><nd ref="1"/><nd ref="4"/><tag k="highway" v="residential"/></way>
    <way id="21"><nd ref="5"/><nd ref="1"/><tag k="highway" v="residential"/></way>
    <way id="30"><nd ref="5"/><nd ref="6"/><tag k="highway" v="residential"/><tag k="access" v="private"/></way>
    <way id="40"><nd ref="1"/><nd ref="6"/><tag k="highway" v="residential"/><tag k="oneway:conditional" v="yes @ (Mo-Fr)"/></way>
    <relation id="100"><member type="way" ref="10" role="from"/><member type="way" ref="20" role="to"/><member type="node" ref="1" role="via"/><tag k="type" v="restriction"/><tag k="restriction" v="no_left_turn"/></relation></osm>''')
    original=source.read_bytes();pilot=hashlib.sha256(NET.read_bytes()).hexdigest();bounds=(79.998,12.998,80.002,13.002)
    first=import_network(source,tmp_path/'first',bounds,license_confirmed=True)
    second=import_network(source,tmp_path/'second',bounds,license_confirmed=True)
    assert source.read_bytes()==original and hashlib.sha256(NET.read_bytes()).hexdigest()==pilot
    assert first['topology_sha256']==second['topology_sha256']
    checks=first['source_restrictions']
    assert checks['oneway_imported_edges_checked']>=1 and checks['oneway_violations']==[]
    assert checks['access_restriction_findings']==[]
    assert first['excluded_imported_edges']['access_or_unreviewed_conditional']>=2
    assert checks['node_turn_relations_checked']==1 and checks['turn_restriction_violations']==[]
    assert first['coordinate_roundtrip_max_m']<.01 and first['indexed_midpoint_match_max_m']<.01
    assert all(pair['legal_connections_verified'] for pair in first['sampled_route_pairs'])
    assert first['activated_in_application'] is False
    actual=first['geometry_bounds'];assert bounds[0]<=actual[0]<=actual[2]<=bounds[2] and bounds[1]<=actual[1]<=actual[3]<=bounds[3]
