"""Regression: moving away from incident must not cancel an initiated hospital leg."""
import json
from citybrain.live.service import LiveService
from citybrain.chennai.network import PILOT

def test_second_leg_continues_after_leaving_incident():
    s=LiveService();path=next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()))
    i=s.submit(dict(test=True,confirmed=True,type='ROAD_COLLISION',coordinates=s.graph.point_at(path[10],.5)))
    s.verify(i['id'],'VERIFIED_FOR_TESTING');s.position(dict(source='USER_SELECTED',coordinates=s.graph.point_at(path[10],.5),edge=path[10]))
    h=s.directory[0]['id'];s.hospital_update(h,dict(accepting=True,beds=2),'test')
    s.recommend(dict(incident_id=i['id'],incident_edge=path[10],leg='INCIDENT_TO_HOSPITAL',hospital_id=h,incident_arrival_confirmed=True))
    e=s.current['geometry'][4];s.position(dict(source='USER_SELECTED',edge=e['edge'],coordinates=e['coordinates'][-1]))
    assert s.current['status']!='UNAVAILABLE'
    assert s.current['hospital']['id']==h
    s.store.close()
