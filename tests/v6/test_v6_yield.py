"""Entry, yielding and passage are distinct observable events in ordinary SUMO."""
import json
from pathlib import Path

from tools.check_v6_yield import challenge


def test_permissive_turn_waits_inside_for_traffic_and_outside_for_blockage():
    actual = challenge()
    cases = actual['cases']
    alone = cases['alone']['1']
    assert alone['stopped_on_approach_s'] == alone['stopped_inside_s'] == 0
    exit_lane = alone['transitions'][-1]['lane']
    for slot in ('4', '5'):
        left, opponent = cases[slot]['1'], cases[slot][slot]
        assert left['stopped_on_approach_s'] == 0 < left['stopped_inside_s']
        entry, wait, continuation, exit_sample = left['transitions'][1:]
        assert wait['stopped'] and wait['lane'] == entry['lane'] == ':7732945699_1_0'
        assert continuation['lane'] == ':7732945699_4_0'
        other_exit = opponent['transitions'][-1]['time_s']
        assert entry['time_s'] < wait['time_s'] < other_exit <= continuation['time_s']
        assert continuation['time_s'] < exit_sample['time_s'] < left['arrival_s']
        assert exit_sample['time_s'] > alone['transitions'][-1]['time_s']
        assert exit_sample['lane'] == exit_lane

    left, blocker = cases['blocked']['1'], cases['blocked']['blocker']
    assert left['stopped_inside_s'] == 0 < left['stopped_on_approach_s']
    stopped, released = blocker['transitions'][1:]
    assert stopped['lane'] == exit_lane and stopped['position_m'] == 8
    assert stopped['stopped'] and not released['stopped']
    assert released['position_m'] > stopped['position_m']
    initial, wait, entry = left['transitions'][:3]
    assert initial['lane'] == wait['lane'] and wait['stopped']
    assert entry['lane'] == ':7732945699_1_0'
    assert stopped['time_s'] < wait['time_s'] < released['time_s'] < entry['time_s']
    published = Path(__file__).resolve().parents[2] / 'docs/v6-movements-20261222/yield.json'
    assert actual == json.loads(published.read_text())
