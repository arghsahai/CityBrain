"""Matched, isolated eligibility study for the reviewed V6 pilot. No runtime switch."""
import argparse
from collections import defaultdict
from copy import deepcopy
import csv
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

from citybrain.v6.corridor import NET, TLS
from tools.evaluate_v6 import run

# First three reproduce the integrated arm. The cross approach uses a different
# legal incident and the diversion exercises the original first-leg pilot.
CASES = [('pilot', 'queue', seed) for seed in range(42, 47)] + [
    ('pilot', 'normal', 45), ('pilot', 'heavy', 46),
    ('cross', 'moderate', 45), ('cross', 'heavy', 46),
    ('diversion', 'normal', 45), ('diversion', 'moderate', 46),
]


def eligibility(ahead, headways, eta, blocked):
    # Never assume faster service than the existing illustrative 2 s proxy.
    spacing = max(2., median(headways)) if headways else 2.
    if blocked or eta > 16:
        return 'defer', spacing
    if (ahead + 1) * spacing > 10:
        return 'decline', spacing
    return 'eligible', spacing


class QueueStudy:
    def __init__(self, layout, candidate):
        self.layout = layout
        self.candidate = candidate
        self.decisions = []
        self.spacings = defaultdict(list)
        self.last = {}
        self.previous = set()
        self.waited = set()
        self.paths = []
        self.closure = None
        self.denied = set()
        self.grant_checks = 0

    def capture_staging(self, c):
        self.original = deepcopy((c.example, c.state['fleet'], c.state['facilities']))

    def start(self, c, s):
        with c.change():
            if self.layout == 'diversion':
                c.example, c.state['fleet'], c.state['facilities'] = self.original
            elif self.layout == 'cross':
                edge = '24160185#16'
                for a in c.state['fleet'].values():
                    point = c.graph.point_at(edge, a['position']['fraction'])
                    a['position'] = c.graph.snap(point, edge)
                c.example = c.graph.point_at('24160185#17', .45)
            elif self.layout != 'pilot':
                raise ValueError('Unknown layout')
        self.staging = dict(incident=c.example, fleet=[a['position'] for a in c.state['fleet'].values()],
                            facilities=[f['position'] for f in c.state['facilities'].values()])
        self.corridor = s.corridor
        self.original_approach = s.corridor.approach
        # Only this disposable instance is instrumented. Never mask an active
        # intervention's approach, exit gate, cancellation or restoration.
        s.corridor.approach = self.approach

    def approach(self, key):
        r = self.original_approach(key)
        co = self.corridor
        if not r or co.mode != 'NORMAL':
            return r
        i = r['index']
        signature = (key, r['route'], i)
        if self.candidate and signature in self.denied:
            return None
        phase = co.io.read()
        length, colors = co.phases[phase['phase']]
        if ('y' in colors or colors[i] == 'G' or co.last < co.cooldown or
                length - (phase['next_switch'] - co.last) < 10 or signature in co.used):
            return r
        incoming = co.links[i][0]
        v = co.conn.vehicle
        position = v.getLanePosition(key) if v.getLaneID(key) == incoming else -1
        ahead = sum(v.getLanePosition(other) > position
                    for other in co.conn.lane.getLastStepVehicleIDs(incoming) if other != key)
        gaps = self.spacings[i]
        choice, spacing = eligibility(ahead, gaps, r['eta'], r['blocked'])
        if not self.decisions or (choice, i) != (self.decisions[-1]['choice'], self.decisions[-1]['link']):
            self.decisions.append(dict(time=co.last, link=i, choice=choice, vehicles_ahead=ahead,
                                       headways_s=list(gaps), spacing_s=spacing, blocked=r['blocked'],
                                       eta_s=round(r['eta'], 2)))
        if self.candidate and choice == 'decline':
            self.denied.add(signature)
        return None if self.candidate and choice != 'eligible' else r

    def observe(self, c, s):
        co = s.corridor
        conn = s.connection
        now = c.state['time']
        colors = c.state['corridor']['signals']
        if conn.simulation.getCollidingVehiclesIDList():
            raise RuntimeError('Collision observed')
        if co.mode == 'PRIORITY' and now == co.since:
            i = co.owner['index']
            if colors != 'r'*i + 'G' + 'r'*(13-i) or co.blocked(co.links[i][1]) or not co.clear():
                raise RuntimeError('Ineligible grant')
            self.grant_checks += 1

        # Headways only between successive previously stopped vehicles entering
        # the exact via lane under one continuous ordinary protected green.
        entering = set()
        for i, (incoming, _, via) in enumerate(co.links):
            if conn.lane.getLastStepHaltingNumber(incoming):
                self.waited.update(x for x in conn.lane.getLastStepVehicleIDs(incoming)
                                   if conn.vehicle.getSpeed(x) < .1)
            occupants = set(conn.lane.getLastStepVehicleIDs(via))
            entering.update(occupants)
            if co.mode != 'NORMAL' or colors[i] != 'G':
                self.last.pop(i, None)
                continue
            new = occupants - self.previous
            if not new:
                continue
            prior = self.last.pop(i, None)
            if len(new) == 1 and new <= self.waited:
                if prior is not None:
                    self.spacings[i].append(now-prior)
                self.last[i] = now
        self.previous = entering

        for key in s.active:
            m = c.state['missions'][key]
            if not m.get('route_verified'):
                continue
            path = list(conn.vehicle.getRoute(key))
            if path != m['route']['route']:
                raise RuntimeError('Route mismatch')
            if not self.paths or self.paths[-1] != path:
                self.paths.append(path)
            if self.layout == 'diversion' and not self.closure:
                self.closure = path[2]
                base = c.costs
                c.costs = lambda: {**base(), self.closure: dict(blocked=True)}

    def finish(self, result):
        row = result['metrics']
        if row['conflict_steps'] or row['booking_conflicts'] or self.grant_checks != row['grants']:
            raise RuntimeError('Conflict or missing eligibility evidence')
        if self.closure and (row['reroutes'] < 1 or self.closure in self.paths[1]):
            raise RuntimeError('Diversion not verified')
        outcomes = classify(result['signal_events'])
        result.update(staging=self.staging, paths=self.paths, closure=self.closure,
                      eligibility=self.decisions, outcomes=outcomes, grant_checks=self.grant_checks,
                      network_sha256=sha256(NET.read_bytes()).hexdigest())
        return result


def classify(events):
    outcomes = []
    changes = []
    for event in events:
        changes.append(event)
        if event['event'] != 'RESTORED':
            continue
        times = {e['event']: e['time'] for e in changes}
        if times['ALL_RED'] - times['CLEARING'] < 5:
            raise RuntimeError('Short yellow')
        if 'PRIORITY' not in times:
            if times['RESTORED'] - times['ALL_RED'] < 2:
                raise RuntimeError('Short clearance')
            outcomes.append('aborted')
        else:
            if (times['PRIORITY'] - times['ALL_RED'] < 2 or
                    times['RETURN_YELLOW'] - times['PRIORITY'] != 10 or
                    times['RETURN_RED'] - times['RETURN_YELLOW'] < 5 or
                    times['RESTORED'] - times['RETURN_RED'] < 2):
                raise RuntimeError('Invalid clearance or grant duration')
            if 'CANCELLED' in times:
                outcomes.append('aborted')
            elif times['PRIORITY'] <= times.get('PASSED', -1) < times['RETURN_YELLOW']:
                outcomes.append('successful')
            else:
                outcomes.append('ineffective')
        changes = []
    if changes:
        raise RuntimeError('Restoration missing')
    return outcomes


def compare(layout, scenario, seed):
    pair = {}
    for name in ('existing', 'candidate'):
        study = QueueStudy(layout, name == 'candidate')
        pair[name] = study.finish(run('V6', scenario, seed, study=study))
    old, new = pair.values()
    if old['staging'] != new['staging'] or old['paths'] != new['paths']:
        raise RuntimeError('Unmatched routes')
    row = dict(layout=layout, demand=scenario, seed=seed)
    for name, record in pair.items():
        row[name] = ','.join(record['outcomes']) or 'no request'
        for k in ('hospital_s', 'background_loss_s', 'background_departed'):
            row[name+'_'+k] = record['metrics'][k]
    row['ambulance_s_saved'] = row['existing_hospital_s'] - row['candidate_hospital_s']
    row['extra_background_s'] = round(row['candidate_background_loss_s'] - row['existing_background_loss_s'], 2)
    return row, pair


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    directory = parser.parse_args().output
    directory.mkdir(parents=True, exist_ok=False)
    with (directory/'paired.csv').open('x') as handle:
        for layout, scenario, seed in CASES:
            row, pair = compare(layout, scenario, seed)
            (directory/f'{layout}-{scenario}-{seed}.json').write_text(json.dumps(pair, indent=2)+'\n')
            if not handle.tell():
                writer = csv.DictWriter(handle, fieldnames=list(row), lineterminator='\n')
                writer.writeheader()
            writer.writerow(row)
            handle.flush()
            print(row, flush=True)
