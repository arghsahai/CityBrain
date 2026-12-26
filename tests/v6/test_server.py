import http.client,json,threading
from pathlib import Path
import pytest
from citybrain.live.graph import PilotGraph
from citybrain.v6.coordinator import Coordinator
from citybrain.v6.server import make_server

@pytest.fixture
def service(tmp_path):
 c=Coordinator(PilotGraph(),tmp_path/'test.sqlite')
 with c.change():c.state['simulation']='RUNNING';c.emit('SIMULATION_STARTED')
 server=make_server(c,0);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
 yield c,server.server_port
 server.closing.set();server.shutdown();server.server_close();thread.join();c.db.close()
def request(port,path,method='GET',body=None,headers=None):
 conn=http.client.HTTPConnection('127.0.0.1',port,timeout=3);conn.request(method,path,body=body,headers=headers or {});r=conn.getresponse();result=(r.status,dict(r.getheaders()),r.read());conn.close();return result

def test_host_origin_json_guards_and_v5_not_served(service):
 c,p=service
 for headers in [{'Host':'attacker.test'},{'Origin':'https://attacker.test'},{'Sec-Fetch-Site':'cross-site'}]:
  assert request(p,'/api/v6/state',headers=headers)[0]==403
 assert request(p,'/api/v6/report','POST','{}',{'Content-Type':'application/json'})[0]==400
 headers={'Content-Type':'application/json','X-CityBrain-Test':'local-only','X-CityBrain-Session':c.snapshot()['session_id']}
 assert request(p,'/api/v6/report','POST','[1]',headers)[0]==400
 assert request(p,'/api/v6/report','POST','a'*4097,headers)[0]==400
 assert not c.state['missions']
 assert request(p,'/api/state')[0]==404
 assert request(p,'/../AGENTS.md')[0]==404

def test_idempotent_http_write_and_sse_reconnect_authoritative_snapshot(service):
 c,p=service;body=json.dumps(dict(command='unique_browser_request',coordinates=c.example,confirmed=True));headers={'Content-Type':'application/json','X-CityBrain-Test':'local-only','X-CityBrain-Session':c.snapshot()['session_id']}
 first=json.loads(request(p,'/api/v6/report','POST',body,headers)[2]);second=json.loads(request(p,'/api/v6/report','POST',body,headers)[2]);assert first['id']==second['id'];assert len(c.state['missions'])==1
 def snapshot(last):
  conn=http.client.HTTPConnection('127.0.0.1',p,timeout=3);conn.request('GET','/api/v6/events',headers={'Last-Event-ID':str(last)});r=conn.getresponse();assert r.status==200;assert r.getheader('Cache-Control')=='no-store'
  assert r.readline().startswith(b'id: ');s=json.loads(r.readline().decode().removeprefix('data: '));conn.close();return s
 a=snapshot(999999);c.action(first['id'],dict(action='DECLINE',offer=first['offer']['id'],ambulance=first['offer']['ambulance']));b=snapshot(a['version'])
 assert b['version']>a['version'];assert b['missions'][first['id']]['offer']['ambulance']!=first['offer']['ambulance'];assert len(b['missions'])==1

def test_existing_database_is_preserved(tmp_path):
 path=tmp_path/'old.sqlite';c=Coordinator(PilotGraph(),path);c.db.close();before=path.read_bytes()
 with pytest.raises(ValueError):Coordinator(PilotGraph(),path)
 assert path.read_bytes()==before

@pytest.mark.parametrize('session',[None,'a'*24])
def test_missing_or_replaced_session_cannot_write_into_fresh_server(service,session):
 c,p=service;headers={'Content-Type':'application/json','X-CityBrain-Test':'local-only'}
 if session is not None:headers['X-CityBrain-Session']=session
 code,_,data=request(p,'/api/v6/report','POST',json.dumps(dict(command='stale_request_001',coordinates=c.example,confirmed=True)),headers)
 assert code==409 and json.loads(data)['error']=='TEST_SESSION_CHANGED'
 assert not c.state['missions'] and not c.state['commands']

def test_assessment_http_arrival_scope_and_duplicate_report_privacy(service):
 c,p=service;headers={'Content-Type':'application/json','X-CityBrain-Test':'local-only','X-CityBrain-Session':c.snapshot()['session_id']}
 body=dict(command='private_report_command',coordinates=c.example,confirmed=True)
 m=c.report(body);offer=m['offer'];c.action(m['id'],dict(action='ACCEPT',offer=offer['id'],ambulance=offer['ambulance']))
 payload=dict(mission=m['id'],ambulance=offer['ambulance'],revision=0,action='PROPOSE',patients=[dict(text='possible fracture')])
 assert request(p,'/api/v6/assessment','POST',json.dumps(payload),headers)[0]==400
 with c.change():c.state['missions'][m['id']].update(state='AT_INCIDENT',arrival=dict(route_verified=True,source='UNIT_FIXTURE'))
 assert request(p,'/api/v6/assessment','POST',json.dumps(payload),headers)[0]==200
 public=json.loads(request(p,'/api/v6/state')[2]);assert 'assessment' not in public['missions'][m['id']]
 crew=json.loads(request(p,'/api/v6/state?workspace=crew&ambulance='+offer['ambulance'])[2]);assert crew['missions'][m['id']]['assessment']['patients'][0]['text']=='possible fracture'
 code,_,raw=request(p,'/api/v6/report','POST',json.dumps(body),headers);assert code==200 and 'assessment' not in json.loads(raw)


def test_hospital_report_session_cas_and_no_inventory_injection(service):
 c,p=service
 headers={'Content-Type':'application/json','X-CityBrain-Test':'local-only','X-CityBrain-Session':c.state['session_id']}
 f=c.state['facilities']['F-1']
 body=dict(action='REPORT',facility='F-1',revision=0,accepting=False,automatic=False,
           resources={k:dict(available=0,functional=True) for k in f['resources']})
 def send(data,h=headers):
  return request(p,'/api/v6/hospital','POST',json.dumps(data),h)[0]
 assert send(body,{**headers,'X-CityBrain-Session':'wrong'})==409
 assert send(body,{**headers,'Origin':'https://external.invalid'})==400
 body['resources']['bed']['reserved']=1
 assert send(body)==400
 del body['resources']['bed']['reserved']
 assert send(body)==200 and send(body)==400
 assert c.state['facilities']['F-1']['revision']==1
 assert c.state['facilities']['F-1']['resources']['bed']['reserved']==0


def test_citizen_receipt_lookup_is_exact_and_scoped(service):
    c, port = service
    headers = {'Content-Type': 'application/json', 'X-CityBrain-Test': 'local-only',
               'X-CityBrain-Session': c.snapshot()['session_id']}

    def submit(command):
        body = json.dumps(dict(command=command, coordinates=c.example, confirmed=True))
        status, _, raw = request(port, '/api/v6/report', 'POST', body, headers)
        assert status == 200
        return json.loads(raw)

    def state(command, workspace='citizen'):
        lookup = {'X-CityBrain-Report-Command': command} if command else {}
        status, response, raw = request(port, '/api/v6/state?workspace='+workspace, headers=lookup)
        assert status == 200 and response['Cache-Control'] == 'no-store'
        result = json.loads(raw)
        assert 'commands' not in result
        return result

    first = submit('first_submission')
    assert state('same_pin')['report_mission_id'] is None
    duplicate = submit('same_pin')
    assert duplicate['id'] == first['id']
    assert duplicate['report_command'] == 'same_pin'
    assert state('first_submission')['report_mission_id'] == first['id']
    assert state('same_pin')['report_mission_id'] == first['id']
    assert 'report_mission_id' not in state(None)
    for role in ('crew', 'control', 'hospital'):
        assert 'report_mission_id' not in state('same_pin', role)
    assert 'same_pin' not in json.dumps(c.snapshot('citizen'))
    assert len(c.snapshot()['missions']) == 1
