"""One-command isolated V6 TEST app; never a public no-auth deployment."""
import argparse,contextlib,os,shutil,signal,tempfile
from pathlib import Path
from citybrain.live.graph import PilotGraph
from citybrain.live.traffic import OfflineTraffic
from datetime import datetime,timezone
from .coordinator import Coordinator
from .simulation import Simulation
from .server import make_server

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--local-test',action='store_true',required=True);p.add_argument('--port',type=int,default=8786);p.add_argument('--speed',type=float,default=1);p.add_argument('--offer-seconds',type=float,default=120)
    p.add_argument('--traffic',choices=['normal','moderate','heavy','queue'])
    p.add_argument('--priority',action='store_true')
    a=p.parse_args()
    if a.priority and not a.traffic:p.error('--priority needs a disposable --traffic scenario')
    if not 0<=a.port<=65535:p.error('Invalid loopback port')
    if not shutil.which('sumo'):p.error('SUMO executable missing. See docs/V6_LOCAL_TEST.md; no simulation is fabricated.')
    def stop(*_):raise KeyboardInterrupt
    signal.signal(signal.SIGTERM,stop)
    try:
        with tempfile.TemporaryDirectory(prefix='citybrain-v6-') as d:
            Path(d).chmod(0o700);graph=PilotGraph();traffic=OfflineTraffic(graph,lambda:datetime.now(timezone.utc));c=Coordinator(graph,Path(d)/'test.sqlite',offer_seconds=a.offer_seconds,costs=lambda:traffic.snapshot()['costs']);os.chmod(Path(d)/'test.sqlite',0o600);sim=Simulation(c,d,speed=a.speed,traffic=a.traffic,priority=a.priority);server=None
            try:
                sim.start();server=make_server(c,a.port)
                print('CityBrain V6 · LOCAL SYNTHETIC TEST ONLY · no login · genuine providers disabled',flush=True)
                print(f'Actual owned SUMO clock ×{a.speed:g}; TEST corridor enabled={a.priority}; no physical control.',flush=True)
                for role in ('citizen','crew','control','hospital'):print(f'{role}: http://127.0.0.1:{server.server_port}/{role}',flush=True)
                print('Suggested accident location: '+str(c.example)+' · retained Chennai road-level TEST point',flush=True)
                print('Choose Ambulance1/2 in Crew for offers. Ctrl-C removes disposable state. Open Hospital for incoming requests and handover.',flush=True)
                server.serve_forever(poll_interval=.2)
            finally:
                if server:server.closing.set();server.server_close()
                sim.close();c.db.close()
    except KeyboardInterrupt:print('V6 TEST stopped; owned simulation and disposable state removed.')
    except Exception as e:p.error('Unable to start local TEST. Check SUMO/TraCI/Python dependencies, port and retained assets. '+type(e).__name__)
if __name__=='__main__':main()
