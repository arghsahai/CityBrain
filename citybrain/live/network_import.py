"""Separate offline OSM import/audit; never replaces the retained live pilot."""
import argparse
from collections import Counter,defaultdict
import hashlib
import heapq
import json
import math
import shutil
from pathlib import Path
import subprocess
import time
import xml.etree.ElementTree as ET
import sumolib
from citybrain.chennai.network import ROOT


def bounds_value(values):
    values=tuple(map(float,values))
    if len(values)!=4 or not all(math.isfinite(n) for n in values) or not (-180<=values[0]<values[2]<=180 and -90<=values[1]<values[3]<=90):raise ValueError('Finite ordered WGS84 bounds required')
    return values


def adjacency(net):
    roads={e.getID():e for e in net.getEdges() if e.allows('passenger')}
    return roads,{key:sorted(other.getID() for other,connections in edge.getOutgoing().items() if other.getID() in roads and any(c.allows('passenger') for c in connections)) for key,edge in roads.items()}


def components(graph):
    # Iterative Kosaraju: bounded stack even for a city-size network.
    seen=set();order=[]
    for start in sorted(graph):
        if start in seen:continue
        stack=[(start,False)]
        while stack:
            node,done=stack.pop()
            if done:order.append(node);continue
            if node in seen:continue
            seen.add(node);stack.append((node,True));stack.extend((other,False) for other in reversed(graph[node]) if other not in seen)
    reverse={node:[] for node in graph}
    for node,others in graph.items():
        for other in others:reverse[other].append(node)
    seen=set();groups=[]
    for start in reversed(order):
        if start in seen:continue
        group=[];stack=[start];seen.add(start)
        while stack:
            node=stack.pop();group.append(node)
            for other in reverse[node]:
                if other not in seen:seen.add(other);stack.append(other)
        groups.append(sorted(group))
    return sorted(groups,key=lambda g:(-len(g),g[0]))


def route(roads,graph,start,end):
    initial=roads[start].getLength()/roads[start].getSpeed();queue=[(initial,start)];cost={start:initial};parent={}
    while queue:
        seconds,node=heapq.heappop(queue)
        if seconds!=cost[node]:continue
        if node==end:
            path=[node]
            while node in parent:node=parent[node];path.append(node)
            return list(reversed(path)),seconds
        for other in graph[node]:
            candidate=seconds+roads[other].getLength()/roads[other].getSpeed()
            if candidate<cost.get(other,math.inf):cost[other]=candidate;parent[other]=node;heapq.heappush(queue,(candidate,other))
    return None,None


class SpatialIndex:
    """250 m uniform grid over complete road segments, not just centroids."""
    def __init__(self,roads,cell=250):
        self.cell=cell;self.grid=defaultdict(set);self.roads=roads
        for key,edge in roads.items():
            points=edge.getShape()
            for a,b in zip(points,points[1:]):
                x0,x1=sorted((int(a[0]//cell),int(b[0]//cell)));y0,y1=sorted((int(a[1]//cell),int(b[1]//cell)))
                if (x1-x0+1)*(y1-y0+1)>100000:raise ValueError('Unbounded segment index footprint')
                for x in range(x0,x1+1):
                    for y in range(y0,y1+1):self.grid[x,y].add(key)
    def match(self,point,radius=100):
        x,y=point;keys=set()
        for col in range(int((x-radius)//self.cell),int((x+radius)//self.cell)+1):
            for row in range(int((y-radius)//self.cell),int((y+radius)//self.cell)+1):keys.update(self.grid.get((col,row),()))
        candidates=[]
        for key in sorted(keys):
            for a,b in zip(self.roads[key].getShape(),self.roads[key].getShape()[1:]):
                dx,dy=b[0]-a[0],b[1]-a[1];length=dx*dx+dy*dy
                fraction=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/length)) if length else 0
                distance=math.hypot(x-a[0]-fraction*dx,y-a[1]-fraction*dy)
                if distance<=radius:candidates.append((distance,key))
        return min(candidates) if candidates else None


def source_checks(osm,roads,graph):
    ways={w.get('id'):{t.get('k'):t.get('v') for t in w.findall('tag')} for w in osm.findall('way')}
    def original(key):return key.split('#')[0].lstrip('-')
    oneway=[];access=[];checked_oneway=0
    for key,edge in roads.items():
        tags=ways.get(original(key),{});direction=tags.get('oneway') or ('yes' if tags.get('junction')=='roundabout' else '')
        if direction in {'yes','true','1','-1'}:
            checked_oneway+=1
            if (direction=='-1')!=(key.startswith('-')):oneway.append(key)
        if tags.get('motorcar',tags.get('motor_vehicle',tags.get('vehicle',tags.get('access')))) not in {None,'yes','permissive','designated'}:access.append(key)
    checked=0;unresolved=[];turns=[]
    for rel in osm.findall('relation'):
        tags={t.get('k'):t.get('v') for t in rel.findall('tag')}
        if tags.get('type')!='restriction':continue
        members={m.get('role'):m for m in rel.findall('member')};kind=tags.get('restriction','');via=members.get('via')
        if via is None or via.get('type')!='node' or not {'from','to'}<=members.keys() or tags.get('except') or 'restriction:conditional' in tags or kind not in {'no_left_turn','no_right_turn','no_straight_on','no_u_turn','only_left_turn','only_right_turn','only_straight_on'} or len(members)!=len(rel.findall('member')):
            unresolved.append(rel.get('id'));continue
        frm,to=members['from'].get('ref'),members['to'].get('ref');incoming=[key for key,e in roads.items() if original(key)==frm and e.getToNode().getID()==via.get('ref')]
        if not incoming:continue  # Out of selected coverage or non-passenger road.
        checked+=1
        for key in incoming:
            for other in graph[key]:
                same=original(other)==to
                if kind=='no_u_turn':same=same and roads[other].getToNode()==roads[key].getFromNode()
                if (kind.startswith('no_') and same) or (kind.startswith('only_') and not same):turns.append(dict(relation=rel.get('id'),from_edge=key,to_edge=other,restriction=kind))
    return dict(oneway_imported_edges_checked=checked_oneway,oneway_violations=oneway,access_restriction_findings=access,node_turn_relations_checked=checked,turn_restriction_violations=turns,unresolved_turn_relations=unresolved,
        limitation='Passenger-class proxy only; conditional/except/via-way restrictions and emergency access require separate review. Findings block activation; no clinical/fleet/field validation.')


def import_network(source,output,bounds,*,license_confirmed=False):
    source=Path(source).resolve();output=Path(output).resolve();bounds=bounds_value(bounds)
    if not license_confirmed:raise ValueError('Explicit licensed-input confirmation required')
    if output.is_relative_to(ROOT.resolve()):raise ValueError('Output must be outside the repository; retained pilot/research cannot be overwritten')
    if output.exists():raise ValueError('Output must be a new directory')
    if not source.is_file() or source.stat().st_size>512*1024*1024:raise ValueError('Expected bounded local OSM XML input, maximum 512 MiB')
    osm=ET.parse(source).getroot()
    if osm.tag!='osm':raise ValueError('OSM XML input required')
    nodes=[(float(n.get('lon')),float(n.get('lat'))) for n in osm.findall('node')]
    if not nodes or any(not math.isfinite(x+y) or not -180<=x<=180 or not -90<=y<=90 for x,y in nodes):raise ValueError('Invalid source geography')
    if not any(bounds[0]<=x<=bounds[2] and bounds[1]<=y<=bounds[3] for x,y in nodes):raise ValueError('No retained source nodes intersect requested bounds')
    output.mkdir(mode=0o700);network=output/'network.net.xml';raw=output/'raw.net.xml'
    command=[sumolib.checkBinary('netconvert'),'--osm-files',str(source),'--type-files',str(ROOT/'simulation/chennai/network/osmNetconvert.typ.xml'),'--output-file',str(raw),
        '--keep-edges.in-geo-boundary',','.join(map(str,bounds)),'--keep-edges.by-vclass','passenger','--geometry.remove','true','--no-turnarounds','true','--output.street-names','true','--output.original-names','true','--xml-validation','never']
    result=subprocess.run(command,capture_output=True,text=True,timeout=180)
    (output/'import.log').write_text(result.stdout+result.stderr)
    if result.returncode:raise ValueError('netconvert failed; inspect the new output import.log')
    net=sumolib.net.readNet(str(raw));roads,graph=adjacency(net)
    ways={w.get('id'):{t.get('k'):t.get('v') for t in w.findall('tag')} for w in osm.findall('way')}
    keep=[];excluded=Counter()
    for key,edge in roads.items():
        tags=ways.get(key.split('#')[0].lstrip('-'),{});access=tags.get('motorcar',tags.get('motor_vehicle',tags.get('vehicle',tags.get('access'))))
        conditional=any(name+':conditional' in tags for name in ('access','vehicle','motor_vehicle','motorcar','oneway')) or tags.get('oneway') in {'reversible','alternating'}
        if access not in {None,'yes','permissive','designated'} or conditional:excluded['access_or_unreviewed_conditional']+=1;continue
        points=[net.convertXY2LonLat(*point) for point in edge.getShape()]
        if not all(bounds[0]<=x<=bounds[2] and bounds[1]<=y<=bounds[3] for x,y in points):excluded['complete_shape_outside_bounds']+=1;continue
        keep.append(key)
    if not keep:raise ValueError('No roads remain after conservative boundary/access selection; inspect raw.net.xml')
    selection=output/'selected-edges.txt';selection.write_text('\n'.join(sorted(keep))+'\n')
    selection_command=[command[0],'--sumo-net-file',str(raw),'--keep-edges.input-file',str(selection),'--output-file',str(network),'--xml-validation','never']
    selected=subprocess.run(selection_command,capture_output=True,text=True,timeout=180)
    with (output/'import.log').open('a') as stream:stream.write(selected.stdout+selected.stderr)
    if selected.returncode:raise ValueError('Conservative selection failed; inspect the new output import.log')
    boundary_commands=[]
    for iteration in range(4):
        net=sumolib.net.readNet(str(network));roads,graph=adjacency(net)
        outside={key for key,edge in roads.items() if any(not(bounds[0]<=x<=bounds[2] and bounds[1]<=y<=bounds[3]) for x,y in (net.convertXY2LonLat(*p) for p in edge.getShape()))}
        if not outside:break
        excluded['junction_rebuilt_outside_bounds']+=len(outside)
        if not set(roads)-outside:raise ValueError('Boundary pruning leaves no road coverage')
        selection.write_text('\n'.join(sorted(set(roads)-outside))+'\n');next_network=output/f'boundary-pass-{iteration}.net.xml'
        cmd=[command[0],'--sumo-net-file',str(network),'--keep-edges.input-file',str(selection),'--output-file',str(next_network),'--xml-validation','never']
        checked=subprocess.run(cmd,capture_output=True,text=True,timeout=180);boundary_commands.append(cmd)
        with (output/'import.log').open('a') as stream:stream.write(checked.stdout+checked.stderr)
        if checked.returncode:raise ValueError('Boundary pruning failed; inspect import.log')
        shutil.copyfile(next_network,network)
    else:raise ValueError('Junction boundary geometry did not converge; artifact blocked')
    if any(len(e.getShape())<2 or not math.isfinite(e.getLength()+e.getSpeed()) or e.getLength()<=0 or e.getSpeed()<=0 for e in roads.values()):raise ValueError('Invalid imported road geometry/cost')
    if not roads:raise ValueError('No passenger-proxy routable roads in selected input')
    groups=components(graph);index=SpatialIndex(roads);coordinates=[];roundtrip=[];matching=[]
    for key in sorted(roads)[::max(1,len(roads)//100)]:
        points=roads[key].getShape();a,b=points[0],points[1];mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        lonlat=net.convertXY2LonLat(*mid);back=net.convertLonLat2XY(*lonlat);roundtrip.append(math.dist(mid,back));matching.append(index.match(mid)[0])
    for edge in roads.values():coordinates.extend(net.convertXY2LonLat(*p) for p in edge.getShape())
    ordered=sorted(groups[0],key=lambda key:(sum(roads[key].getShape()[0]),key));pairs=[]
    if len(ordered)>1:
        starts=sorted({0,len(ordered)//3,2*len(ordered)//3})
        for i in starts:
            start,end=ordered[i],ordered[(i+max(1,len(ordered)//2))%len(ordered)];at=time.perf_counter();path,seconds=route(roads,graph,start,end)
            pairs.append(dict(start=start,end=end,route=path,eta_seconds=seconds,eta_label='ROAD_LENGTH_SPEED_PROXY_NOT_FIELD_VALIDATED',search_ms=(time.perf_counter()-at)*1000,separation_m=math.dist(roads[start].getShape()[0],roads[end].getShape()[-1]),legal_connections_verified=all(b in graph[a] for a,b in zip(path,path[1:]))))
    checks=source_checks(osm,roads,graph);findings=checks['oneway_violations']+checks['access_restriction_findings']+checks['turn_restriction_violations']+checks['unresolved_turn_relations']
    report=dict(schema=1,source='RETAINED_OR_USER_SUPPLIED_OSM_OFFLINE_IMPORT',license='ODbL-1.0',license_confirmed=True,attribution='© OpenStreetMap contributors',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),network_sha256=hashlib.sha256(network.read_bytes()).hexdigest(),
        netconvert_version=subprocess.check_output([command[0],'--version'],text=True).splitlines()[0],command=command,requested_selection_bounds=bounds,geometry_bounds=[min(p[0] for p in coordinates),min(p[1] for p in coordinates),max(p[0] for p in coordinates),max(p[1] for p in coordinates)],
        boundary_policy='Only complete edge shapes inside requested bounds retained; boundary-crossing edges and private/prohibited/conditional-access roads excluded conservatively.',excluded_imported_edges=dict(excluded),selection_command=selection_command,boundary_commands=boundary_commands,topology_sha256=hashlib.sha256(json.dumps({key:dict(shape=roads[key].getShape(),length=roads[key].getLength(),speed=roads[key].getSpeed(),successors=graph[key]) for key in sorted(roads)},sort_keys=True).encode()).hexdigest(),directed_edges=len(roads),legal_connections=sum(map(len,graph.values())),strong_components=len(groups),largest_strong_component_edges=len(groups[0]),
        spatial_index_cells=len(index.grid),matching_validation='Geometry/index distance only; no direction or heading inference. Callers must preserve ambiguous directed-road choices.',coordinate_roundtrip_max_m=max(roundtrip),indexed_midpoint_match_max_m=max(matching),sampled_route_pairs=pairs,source_restrictions=checks,
        eligible_for_separate_review=not findings and max(roundtrip)<.01 and max(matching)<.01 and len(pairs)>=3,activated_in_application=False,
        external_gates=['Larger licensed input with trustworthy boundary/provenance','Manual restriction/entrance/emergency-access review','Independent performance and geographically separated route acceptance','Explicit application integration; current 781-edge pilot unchanged','No genuine provider, clinical or physical-signal authorization'])
    (output/'spatial-index.json').write_text(json.dumps({f'{x},{y}':sorted(keys) for (x,y),keys in sorted(index.grid.items())},sort_keys=True)+'\n')
    (output/'validation.json').write_text(json.dumps(report,indent=2)+'\n');return report


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--source',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--bounds',nargs=4,type=float,required=True);parser.add_argument('--license-confirmed',action='store_true');args=parser.parse_args()
    try:r=import_network(args.source,args.output,args.bounds,license_confirmed=args.license_confirmed)
    except (ValueError,OSError,ET.ParseError,subprocess.SubprocessError) as error:parser.exit(1,str(error)+'\n')
    print(json.dumps({key:r[key] for key in ('directed_edges','strong_components','largest_strong_component_edges','eligible_for_separate_review','activated_in_application')}));print('Review '+str(args.output/'validation.json'))


if __name__=='__main__':main()
