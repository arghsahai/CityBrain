"""Bounded state machine for the reviewed isolated SUMO fixture only.

I/O is injected; this module opens no connection and cannot address a physical
controller. The actual adapter is owned by the isolated demonstration runner.
"""
import math
from .contract import ContractError,MIN_GREEN,YELLOW,ALL_RED,MAX_PRIORITY


class PriorityController:
    def __init__(self,junction,io):
        self.junction=junction;self.io=io;self.key=junction['id']
        self.state='NORMAL';self.stage=None;self.started=None;self.last_time=None
        self.request=None;self.reason=None;self.events=[];self.used=set()
        self.expected=None;self.snapshot=None;self.normal_signature=None;self.green_since=None
        self.restore_verified=False;self.interventions=0;self.last_readback=None;self.readback_time=None

    def event(self,now,state,reason):
        self.state=state;self.events.append(dict(time=now,state=state,reason=reason,junction=self.key,readback=self.last_readback,readback_time=self.readback_time))
        self.events=self.events[-128:]

    def signature(self,request):
        if not request:return None
        return (request['vehicle'],tuple(request['route']),request['movement'])

    def valid(self,request):
        if not request or request.get('stage')!='APPROACH':return False
        index=request.get('movement');movement=self.junction['movements'].get(index)
        return bool(movement and request.get('incoming')==movement[0] and request.get('outgoing')==movement[1]
                    and request.get('junction')==self.key and 0<=request.get('distance',-1)<=80)

    def color(self,now,state,stage):
        self.io.write(state)
        actual=self.io.read()
        if actual['state']!=state or actual['program']!='online':raise ContractError('Intervention read-back mismatch')
        self.last_readback=dict(actual);self.readback_time=now
        self.expected=state;self.stage=stage;self.started=now

    def normal(self,now,actual):
        if not math.isfinite(actual['next_switch']) or actual['next_switch']<now-1e-6:raise ContractError('Invalid next-switch time')
        phase=actual['phase'];phases=self.junction['normal_phases']
        if actual['program']!='0' or not 0<=phase<len(phases) or actual['state']!=phases[phase]['state']:
            raise ContractError('Normal program changed outside controller')
        signature=(phase,actual['state'])
        if signature!=self.normal_signature:
            initial=self.normal_signature is None
            elapsed=max(0,phases[phase]['duration']-(actual['next_switch']-now)) if initial else 0
            self.green_since=now-elapsed;self.normal_signature=signature

    def finish(self,now):
        phases=self.junction['normal_phases'];phase=self.snapshot['phase']
        remaining=self.snapshot['next_switch']-self.snapshot['at'];elapsed=now-self.snapshot['at']
        while elapsed>=remaining-1e-8:
            elapsed-=remaining;phase=(phase+1)%len(phases);remaining=phases[phase]['duration']
        remaining-=elapsed
        # Restoration re-enables this phase now; its earlier counterfactual
        # elapsed time cannot count as green/clearance actually served.
        colors=phases[phase]['state']
        minimum=MIN_GREEN if any(c in 'Gg' for c in colors) else YELLOW if 'y' in colors else ALL_RED
        remaining=max(remaining,minimum)
        self.io.restore(phase,remaining)
        actual=self.io.read()
        if actual['program']!='0' or actual['phase']!=phase or actual['state']!=phases[phase]['state'] or abs(actual['next_switch']-(now+remaining))>1e-6:
            raise ContractError('Restoration program/phase/state/duration read-back mismatch')
        self.last_readback=dict(actual);self.readback_time=now
        self.restore_verified=True;self.used.add(self.signature(self.request))
        self.normal_signature=(phase,actual['state']);self.green_since=now
        self.expected=None;self.event(now,'RESTORED',self.reason or 'BOUNDED_PRIORITY_FINISHED')

    def tick(self,now,request=None):
        if self.state=='FAILED_SAFE':return self.state
        try:
            if not isinstance(now,(int,float)) or not math.isfinite(now):raise ContractError('Invalid simulation clock')
            if self.last_time is not None and not 0<now-self.last_time<=1.000001:
                raise ContractError('Controller requires monotonic steps of at most one simulation second')
            self.last_time=now;actual=self.io.read();self.last_readback=dict(actual);self.readback_time=now
            if self.expected is not None and (actual['state']!=self.expected or actual['program']!='online'):
                raise ContractError('Controlled state changed outside controller')
            if self.state in {'NORMAL','RESTORED','PRIORITY_REQUESTED'}:
                self.normal(now,actual)
                if self.state!='PRIORITY_REQUESTED':
                    if not self.valid(request) or self.signature(request) in self.used:return self.state
                    self.request=request.copy();self.reason=None;self.restore_verified=False
                    self.event(now,'PRIORITY_REQUESTED','MAPPED_TEST_AMBULANCE_APPROACH')
                if not self.valid(request) or self.signature(request)!=self.signature(self.request):
                    self.last_readback=dict(actual);self.readback_time=now
                    self.restore_verified=True;self.used.add(self.signature(self.request));self.event(now,'RESTORED','REQUEST_CANCELLED_BEFORE_INTERVENTION');return self.state
                state=actual['state']
                if any(c in 'Gg' for c in state) and now-self.green_since<MIN_GREEN:return self.state
                self.snapshot=dict(actual,at=now)
                if any(c in 'Ggy' for c in state):
                    yellow=''.join('y' if c in 'Ggy' else 'r' for c in state)
                    self.color(now,yellow,'YELLOW_TO_PRIORITY')
                else:self.color(now,'r'*len(state),'RED_TO_PRIORITY')
                self.event(now,'CLEARANCE','MINIMUM_GREEN_AND_CLEARANCE_REQUIRED')
            elif self.state=='CLEARANCE':
                if self.signature(request)!=self.signature(self.request) or request.get('stage') not in {'APPROACH','INTERNAL'}:
                    self.reason='ROUTE_CHANGED_OR_VEHICLE_UNOBSERVED'
                if self.stage=='YELLOW_TO_PRIORITY' and now-self.started>=YELLOW:
                    self.color(now,'r'*len(self.expected),'RED_TO_PRIORITY')
                elif self.stage=='RED_TO_PRIORITY' and now-self.started>=ALL_RED:
                    if self.reason:self.finish(now)
                    else:
                        state=self.junction['proposed_single_movement_priority'][str(self.request['movement'])]
                        self.color(now,state,'GRANT');self.interventions+=1
                        self.event(now,'SIMULATED_PRIORITY_ACTIVE','SINGLE_MOVEMENT_BOUNDED_SIMULATION_GRANT')
            elif self.state=='SIMULATED_PRIORITY_ACTIVE':
                if self.signature(request)!=self.signature(self.request):self.reason=self.reason or 'ROUTE_CHANGED_OR_VEHICLE_UNOBSERVED'
                elif request.get('stage')=='PASSED':self.reason=self.reason or 'PASSAGE_OBSERVED_ON_EXPECTED_OUTGOING_LANE'
                elif request.get('stage') not in {'APPROACH','INTERNAL'}:self.reason=self.reason or 'VEHICLE_UNOBSERVED'
                # The reviewed grant is both minimum-green and maximum-hold 10 s.
                # Cancellation/passage latches immediately; clearance starts at the bound.
                if now-self.started>=MAX_PRIORITY:
                    self.reason=self.reason or 'MAXIMUM_PRIORITY_TIMEOUT'
                    self.color(now,''.join('y' if c=='G' else 'r' for c in self.expected),'YELLOW_RESTORE')
                    self.event(now,'RESTORING',self.reason)
            elif self.state=='RESTORING':
                if self.stage=='YELLOW_RESTORE' and now-self.started>=YELLOW:self.color(now,'r'*len(self.expected),'RED_RESTORE')
                elif self.stage=='RED_RESTORE' and now-self.started>=ALL_RED:self.finish(now)
        except Exception as error:
            # Do not issue an unverified abrupt green->red or falsely claim restoration.
            # The owning runner must stop its isolated SUMO process on this state.
            self.restore_verified=False;self.event(now,'FAILED_SAFE',type(error).__name__+':'+str(error))
        return self.state

    def telemetry(self):
        return dict(junction=self.key,state=self.state,stage=self.stage,reason=self.reason,
            source='ISOLATED_SUMO_CONTROLLER',readback=self.last_readback,readback_time=self.readback_time,restoration_verified=self.restore_verified,
            interventions=self.interventions,events=list(self.events))
