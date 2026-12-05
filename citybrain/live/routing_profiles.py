"""Explicit offline TEST profiles; never downloads input or starts a simulator.

Only the retained, audited topology/geography is eligible. Different inputs need
a new reviewed increment, not an edited JSON activation flag.
"""
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import xml.etree.ElementTree as ET
from xml.sax import parse
from citybrain.chennai.network import ROOT
from .graph import PilotGraph

EXPANDED_BOUNDS=(80.125,12.815,80.185,12.865)
SOURCE_SHA='3276d00790a4f4674ccc4b744da7260132be865a955a699106ce429ec3e36225'
TOPOLOGY_SHA='2434bd23715e36c5c7b8b2c10271d5939a87ca3a6df0f7b8ba36c317a5b97cd6'
GEOGRAPHY_SHA='b291dbad9ddb76ba18f481d37ae6a9de5b9552ff85d364378f5a8208c6220a4b'
NAMES_SHA='7caaabd1f6ab93773977fb23168f7b696bf6223f485b2c098fc044221b08b3e9'


class RoutingProfileError(ValueError):pass


def read_regular(path,limit):
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    with os.fdopen(fd,'rb') as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):raise RoutingProfileError('REGULAR_ROUTING_FILE_REQUIRED')
        data=stream.read(limit+1)
    if len(data)>limit:raise RoutingProfileError('ROUTING_FILE_LIMIT')
    return data


def digest(value):return hashlib.sha256(value).hexdigest()


def retained_expanded(bundle):
    from .network_import import adjacency,source_checks
    import sumolib
    try:
        bundle=Path(bundle)
        def invalid(_):raise RoutingProfileError('INVALID_ROUTING_NUMBER')
        report=json.loads(read_regular(bundle/'validation.json',512*1024),parse_constant=invalid)
        checks=report['source_restrictions'];keys=('oneway_violations','access_restriction_findings','turn_restriction_violations','unresolved_turn_relations')
        if (type(report['schema']) is not int or report['schema']!=1 or report['source']!='RETAINED_OR_USER_SUPPLIED_OSM_OFFLINE_IMPORT'
            or report['license']!='ODbL-1.0' or report['license_confirmed'] is not True or report['eligible_for_separate_review'] is not True
            or report['source_sha256']!=SOURCE_SHA or report['topology_sha256']!=TOPOLOGY_SHA or tuple(report['requested_selection_bounds'])!=EXPANDED_BOUNDS
            or type(report['directed_edges']) is not int or report['directed_edges']!=4672 or any(checks[key]!=[] for key in keys)):
            raise RoutingProfileError('RETAINED_ROUTING_REVIEW_GATE')
        raw=read_regular(bundle/'network.net.xml',32*1024*1024)
        if digest(raw)!=report['network_sha256'] or b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():raise RoutingProfileError('ROUTING_NETWORK_FINGERPRINT')
        # Parse bounded bytes first; no external XML declarations are accepted.
        if ET.fromstring(raw).tag!='net':raise RoutingProfileError('ROUTING_NETWORK_FORMAT')
        reader=sumolib.net.NetReader();parse(io.BytesIO(raw),reader);net=reader.getNet()
        roads,successors=adjacency(net)
        topology={key:dict(shape=roads[key].getShape(),length=roads[key].getLength(),speed=roads[key].getSpeed(),successors=successors[key]) for key in sorted(roads)}
        geography={key:dict(coordinates=[list(net.convertXY2LonLat(*p)) for p in roads[key].getShape()],length=roads[key].getLength(),speed=roads[key].getSpeed(),successors=successors[key]) for key in sorted(roads)}
        if digest(json.dumps({key:roads[key].getName() or key for key in sorted(roads)},sort_keys=True).encode())!=NAMES_SHA:raise RoutingProfileError('UNREVIEWED_ROUTING_NAMES')
        if len(roads)!=4672 or digest(json.dumps(topology,sort_keys=True,allow_nan=False).encode())!=TOPOLOGY_SHA or digest(json.dumps(geography,sort_keys=True,allow_nan=False).encode())!=GEOGRAPHY_SHA:
            raise RoutingProfileError('UNREVIEWED_ROUTING_GEOGRAPHY_OR_TOPOLOGY')
        source=read_regular(ROOT/'simulation/chennai/network/chennai.osm.xml',512*1024*1024)
        if digest(source)!=SOURCE_SHA:raise RoutingProfileError('RETAINED_ROUTING_SOURCE_CHANGED')
        actual=source_checks(ET.fromstring(source),roads,successors)
        if any(actual[key] for key in keys):raise RoutingProfileError('UNRESOLVED_ROUTING_RESTRICTIONS')
        graph=PilotGraph(network=net,bounds=EXPANDED_BOUNDS,profile=dict(id='retained-expanded-test',label='Expanded retained TEST area',source='RETAINED_OSM_OFFLINE',topology_sha256=TOPOLOGY_SHA,geography_sha256=GEOGRAPHY_SHA,access='PASSENGER_PROXY_ONLY',field_validated=False))
        if len(graph.edges)!=4672:raise RoutingProfileError('ROUTING_BOUNDARY_OR_GEOMETRY_CHANGED')
        return graph
    except RoutingProfileError:raise
    except Exception:raise RoutingProfileError('INVALID_RETAINED_ROUTING_BUNDLE') from None


def select_graph(profile='pilot',bundle=None):
    if profile=='pilot':
        if bundle is not None:raise RoutingProfileError('BUNDLE_REQUIRES_EXPLICIT_EXPANDED_PROFILE')
        return PilotGraph()
    if profile!='retained-expanded-test':raise RoutingProfileError('UNKNOWN_ROUTING_PROFILE')
    if bundle is None:raise RoutingProfileError('EXPANDED_ROUTING_BUNDLE_REQUIRED')
    return retained_expanded(bundle)
