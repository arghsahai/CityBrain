"""Disposable offline TEST showcase. Never reads provider credentials or research outputs."""
import argparse
from contextlib import AbstractContextManager
import importlib.util
import json
import os
from pathlib import Path
import secrets
import shutil
import signal
import sys
import tempfile


def dependencies():
    errors=[]
    if sys.version_info<(3,10):errors.append('Python 3.10 or newer is required')
    for name in ('sumolib','traci','pyproj'):
        if importlib.util.find_spec(name) is None:errors.append('Missing '+name+'; install requirements-chennai.txt into your virtual environment')
    return errors


class DemoSession(AbstractContextManager):
    """Own exactly one new directory, store and loopback server; no reusable secrets."""
    def __init__(self,port=8784,parent=None,recording=None,routing_profile='pilot',routing_bundle=None):
        self.port=port;self.parent=parent;self.recording=recording;self.directory=None;self.service=None;self.server=None
        self.routing_profile=routing_profile;self.routing_bundle=routing_bundle

    def __enter__(self):
        errors=dependencies()
        if errors:raise ValueError('; '.join(errors))
        from citybrain.chennai.network import PILOT
        from .service import LiveService
        from .store import Store
        from .missions import Missions
        from .traffic import OfflineTraffic
        from .server import Credentials,make_server
        from .routing_profiles import select_graph,RoutingProfileError
        try:
            graph=select_graph(self.routing_profile,self.routing_bundle)
            self.directory=Path(tempfile.mkdtemp(prefix='citybrain-v5-test-',dir=self.parent));self.directory.chmod(0o700)
            self.service=LiveService(store=Store(self.directory/'test.sqlite'),graph=graph)
            self.service.traffic=OfflineTraffic(self.service.graph,self.service.clock)
            if self.recording is not None:
                from .signal_demo import SignalDemoRecording
                self.service.signal_demo=SignalDemoRecording(self.recording)
                if not self.service.signal_demo.snapshot()['available']:raise ValueError('Signal recording unavailable or invalid')
            missions=Missions(self.service)
            path=next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()))
            for number,edge in enumerate((path[0],path[1]),1):
                missions.fleet(dict(id=f'TEST-{number}',available=True,coordinates=self.service.graph.point_at(edge,.5),edge=edge))
            crew=missions.crew.enroll(dict(crew_id='TEST-CREW-DEMO',ambulance_id='TEST-1'))['token']
            operator,hospital=secrets.token_urlsafe(32),secrets.token_urlsafe(32)
            incident=self.service.graph.snap(self.service.graph.point_at(path[10],.5),path[10]);facility=None
            for candidate in self.service.directory:
                if candidate.get('routing_eligible') is False:continue
                try:self.service.graph.route(incident,self.service.graph.snap(candidate['coordinates'],candidate['destination_edge']))
                except ValueError:continue
                facility=candidate;break
            if facility is None:raise RoutingProfileError('NO_REACHABLE_TEST_FACILITY')
            self.service.hospital_update(facility['id'],dict(accepting=True,beds=4,icu=True,trauma=True,capabilities=['OXYGEN','ISOLATION']),'TEST-FACILITY-DEMO')
            self.server=make_server(self.service,Credentials(operator,hospital,facility['id']),self.port)
            self.credentials_file=self.directory/'PRIVATE-TEST-access.json'
            payload=dict(warning='PRIVATE temporary TEST credentials. Do not share, commit, photograph or paste into logs. Valid only for this disposable server; crew expires in 12 hours.',
                urls={role:f'http://127.0.0.1:{self.server.server_port}/{role}' for role in ('control','citizen','crew','hospital')},
                operator=dict(token=operator),crew=dict(token=crew,ambulance_id='TEST-1',alias='TEST-CREW-DEMO'),hospital=dict(token=hospital,facility_id=facility['id'],name=facility['name']),
                demonstration=dict(incident_coordinates=self.service.graph.point_at(path[10],.5),incident_edge=path[10],ambulance_edge=path[0],position_source='MANUAL_TEST',provider_requests='DISABLED',routing_profile=self.service.graph.geography()['routing_profile']))
            fd=os.open(self.credentials_file,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
            with os.fdopen(fd,'w') as stream:json.dump(payload,stream,indent=2);stream.write('\n')
            return self
        except BaseException:
            self.close();raise

    def close(self):
        if self.server:self.server.server_close();self.server=None
        if self.service:self.service.store.close();self.service=None
        if self.directory:shutil.rmtree(self.directory);self.directory=None

    def __exit__(self,*exc):self.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8784,help='Loopback port; 0 chooses a free port')
    parser.add_argument('--signal-demo-recording',type=Path,help='Optional read-only saved isolated SUMO comparison; never starts a simulator')
    parser.add_argument('--check',action='store_true',help='Check required Python dependencies without starting or creating state')
    parser.add_argument('--routing-profile',choices=['pilot','retained-expanded-test'],default='pilot',help='Explicit disposable TEST routing area; pilot remains default')
    parser.add_argument('--routing-bundle',type=Path,help='Reviewed retained import output containing network.net.xml and validation.json')
    args=parser.parse_args()
    if not 0<=args.port<=65535:parser.error('Port must be between 0 and 65535')
    errors=dependencies()
    if errors:parser.error('; '.join(errors))
    if args.check:
        from .routing_profiles import select_graph,RoutingProfileError
        try:graph=select_graph(args.routing_profile,args.routing_bundle)
        except RoutingProfileError as error:parser.error('Routing profile unavailable: '+str(error))
        print('Required Python dependencies available. Providers disabled; SUMO/Chromium are optional for separate demos/browser verification.')
        print('Routing profile: '+graph.profile['id']+' · '+str(len(graph.edges))+' directed TEST roads');return
    def stop(_signum,_frame):raise KeyboardInterrupt
    signal.signal(signal.SIGTERM,stop)
    try:
        with DemoSession(args.port,recording=args.signal_demo_recording,routing_profile=args.routing_profile,routing_bundle=args.routing_bundle) as demo:
            print('CityBrain V5 disposable TEST session. No real dispatch; genuine providers disabled.',flush=True)
            print('Routing: '+demo.service.graph.profile['id']+' · '+str(len(demo.service.graph.edges))+' directed TEST roads; passenger proxy, not field validated.',flush=True)
            for role in ('control','citizen','crew','hospital'):print(f'{role}: http://127.0.0.1:{demo.server.server_port}/{role}',flush=True)
            print(f'Start guide: http://127.0.0.1:{demo.server.server_port}/start',flush=True)
            print('Private access file (open in a private editor; do not print): '+str(demo.credentials_file),flush=True)
            print('Sign in using the matching role token. Citizen reporting requires no credential.',flush=True)
            print('Walkthrough: docs/V5_TEST_LAUNCHER.md. Stop with Ctrl-C; all session data and credentials are deleted.',flush=True)
            demo.server.serve_forever(poll_interval=.2)
    except KeyboardInterrupt:print('TEST session stopped; disposable state removed.',flush=True)
    except (ValueError,OSError):
        parser.error('Unable to initialize TEST session. Check dependencies, optional signal recording, retained pilot assets, private temporary-directory permissions and whether the loopback port is in use. No provider requests were made.')


if __name__=='__main__':main()
