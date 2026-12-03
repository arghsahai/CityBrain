"""Consented browser TEST measurements. Not an institutional fleet feed."""
from datetime import datetime
import math
import secrets
from .graph import LiveError


class DeviceGPS:
    def __init__(self,missions):
        self.m=missions

    def consent(self,key,crew_id,enabled,confirmed=False,session=None):
        with self.m.transaction():
            mission=self.m.get(key);self.m.crew.authorize(crew_id,mission)
            current=self.m.store.get('gps',crew_id)
            if not enabled and session is not None and (not current or current['session']!=session):
                return dict(active=False,session=None,stopped=False)
            if enabled and confirmed is not True:raise LiveError('GPS_CONSENT_REQUIRED')
            row=dict(id=crew_id,mission_id=key,active=enabled,session=secrets.token_hex(16),
                     expires_at=self.m.service.now()+3600,last=None)
            self.m.save('gps',row)
            self.m.record(mission,'TEST_DEVICE_SHARING_STARTED' if enabled else 'TEST_DEVICE_SHARING_STOPPED')
            mission['history'][-1]['actor']=crew_id;self.m.save('missions',mission)
            return dict(active=enabled,session=row['session'] if enabled else None,expires_at=row['expires_at'])

    def validate(self,key,crew_id,body):
        row=self.m.store.get('gps',crew_id)
        if not row or not row['active'] or row['mission_id']!=key or row['session']!=body.get('session') or row['expires_at']<=self.m.service.now():
            raise LiveError('ACTIVE_GPS_CONSENT_REQUIRED')
        accuracy=body.get('accuracy_m');sequence=body.get('sequence')
        if type(accuracy) not in (int,float) or not math.isfinite(accuracy) or not 0<accuracy<=50:raise LiveError('GPS_ACCURACY_REQUIRED')
        if type(sequence) is not int or sequence<1:raise LiveError('GPS_SEQUENCE_REQUIRED')
        try:
            stamp=datetime.fromisoformat(body['timestamp'])
            if stamp.tzinfo is None:raise ValueError()
            epoch=stamp.timestamp()
        except (KeyError,ValueError,TypeError,OverflowError):raise LiveError('GPS_TIMESTAMP_REQUIRED')
        if not -5<=self.m.service.now()-epoch<=30:raise LiveError('GPS_STALE_OR_FUTURE')
        last=row['last'];point=body['coordinates']
        if last:
            elapsed=epoch-last['epoch']
            if sequence<=last['sequence'] or elapsed<=0:raise LiveError('GPS_OUT_OF_ORDER')
            distance=math.hypot((point[0]-last['coordinates'][0])*108500,(point[1]-last['coordinates'][1])*111320)
            if distance/elapsed>60:raise LiveError('GPS_IMPLAUSIBLE_SPEED')
        row['last']=dict(sequence=sequence,epoch=epoch,coordinates=point)
        self.m.save('gps',row)
        return dict(accuracy_m=accuracy,measured_at=stamp.isoformat(),measured_epoch=epoch)
