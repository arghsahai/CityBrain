"""TEST crew authorization boundaries, persistence and full two-leg lifecycle."""
from datetime import datetime, timedelta, timezone
import json
import threading
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from citybrain.chennai.network import PILOT
from citybrain.live.graph import LiveError
from citybrain.live.missions import Missions
from citybrain.live.server import Credentials, make_server
from citybrain.live.service import LiveService
from citybrain.live.store import Store

OP, HOSP = 'o'*40, 'h'*40


@pytest.fixture
def crew_api(tmp_path):
    clock = [datetime(2026, 12, 1, tzinfo=timezone.utc)]
    service = LiveService(store=Store(str(tmp_path/'crew.sqlite')), clock=lambda: clock[0])
    missions = Missions(service)
    path = next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()))
    for i in (1, 2):
        missions.fleet(dict(id=f'TEST-{i}', available=True, edge=path[0],
                           coordinates=service.graph.point_at(path[0], .5)))
    keys = []
    for i in (1, 2):
        incident = service.submit(dict(test=True, confirmed=True, type='OTHER_TEST',
                                      coordinates=service.graph.point_at(path[10+i], .5)))
        key = missions.create(incident)['id']
        missions.action(key, dict(action='VERIFY'))
        missions.action(key, dict(action='ASSIGN', ambulance_id=f'TEST-{i}', incident_edge=path[10+i]))
        keys.append(key)
    server = make_server(service, Credentials(OP, HOSP, service.directory[0]['id']), 0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    def call(path, body=None, token=OP):
        headers = {'Content-Type': 'application/json'}
        if token:
            headers['Authorization'] = 'Bearer '+token
        request = Request(f'http://127.0.0.1:{server.server_port}/api/live/'+path,
                          data=json.dumps(body).encode() if body is not None else None, headers=headers)
        try:
            response = urlopen(request, timeout=3)
        except HTTPError as error:
            response = error
        with response:
            return response.code, json.load(response)

    yield call, service, missions, keys, path, clock
    server.shutdown(); server.server_close(); thread.join(); service.store.close()


def enroll(call, key='TEST-CREW-1', ambulance='TEST-1'):
    code, row = call('crew-enroll', dict(crew_id=key, ambulance_id=ambulance))
    assert code == 201
    return row['token']


def test_crew_scope_and_operator_only_actions(crew_api):
    call, s, m, keys, path, _ = crew_api
    token = enroll(call)
    assert call('session', token=token)[1]['crew']['ambulance_id'] == 'TEST-1'
    code, view = call('missions', token=token)
    assert code == 200
    assert [row['id'] for row in view['missions']] == keys[:1]
    assert [a['id'] for a in view['fleet']] == ['TEST-1']
    assert 'assignment_explanation' not in view['missions'][0]
    assert keys[1] not in json.dumps(view)
    assert 'TEST-2' not in json.dumps(view)
    for action in ('VERIFY', 'ASSIGN', 'APPROVE', 'CANCEL'):
        assert call('mission-action', dict(id=keys[0], action=action, crew_id='spoof'), token)[1]['error'] == 'CREW_ACTION_FORBIDDEN'
    for endpoint, body in (
        ('mission-route', dict(incident_edge=path[12])),
        ('mission-position', dict(edge=path[0], coordinates=s.graph.point_at(path[0], .5))),
        ('mission-action', dict(action='START')),
        ('mission-hospitals', {}),
        ('mission-reassess', {}),
    ):
        assert call(endpoint, dict(id=keys[1], **body), token)[1]['error'] == 'CREW_ASSIGNMENT_REQUIRED'
    for endpoint in ('crew-enroll', 'crew-revoke', 'mission-rank', 'verify', 'position', 'recommend', 'transition', 'delete', 'traffic-test'):
        assert call(endpoint, {}, token)[0] == 403
    assert call('hospital', dict(hospital_id=s.directory[0]['id']), token)[0] == 403
    assert call('missions', token=HOSP)[0] == 403
    assert call('crew-enroll', {}, None)[0] == 401
    assert call('crew-enroll', {}, HOSP)[0] == 403
    assert call('state', token=token)[1]['incidents'] == []


def test_credential_persistence_revocation_and_secret_minimization(crew_api):
    call, s, m, keys, path, _ = crew_api
    token = enroll(call)
    dbpath = s.store.db.execute('PRAGMA database_list').fetchone()[2]
    fresh = Store(dbpath)
    try:
        restored = Missions(LiveService(store=fresh, clock=s.clock, graph=s.graph))
        assert restored.crew.authenticate('Bearer '+token)['id'] == 'TEST-CREW-1'
        assert token not in json.dumps(fresh.rows('crew'))
        assert token.encode() not in open(dbpath, 'rb').read()
        for endpoint in ('session', 'missions', 'state'):
            payload = json.dumps(call(endpoint, token=token)[1])
            assert token not in payload and 'token_hash' not in payload
        assert 'token_hash' not in json.dumps(call('missions')[1])
        assert call('crew-revoke', dict(crew_id='TEST-CREW-1'))[0] == 200
        assert restored.crew.authenticate('Bearer '+token) is None
        assert call('session', token=token)[0] == 401
        # A previously resolved identity must be revalidated at mutation time.
        with pytest.raises(LiveError, match='CREW_AUTHORIZATION_REQUIRED'):
            restored.position(keys[0], dict(edge=path[0], coordinates=s.graph.point_at(path[0], .5)), crew_id='TEST-CREW-1')
        assert call('crew-enroll', dict(crew_id='TEST-CREW-1', ambulance_id='TEST-2'))[0] == 400
    finally:
        fresh.close()


def test_credential_expiry_and_enrollment_validation(crew_api):
    call, s, m, keys, path, clock = crew_api
    for body in (dict(crew_id='person name', ambulance_id='TEST-1'),
                 dict(crew_id='TEST-CREW-1', ambulance_id='TEST-unknown'),
                 dict(crew_id='TEST-CREW-1', ambulance_id=[])):
        assert call('crew-enroll', body)[0] == 400
    token = enroll(call)
    clock[0] += timedelta(hours=12)
    assert call('session', token=token)[0] == 401
    assert call('missions', token=token)[0] == 403
    assert call('mission-action', dict(id=keys[0], action='START'), token)[0] == 401
    assert m.crew.authenticate('Bearer '+'é'*40) is None


def test_authenticated_fleet_participation_and_assignment_release(crew_api):
    call, s, m, keys, path, _ = crew_api
    token = enroll(call)
    body = dict(id='TEST-1', available=False, edge=path[0], coordinates=s.graph.point_at(path[0], .5))
    assert call('fleet', body, token)[1]['error'] == 'ASSIGNED_USE_MISSION_POSITION'
    assert call('fleet', dict(body, id='TEST-2'), token)[1]['error'] == 'CREW_FLEET_SCOPE_REQUIRED'
    assert call('mission-action', dict(id=keys[0], action='CANCEL'))[0] == 200
    assert call('missions', token=token)[1]['missions'] == []
    assert call('mission-position', dict(body, id=keys[0]), token)[1]['error'] == 'CREW_ASSIGNMENT_REQUIRED'
    assert call('fleet', body, token)[0] == 200
    assert not s.store.get('fleet', 'TEST-1')['available']
    assert call('fleet', dict(body, available=True), token)[0] == 200
    assert s.store.get('fleet', 'TEST-1')['available']
    assert call('fleet', dict(body, id='TEST-new'), token)[0] == 400


def test_scoped_crew_completes_both_legs_with_operator_approval(crew_api):
    call, s, m, keys, path, _ = crew_api
    token = enroll(call)
    key = keys[0]

    def action(action, credential=token, **body):
        status, result = call('mission-action', dict(id=key, action=action, **body), credential)
        assert status == 200, result
        assert 'assignment_explanation' not in result or credential == OP
        return result

    def depart():
        code, row = call('mission-route', dict(id=key, incident_edge=path[11]), token)
        assert code == 200
        assert call('mission-action', dict(id=key, action='START', recommendation_id=row['recommendation']['id']), token)[0] == 400
        row = action('APPROVE', OP, recommendation_id=row['recommendation']['id'])
        action('START', recommendation_id=row['recommendation']['id'])

    def arrive():
        end = m.get(key)['recommendation']['geometry'][-1]
        status, result = call('mission-position', dict(id=key, edge=end['edge'], coordinates=end['coordinates'][-1]), token)
        assert status == 200
        assert 'assignment_explanation' not in result
        return action('ARRIVE', confirmed=True)

    depart()
    assert arrive()['state'] == 'AT_INCIDENT'
    action('ASSESS', assessment=dict(patient_count=1, icu=False, trauma=False, qualified=True))
    hid = s.directory[0]['id']
    assert call('hospital', dict(hospital_id=hid, accepting=True, beds=2), HOSP)[0] == 200
    code,candidates=call('mission-hospitals',dict(id=key),token)
    assert code==200 and candidates[0]['id']==hid
    action('REQUEST_TRANSPORT',hospital_id=candidates[0]['id'])
    pending=call('transport-requests',token=HOSP)[1]
    assert len(pending)==1
    assert call('transport-decision',dict(id=pending[0]['id'],decision='ACCEPTED',qualified=True),HOSP)[0]==200
    action('CONFIRM_HOSPITAL', hospital_id=candidates[0]['id'], qualified=True)
    depart()
    row = arrive()
    assert row['state'] == 'COMPLETED'
    assert row['history'][-1]['actor'] == 'TEST-CREW-1'
    assert s.store.get('fleet', 'TEST-1')['mission_id'] is None
    assert call('missions', token=token)[1]['missions'] == []
    assert call('mission-action', dict(id=key, action='ARRIVE', confirmed=True), token)[0] == 400
