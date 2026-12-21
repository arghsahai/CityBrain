"""Matched, isolated SUMO TEST comparisons. No historical experiment inputs or writes."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch
import xml.etree.ElementTree as ET

from citybrain.chennai.network import NET
from citybrain.live.graph import PilotGraph
from citybrain.v6 import transport
from citybrain.v6.assessment import rank_facilities
from citybrain.v6.coordinator import Coordinator
from citybrain.v6.corridor import TLS
from citybrain.v6.demand import PERIOD
from citybrain.v6.simulation import Simulation

ARMS = ('A','B','C','D','V6')


class DistanceGraph(PilotGraph):
    """Use the existing validated search with one cost unit per metre."""
    def route(self, start, end, costs=None):
        r=super().route(start,end,{e:dict(seconds=v['length']) for e,v in self.edges.items()})
        for step in r['components']:
            step['seconds']=step['distance_m']/self.edges[step['edge']]['speed']
        r['eta_seconds']=sum(x['seconds'] for x in r['components'])
        return r


def metrics(path):
    trips=ET.parse(path).findall('tripinfo')
    ambulance=[x for x in trips if not x.get('id').startswith('bg')]
    background=[x for x in trips if x.get('id').startswith('bg')]
    if len(ambulance)!=2 or any(float(x.get('arrival'))<0 for x in ambulance):
        raise ValueError('Both measured ambulance trips required')
    def total(rows,field):
        return round(sum(float(x.get(field)) for x in rows),3)
    return dict(travel_s=total(ambulance,'duration'),stopped_s=total(ambulance,'waitingTime'),
                distance_m=total(ambulance,'routeLength'),background_loss_s=total(background,'timeLoss'),
                background_departed=len(background),background_unfinished=sum(float(x.get('arrival'))<0 for x in background))


class JunctionTrace:
    """Read-only diagnostics for the matched single-ambulance fixture."""

    def __init__(self):
        self.pending = None
        self.samples = []

    def observe(self, sim):
        corridor = sim.corridor
        now = sim.c.state['time']
        if corridor.mode == 'CLEARING' and corridor.since == now:
            self.pending = corridor.owner
        if not self.pending:
            return
        key = self.pending['key']
        index = self.pending['index']
        conn = sim.connection
        vehicles = conn.vehicle
        if (key not in sim.active or corridor.cancelled or
                tuple(vehicles.getRoute(key)) != self.pending['route']):
            self.pending = None
            return
        incoming, outgoing, _ = corridor.links[index]
        lane = vehicles.getLaneID(key)
        on_exit = lane == outgoing
        if not on_exit and self.samples and self.samples[-1]['mode'] == corridor.mode:
            return
        # Sample on transitions and the first actual outgoing-lane observation.
        # The distance is to the stop line, not to the destination.
        distance = next((d for tls, i, d, _ in vehicles.getNextTLS(key)
                         if tls == TLS and i == index), None)
        ahead = None
        if distance is not None and not on_exit:
            position = vehicles.getLanePosition(key) if lane == incoming else -1
            ahead = sum(vehicles.getLanePosition(other) > position
                        for other in conn.lane.getLastStepVehicleIDs(incoming) if other != key)
        self.samples.append(dict(time=now, mode=corridor.mode, link=index,
                                 distance_m=None if distance is None else round(distance, 2),
                                 vehicles_ahead=ahead, on_expected_exit=on_exit))
        if on_exit:
            self.pending = None


def run(arm,scenario,seed,*,study=None):
    if arm not in ARMS or scenario not in PERIOD:
        raise ValueError('Unknown comparison')
    graph=DistanceGraph() if arm=='A' else PilotGraph()
    node=ET.parse(NET).find(f'junction[@id="{TLS}"]')
    foes=[x.get('foes')[::-1] for x in node.findall('request')]
    with TemporaryDirectory(prefix='v6-eval-') as directory:
        c=Coordinator(graph,Path(directory)/'run.sqlite')
        if study is not None:
            study.capture_staging(c)
        s=Simulation(c,directory,traffic=scenario,priority=arm in ('C','V6'),seed=seed,
                     dynamic=arm=='V6',record_trips=True)
        row=dict(arm=arm,scenario=scenario,seed=seed,conflict_steps=0,unsuitable_first_choice=0,
                 booking_conflicts=0,recovery_s=None,peak_queue=0)
        trace = JunctionTrace()
        latency=[]
        def act(fn,*args):
            start=perf_counter()
            result=fn(*args)
            latency.append((perf_counter()-start)*1000)
            return result

        def tick():
            s.tick()
            if s.terminal:
                raise RuntimeError(f"Execution stopped at {c.state['time']}")
            if study is not None:
                study.observe(c,s)
            trace.observe(s)
            colors=c.state['corridor']['signals']
            if any(colors[i]==colors[j]=='G' and flag=='1'
                   for i,mask in enumerate(foes) for j,flag in enumerate(mask)):
                row['conflict_steps']+=1
            row['peak_queue']=max(row['peak_queue'],c.state['traffic']['queue'])

        def until(condition):
            while not condition():
                if c.state['time']>=240:
                    raise RuntimeError('Matched horizon exhausted')
                tick()

        def policy(g,start,facilities,requirements,now,costs):
            ranking=rank_facilities(g,start,facilities,requirements,now,costs)
            if arm in ('A','B','C'):
                def cost(f):
                    return f['distance_m'] if arm=='A' else f['eta_seconds']
                # Score the unconstrained choice for evaluation. Actual booking
                # still requires all hard resources, even in comparison arms.
                unconstrained=rank_facilities(g,start,facilities,[],now,costs)['candidates']
                best=min(unconstrained,key=cost)
                eligible=ranking['candidates']
                row['unsuitable_first_choice']=int(best['id'] not in {f['id'] for f in eligible})
                eligible.sort(key=cost)
            return ranking

        try:
            s.start(False)
            if study is not None:
                study.start(c,s)
            until(lambda:c.state['time']==20)
            m=act(c.report,dict(command='matched_test',coordinates=c.example,confirmed=True))
            key=m['id']
            offer=m['offer']
            amb=offer['ambulance']
            act(c.action,key,dict(action='ACCEPT',offer=offer['id'],ambulance=amb))
            row['dispatch_s']=c.state['time']-m['created']
            def arrived():
                return c.state['missions'][key]['state']=='ARRIVAL_DETECTED'
            until(arrived)
            row['response_s']=c.state['time']-m['created']
            act(c.action,key,dict(action='CONFIRM_ARRIVAL'))
            act(c.assess,key,dict(action='PROPOSE',revision=0,ambulance=amb,patients=[dict(text='bleeding')]))
            with patch.object(transport,'rank_facilities',policy):
                result=act(c.assess,key,dict(action='CONFIRM',revision=1,ambulance=amb,transport=True,
                                              requirements=[['bed','trauma','supplies']],reviewed=True))
            def decide(action):
                ticket=c.state['missions'][key]['transport']
                return act(c.hospital,dict(action=action,mission=key,ambulance=amb,facility=ticket['facility'],
                                           ticket=ticket['ticket'],revision=ticket['revision']))
            row['facility']=result['transport']['name']
            # Identical rejection challenge across arms in the queue scenario.
            if scenario=='queue':
                start=c.state['time']
                decide('DECLINE')
                if c.state['missions'][key]['transport']['facility']==result['transport']['facility']:
                    raise RuntimeError('Alternative allocation failed')
                row['recovery_s']=c.state['time']-start
                row['facility']=c.state['missions'][key]['transport']['name']
            decide('ACCEPT')
            decide('PREPARE')
            until(arrived)
            row['hospital_s']=c.state['time']-m['created']
            decide('CONFIRM_HOSPITAL')
            decide('HANDOVER')
            if not c.state['fleet'][amb]['available'] or c.state['missions'][key]['state']!='COMPLETED':
                raise RuntimeError('Incomplete handover')
            until(lambda:c.state['time']==240)
            for f in c.state['facilities'].values():
                for resource in f['resources'].values():
                    if resource['reserved'] or resource['available']<0:
                        row['booking_conflicts']+=1
            history=s.corridor.history
            row.update(grants=s.corridor.grants,passages=s.corridor.passages,
                       requested=sum(x['event']=='REQUESTED' for x in history),
                       restored=s.corridor.restorations,decision_mean_ms=round(sum(latency)/len(latency),3),
                       decision_max_ms=round(max(latency),3),
                       reroutes=c.db.execute("SELECT count(*) FROM events WHERE type='ROUTE_CHANGED'").fetchone()[0])
            if s.corridor.mode!='NORMAL' or row['requested']!=row['restored']:
                raise RuntimeError('Unverified restoration')
        finally:
            s.close()
            c.db.close()
        trips=Path(directory)/'trips.xml'
        row.update(metrics(trips))
        raw=[{k:x.get(k) for k in ('depart','arrival','routeLength','duration','waitingTime','timeLoss')}
             for x in ET.parse(trips).findall('tripinfo') if not x.get('id').startswith('bg')]
        return dict(metrics=row,signal_events=history,ambulance_trips=raw,junction_samples=trace.samples,
                    decision_ms=[round(x,4) for x in latency])


def publish(directory,rows):
    with (directory/'comparison.csv').open('x') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    bars=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="810" viewBox="0 0 960 810" font-family="sans-serif" fill="#123247">',
          '<rect width="100%" height="100%" fill="#f5f9fa"/>',
          '<text x="28" y="34" font-size="22" font-weight="bold">CityBrain V6 · Matched SUMO TEST</text>']
    for col,(metric,title) in enumerate([('hospital_s','Report to suitable hospital (s)'),('background_loss_s','Background time loss (vehicle-s)')]):
        x=154+col*405
        bars.append(f'<text x="{x}" y="69" font-size="16" font-weight="bold">{title}</text>')
        scale=295/max(row[metric] for row in rows)
        for i,row in enumerate(rows):
            y=93+34*i+9*(i//5)
            if not col:
                bars.append(f'<text x="26" y="{y+14}" font-size="14">{row["scenario"]} · {row["arm"]}</text>')
            width=scale*row[metric]
            color='#007a68' if row['arm']=='V6' else '#4077a1'
            bars.append(f'<rect x="{x}" y="{y}" rx="4" width="{width:.2f}" height="19" fill="{color}"/>')
            bars.append(f'<text x="{x+width+6:.2f}" y="{y+14}" font-size="13">{row[metric]:.1f}</text>')
    (directory/'comparison.svg').write_text('\n'.join(bars+['</svg>'])+'\n')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--seed',type=int,default=42)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    rows=[]
    for scenario in PERIOD:
        for arm in ARMS:
            result=run(arm,scenario,args.seed)
            result['network_sha256']=sha256(NET.read_bytes()).hexdigest()
            (args.output/f'{scenario}-{arm}.json').write_text(json.dumps(result,indent=2)+'\n')
            rows.append(result['metrics'])
            print(rows[-1],flush=True)
    publish(args.output,rows)


if __name__=='__main__':
    main()
