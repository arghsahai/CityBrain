"""An ordinary red approach alone cannot establish junction clearance."""
import json
from pathlib import Path

from tools.check_v6_yield import challenge


def test_ordinary_red_can_coincide_with_an_occupied_internal_lane():
    actual = challenge(clearance=True)
    cases = actual['cases']
    for case in cases.values():
        phases = case['phases']
        assert [(p['time_s'], p['light']) for p in phases[:3]] == [
            (30.5, 'GgrrGG'), (40.5, 'yyrrGy'), (45.5, 'rrGGGr')]
        assert all(p['light'][4] == 'G' for p in phases)
        for slot, probe in case['probes'].items():
            if slot == 'blocker':
                continue
            entry = next(t for t in probe['transitions'] if t['lane'].startswith(':'))
            assert entry['light'][int(slot)] in 'gG'
            front = probe['transitions'][-1]
            past = probe['length_past_exit']
            assert front['position_m'] < past['length_m'] <= past['position_m']
            assert entry['time_s'] < front['time_s'] < past['time_s'] < probe['arrival_s']

    red = cases['5']['phases'][2]
    assert red['left_lane'] == ':7732945699_4_0'
    left = cases['5']['probes']['1']
    assert left['transitions'][1]['time_s'] < red['time_s'] < left['transitions'][-1]['time_s']
    assert cases['4']['phases'][2]['left_lane'] == '828342699_0'
    assert cases['4']['probes']['1']['length_past_exit']['time_s'] > red['time_s']
    assert cases['alone']['probes']['1']['length_past_exit']['time_s'] < red['time_s']

    blocked = cases['blocked']
    turn = blocked['probes']['1']
    release = blocked['probes']['blocker']['transitions'][-1]
    assert turn['stopped_on_approach_s'] > 0 == turn['stopped_inside_s']
    assert all(p['left_lane'] == turn['transitions'][0]['lane'] for p in blocked['phases'][:-1])
    assert not release['stopped'] and red['time_s'] < release['time_s'] < 90.5
    assert turn['transitions'][2]['time_s'] == blocked['phases'][-1]['time_s'] == 90.5
    published = Path(__file__).resolve().parents[2] / 'docs/v6-clearance-20261223/ordinary.json'
    assert actual == json.loads(published.read_text())
