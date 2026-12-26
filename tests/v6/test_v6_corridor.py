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


def test_offer_loses_route_before_accept_and_recovers(tmp_path):
    with owned(tmp_path,None,False) as (c,sim):
        m=c.report(dict(command='late_closure',confirmed=True,coordinates=c.example))
        offer=m['offer']
        c.costs=lambda:{e:dict(blocked=True) for e in c.graph.edges}
        result=c.action(m['id'],dict(action='ACCEPT',offer=offer['id'],ambulance=offer['ambulance']))
        assert result['state']=='UNAVAILABLE' and not result['ambulance']
        assert all(a['available'] and not a['offer'] for a in c.state['fleet'].values())
        sim.tick()
        assert not sim.terminal and not sim.active
        c.costs=lambda:{}
        again=c.action(m['id'],dict(action='RECHECK',revision=result['retry_revision']))
        assert again['state']=='OFFERED' and again['offer']['id']!=offer['id']


def test_closure_after_first_pose_beats_cooldown(tmp_path):
    with owned(tmp_path,None,False) as (c,sim):
        key=dispatch(c,c.example)
        sim.tick()
        m=c.state['missions'][key]
        path=m['route']['route']
        assert m['state']=='EN_ROUTE' and m['checked_at']==.5
        c.costs=lambda:{path[2]:dict(blocked=True)}
        sim.tick()
        assert not sim.terminal
        assert path[2] not in sim.connection.vehicle.getRoute(key)
        assert list(sim.connection.vehicle.getRoute(key))==m['route']['route']
        advance(sim,lambda:m['state']=='ARRIVAL_DETECTED')
        assert m['arrival']['route_verified']


def test_closed_destination_freezes_before_next_step(tmp_path):
    with owned(tmp_path,None,False) as (c,sim):
        key=dispatch(c,c.example)
        sim.tick()
        v=sim.connection.vehicle
        clock=sim.connection.simulation.getTime()
        destination=v.getRoute(key)[-1]
        c.costs=lambda:{destination:dict(blocked=True)}
        sim.tick()
        assert sim.terminal and c.state['simulation']=='FAILED_SAFE'
        sim.tick()
        assert sim.connection.simulation.getTime()==clock
        assert not c.state['missions'][key]['arrival']


def test_second_closure_overrides_switch_hold_but_soft_cost_does_not(tmp_path):
    with owned(tmp_path,None,False) as (c,sim):
        key=dispatch(c,c.example)
        sim.tick()
        v=sim.connection.vehicle
        first=v.getRoute(key)[2]
        costs={first:dict(blocked=True)}
        c.costs=lambda:costs
        sim.tick()
        diverted=v.getRoute(key)
        assert first not in diverted
        second=diverted[1]
        costs[second]=dict(seconds=10000)
        sim.tick()
        assert v.getRoute(key)==diverted and not sim.terminal
        costs[second]=dict(blocked=True)
        sim.tick()
        assert not sim.terminal and not {first,second}.intersection(v.getRoute(key))
        assert c.db.execute("SELECT COUNT(*) FROM events WHERE type='ROUTE_CHANGED'").fetchone()[0]==2
        advance(sim,lambda:c.state['missions'][key]['state']=='ARRIVAL_DETECTED')


def test_closure_with_active_intervention_never_claims_restoration(tmp_path):
    with owned(tmp_path) as (c,sim):
        key=hospital_leg(c,sim)
        advance(sim,lambda:sim.corridor.mode=='CLEARING')
        clock=sim.connection.simulation.getTime()
        destination=sim.connection.vehicle.getRoute(key)[-1]
        c.costs=lambda:{destination:dict(blocked=True)}
        sim.tick()
        assert sim.terminal and c.state['corridor']['mode']=='FAILED_SAFE'
        assert sim.corridor.grants==sim.corridor.restorations==0
        assert sim.connection.simulation.getTime()==clock


def test_sparse_junction_keeps_ordinary_cycle_during_downstream_priority(tmp_path):
    """Read both signals through one hospital trip. Never write the sparse one."""
    sparse = '7732945699'
    with owned(tmp_path) as (c, sim):
        lights = sim.connection.trafficlight
        assert set(lights.getIDList()) == {sparse, TLS}
        groups = lights.getControlledLinks(sparse)
        assert [len(group) for group in groups] == [1, 1, 0, 0, 1, 1]
        assert tuple(groups[0][0]) == ('30424374#15_0', '30424374#16_0', ':7732945699_0_0')
        # The left turn has a second internal segment. Do not use a signal
        # slot number as the index into the four-row junction foes matrix.
        assert groups[1][0][2] == ':7732945699_1_0'
        assert [groups[i][0][2] for i in (4, 5)] == [':7732945699_2_0', ':7732945699_3_0']
        programs = lights.getAllProgramLogics(sparse)
        assert len(programs) == 1 and programs[0].programID == '0'
        phases = [(40, 'GgrrGG'), (5, 'yyrrGy'), (40, 'rrGGGr'), (5, 'rryyGr')]
        assert [(p.duration, p.state) for p in programs[0].phases] == phases

        key = hospital_leg(c, sim)
        start = c.state['time']
        visited = []
        modes = set()
        for _ in range(400):
            sim.tick()
            assert not sim.terminal
            now = c.state['time']
            # SUMO reports the state for the interval just completed.
            cycle, elapsed = divmod(now - .5, 90)
            boundary = 0
            for index, (duration, state) in enumerate(phases):
                boundary += duration
                if elapsed < boundary:
                    break
            assert lights.getProgram(sparse) == '0'
            assert lights.getPhase(sparse) == index
            assert lights.getRedYellowGreenState(sparse) == state
            assert lights.getNextSwitch(sparse) == cycle * 90 + boundary
            modes.add(sim.corridor.mode)
            if c.state['missions'][key]['state'] == 'ARRIVAL_DETECTED':
                break
            lane = sim.connection.vehicle.getLaneID(key)
            if lane in groups[0][0] and (not visited or visited[-1] != lane):
                visited.append(lane)
        else:
            pytest.fail('Missing actual hospital arrival')
        incoming, outgoing, via = groups[0][0]
        assert visited == [incoming, via, outgoing]
        assert now - start >= 90
        assert {'CLEARING', 'ALL_RED', 'PRIORITY', 'RETURN_YELLOW', 'RETURN_RED'} <= modes
        assert sim.corridor.grants == sim.corridor.passages == sim.corridor.restorations == 1
        assert lights.getProgram(TLS) == '0'


def test_priority_readback_loss_withdraws_live_guidance(tmp_path):
    with owned(tmp_path) as (c, sim):
        key = hospital_leg(c, sim)
        advance(sim, lambda: sim.corridor.mode == 'PRIORITY')
        before = c.snapshot()
        assert before['missions'][key]['junction']['phase'] == 'PRIORITY'
        assert before['corridor']['pending'] == 1
        sim.corridor.io.inject_failure = True
        sim.tick()
        assert sim.terminal
        failed = c.snapshot()
        m = failed['missions'][key]
        assert m['state'] == 'FAILED' and m['arrival'] is None
        assert 'junction' not in m and not m.get('instruction')
        corridor = failed['corridor']
        assert corridor['mode'] == 'FAILED_SAFE' and corridor['signals'] is None
        assert corridor['pending'] == 0 and corridor['history'] == before['corridor']['history']
        assert corridor['passages'] == corridor['restorations'] == 0
        assert failed['facilities'] == before['facilities']
        frozen = sim.connection.simulation.getTime()
        sim.tick()
        assert sim.connection.simulation.getTime() == frozen and c.snapshot() == failed


@pytest.mark.parametrize('cancel', [False, True], ids=['after-passage', 'after-cancellation'])
def test_unconfirmed_restore_never_publishes_success(tmp_path, monkeypatch, cancel):
    """Lose read-back after the real TraCI restore, before the worker can verify it."""
    with owned(tmp_path) as (c, sim):
        key = hospital_leg(c, sim)
        controller = sim.corridor
        advance(sim, lambda: controller.mode == 'CLEARING')
        if cancel:
            monkeypatch.setattr(controller, 'blocked', lambda lane: True)
        mode = 'ALL_RED' if cancel else 'RETURN_RED'
        advance(sim, lambda: controller.mode == mode)
        io = controller.io
        restore = io.restore
        attempts = []

        def lose_reply(phase, remaining):
            restore(phase, remaining)
            attempts.append(sim.connection.simulation.getTime())
            io.inject_failure = True

        monkeypatch.setattr(io, 'restore', lose_reply)
        for _ in range(24):
            before = c.snapshot()
            sim.tick()
            if sim.terminal:
                break
        assert sim.terminal and len(attempts) == 1
        assert attempts[0] == before['time'] + .5 >= controller.since + 2
        failed = c.snapshot()
        assert failed['simulation'] == 'FAILED_SAFE' and failed['time'] == before['time']
        assert failed['missions'][key]['state'] == 'FAILED'
        assert failed['facilities'] == before['facilities']
        corridor = failed['corridor']
        assert corridor['mode'] == 'FAILED_SAFE' and corridor['signals'] is None
        assert corridor['restorations'] == controller.restorations == 0
        assert corridor['passages'] == corridor['grants'] == (0 if cancel else 1)
        assert corridor['history'] == before['corridor']['history']
        events = [row['event'] for row in corridor['history']]
        assert ('CANCELLED' if cancel else 'PASSED') in events
        assert 'RESTORED' not in events
        sim.tick()
        assert len(attempts) == 1 and sim.connection.simulation.getTime() == attempts[0]
        assert c.snapshot() == failed


@pytest.mark.parametrize('mode', ['ALL_RED', 'RETURN_RED'])
def test_person_on_ordinary_approach_stops_controlled_junction(tmp_path, mode):
    """A pedestrian outside the reviewed TLS must still invalidate its vehicle-only contract."""
    with owned(tmp_path) as (c, sim):
        hospital_leg(c, sim)
        co = sim.corridor
        advance(sim, lambda: co.mode == mode and c.state['time'] >= co.since + 1.5)
        conn = sim.connection
        assert not conn.person.getIDList()
        before = c.snapshot()
        assert before['corridor']['signals'] == RED
        conn.person.add('test-walker', '30424374#15', 5)
        conn.person.appendWaitingStage('test-walker', 30)
        sim.tick()
        assert conn.person.getIDList() == ('test-walker',)
        assert conn.person.getRoadID('test-walker') == '30424374#15'
        stopped = c.snapshot()
        assert sim.terminal and stopped['simulation'] == 'FAILED_SAFE'
        assert stopped['corridor']['mode'] == 'FAILED_SAFE'
        assert stopped['corridor']['signals'] is None
        assert stopped['corridor']['history'] == before['corridor']['history']
        assert co.io.read()['state'] == RED and co.restorations == 0
        assert co.grants == (1 if mode == 'RETURN_RED' else 0)
        frozen = conn.simulation.getTime()
        sim.tick()
        assert conn.simulation.getTime() == frozen and c.snapshot() == stopped


def test_partial_exit_blockage_exhausts_clearance_without_grant(tmp_path):
    """A crossing vehicle stops with three metres still inside the junction."""
    with owned(tmp_path) as (c, sim):
        mission = hospital_leg(c, sim)
        advance(sim, lambda: c.state['time'] == 94)
        conn = sim.connection
        co = sim.corridor
        vehicle = conn.vehicle
        incoming, outgoing, via = co.links[11]
        path = [lane.rsplit('_', 1)[0] for lane in (incoming, outgoing)]
        key = 'crossing-probe'
        conn.route.add(key, path)
        vehicle.add(key, key, typeID='v6-ambulance', departLane='0',
                    departPos=str(conn.lane.getLength(incoming) - 12))
        vehicle.setStop(key, path[1], pos=2, duration=30)
        sim.tick()
        vehicle.setMaxSpeed(key, 3)
        advance(sim, lambda: co.mode == 'ALL_RED')
        assert co.owner['key'] == mission and co.owner['index'] == 0
        assert vehicle.getLaneID(key) == via
        advance(sim, lambda: vehicle.isStopped(key))
        assert vehicle.getLaneID(key) == outgoing
        assert vehicle.getLength(key) - vehicle.getLanePosition(key) == pytest.approx(3, abs=.01)
        assert all(conn.lane.getLastStepVehicleNumber(lane) == 0 for lane in co.internal)
        assert conn.lane.getLastStepOccupancy(via) > 0
        assert not co.clear()
        before = c.snapshot()
        for _ in range(24):
            sim.tick()
            if sim.terminal:
                break
            assert co.mode == 'ALL_RED' and co.io.read()['state'] == RED
        stopped = c.snapshot()
        assert sim.terminal and stopped['simulation'] == 'FAILED_SAFE'
        assert stopped['corridor']['signals'] is None
        assert stopped['facilities'] == before['facilities']
        assert co.grants == co.passages == co.restorations == 0
        frozen = conn.simulation.getTime()
        assert frozen == co.since + 12 and stopped['time'] == frozen - .5
        assert co.io.read()['state'] == RED and conn.lane.getLastStepOccupancy(via) > 0
        sim.tick()
        assert conn.simulation.getTime() == frozen and c.snapshot() == stopped


# Priority injection and restoration both involve non-transactional TraCI writes.
# Simulate a lost reply *after* the sole reviewed junction accepted each command.
WRITE_SEQUENCE = ['setRedYellowGreenState'] * 5 + ['setProgram', 'setPhase', 'setPhaseDuration']


@pytest.mark.parametrize('cut', range(1, 9), ids=[
    'clearing', 'all-red', 'grant', 'return-yellow', 'return-red',
    'restore-program', 'restore-phase', 'restore-duration',
])
def test_lost_write_reply_stops_both_signal_clocks(tmp_path, monkeypatch, cut):
    with owned(tmp_path) as (c, sim):
        key = hospital_leg(c, sim)
        conn = sim.connection
        lights = conn.trafficlight
        ordinary = '7732945699'
        calls = []

        def interrupt(method):
            original = getattr(lights, method)

            def write(junction, value):
                result = original(junction, value)
                calls.append((junction, method))
                if len(calls) == cut:
                    raise ConnectionError('Injected loss after successful signal write')
                return result
            return write

        for name in set(WRITE_SEQUENCE):
            monkeypatch.setattr(lights, name, interrupt(name))

        for _ in range(400):
            before = c.snapshot()
            sim.tick()
            if sim.terminal:
                break
        assert sim.terminal
        expected = [(TLS, method) for method in WRITE_SEQUENCE[:cut]]
        assert calls == expected
        failed = c.snapshot()
        assert failed['simulation'] == 'FAILED_SAFE' and failed['time'] == before['time']
        assert failed['missions'][key]['state'] == 'FAILED'
        assert failed['facilities'] == before['facilities']
        history = failed['corridor']
        assert history['mode'] == 'FAILED_SAFE' and history['signals'] is None
        assert history['history'] == before['corridor']['history']
        assert history['grants'] == int(cut > 3)
        assert history['passages'] == int(cut > 3)
        assert history['restorations'] == sim.corridor.restorations == 0

        # Only the test observer can inspect the interrupted simulator. A program
        # ID of 0 alone cannot establish verified restoration of the full cycle.
        def observe(junction):
            return (lights.getProgram(junction), lights.getPhase(junction),
                    lights.getRedYellowGreenState(junction), lights.getNextSwitch(junction))

        stopped = conn.simulation.getTime()
        observed = observe(TLS), observe(ordinary)
        assert stopped == before['time'] + .5
        assert observed[0][0] == ('online' if cut <= 5 else '0')
        if cut >= 6:
            # Same visible program, phase and colors, three different clocks
            # in the pinned normal-demand hospital fixture.
            assert stopped == 124
            assert observed[0] == ('0', 0, 'rrrgGGgrrrgGGg', {6: 125, 7: 159, 8: 134}[cut])
        assert observed[1] == ('0', 0, 'GgrrGG', 130)
        for _ in range(3):
            sim.tick()
        assert calls == expected and conn.simulation.getTime() == stopped
        assert (observe(TLS), observe(ordinary)) == observed
        assert c.snapshot() == failed
        print('INTERRUPTED', cut, calls[-1][1], stopped, observed)
