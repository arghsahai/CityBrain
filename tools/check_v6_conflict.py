"""Independent retained-junction challenge with two conflicting TEST approaches."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

from citybrain.chennai.network import NET
from citybrain.live.graph import PilotGraph
from citybrain.v6.coordinator import Coordinator
from citybrain.v6.corridor import TLS
from citybrain.v6.simulation import Simulation


def challenge():
    node = ET.parse(NET).find(f'junction[@id="{TLS}"]')
    assert node.find('request[@index="0"]').get('foes')[::-1][4] == '1'
    with TemporaryDirectory(prefix='v6-conflict-') as directory:
        c = Coordinator(PilotGraph(), Path(directory)/'state.db')
        sim = Simulation(c, directory, traffic='normal', priority=True)
        try:
            sim.start(False)
            for _ in range(40):
                sim.tick()
            with c.change():
                for a,edge in zip(c.state['fleet'].values(), ('30424374#18','24160185#18')):
                    a['position']=c.graph.snap(c.graph.point_at(edge,.08),edge)
            keys=[]
            for fraction in (.5,.8):
                point=c.graph.point_at('24160185#19',fraction)
                m=c.report(dict(command='conflict_'+str(len(keys)),coordinates=point,confirmed=True))
                o=m['offer']
                c.action(m['id'],dict(action='ACCEPT',offer=o['id'],ambulance=o['ambulance']))
                keys.append(m['id'])
            sim.tick()
            links=[sim.connection.vehicle.getNextTLS(k)[0][:2] for k in keys]
            assert set(links)=={(TLS,0),(TLS,4)} and c.state['corridor']['pending']==2
            samples=0
            for _ in range(600):
                colors=sim.connection.trafficlight.getRedYellowGreenState(TLS)
                assert not (colors[0] in 'Gg' and colors[4] in 'Gg')
                assert not sim.connection.simulation.getCollidingVehiclesIDList()
                samples+=1
                if all(c.state['missions'][k]['state']=='ARRIVAL_DETECTED' for k in keys):
                    break
                sim.tick()
                assert not sim.terminal
            else:
                raise AssertionError('Both arrivals required')
            assert sim.corridor.grants==sim.corridor.passages==sim.corridor.restorations==1
            assert sim.connection.trafficlight.getProgram(TLS)=='0'
            return dict(status='PASS',simulator='owned SUMO',links=links,samples=samples,
                        conflicting_green_samples=0,collision_samples=0,history=sim.corridor.history,
                        arrivals=[c.state['missions'][k]['arrival'] for k in keys])
        finally:
            sim.close()
            c.db.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    result=challenge()
    with args.output.open('x') as handle:
        json.dump(result,handle,indent=2)
        handle.write('\n')
    print(result['status'])
