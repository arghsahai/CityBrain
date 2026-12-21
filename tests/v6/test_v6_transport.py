"""M3 actual owned simulator journeys and transactional TEST ledger."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy

import pytest
from citybrain.live.graph import LiveError, PilotGraph
from citybrain.v6.coordinator import Coordinator
from citybrain.v6.simulation import Simulation


@pytest.fixture
def journey(tmp_path):
    c = Coordinator(PilotGraph(), tmp_path/'m3.sqlite')
    sim = Simulation(c, tmp_path)
    sim.start(background=False)
    try:
        yield c, sim
    finally:
        sim.close()
        c.db.close()


def report(c, point):
    m = c.report(dict(command='request_'+str(len(c.state['missions'])), coordinates=point, confirmed=True))
    o = m['offer']
    c.action(m['id'], dict(action='ACCEPT', offer=o['id'], ambulance=o['ambulance']))
    return m['id']


def arrive(c, sim, key):
    poses = []
    for _ in range(1500):
        sim.tick()
        assert not sim.terminal
        m = c.state['missions'][key]
        if m['state'] == 'ARRIVAL_DETECTED':
            assert m['arrival']['source']=='SUMO_ARRIVED_ID' and len(set(poses)) > 3
            return poses
        if m['state']=='EN_ROUTE':
            assert m['route_verified']
            a = c.state['fleet'][m['ambulance']]
            poses.append(tuple(a['position']['coordinates']))
    pytest.fail('No actual arrival')


def review(c, key):
    m = c.action(key, dict(action='CONFIRM_ARRIVAL'))
    c.assess(key, dict(action='PROPOSE', ambulance=m['ambulance'], revision=0,
                       patients=[dict(text='heavy bleeding')]))
    return dict(action='CONFIRM', ambulance=m['ambulance'], revision=1, transport=True,
                requirements=[['bed','trauma']], reviewed=True)


def request(c, sim):
    key = report(c, c.example)
    arrive(c, sim, key)
    c.assess(key, review(c, key))
    return key


def decision(c, key, action):
    m = c.state['missions'][key]
    t = m['transport']
    return dict(action=action, mission=key, ambulance=m['ambulance'], facility=t['facility'],
                revision=t['revision'], ticket=t['ticket'])


def update(f, **values):
    body = dict(action='REPORT', facility=f['id'], revision=f['revision'], automatic=False,
                accepting=True, resources={k:dict(available=r['available'], functional=r['functional'])
                                           for k,r in f['resources'].items()})
    body.update(values)
    return body


def test_actual_two_legs_private_handover_and_release(journey):
    c, sim = journey
    key = request(c, sim)
    m = c.state['missions'][key]
    endpoint = deepcopy(m['end'])
    who = m['ambulance']
    accept = decision(c,key,'ACCEPT')
    facility = accept['facility']
    assert facility == 'F-2'
    before = c.snapshot('hospital',facility=facility)
    assert before['missions'][key]['summary'][0][0]['code']=='bleeding'
    assert 'heavy bleeding' not in str(before)
    assert not c.snapshot('hospital',facility='F-1')['missions']
    assert 'transport' not in c.snapshot('citizen')['missions'][key]
    c.hospital(accept)
    with pytest.raises(LiveError):
        c.hospital(accept)
    with pytest.raises(LiveError):
        c.hospital(decision(c,key,'CONFIRM_HOSPITAL'))
    assert c.state['fleet'][who]['position']==endpoint
    poses = arrive(c,sim,key)
    assert max(abs(a-b) for a,b in zip(poses[0],endpoint['coordinates']))<.0001
    with pytest.raises(LiveError):
        c.action(key,dict(action='CONFIRM_ARRIVAL'))
    c.hospital(decision(c,key,'CONFIRM_HOSPITAL'))
    with pytest.raises(LiveError):
        c.hospital(decision(c,key,'HANDOVER'))
    assert not c.state['fleet'][who]['available']
    c.hospital(decision(c,key,'PREPARE'))
    done = decision(c,key,'HANDOVER')
    c.hospital(done)
    with pytest.raises(LiveError):
        c.hospital(done)
    assert c.state['missions'][key]['state']=='COMPLETED'
    assert c.state['fleet'][who]['available'] and c.state['fleet'][who]['mission'] is None
    r = c.state['facilities'][facility]['resources']['bed']
    assert (r['available'],r['reserved'],r['occupied'])==(5,0,1)
    assert c.report(dict(command='new_report',coordinates=c.example,confirmed=True))['id']!=key


def test_concurrent_last_unit_and_cancel(journey):
    c, sim = journey
    keys = [report(c,c.example),report(c,[c.example[0]+.00003,c.example[1]])]
    arrive(c,sim,keys[0])
    while c.state['missions'][keys[1]]['state']!='ARRIVAL_DETECTED':
        sim.tick()
        assert not sim.terminal
    for f in c.state['facilities'].values():
        body = update(f, accepting=f['id']=='F-2')
        body['resources']['bed']['available']=1
        c.hospital(body)
    bodies = [review(c,k) for k in keys]
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(c.assess, keys, bodies))
    assert sorted(m['state'] for m in results)==['NO_CAPACITY','REQUESTED']
    winner = next(m['id'] for m in results if m['state']=='REQUESTED')
    loser = next(m['id'] for m in results if m['state']=='NO_CAPACITY')
    f = c.state['facilities']['F-2']
    assert f['resources']['bed']['reserved']==1
    bad = update(f)
    bad['resources']['bed']['functional']=False
    with pytest.raises(LiveError):
        c.hospital(bad)
    c.hospital(decision(c,winner,'CANCEL'))
    assert c.state['facilities']['F-2']['resources']['bed']['available']==1
    m = c.state['missions'][loser]
    c.assess(loser,dict(action='RANK',ambulance=m['ambulance'],revision=2,transport=True))
    assert c.state['missions'][loser]['state']=='REQUESTED'


@pytest.mark.parametrize('event',['DECLINED','CLOSED','EXPIRED','ROUTE_LOST'])
def test_alternative_release_and_stale_ticket(journey,event):
    c,sim = journey
    key = request(c,sim)
    old = decision(c,key,'ACCEPT')
    f = c.state['facilities'][old['facility']]
    if event=='DECLINED':
        c.hospital(decision(c,key,'DECLINE'))
    elif event=='CLOSED':
        c.hospital(update(f,accepting=False))
    elif event=='ROUTE_LOST':
        c.costs=lambda:{f['position']['edge']:dict(blocked=True)}
        c.hospital(old)
    else:
        for _ in range(360):
            sim.tick()
    m = c.state['missions'][key]
    assert m['last_outcome']==event
    assert f['resources']['bed']['reserved']==0
    if event!='ROUTE_LOST':
        assert m['transport']['facility']=='F-3'
    with pytest.raises(LiveError):
        c.hospital(old)


def test_automatic_report_revision_and_failed_simulation(journey):
    c,sim = journey
    key = request(c,sim)
    f = c.state['facilities']['F-2']
    body = update(f,automatic=True)
    for number in (-1,True,1000):
        invalid=deepcopy(body)
        invalid['resources']['bed']['available']=number
        with pytest.raises(LiveError):
            c.hospital(invalid)
    c.hospital(body)
    with pytest.raises(LiveError):
        c.hospital(body)
    for _ in range(21):
        sim.tick()
    assert c.state['missions'][key]['transport']['automatic']
    sim.connection.close()
    sim.tick()
    assert sim.terminal and c.state['missions'][key]['state']=='FAILED'
    with pytest.raises(LiveError):
        c.hospital(decision(c,key,'HANDOVER'))
    assert c.state['facilities']['F-2']['resources']['bed']['reserved']==1


def test_fresh_report_resumes_waiting_transport_once(journey):
    c,sim=journey
    for f in c.state['facilities'].values():
        c.hospital(update(f,accepting=False))
    key=request(c,sim)
    assert c.state['missions'][key]['state']=='NO_CAPACITY'
    f=c.state['facilities']['F-2']
    report_body=update(f,accepting=True)
    c.hospital(report_body)
    assert c.state['missions'][key]['state']=='REQUESTED'
    assert c.state['facilities']['F-2']['resources']['bed']['reserved']==1
    with pytest.raises(LiveError,match='REQUEST_CHANGED'):
        c.hospital(report_body)
    c.hospital(decision(c,key,'DECLINE'))
    c.hospital(update(c.state['facilities']['F-2']))
    assert c.state['missions'][key]['state']=='NO_CAPACITY'
    assert c.state['facilities']['F-2']['resources']['bed']['reserved']==0


def test_hospital_navigation_starts_without_incident_diversion_notice(journey):
    c, sim = journey
    key = report(c, c.example)
    sim.tick()
    blocked = sim.connection.vehicle.getRoute(key)[2]
    c.costs = lambda: {blocked: dict(blocked=True)}
    arrive(c, sim, key)
    assert 'route_notice' in c.state['missions'][key]
    c.assess(key, review(c, key))
    c.hospital(decision(c, key, 'ACCEPT'))
    m = c.state['missions'][key]
    assert m['leg'] == 'hospital'
    assert not {'route_notice','checked_at','changed_at'}.intersection(m)
    arrive(c, sim, key)


def test_lost_route_never_acknowledges_acceptance(journey):
    c, sim = journey
    key = request(c, sim)
    body = decision(c, key, 'ACCEPT')
    f = c.state['facilities'][body['facility']]
    c.costs = lambda: {f['position']['edge']: dict(blocked=True)}
    result = c.hospital(body)
    assert result['applied'] is False and result['error'] == 'ROUTE_LOST'
    assert c.state['missions'][key]['last_outcome'] == 'ROUTE_LOST'
    assert sum(r['reserved'] for r in f['resources'].values()) == 0
    with pytest.raises(LiveError, match='REQUEST_CHANGED'):
        c.hospital(body)


def test_failure_releases_only_unaccepted_hold_once(journey):
    c, sim = journey
    original = deepcopy(c.state['facilities']['F-2']['resources'])
    key = request(c, sim)
    body = decision(c, key, 'ACCEPT')
    sim.connection.close()
    sim.tick()
    assert sim.terminal and c.state['missions'][key]['state'] == 'FAILED'
    assert c.state['facilities']['F-2']['resources'] == original
    assert 'transport' not in c.state['missions'][key]
    sim.tick()
    assert c.state['facilities']['F-2']['resources'] == original
    with pytest.raises(LiveError, match='SIMULATION_NOT_READY'):
        c.hospital(body)


def test_handover_removes_previous_crew_assessment_and_ticket(journey):
    c, sim = journey
    key = request(c, sim)
    who = c.state['missions'][key]['ambulance']
    assert 'assessment' in c.snapshot('crew', who)['missions'][key]
    for action in ['ACCEPT','PREPARE']:
        c.hospital(decision(c, key, action))
    arrive(c, sim, key)
    for action in ['CONFIRM_HOSPITAL','HANDOVER']:
        c.hospital(decision(c, key, action))
    completed = c.snapshot('crew', who)['missions'][key]
    assert completed['state'] == 'COMPLETED'
    assert not {'assessment','transport','attempted'}.intersection(completed)
    assert 'heavy bleeding' not in str(c.snapshot('hospital', facility='F-2'))
    c.fail()
    assert c.state['facilities']['F-2']['resources']['bed']['occupied'] == 1


def test_expiry_racing_acceptance_serializes_entire_ledger(journey):
    from threading import Barrier
    c, sim = journey
    initial = deepcopy(c.state['facilities'])
    key = request(c, sim)
    accept = decision(c, key, 'ACCEPT')
    deadline = c.state['missions'][key]['transport']['expires']
    while c.state['time'] < deadline - .5:
        sim.tick()
        assert not sim.terminal
    barrier = Barrier(2)

    def advance():
        barrier.wait(timeout=5)
        sim.tick()

    def respond():
        barrier.wait(timeout=5)
        try:
            return c.hospital(accept)['applied']
        except LiveError as exc:
            assert exc.code == 'REQUEST_CHANGED'
            return False

    with ThreadPoolExecutor(2) as pool:
        step = pool.submit(advance)
        accepted = pool.submit(respond).result()
        step.result()
    assert not sim.terminal and c.state['time'] == deadline
    mission = c.state['missions'][key]
    ticket = mission['transport']
    assert ticket['facility'] == ('F-2' if accepted else 'F-3')
    assert ('accepted' in ticket) == accepted
    with pytest.raises(LiveError, match='REQUEST_CHANGED'):
        c.hospital(accept)
    for fid, facility in c.state['facilities'].items():
        for k, row in facility['resources'].items():
            quantities = [row[col] for col in ('available','reserved','occupied')]
            assert min(quantities) >= 0
            assert sum(quantities) == initial[fid]['resources'][k]['available']
            assert row['reserved'] == (ticket['demand'].get(k, 0) if fid == ticket['facility'] else 0)
