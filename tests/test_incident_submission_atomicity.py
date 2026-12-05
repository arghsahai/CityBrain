"""A rejected public TEST submission must not leave an orphan report or audit."""
from test_live_http import api
from citybrain.live.missions import Missions
from citybrain.live.graph import LiveError
import json,pytest


def body(service):
    edge=next(iter(service.graph.edges));return dict(test=True,confirmed=True,type='ROAD_COLLISION',coordinates=service.graph.point_at(edge,.5))

@pytest.mark.parametrize('failure',[LiveError('TEST_CREATION_FAULT'),ValueError('TEST_CREATION_FAULT'),RuntimeError('TEST_CREATION_FAULT')])
def test_failed_mission_creation_rolls_back_public_report_and_audit(api,monkeypatch,failure):
    call,s,_=api;save=Missions.save
    def fail(self,kind,row):
        if kind=='missions':raise failure
        return save(self,kind,row)
    monkeypatch.setattr(Missions,'save',fail);code,_=call('incidents',body(s));assert code in (400,500)
    assert s.store.rows('incidents')==[] and s.store.rows('missions')==[] and s.store.rows('audit')==[]

def test_mission_limit_preserves_existing_records_without_an_orphan_report(api):
    call,s,_=api
    with s.store.write():s.store.db.executemany('INSERT INTO records VALUES (?,?,?,?)',[('missions','TEST-'+str(i),s.now(),json.dumps(dict(id='TEST-'+str(i)))) for i in range(1000)])
    before=list(s.store.db.execute('SELECT * FROM records ORDER BY kind,id'));code,result=call('incidents',body(s));assert code==400 and result['error']=='MISSION_LIMIT'
    assert list(s.store.db.execute('SELECT * FROM records ORDER BY kind,id'))==before

def test_success_creates_one_linked_report_and_duplicate_does_not_partially_write(api):
    call,s,_=api;code,result=call('incidents',body(s));assert code==201
    mission=s.store.get('missions',result['mission_id']);assert mission['incident_id']==result['id'] and mission['state']=='REPORTED'
    before=list(s.store.db.execute('SELECT * FROM records ORDER BY kind,id'));code,_=call('incidents',body(s));assert code==400
    assert list(s.store.db.execute('SELECT * FROM records ORDER BY kind,id'))==before
