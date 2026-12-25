"""Reproduce the omitted arm without modifying either reviewed network."""
import json
from pathlib import Path

from citybrain.v6.corridor import TLS
from tools.audit_v6_signal_slots import JUNCTION, audit


def test_omitted_residential_approach_keeps_redundant_signal_states():
    report = audit()
    full, pilot = report['before'], report['after_matching_pilot']
    assert {k: full['slots'][k]['to'] for k in report['missing_slots']} == {
        '2': '-30424374#15', '3': '30424374#16'}
    assert set(pilot['slots']) == {'0', '1', '4', '5'}
    assert all(p['state'][4] == 'G' for p in pilot['phases'])
    assert any(p['state'][2:4] == 'GG' for p in pilot['phases'])
    assert full['slots']['4']['via'] != pilot['slots']['4']['via']
    pedestrians = report['pilot_pedestrians']
    assert pedestrians['crossing_edges'] == pedestrians['walking_areas'] == 0
    assert pedestrians['allowed_slots'] == {JUNCTION: [0, 1, 4, 5], TLS: list(range(14))}
    saved = Path(__file__).resolve().parents[2] / 'docs/v6-clearance-20261225/slots.json'
    assert report == json.loads(saved.read_text())
