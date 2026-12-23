"""Check ordinary left-turn yield and exit clearance. No traffic-light writes."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import sumolib

from citybrain.live.graph import PilotGraph
from citybrain.v6.coordinator import Coordinator
from citybrain.v6.corridor import NET, NETWORK
from citybrain.v6.simulation import Simulation
from tools.audit_v6_movements import JUNCTION, check, movements


def observe(sim, rows, scenario, *, clearance=False):
    conn = sim.connection
    vehicles = conn.vehicle
    active, records = set(), {}
    left = rows[1]
    start = conn.simulation.getTime()
    check(start == (30 if clearance else 0), 'Unmatched ordinary cycle')
    phases = []

    def insert(key, edges, position, end):
        conn.route.add(key, edges)
        vehicles.add(key, key, typeID='v6-ambulance', depart='now',
                     departPos=str(position), arrivalPos=str(end))
        active.add(key)
        records[key] = dict(route=edges, transitions=[], stopped_on_approach_s=0, stopped_inside_s=0)

    def approach(slot, distance):
        row = rows[slot]
        edges = [row[k].rsplit('_', 1)[0] for k in ('incoming', 'outgoing')]
        insert(str(slot), edges, conn.lane.getLength(row['incoming']) - distance, 15)

    approach(1, 20)
    if scenario == 'blocked':
        exit_edge = left['outgoing'].rsplit('_', 1)[0]
        insert('blocker', [exit_edge], 5, 40)
        vehicles.setStop('blocker', exit_edge, pos=8, duration=16)
    elif scenario != 'alone':
        approach(int(scenario), 22)

    for step in range(1, 201 if clearance else 81):
        sim.tick()
        check(not sim.terminal, 'Simulator failed')
        now = conn.simulation.getTime()
        check(now == start + step * .5 and not conn.simulation.getCollidingVehiclesIDList()
              and not conn.person.getIDList(), 'Clock, collision or pedestrian mismatch')
        check(not conn.simulation.getStartingTeleportIDList(), 'Unexpected teleport')
        light = conn.trafficlight.getRedYellowGreenState(JUNCTION)
        check(conn.trafficlight.getProgram(JUNCTION) == '0', 'Expected ordinary program')
        if clearance:
            if not phases or light != phases[-1]['light']:
                phases.append(dict(time_s=now, light=light,
                                   left_lane=vehicles.getLaneID('1') if '1' in vehicles.getIDList() else None))
        else:
            check(light == 'GgrrGG', 'Expected ordinary opening phase')
        for key in sorted(active):
            record = records[key]
            if key in conn.simulation.getArrivedIDList():
                record['arrival_s'] = now
                active.remove(key)
                continue
            check(key in vehicles.getIDList() and list(vehicles.getRoute(key)) == record['route'],
                  'Missing or rerouted probe')
            if step == 1:
                vehicles.setMaxSpeed(key, 3)
                if key != 'blocker':
                    signals = vehicles.getNextTLS(key)
                    check(signals and signals[0][:2] == (JUNCTION, int(key)), 'Unexpected movement')
            lane = vehicles.getLaneID(key)
            # Exclude the initial zero-speed insertion sample.
            stopped = step > 1 and vehicles.getSpeed(key) < .1
            if stopped and key != 'blocker':
                if lane == rows[int(key)]['incoming']:
                    record['stopped_on_approach_s'] += .5
                elif lane in rows[int(key)]['internal']:
                    record['stopped_inside_s'] += .5
            changes = record['transitions']
            if not changes or (lane, stopped) != (changes[-1]['lane'], changes[-1]['stopped']):
                changes.append(dict(time_s=now, lane=lane, stopped=stopped,
                                    position_m=round(vehicles.getLanePosition(key), 2)))
                if clearance:
                    changes[-1].update(light=light)
            if clearance and key != 'blocker' and lane == rows[int(key)]['outgoing']:
                # The first outgoing sample only locates the vehicle front.
                length = vehicles.getLength(key)
                position = vehicles.getLanePosition(key)
                if position >= length and 'length_past_exit' not in record:
                    record['length_past_exit'] = dict(time_s=now, light=light,
                                                      length_m=length, position_m=round(position, 2))
        if not active:
            break
    check(not active, 'Missing arrival within observation window')
    for key, record in records.items():
        if key == 'blocker':
            continue
        row = rows[int(key)]
        observed = []
        for sample in record['transitions']:
            if not observed or sample['lane'] != observed[-1]:
                observed.append(sample['lane'])
        check(observed == [row['incoming'], *row['internal'], row['outgoing']], 'Incomplete path')
    if clearance:
        return dict(phases=phases, probes=records)
    return records


def challenge(*, clearance=False):
    check(sha256(NET.read_bytes()).hexdigest() == NETWORK, 'Unreviewed network')
    node = sumolib.net.readNet(str(NET), withInternal=True).getNode(JUNCTION)
    cases = {}
    with TemporaryDirectory(prefix='v6-yield-') as root:
        graph = PilotGraph()
        for case in ('alone', '4', '5', 'blocked'):
            directory = Path(root) / case
            directory.mkdir()
            coordinator = Coordinator(graph, directory / 'state.db')
            sim = Simulation(coordinator, directory)
            try:
                sim.start(False)
                rows = movements(sim.connection, node)
                if clearance:
                    for _ in range(60):
                        sim.tick()
                        check(not sim.terminal, 'Warmup failed')
                cases[case] = observe(sim, rows, case, clearance=clearance)
            finally:
                sim.close()
                coordinator.db.close()
    if clearance:
        return dict(junction=JUNCTION, network_sha256=NETWORK, warmup_s=30,
                    max_probe_speed_mps=3, cases=cases)
    return dict(junction=JUNCTION, network_sha256=NETWORK, phase='GgrrGG',
                max_probe_speed_mps=3, cases=cases)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--clearance', action='store_true', help='Start 30 s into the ordinary cycle')
    args = parser.parse_args()
    output = args.output
    result = challenge(clearance=args.clearance)
    with output.open('x') as f:
        json.dump(result, f, indent=2)
        f.write('\n')
