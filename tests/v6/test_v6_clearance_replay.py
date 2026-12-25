"""Compare retained pre-fix records with the six integrated clearance replays."""
import json
from pathlib import Path

import pytest

from citybrain.v6.corridor import NETWORK
from tools.study_v6_queue import classify


DOCS = Path(__file__).resolve().parents[2] / 'docs'


@pytest.mark.parametrize('scenario,seed,exit_mode', [
    ('normal', 42, 'PRIORITY'), ('moderate', 42, 'PRIORITY'),
    ('heavy', 42, 'RETURN_YELLOW'), ('queue', 42, 'NORMAL'),
    ('queue', 43, 'NORMAL'), ('queue', 44, 'NORMAL'),
])
def test_recorded_replay_preserves_physical_results_and_exit_order(scenario, seed, exit_mode):
    original = (f'v6-queue-20261220/queue-{seed}-V6.json' if scenario == 'queue'
                else f'v6-eval-20261219/{scenario}-V6.json')
    prior = json.loads((DOCS/original).read_text())
    replay = json.loads((DOCS/f'v6-clearance-20261225/replay/{scenario}-{seed}.json').read_text())
    assert prior['network_sha256'] == NETWORK
    for item in (prior, replay):
        for key in ('decision_mean_ms', 'decision_max_ms'):
            item['metrics'].pop(key)
    for field in ('metrics', 'signal_events', 'ambulance_trips'):
        assert replay[field] == prior[field]
    if scenario == 'queue':
        assert replay['junction_samples'] == prior['junction_samples']
    exits = [s for s in replay['junction_samples'] if s['on_expected_exit']]
    assert len(exits) == 1 and exits[0]['mode'] == exit_mode
    events = replay['signal_events']
    times = {e['event']: e['time'] for e in events}
    if exit_mode == 'NORMAL':
        assert 'PASSED' not in times and times['RESTORED'] < exits[0]['time']
    else:
        assert exits[0]['time'] == times['PASSED'] < times['RESTORED']
    expected = 'successful' if exit_mode == 'PRIORITY' else 'ineffective'
    assert classify(events) == [expected]
