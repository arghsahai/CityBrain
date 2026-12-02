import pytest
from citybrain.signal_priority.controller import PriorityController
from citybrain.signal_priority.contract import build,validate


class FakeIO:
    def __init__(self,spec):
        self.spec=spec;self.now=0;self.program='0';self.phase=0;self.state=spec['normal_phases'][0]['state'];self.next_switch=15;self.commands=[];self.bad=False
    def read(self):
        if self.bad:raise ConnectionError('injected read failure')
        return dict(program=self.program,phase=self.phase,state=self.state,next_switch=self.next_switch)
    def write(self,state):
        self.state=state;self.program='online';self.commands.append((self.now,state))
    def restore(self,phase,remaining):
        self.program='0';self.phase=phase;self.state=self.spec['normal_phases'][phase]['state'];self.next_switch=self.now+remaining


@pytest.fixture
def controller(tmp_path):
    spec=validate(build(tmp_path))['junctions'][0];io=FakeIO(spec);c=PriorityController(spec,io)
    movement=next(iter(spec['movements']));lanes=spec['movements'][movement]
    request=dict(vehicle='TEST-AMBULANCE',route=['a','b'],junction=spec['id'],movement=movement,incoming=lanes[0],outgoing=lanes[1],distance=50,stage='APPROACH')
    return c,io,request


def tick(c,io,time,request):io.now=time;return c.tick(time,request)


@pytest.mark.parametrize('ending',['PASSED','CHANGED','MISSING','TIMEOUT'])
def test_clearance_bounded_grant_and_verified_restoration(controller,ending):
    c,io,r=controller
    for t in range(11):tick(c,io,t,r)
    assert c.state=='CLEARANCE' and io.commands==[(10,'yyyrrryyyrrr')]
    for t in range(11,15):tick(c,io,t,r)
    assert c.state=='SIMULATED_PRIORITY_ACTIVE' and c.interventions==1
    final=dict(r,stage='PASSED') if ending=='PASSED' else dict(r,route=['a','other']) if ending=='CHANGED' else None if ending=='MISSING' else r
    for t in range(15,29):tick(c,io,t,final)
    assert c.state=='RESTORED' and c.restore_verified and io.program=='0'
    # Counterfactual phase 3 has only 6 s left at t28. A newly enabled
    # green must receive the reviewed 10 s minimum, not that residual.
    assert io.phase==3 and io.next_switch==38
    assert c.telemetry()['readback']['program']=='0'
    assert any(e['state']=='SIMULATED_PRIORITY_ACTIVE' and e['readback']['state'].count('G')==1 for e in c.events)
    assert [t for t,s in io.commands]==[10,13,14,24,27]
    assert any(e['state']=='RESTORING' for e in c.events)
    assert any(e['reason']=='MAXIMUM_PRIORITY_TIMEOUT' for e in c.events)==(ending=='TIMEOUT')
    tick(c,io,29,r);assert c.state=='RESTORED' # same request cannot reserve repeatedly


def test_route_change_during_clearance_never_grants(controller):
    c,io,r=controller
    for t in range(11):tick(c,io,t,r)
    for t in range(11,15):tick(c,io,t,None)
    assert c.state=='RESTORED' and c.interventions==0 and c.restore_verified


def test_bad_scope_and_readback_fail_closed(controller):
    c,io,r=controller
    tick(c,io,0,dict(r,junction='outside-fixture'));assert c.state=='NORMAL' and not io.commands
    for t in range(1,12):tick(c,io,t,r)
    io.bad=True;tick(c,io,12,r)
    assert c.state=='FAILED_SAFE' and not c.restore_verified
    count=len(io.commands);tick(c,io,13,r);assert len(io.commands)==count


def test_restore_mismatch_does_not_claim_success(controller):
    c,io,r=controller
    original=io.restore
    def broken(phase,remaining):original(phase,remaining);io.state='r'*12
    io.restore=broken
    for t in range(29):tick(c,io,t,r)
    assert c.state=='FAILED_SAFE' and not c.restore_verified


def test_nonmonotonic_or_large_steps_abort(controller):
    c,io,r=controller;tick(c,io,0,r);tick(c,io,2,r)
    assert c.state=='FAILED_SAFE' and not io.commands


def test_normal_phase_boundary_next_switch_equal_to_now_is_valid(controller):
    c,io,_=controller
    for t in range(16):tick(c,io,t,None)
    assert c.state=='NORMAL' and not io.commands
