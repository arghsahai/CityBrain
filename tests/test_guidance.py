from types import SimpleNamespace
from citybrain.live.guidance import guidance, maneuver


def test_cardinal_maneuvers_wrap_and_safety_label():
    assert maneuver(0,90)=='Turn right'
    assert maneuver(0,-90)=='Turn left'
    assert maneuver(175,-175)=='Continue'
    assert maneuver(0,180)=='Turn back'
    graph=SimpleNamespace(edges={'a':dict(name='First road'),'b':dict(name='Second road')})
    m=dict(state='EN_ROUTE_TO_INCIDENT',hospital_id=None,recommendation=dict(status='ACKNOWLEDGED',
        geometry=[dict(edge='a',coordinates=[[80,13],[80,13.01]]),dict(edge='b',coordinates=[[80,13.01],[80.01,13.01]])],components=[dict(distance_m=100),dict(distance_m=200)],eta_seconds=30))
    g=guidance(m,dict(source='MANUAL_TEST',position=dict(coordinates=[80,13]),updated_at='now'),graph)
    assert g['distance_m']==300 and g['eta_seconds']==30
    assert g['steps'][1]['instruction']=='Turn right Second road'
    assert g['source']=='GEOMETRY_DERIVED_TEST' and not g['field_validated']
    for status in ('COMPLETED','CANCELLED','AT_INCIDENT'):
        m['state']=status
        assert not guidance(m,None,graph)['usable']
        assert guidance(m,None,graph)['steps']==[]
    m['state']='EN_ROUTE_TO_INCIDENT';m['recommendation']['status']='UNAVAILABLE'
    assert guidance(m,None,graph)['eta_seconds'] is None
