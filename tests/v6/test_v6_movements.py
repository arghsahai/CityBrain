"""Protect the distinction between signal slots, request rows and observed paths."""
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from tools.audit_v6_movements import audit, internal_path


def test_owned_sparse_movement_evidence():
    actual = audit()
    rows = {m['slot']: m for m in actual['movements']}
    assert {k: m['request'] for k, m in rows.items()} == {0: 0, 1: 1, 4: 2, 5: 3}
    assert rows[1]['yield_to'] == rows[1]['foes'] == [4, 5]
    assert rows[1]['internal'] == [':7732945699_1_0', ':7732945699_4_0']
    assert {k: m['additional_internal_conflicts'] for k, m in rows.items()} == {
        0: [1], 1: [0], 4: [5], 5: [4]}
    for slot, row in rows.items():
        assert row['transitions'][1]['signal'][slot] in 'Gg'
        assert row['arrived_s'] > row['transitions'][-1]['time_s']
    published = Path(__file__).resolve().parents[2] / 'docs/v6-movements-20261222/ordinary.json'
    assert actual == json.loads(published.read_text())


@pytest.mark.parametrize('continuation,reason', [
    ([], 'Missing'),
    (['', ''], 'ambiguous'),
    ([':7732945699_1_0'], 'Invalid internal'),
    ([':other_0_0'], 'Invalid internal'),
])
def test_reject_unverifiable_internal_lane_chain(continuation, reason):
    first = ':7732945699_1_0'

    def links(lane):
        vias = [first] if lane == 'incoming' else continuation
        return [('outgoing', True, True, False, via) for via in vias]

    with pytest.raises(ValueError, match=reason):
        internal_path(SimpleNamespace(getLinks=links), 'incoming', 'outgoing', first)
