"""Actual TraCI checks for the retained pilot only, separate from legacy fixtures."""
from contextlib import contextmanager

import pytest
from citybrain.live.graph import PilotGraph
from citybrain.v6.coordinator import Coordinator
from citybrain.v6.simulation import Simulation
from citybrain.v6.corridor import TLS, RED


@contextmanager
def owned(tmp_path,traffic='normal',priority=True):
    c=Coordinator(PilotGraph(),tmp_path/'corridor.db')
    sim=Simulation(c,tmp_path,traffic=traffic,priority=priority)
    try:
        sim.start(False)
        yield c,sim
    finally:
        sim.close()
        c.db.close()


def dispatch(c,point):
    m=c.report(dict(command='dispatch_'+str(len(c.state['missions'])),confirmed=True,coordinates=point))
    o=m['offer']
    c.action(m['id'],dict(action='ACCEPT',offer=o['id'],ambulance=o['ambulance']))
    return m['id']


def advance(sim,condition):
    for _ in range(650):
        sim.tick()
        assert not sim.terminal
        if condition():
            return
    pytest.fail('Simulator condition not reached')


def hospital_leg(c,sim):
    advance(sim,lambda:c.state['time']==20)
    key=dispatch(c,c.example)
    advance(sim,lambda:c.state['missions'][key]['state']=='ARRIVAL_DETECTED')
    m=c.action(key,dict(action='CONFIRM_ARRIVAL'))
    amb=m['ambulance']
    c.assess(key,dict(action='PROPOSE',ambulance=amb,revision=0,patients=[dict(text='bleeding')]))
    m=c.assess(key,dict(action='CONFIRM',ambulance=amb,revision=1,reviewed=True,
                        requirements=[['bed','trauma']],transport=True))
    t=m['transport']
    c.hospital(dict(action='ACCEPT',mission=key,facility=t['facility'],ticket=t['ticket'],revision=1))
    return key


def test_measured_passage_clearance_and_restoration(tmp_path):
    with owned(tmp_path) as (c,sim):
        key=hospital_leg(c,sim)
        advance(sim,lambda:c.state['missions'][key]['state']=='ARRIVAL_DETECTED')
        history=sim.corridor.history
        events={r['event']:r for r in history}
        assert list(events)==['REQUESTED','CLEARING','ALL_RED','PRIORITY','PASSED','RETURN_YELLOW','RETURN_RED','RESTORED']
        assert events['PRIORITY']['state']=='G'+'r'*13
        for name in ('ALL_RED','RETURN_RED'):
            assert events[name]['state']==RED
        for start,end,seconds in [('CLEARING','ALL_RED',5),('ALL_RED','PRIORITY',2),
                                  ('PRIORITY','RETURN_YELLOW',10),('RETURN_YELLOW','RETURN_RED',5),
                                  ('RETURN_RED','RESTORED',2)]:
            assert events[end]['time']-events[start]['time']>=seconds
        assert sim.connection.trafficlight.getProgram(TLS)=='0'
        assert c.state['traffic']['background']>0
        assert sim.corridor.restorations==sim.corridor.passages==1


def test_readback_failure_freezes_without_restore(tmp_path,monkeypatch):
    with owned(tmp_path) as (c,sim):
        hospital_leg(c,sim)
        sim.corridor.io.inject_failure=True
        for _ in range(400):
            sim.tick()
            if sim.terminal:
                break
        assert sim.corridor.io.written and sim.terminal and sim.corridor.restorations==0
        assert c.state['corridor']['mode']=='FAILED_SAFE' and c.state['corridor']['signals'] is None
        now=sim.connection.simulation.getTime()
        sim.tick()
        assert sim.connection.simulation.getTime()==now


def test_spillback_during_clearance_cancels_before_grant(tmp_path,monkeypatch):
    with owned(tmp_path) as (c,sim):
        hospital_leg(c,sim)
        advance(sim,lambda:sim.corridor.mode=='CLEARING')
        monkeypatch.setattr(sim.corridor,'blocked',lambda lane:True)
        advance(sim,lambda:sim.corridor.mode=='NORMAL')
        assert any(r['event']=='CANCELLED' for r in sim.corridor.history)
        assert sim.corridor.grants==0 and sim.corridor.restorations==1


@pytest.mark.parametrize('scenario',['normal','moderate','heavy','queue'])
def test_actual_demand_and_no_writes_in_normal_program(tmp_path,scenario):
    with owned(tmp_path,scenario,False) as (c,sim):
        advance(sim,lambda:c.state['time']>=50)
        assert c.state['traffic']['background']>0 and c.state['traffic']['peak_occupancy']>0
        assert not sim.corridor.io.written
        if scenario=='queue':
            assert c.state['traffic']['queue']>0


def test_two_ambulances_one_grant(tmp_path):
    with owned(tmp_path) as (c,sim):
        advance(sim,lambda:c.state['time']>=20)
        dest=c.state['facilities']['F-2']['position']['coordinates']
        keys=[dispatch(c,dest),dispatch(c,[dest[0]+.000025,dest[1]])]
        advance(sim,lambda:all(c.state['missions'][k]['state']=='ARRIVAL_DETECTED' for k in keys))
        assert sim.corridor.grants==1 and sim.corridor.restorations==1
        assert all(r['state'].count('G')==1 for r in sim.corridor.history if r['event']=='PRIORITY')


def test_actual_legal_reroute_and_readback(tmp_path):
    with owned(tmp_path,None,False) as (c,sim):
        key=dispatch(c,c.example)
        old=c.state['missions'][key]['route']['route']
        blocked=old[2]
        c.costs=lambda:{blocked:dict(blocked=True)}
        sim.tick()
        m=c.state['missions'][key]
        assert not sim.terminal and m.get('changed_at')
        assert blocked not in m['route']['route']
        assert list(sim.connection.vehicle.getRoute(key))==m['route']['route']
        advance(sim,lambda:c.state['missions'][key]['state']=='ARRIVAL_DETECTED')
        assert c.db.execute("SELECT COUNT(*) FROM events WHERE type='ROUTE_CHANGED'").fetchone()[0]==1


def test_disappearance_during_clearance_halts_all_steps(tmp_path):
    with owned(tmp_path) as (c,sim):
        key=hospital_leg(c,sim)
        advance(sim,lambda:sim.corridor.mode=='CLEARING')
        sim.connection.vehicle.remove(key)
        sim.tick()
        assert sim.terminal and sim.corridor.grants==sim.corridor.restorations==0
        assert c.state['simulation']=='FAILED_SAFE'
        clock=sim.connection.simulation.getTime()
        sim.tick()
        assert sim.connection.simulation.getTime()==clock
