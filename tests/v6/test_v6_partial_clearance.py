"""The front can be on the exit while SUMO still reports an occupied via."""
import pytest

from tools.check_v6_clearance import challenge


@pytest.fixture(scope='module')
def observed():
    return challenge()


@pytest.mark.parametrize('mode,following', [('ALL_RED', 'PRIORITY'), ('RETURN_RED', 'NORMAL')])
def test_both_transitions_wait_until_the_tail_leaves(observed, mode, following):
    samples = [s for s in observed['samples'] if s['before'] == mode]
    partial = [s for s in samples if s['front_on_exit'] and s['front_m'] < s['length_m']]
    assert partial
    assert all(s['internal_count'] == 0 and s['internal_occupancy'] > 0 for s in partial)
    assert all(s['after'] == mode for s in partial)
    end = samples[-1]
    assert end['after'] == following and end['time_s'] > partial[-1]['time_s']
    assert end['front_on_exit'] and end['front_m'] >= end['length_m']
    assert end['internal_count'] == end['internal_occupancy'] == 0
    events = {e['event']: e['time'] for e in observed['events']}
    assert events['RETURN_YELLOW'] - events['PRIORITY'] == 10
    assert events['PASSED'] < events['RESTORED']
