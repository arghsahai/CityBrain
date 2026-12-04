"""Revocable, ambulance-scoped TEST crew credentials; raw tokens are never stored."""
import hashlib
import re
import secrets

from .graph import LiveError


class CrewAccess:
    def __init__(self, missions):
        self.missions = missions
        self.store = missions.store
        self.service = missions.service

    @staticmethod
    def public(row):
        return {k: v for k, v in row.items() if k != 'token_hash'}

    def active(self, key):
        row = self.store.get('crew', key)
        if not row or row['revoked'] or row['expires_at'] <= self.service.now():
            raise LiveError('CREW_AUTHORIZATION_REQUIRED')
        return row

    def authenticate(self, header):
        if not header or not header.startswith('Bearer '):
            return None
        token = header[7:]
        if not token.isascii() or not 32 <= len(token) <= 256:
            return None
        digest = hashlib.sha256(token.encode()).hexdigest()
        for row in self.store.rows('crew'):
            if secrets.compare_digest(digest, row['token_hash']):
                try:
                    return self.public(self.active(row['id']))
                except LiveError:
                    return None
        return None

    def enroll(self, body):
        key, ambulance = body.get('crew_id'), body.get('ambulance_id')
        if not isinstance(key, str) or not re.fullmatch(r'TEST-CREW-[A-Za-z0-9_-]{1,40}', key):
            raise LiveError('TEST_CREW_ID_REQUIRED')
        if not isinstance(ambulance, str):
            raise LiveError('TEST_AMBULANCE_ID_REQUIRED')
        with self.missions.transaction():
            if not self.store.get('fleet', ambulance):
                raise LiveError('AMBULANCE_NOT_FOUND')
            if self.store.get('crew', key):
                raise LiveError('CREW_ID_ALREADY_ENROLLED')
            if len(self.store.rows('crew')) >= 100:
                raise LiveError('CREW_LIMIT')
            token = secrets.token_urlsafe(32)
            row = dict(id=key, ambulance_id=ambulance, test=True, revoked=False,
                       created_at=self.service.iso(), expires_at=self.service.now()+43200,
                       token_hash=hashlib.sha256(token.encode()).hexdigest())
            self.missions.save('crew', row)
            return dict(self.public(row), token=token)

    def revoke(self, key):
        if not isinstance(key, str):
            raise LiveError('TEST_CREW_ID_REQUIRED')
        with self.missions.transaction():
            row = self.store.get('crew', key)
            if not row:
                raise LiveError('CREW_NOT_FOUND')
            row['revoked'] = True
            self.missions.save('crew', row)
            return self.public(row)

    def authorize(self, key, mission):
        # Called inside the same SQLite write transaction as the mission operation.
        row = self.active(key)
        ambulance = self.store.get('fleet', row['ambulance_id'])
        if (not ambulance or ambulance.get('mission_id') != mission['id']
                or mission['ambulance_id'] != row['ambulance_id']):
            raise LiveError('CREW_ASSIGNMENT_REQUIRED')
        return row

    def view(self, key):
        with self.missions.transaction():
            row = self.active(key)
            self.missions.repair_orphan_assignments(row['ambulance_id'])
            ambulance = self.store.get('fleet', row['ambulance_id'])
            if not ambulance:
                consent=self.store.get('gps',key)
                if consent and consent.get('active'):
                    consent['active']=False;self.missions.save('gps',consent)
            missions = []
            if ambulance and ambulance.get('mission_id'):
                mission = self.missions.get(ambulance['mission_id'])
                self.authorize(key, mission)
                self.missions.reassess(mission)
                missions.append(self.mission_view(self.missions.describe(mission)))
            return dict(missions=missions, fleet=[ambulance] if ambulance else [], crew=self.public(row),
                        recovery=ambulance.get('recovery') if ambulance else dict(reason='AMBULANCE_RETAINED_DATA_UNAVAILABLE'))

    @staticmethod
    def mission_view(mission):
        # Fleet ranking includes other resources and is reserved for the operator.
        return {k: v for k, v in mission.items() if k != 'assignment_explanation'}
