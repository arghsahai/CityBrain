"""Browser network context is an extra fence, never a replacement for authorization."""
import json
from urllib.request import urlopen
from test_live_http import api,OP,HOSP
from citybrain.chennai.network import PILOT
from citybrain.live.missions import Missions


def report(service,kind='ROAD_COLLISION'):
    edge=next(iter(service.graph.edges));return dict(test=True,confirmed=True,type=kind,coordinates=service.graph.point_at(edge,.5))

def test_geography_and_http_headers_publish_the_actual_bound_context(api):
    call,s,_=api
    with urlopen(call.base+'/api/live/geography',timeout=3) as response:
        body=json.load(response);assert body['routing_context']==s.routing_context
        assert response.headers['X-CityBrain-Routing-Fingerprint']==s.routing_context['fingerprint']
    assert len(s.routing_context['fingerprint'])==64

def test_stale_context_refuses_public_and_privileged_writes_without_side_effects(api):
    call,s,_=api;headers={'X-CityBrain-Routing-Fingerprint':'0'*64};before=s.store.db.execute('SELECT * FROM records').fetchall()
    assert call('incidents',report(s),headers=headers)==(409,dict(error='ROUTING_CONTEXT_CHANGED'))
    assert call('mission-action',dict(id='unknown',action='CANCEL'),OP,headers)[0]==409
    assert s.store.db.execute('SELECT * FROM records').fetchall()==before

def test_matching_or_legacy_context_still_requires_all_existing_validation_and_scope(api):
    call,s,hid=api;headers={'X-CityBrain-Routing-Fingerprint':s.routing_context['fingerprint']}
    assert call('incidents',report(s),headers=headers)[0]==201
    assert call('incidents',report(s,'OTHER_TEST'))[0]==201 # Supported no-header programmatic clients.
    assert call('incidents',{},headers=headers)[0]==400
    assert call('incidents',report(s,'ROAD_HAZARD'),headers={'Origin':call.base})[0]==409
    assert call('mission-action',dict(id='unknown',action='CANCEL'),headers=headers)[0]==401
    assert call('hospital',dict(hospital_id=hid,accepting=True),OP,headers)[0]==403
    assert call('incidents',report(s,'ROAD_HAZARD'),headers=dict(headers,Origin='https://foreign.example'))[0]==400

def test_stale_context_does_not_block_authenticated_gps_stop_cleanup(api):
    call,s,_=api;m=Missions(s);path=next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()))
    m.fleet(dict(id='TEST-CONTEXT',available=True,coordinates=s.graph.point_at(path[0],.5),edge=path[0]));incident=s.submit(dict(test=True,confirmed=True,type='OTHER_TEST',coordinates=s.graph.point_at(path[10],.5)));key=m.create(incident)['id'];m.action(key,dict(action='VERIFY'));m.action(key,dict(action='ASSIGN',ambulance_id='TEST-CONTEXT',incident_edge=path[10]));token=m.crew.enroll(dict(crew_id='TEST-CREW-CONTEXT',ambulance_id='TEST-CONTEXT'))['token']
    code,started=call('gps-start',dict(id=key,confirmed=True),token);assert code==200
    code,stopped=call('gps-stop',dict(id=key,session=started['session']),token,{'X-CityBrain-Routing-Fingerprint':'0'*64});assert code==200 and stopped['active'] is False
    assert call('gps-stop',dict(id=key,session=started['session']),headers={'X-CityBrain-Routing-Fingerprint':'0'*64})[0]==401
