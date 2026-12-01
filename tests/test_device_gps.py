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
