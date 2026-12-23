"""Measure delay before SUMO insertion separately from tripinfo timeLoss."""
import argparse
import csv
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from citybrain.v6.demand import flows
from tools.evaluate_v6 import run
from tools.study_v6_queue import QueueStudy


def schedule(horizon):
    """Read the actual fixed-period demand. Departures at the horizon are excluded."""
    due = {}
    for flow in ET.fromstring('<routes>' + flows('queue') + '</routes>'):
        begin, end, period = (float(flow.attrib[k]) for k in ('begin', 'end', 'period'))
        if period <= 0 or period % .5:
            raise ValueError('Expected half-second aligned periods')
        index = 0
        while begin + index * period < min(end, horizon):
            due[f"{flow.attrib['id']}.{index}"] = begin + index * period
            index += 1
    return due


def account(due, entered, pending, horizon, area):
    if entered.keys() & pending or entered.keys() | pending != due.keys():
        raise ValueError('Unmatched vehicle IDs')
    if any(not due[k] <= t < horizon for k, t in entered.items()):
        raise ValueError('Invalid insertion time')
    admitted_wait = sum(t - due[k] for k, t in entered.items())
    pending_wait = sum(horizon - due[k] for k in pending)
    if admitted_wait + pending_wait != area:
        raise ValueError('Pending queue integral disagrees with individual delays')
    return dict(due=len(due), entered=len(entered), pending=len(pending),
                admitted_wait_s=admitted_wait, pending_wait_s=pending_wait, entry_wait_s=area)


class EntryStudy(QueueStudy):
    def __init__(self, candidate):
        super().__init__('pilot', candidate)
        self.entered = {}
        self.area = 0
        self.time = 0

    def observe(self, c, s):
        super().observe(c, s)
        sim = s.connection.simulation
        now = sim.getTime()
        if now - self.time != .5 or sim.getStartingTeleportIDList():
            raise ValueError('Unmatched clock or teleport')
        for key in sim.getDepartedIDList():
            if key.startswith('bg'):
                if key in self.entered:
                    raise ValueError('Repeated insertion')
                self.entered[key] = self.time
        self.pending = {k for k in sim.getPendingVehicles() if k.startswith('bg')}
        self.area += .5 * len(self.pending)
        self.time = now

    def finish(self, result):
        super().finish(result)
        if self.time != 240 or len(self.entered) != result['metrics']['background_departed']:
            raise ValueError('Tripinfo or horizon mismatch')
        result['entry'] = account(schedule(self.time), self.entered, self.pending, self.time, self.area)
        return result


def measure(seed):
    pair = {}
    row = dict(seed=seed)
    for arm in ('existing', 'candidate'):
        study = EntryStudy(arm == 'candidate')
        result = study.finish(run('V6', 'queue', seed, study=study))
        pair[arm] = result
        metrics = result['metrics']
        row[arm] = ','.join(result['outcomes']) or 'no request'
        for field in ('hospital_s', 'background_loss_s', 'background_unfinished'):
            row[arm+'_'+field] = metrics[field]
        row.update({arm+'_'+k: v for k, v in result['entry'].items()})
    if any(pair['existing'][k] != pair['candidate'][k] for k in ('staging', 'paths', 'network_sha256')):
        raise ValueError('Unmatched paths or staging')
    for field in ('hospital_s', 'background_loss_s', 'entry_wait_s', 'pending'):
        row['delta_'+field] = round(row['candidate_'+field] - row['existing_'+field], 2)
    return row, pair


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    directory = parser.parse_args().output
    directory.mkdir(parents=True, exist_ok=False)
    with (directory/'paired.csv').open('x') as handle:
        for seed in range(42, 52):
            row, pair = measure(seed)
            (directory/f'{seed}.json').write_text(json.dumps(pair, indent=2)+'\n')
            if not handle.tell():
                writer = csv.DictWriter(handle, fieldnames=list(row), lineterminator='\n')
                writer.writeheader()
            writer.writerow(row)
            handle.flush()
            print(seed, row['delta_hospital_s'], row['delta_entry_wait_s'], flush=True)
