"""Explicit no-login LOCAL TEST boundary. Does not alter the V5 server."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import json,threading
from urllib.parse import urlparse,parse_qs
from citybrain.live.graph import LiveError
from citybrain.live.server import Limits
ASSETS=Path(__file__).resolve().parents[2]/'dashboard/v6'

def make_server(c,port=8786):
    limits=Limits();streams=threading.BoundedSemaphore(8)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def setup(self):super().setup();self.connection.settimeout(5)
        def boundary(self):
            host=self.headers.get('Host');allowed={f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}'}
            if host not in allowed:raise LiveError('INVALID_HOST')
            if self.headers.get('Origin') not in (None,'http://'+host):raise LiveError('INVALID_ORIGIN')
            if self.path.startswith('/api/') and self.headers.get('Sec-Fetch-Site')=='cross-site':raise LiveError('CROSS_SITE_REQUEST_BLOCKED')
        def response_headers(self,kind):
            self.send_header('Content-Type',kind);self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer')
            self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' blob:; worker-src 'self' blob:; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
            self.send_header('Permissions-Policy','geolocation=(self), camera=(), microphone=()')
        def reply(self,obj,status=200,kind='application/json'):
            data=obj if isinstance(obj,bytes) else json.dumps(obj,allow_nan=False).encode();self.send_response(status);self.response_headers(kind);self.send_header('Content-Length',str(len(data)));self.end_headers()
            try:self.wfile.write(data)
            except (BrokenPipeError,ConnectionResetError):pass
        def do_GET(self):
            try:
                self.boundary();parsed=urlparse(self.path);path=parsed.path;query=parse_qs(parsed.query)
                workspace=query.get('workspace',['citizen'])[0];ambulance=query.get('ambulance',[''])[0]
                if path=='/api/v6/state':
                    return self.reply(c.snapshot(workspace, ambulance, query.get('facility',[''])[0],
                                                 report_command=self.headers.get('X-CityBrain-Report-Command')))
                if path=='/api/v6/geography':return self.reply(c.graph.geography())
                if path=='/api/v6/events':
                    if not streams.acquire(False):return self.reply({'error':'STREAM_LIMIT'},503)
                    try:
                        self.send_response(200);self.response_headers('text/event-stream');self.end_headers();version=-1
                        # Healthy clients stay subscribed. Periodic snapshots detect closed peers.
                        while not self.server.closing.is_set():
                            with c.changed:
                                if c.state['version']==version:c.changed.wait(1)
                                if self.server.closing.is_set():break
                                state=c.snapshot(workspace,ambulance,query.get('facility',[''])[0])
                            version=state['version'];self.wfile.write(('id: '+str(version)+'\ndata: '+json.dumps(state,allow_nan=False)+'\n\n').encode());self.wfile.flush()
                    except (BrokenPipeError,ConnectionResetError,TimeoutError):pass
                    finally:streams.release()
                    return
                if path in ['/','/citizen','/crew','/control','/hospital']:path='/index.html'
                # Static allowlist, never arbitrary filesystem access.
                files={'/monitor.js':'text/javascript','/hospital.js':'text/javascript','/index.html':'text/html','/app.js':'text/javascript','/style.css':'text/css','/assessment.js':'text/javascript'}
                if path not in files:return self.reply({'error':'NOT_FOUND'},404)
                target=ASSETS/path[1:]
                if not target.exists():return self.reply({'error':'ASSET_UNAVAILABLE'},404)
                return self.reply(target.read_bytes(),kind=files[path])
            except LiveError as e:self.reply({'error':e.code},403)
        def do_POST(self):
            try:
                self.boundary()
                if self.headers.get('X-CityBrain-Test')!='local-only' or self.headers.get('Content-Type','').split(';')[0]!='application/json':raise LiveError('LOCAL_TEST_JSON_REQUIRED')
                if self.headers.get('X-CityBrain-Session')!=c.state['session_id']:return self.reply({'error':'TEST_SESSION_CHANGED'},409)
                if not limits.check('writes',90):return self.reply({'error':'RATE_LIMITED'},429)
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=4096:raise LiveError('BODY_SIZE_LIMIT')
                body=json.loads(self.rfile.read(size))
                if not isinstance(body,dict):raise LiveError('JSON_OBJECT_REQUIRED')
                if self.path=='/api/v6/report':
                    mission=c.report(body)
                    mission['report_command'] = body['command']
                    mission.pop('assessment',None);mission.pop('transport',None);mission.pop('attempted',None);return self.reply(mission)
                if self.path=='/api/v6/hospital':
                    outcome = c.hospital(body)
                    return self.reply(outcome, 200 if outcome['applied'] else 409)
                if self.path=='/api/v6/assessment':return self.reply(c.assess(body.get('mission'),body))
                if self.path=='/api/v6/action':return self.reply(c.action(body.get('mission'),body))
                self.reply({'error':'NOT_FOUND'},404)
            except LiveError as e:self.reply({'error':e.code},400)
            except (ValueError,TypeError,KeyError):self.reply({'error':'INVALID_REQUEST'},400)
            except Exception:self.reply({'error':'REQUEST_FAILED'},500)
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler);server.daemon_threads=True;server.closing=threading.Event();return server
