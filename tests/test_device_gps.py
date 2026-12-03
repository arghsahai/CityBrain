from datetime import timedelta
from test_crew import crew_api, enroll, OP, HOSP


def test_device_consent_scope_ordering_accuracy_speed_and_revocation(crew_api):
    call,s,m,keys,path,clock=crew_api
    token=enroll(call);key=keys[0]
    assert call('gps-start',dict(id=key,confirmed=True),OP)[0]!=200
    assert call('gps-start',dict(id=key,confirmed=True),HOSP)[0]==403
    assert call('gps-start',dict(id=keys[1],confirmed=True),token)[0]==400
    assert call('gps-start',dict(id=key),token)[1]['error']=='GPS_CONSENT_REQUIRED'
    code,session=call('gps-start',dict(id=key,confirmed=True),token)
    assert code==200
    body=dict(id=key,session=session['session'],sequence=1,timestamp=clock[0].isoformat(),accuracy_m=5,
              edge=path[0],coordinates=s.graph.point_at(path[0],.5))
    for changes,error in [({'accuracy_m':51},'GPS_ACCURACY_REQUIRED'),({'accuracy_m':True},'GPS_ACCURACY_REQUIRED'),
                          ({'timestamp':(clock[0]-timedelta(seconds=31)).isoformat()},'GPS_STALE_OR_FUTURE'),
                          ({'timestamp':clock[0].replace(tzinfo=None).isoformat()},'GPS_TIMESTAMP_REQUIRED'),
                          ({'session':'wrong'},'ACTIVE_GPS_CONSENT_REQUIRED')]:
        assert call('gps-position',dict(body,**changes),token)[1]['error']==error
    assert call('gps-position',body,token)[0]==200
    fleet=s.store.get('fleet','TEST-1')
    assert fleet['source']=='DEVICE_GPS_TEST' and fleet['device']['accuracy_m']==5
    assert call('gps-position',body,token)[1]['error']=='GPS_OUT_OF_ORDER'
    clock[0]+=timedelta(seconds=1)
    assert call('gps-position',dict(body,sequence=2,timestamp=clock[0].isoformat(),edge=path[10],coordinates=s.graph.point_at(path[10],.5)),token)[1]['error']=='GPS_IMPLAUSIBLE_SPEED'
    clock[0]+=timedelta(seconds=31)
    view=call('missions',token=token)[1]['missions'][0]
    assert view['guidance']['position_stale']
    assert call('mission-action',dict(id=key,action='ARRIVE',confirmed=True),token)[1]['error']=='POSITION_STALE_UPDATE_REQUIRED'
    assert call('gps-stop',dict(id=key),token)[0]==200
    assert call('gps-position',dict(body,sequence=2,timestamp=clock[0].isoformat()),token)[1]['error']=='ACTIVE_GPS_CONSENT_REQUIRED'
    # A normal manual update cannot impersonate a device measurement.
    assert call('mission-position',dict(body,source='DEVICE_GPS_TEST'),token)[0]==200
    assert s.store.get('fleet','TEST-1')['source']=='MANUAL_TEST'
    assert 'device' not in s.store.get('fleet','TEST-1')


def test_device_consent_expiry_and_credential_revocation(crew_api):
    call,s,m,keys,path,clock=crew_api;token=enroll(call);key=keys[0]
    session=call('gps-start',dict(id=key,confirmed=True),token)[1]
    clock[0]+=timedelta(hours=1)
    body=dict(id=key,session=session['session'],sequence=1,timestamp=clock[0].isoformat(),accuracy_m=5,
              edge=path[0],coordinates=s.graph.point_at(path[0],.5))
    assert call('gps-position',body,token)[1]['error']=='ACTIVE_GPS_CONSENT_REQUIRED'
    call('crew-revoke',dict(crew_id='TEST-CREW-1'))
    assert call('gps-position',body,token)[0]==401


def test_device_session_replacement_and_restart_preserve_scope_and_order(crew_api):
    from citybrain.live.missions import Missions
    from citybrain.live.service import LiveService
    from citybrain.live.store import Store
    from citybrain.live.gps import DeviceGPS
    from citybrain.live.graph import LiveError
    import pytest
    call,s,m,keys,path,clock=crew_api;token=enroll(call);key=keys[0]
    first=call('gps-start',dict(id=key,confirmed=True),token)[1]
    latest=call('gps-start',dict(id=key,confirmed=True),token)[1]
    body=dict(id=key,session=latest['session'],sequence=1,timestamp=clock[0].isoformat(),accuracy_m=5,
              edge=path[0],coordinates=s.graph.point_at(path[0],.5))
    assert call('gps-position',dict(body,session=first['session']),token)[1]['error']=='ACTIVE_GPS_CONSENT_REQUIRED'
    assert call('gps-position',body,token)[0]==200
    fresh=Store(s.store.db.execute('PRAGMA database_list').fetchone()[2])
    try:
        restored=Missions(LiveService(store=fresh,clock=s.clock,graph=s.graph))
        assert restored.crew.authenticate('Bearer '+token)['id']=='TEST-CREW-1'
        assert restored.refresh(key)['guidance']['position_source']=='DEVICE_GPS_TEST'
        with pytest.raises(LiveError,match='GPS_OUT_OF_ORDER'):restored.position(key,body,crew_id='TEST-CREW-1',device=True)
        clock[0]+=timedelta(seconds=2)
        restored.position(key,dict(body,sequence=2,timestamp=clock[0].isoformat()),crew_id='TEST-CREW-1',device=True)
        DeviceGPS(restored).consent(key,'TEST-CREW-1',False)
        assert call('gps-position',dict(body,sequence=3,timestamp=clock[0].isoformat()),token)[1]['error']=='ACTIVE_GPS_CONSENT_REQUIRED'
    finally:fresh.close()


def test_delayed_stop_cannot_revoke_a_replacement_device_session(crew_api):
    call,s,m,keys,path,clock=crew_api;token=enroll(call);key=keys[0]
    first=call('gps-start',dict(id=key,confirmed=True),token)[1]
    latest=call('gps-start',dict(id=key,confirmed=True),token)[1]
    before=s.store.get('gps','TEST-CREW-1')
    code,result=call('gps-stop',dict(id=key,session=first['session']),token)
    assert code==200 and result['stopped'] is False
    assert s.store.get('gps','TEST-CREW-1')==before
    body=dict(id=key,session=latest['session'],sequence=1,timestamp=clock[0].isoformat(),accuracy_m=5,
              edge=path[0],coordinates=s.graph.point_at(path[0],.5))
    assert call('gps-position',body,token)[0]==200
    assert call('gps-stop',dict(id=key,session=latest['session']),token)[0]==200
    assert call('gps-position',dict(body,sequence=2),token)[1]['error']=='ACTIVE_GPS_CONSENT_REQUIRED'
    # Compatibility: an explicit scoped stop without a session still stops sharing.
    call('gps-start',dict(id=key,confirmed=True),token)
    assert call('gps-stop',dict(id=key),token)[0]==200
    assert not s.store.get('gps','TEST-CREW-1')['active']
