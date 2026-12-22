"""Read-only signal audit for the second V6 junction in owned disposable SUMO."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import sumolib

from citybrain.live.graph import PilotGraph
from citybrain.v6.coordinator import Coordinator
from citybrain.v6.corridor import NET, NETWORK
from citybrain.v6.simulation import Simulation

JUNCTION = '7732945699'


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def internal_path(lanes, incoming, outgoing, first):
    """Follow TraCI connections, including internal junction continuations."""
    path = []
    current = incoming
    while True:
        choices = [link[4] for link in lanes.getLinks(current) if link[0] == outgoing]
        check(len(choices) == 1, 'Missing or ambiguous continuation')
        via = choices[0]
        if not path:
            check(via and via == first, 'Signal and lane links disagree')
        if not via:
            return path
        check(via.startswith(':' + JUNCTION + '_') and via not in path, 'Invalid internal path')
        path.append(via)
        current = via


def movements(conn, node):
    groups = conn.trafficlight.getControlledLinks(JUNCTION)
    check([len(group) for group in groups] == [1, 1, 0, 0, 1, 1], 'Signal mapping changed')
    links = [x for x in node.getConnections() if x.getTLSID() == JUNCTION]
    check(sorted(x.getTLLinkIndex() for x in links) == [0, 1, 4, 5], 'Unexpected XML links')
    slots = {x.getTLLinkIndex(): x for x in links}
    rows = {}
    lane_owner = {}
    for slot, link in sorted(slots.items()):
        incoming, outgoing, first = groups[slot][0]
        check(link.allows('passenger') and (incoming, outgoing, first) == (
            link.getFromLane().getID(), link.getToLane().getID(), link.getViaLaneID()
        ), 'Unexpected lane or permission')
        path = internal_path(conn.lane, incoming, outgoing, first)
        # SUMO request ordering follows incoming lanes and their connections.
        # Independently verify it via the terminal internal lane (not slot ID).
        row = node.getLinkIndex(link)
        check(0 <= row < len(node.getInternal()) and node.getInternal()[row] == path[-1],
              'Request row mismatch')
        for lane in path:
            check(lane not in lane_owner, 'Ambiguous internal lane ownership')
            lane_owner[lane] = slot
        rows[slot] = dict(slot=slot, request=row, incoming=incoming, internal=path, outgoing=outgoing)
    check(sorted(m['request'] for m in rows.values()) == list(range(4)), 'Incomplete request rows')
    check(set(lane_owner) == {l for l in conn.lane.getIDList() if l.startswith(':'+JUNCTION+'_')},
          'Unmapped internal lane')

    for slot, m in rows.items():
        m['foes'] = [j for j, other in rows.items() if node.areFoes(m['request'], other['request'])]
        m['yield_to'] = [j for j in rows if node.forbids(slots[j], slots[slot])]
        # Two distinct opposing movements can have the very same incoming lane.
        observed = conn.lane.getFoes(m['incoming'], m['outgoing'])
        check(Counter(observed) == Counter(rows[j]['incoming'] for j in m['yield_to']),
              'Unexpected right-of-way read-back')
        m['internal_foes'] = {lane: sorted(conn.lane.getInternalFoes(lane)) for lane in m['internal']}
        conflicts = {lane_owner[l] for foes in m['internal_foes'].values() for l in foes}
        check(set(m['yield_to']) <= set(m['foes']) <= conflicts, 'Missing conflict evidence')
        m['additional_internal_conflicts'] = sorted(conflicts - set(m['foes']))
    return rows


def trace(sim, m):
    """One low-speed TEST vehicle at a time to resolve the shortest segment."""
    conn = sim.connection
    vehicle = conn.vehicle
    key = 'probe-' + str(m['slot'])
    expected = [m['incoming'], *m['internal'], m['outgoing']]
    edges = [m[name].rsplit('_', 1)[0] for name in ('incoming', 'outgoing')]
    conn.route.add(key, edges)
    vehicle.add(key, key, typeID='v6-ambulance', depart='now', departPos='10', arrivalPos='20')
    changes = []
    for _ in range(320):
        sim.tick()
        check(not sim.terminal, 'Simulator failure')
        now = conn.simulation.getTime()
        check(not conn.person.getIDList() and not conn.simulation.getCollidingVehiclesIDList(),
              'Unexpected person or collision')
        check(conn.trafficlight.getProgram(JUNCTION) == '0', 'Ordinary program lost')
        if key in conn.simulation.getArrivedIDList():
            check([x['lane'] for x in changes] == expected, 'Incomplete trajectory')
            return dict(transitions=changes, arrived_s=now)
        check(key in vehicle.getIDList() and list(vehicle.getRoute(key)) == edges,
              'Vehicle missing or route changed')
        if not changes:
            vehicle.setMaxSpeed(key, 3)
            signals = vehicle.getNextTLS(key)
            check(signals and signals[0][:2] == (JUNCTION, m['slot']), 'Unexpected approach')
        lane = vehicle.getLaneID(key)
        if not changes or changes[-1]['lane'] != lane:
            changes.append(dict(time_s=now, lane=lane,
                                signal=conn.trafficlight.getRedYellowGreenState(JUNCTION)))
    raise ValueError('No SUMO arrival')


def audit():
    check(sha256(NET.read_bytes()).hexdigest() == NETWORK, 'Unreviewed pilot')
    net = sumolib.net.readNet(str(NET), withInternal=True)
    with TemporaryDirectory(prefix='v6-movement-') as directory:
        c = Coordinator(PilotGraph(), Path(directory)/'state.db')
        sim = Simulation(c, directory)
        try:
            sim.start(False)
            rows = movements(sim.connection, net.getNode(JUNCTION))
            for m in rows.values():
                m.update(trace(sim, m))
            return dict(junction=JUNCTION, network_sha256=NETWORK, sumo=sim.connection.getVersion()[1],
                        mode='ordinary program only', max_probe_speed_mps=3, movements=list(rows.values()))
        finally:
            sim.close()
            c.db.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    output = parser.parse_args().output
    result = audit()
    with output.open('x') as handle:
        json.dump(result, handle, indent=2)
        handle.write('\n')
    print('Verified four ordinary movements')
