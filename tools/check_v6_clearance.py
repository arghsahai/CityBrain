"""Measure partial internal-lane occupancy at grant and return in owned SUMO."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from citybrain.live.graph import PilotGraph
from citybrain.v6.coordinator import Coordinator
from citybrain.v6.corridor import Corridor, TLS
from citybrain.v6.simulation import Simulation


def challenge():
    with TemporaryDirectory(prefix='v6-clearance-') as root:
        c = Coordinator(PilotGraph(), Path(root)/'state.db')
        # No generated demand. Two legal movements and one controller only.
        sim = Simulation(c, root)
        try:
            sim.start(False)
            conn = sim.connection
            corridor = Corridor(conn, True)
            return measure(sim, corridor)
        finally:
            sim.close()
            c.db.close()


def measure(sim, corridor):
    conn = sim.connection
    v = conn.vehicle
    schedule = {
        2.5: ('cross', 4, 12, 2),
        8.5: ('ambulance', 0, 23, 1.5),
    }
    samples = []
    for step in range(96):
        insertion = schedule.get(step * .5)
        if insertion:
            key, slot, offset, speed = insertion
            incoming, outgoing, _ = corridor.links[slot]
            edges = [lane.rsplit('_', 1)[0] for lane in (incoming, outgoing)]
            conn.route.add(key, edges)
            v.add(key, key, typeID='v6-ambulance', departLane='0', arrivalPos='30',
                  departPos=str(conn.lane.getLength(incoming) - offset))
        sim.tick()
        now = conn.simulation.getTime()
        if sim.terminal or now != (step + 1) * .5 or conn.simulation.getCollidingVehiclesIDList():
            raise RuntimeError('Invalid probe run')
        if insertion:
            if list(v.getRoute(key)) != edges or v.getNextTLS(key)[0][:2] != (TLS, slot):
                raise RuntimeError('Probe route mismatch')
            v.setMaxSpeed(key, speed)
        missions = {}
        if 'ambulance' in v.getIDList():
            missions['ambulance'] = dict(state='EN_ROUTE', created=8.5)
        mode = corridor.mode
        status = corridor.tick(now, missions)
        if mode not in ('ALL_RED', 'RETURN_RED'):
            continue
        subject, index = ('cross', 4) if mode == 'ALL_RED' else ('ambulance', 0)
        _, outgoing, via = corridor.links[index]
        lane = v.getLaneID(subject)
        samples.append(dict(time_s=now, before=mode, after=status['mode'], subject=subject,
                            front_on_exit=lane == outgoing, length_m=v.getLength(subject),
                            front_m=round(v.getLanePosition(subject), 3),
                            internal_count=conn.lane.getLastStepVehicleNumber(via),
                            internal_occupancy=round(conn.lane.getLastStepOccupancy(via), 6)))
        if status['mode'] == 'NORMAL':
            return dict(junction=TLS, sumo=conn.getVersion()[1], samples=samples, events=status['history'])
    raise RuntimeError('No verified restoration')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    result = challenge()
    with parser.parse_args().output.open('x') as out:
        json.dump(result, out, indent=2)
        out.write('\n')
