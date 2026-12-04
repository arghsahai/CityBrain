"""Bounded read-only projection of a declared local simulation recording.

No TraCI/SUMO/controller import or actuation path exists in this module.
"""
import json
import math
import os
import re
import stat

STATES={'NORMAL','PRIORITY_REQUESTED','CLEARANCE','SIMULATED_PRIORITY_ACTIVE','RESTORING','RESTORED','FAILED_SAFE'}
MAX_BYTES=2*1024*1024


def number(value,nullable=False):
    if nullable and value is None:return None
    if type(value) not in (int,float) or not 0<=value<=1e9 or not math.isfinite(value):raise ValueError('Invalid metric')
    return value


def count(value):
    if type(value) is not int or not 0<=value<=100000:raise ValueError('Invalid count')
    return value


def boolean(value):
    if type(value) is not bool:raise ValueError('Invalid flag')
    return value


def readback(value):
    if value is None:return None
    state=value['state'];program=value['program']
    if not isinstance(state,str) or len(state)!=12 or set(state)-set('rGgy') or program not in {'0','online'}:raise ValueError('Invalid readback')
    return dict(state=state,program=program,phase=count(value['phase']),next_switch=number(value['next_switch']))



def coordinate(value):
    if not isinstance(value,list) or len(value)!=2 or any(type(n) not in (int,float) or abs(n)>10000 or not math.isfinite(n) for n in value):raise ValueError('Invalid isolated position')
    return value


def replay_projection(record):
    if 'geometry' not in record:
        if any('frames' in record[name] for name in ('normal','priority')):raise ValueError('Frames require geometry')
        return None
    geometry=record['geometry'];bounds=geometry['bounds']
    if geometry['units']!='SIMULATION_METRES' or not isinstance(bounds,list) or len(bounds)!=4:raise ValueError('Invalid simulation extent')
    coordinate(bounds[:2]);coordinate(bounds[2:])
    if not bounds[0]<bounds[2] or not bounds[1]<bounds[3]:raise ValueError('Invalid simulation extent')
    def point(value):
        value=coordinate(value)
        if not bounds[0]<=value[0]<=bounds[2] or not bounds[1]<=value[1]<=bounds[3]:raise ValueError('Position outside synthetic network')
        return value
    roads=geometry['roads']
    if not isinstance(roads,list) or not 1<=len(roads)<=64:raise ValueError('Invalid road limit')
    roads=[[point(p) for p in road] for road in roads if isinstance(road,list) and 2<=len(road)<=128]
    if len(roads)!=len(geometry['roads']):raise ValueError('Invalid road shape')
    junctions=geometry['junctions']
    if len(junctions)!=3 or {j['id'] for j in junctions}!={'J1','J2','J3'}:raise ValueError('Invalid replay junctions')
    junctions=[dict(id=j['id'],coordinates=point(j['coordinates'])) for j in junctions]
    arms={}
    for name in ('normal','priority'):
        frames=record[name]['frames']
        if not isinstance(frames,list) or not 1<=len(frames)<=400:raise ValueError('Replay frame limit')
        previous=-1;result=[]
        for frame in frames:
            at=number(frame['time'])
            if at<=previous or at>400:raise ValueError('Replay time order')
            previous=at;pose=frame['ambulance']
            if pose is not None:
                speed=number(pose['speed_mps'])
                if speed>100:raise ValueError('Invalid simulation speed')
                pose=dict(coordinates=point(pose['coordinates']),speed_mps=speed)
            states=frame['junctions']
            if len(states)!=3 or {j['junction'] for j in states}!={'J1','J2','J3'}:raise ValueError('Invalid frame junctions')
            projected=[]
            for row in states:
                state=row['state'];observed=readback(row.get('readback'))
                if state not in STATES or name=='normal' and state!='NORMAL':raise ValueError('Unreviewed replay state')
                if state=='SIMULATED_PRIORITY_ACTIVE' and (not observed or observed['program']!='online' or observed['state'].count('G')!=1 or observed['state'].count('r')!=11):raise ValueError('Invalid replay grant')
                if state=='RESTORED' and (not observed or observed['program']!='0'):raise ValueError('Replay restoration lacks readback')
                projected.append(dict(junction=row['junction'],state=state,readback=observed))
            result.append(dict(time=at,ambulance=pose,junctions=projected))
        arms[name]=result
    return dict(geometry=dict(units='SIMULATION_METRES',bounds=bounds,roads=roads,junctions=junctions),arms=arms)


class SignalDemoRecording:
    def __init__(self,path):self.path=path

    def snapshot(self):
        try:
            fd=os.open(self.path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
            with os.fdopen(fd,'rb') as stream:
                if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):raise ValueError('Not a regular recording')
                raw=stream.read(MAX_BYTES+1)
            if len(raw)>MAX_BYTES:raise ValueError('Recording too large')
            def invalid(_):raise ValueError('Invalid JSON number')
            record=json.loads(raw,parse_constant=invalid)
            if type(record['schema']) is not int or record['schema']!=1 or record['scope']!='ISOLATED_SUMO_ONLY' or record['source']!='ACTUAL_ISOLATED_SUMO_TRACI':raise ValueError('Unexpected scope')
            digest=record['network_sha256']
            if not isinstance(digest,str) or not re.fullmatch('[a-f0-9]{64}',digest):raise ValueError('Invalid hash')
            valid=boolean(record['valid_comparison']);arms={}
            for name in ('normal','priority'):
                row=record[name]
                arms[name]={key:number(row[key],nullable=True) for key in ('ambulance_travel_seconds','ambulance_stopped_seconds','background_mean_time_loss_seconds')}
                arms[name].update(intervention_count=count(row['intervention_count']),background_completed=count(row['background_completed']),
                    ambulance_arrived=boolean(row['ambulance_arrived']),restoration_success=boolean(row['restoration_success']))
                if valid and any(arms[name][key] is None for key in ('ambulance_travel_seconds','ambulance_stopped_seconds','background_mean_time_loss_seconds')):raise ValueError('Missing completed metric')
                if valid and (row['terminal']!='COMPLETED' or not row['ambulance_arrived'] or row['teleports'] or row['background_completed']!=row['background_expected']):raise ValueError('Inconsistent completed comparison')
            if arms['normal']['intervention_count']!=0:raise ValueError('Normal arm intervened')
            controllers=[]
            if len(record['priority']['controllers'])!=3:raise ValueError('Unexpected junction count')
            for row in record['priority']['controllers']:
                if row['junction'] not in {'J1','J2','J3'} or row['state'] not in STATES:raise ValueError('Unexpected controller state')
                history=[];previous=-1
                if len(row['events'])>128:raise ValueError('History limit')
                for event in row['events']:
                    at=number(event['time']);state=event['state']
                    if at<previous or state not in STATES:raise ValueError('Invalid event order')
                    previous=at;observed=readback(event.get('readback'))
                    if state=='SIMULATED_PRIORITY_ACTIVE' and (not observed or observed['program']!='online' or observed['state'].count('G')!=1 or observed['state'].count('r')!=11):raise ValueError('Invalid grant readback')
                    history.append(dict(time=at,state=state,readback=observed))
                restored=boolean(row['restoration_verified'])
                if row['state']=='FAILED_SAFE' and restored:raise ValueError('Failed restoration claim')
                final=readback(row.get('readback'))
                if restored and (not final or final['program']!='0'):raise ValueError('Invalid restoration readback')
                controllers.append(dict(junction=row['junction'],state=row['state'],interventions=count(row['interventions']),
                    restoration_verified=restored,readback=final,events=history))
            if {r['junction'] for r in controllers}!={'J1','J2','J3'}:raise ValueError('Repeated junction')
            if sum(r['interventions'] for r in controllers)!=arms['priority']['intervention_count']:raise ValueError('Inconsistent interventions')
            if valid and (not arms['priority']['restoration_success'] or any(r['interventions'] and (r['state']!='RESTORED' or not r['restoration_verified']) for r in controllers)):raise ValueError('Unverified restoration')
            return dict(available=True,source='DECLARED_LOCAL_SIMULATION_REPLAY',scope='ISOLATED_SUMO_ONLY',
                provenance_verified=False,replay=replay_projection(record),valid_comparison=valid,matched_seed=number(record['matched_seed']),network_sha256=digest,metrics=arms,junctions=controllers,
                warning='Saved local isolated-SUMO recording. Not a live controller, Chennai traffic or field validation.')
        except (OSError,ValueError,TypeError,KeyError,UnicodeError,RecursionError,IndexError):
            return dict(available=False,source='DECLARED_LOCAL_SIMULATION_REPLAY',error='SIMULATION_RECORDING_UNAVAILABLE_OR_INVALID')
