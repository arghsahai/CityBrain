"""Delay before insertion includes vehicles still outside at the horizon."""
import pytest

from tools.study_v6_entry import account, measure, schedule


def test_fixed_horizon_excludes_next_emission_and_counts_unadmitted_wait():
    due = schedule(4.5)
    assert len(due) == 7 and 'bg2.1' not in due and 'bg0.3' not in due
    assert len(schedule(240)) == 374
    result = account({'a': 0, 'b': 1}, {'a': 1.5}, {'b'}, 5, 5.5)
    assert result['admitted_wait_s'] == 1.5
    assert result['pending_wait_s'] == 4
    assert result['entry_wait_s'] == 5.5


@pytest.mark.parametrize('entered,pending,area', [
    ({'a': 1}, set(), 1),
    ({'a': 1}, {'a', 'b'}, 10),
    ({'a': 1, 'b': 0}, set(), 0),
    ({'a': 5}, {'b'}, 9),
    ({'a': 1}, {'b'}, 1),
])
def test_invalid_demand_or_incomplete_accounting_fails(entered, pending, area):
    with pytest.raises(ValueError):
        account({'a': 0, 'b': 1}, entered, pending, 5, area)


def test_matched_queues_include_all_waiting_vehicles():
    row, pair = measure(43)
    for arm in pair.values():
        entry = arm['entry']
        assert entry['entered'] + entry['pending'] == 374
        assert entry['pending_wait_s'] > 0
        assert entry['admitted_wait_s'] + entry['pending_wait_s'] == entry['entry_wait_s']
    assert row['delta_pending'] == -29
    assert row['delta_hospital_s'] == 2
