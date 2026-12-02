import json
from copy import deepcopy
import pytest
from citybrain.signal_priority.demo import matched_demo
from citybrain.live.signal_demo import SignalDemoRecording,MAX_BYTES
from citybrain.live.service import LiveService


@pytest.fixture(scope='module')
def recorded(tmp_path_factory):return matched_demo(tmp_path_factory.mktemp('signal-recording')/'demo')


def write(tmp_path,record):
    path=tmp_path/'comparison.json';path.write_text(json.dumps(record));return path


def test_projection_is_readonly_minimal_and_operator_scoped(tmp_path,recorded):
    row=deepcopy(recorded);row['credential']='SHOULD_NOT_RETURN'
    recording=SignalDemoRecording(write(tmp_path,row));projected=recording.snapshot()
    assert projected['available'] and projected['source']=='DECLARED_LOCAL_SIMULATION_REPLAY'
    assert projected['provenance_verified'] is False
    assert len(projected['junctions'])==3 and projected['metrics']['priority']['intervention_count']>0
    assert 'SHOULD_NOT_RETURN' not in json.dumps(projected)
    s=LiveService();s.signal_demo=recording
    try:
        assert s.state()['signal_demo'] is None
        assert s.state(operator=True)['signal_demo']['available']
    finally:s.store.close()


@pytest.mark.parametrize('change',['scope','normal_intervention','false_restoration','unknown_state','multiple_greens','bad_metric','huge_metric','missing_metric','restored_online'])
def test_invalid_simulation_records_fail_without_breaking_service(tmp_path,recorded,change):
    row=deepcopy(recorded)
    if change=='scope':row['scope']='CHENNAI_LIVE'
    elif change=='normal_intervention':row['normal']['intervention_count']=1
    elif change=='false_restoration':row['priority']['restoration_success']=False
    elif change=='unknown_state':row['priority']['controllers'][0]['state']='PHYSICAL_ACTIVE'
    elif change=='multiple_greens':
        event=next(e for c in row['priority']['controllers'] for e in c['events'] if e['state']=='SIMULATED_PRIORITY_ACTIVE')
        event['readback']['state']='G'*12
    elif change=='huge_metric':row['priority']['ambulance_travel_seconds']=10**1000
    elif change=='missing_metric':row['priority']['ambulance_travel_seconds']=None
    elif change=='restored_online':
        controller=next(c for c in row['priority']['controllers'] if c['restoration_verified'])
        controller['readback']['program']='online'
    else:row['priority']['ambulance_travel_seconds']=float('nan')
    assert SignalDemoRecording(write(tmp_path,row)).snapshot()['available'] is False


def test_missing_large_symlink_and_non_regular_records_are_unavailable(tmp_path,recorded):
    path=tmp_path/'absent';assert not SignalDemoRecording(path).snapshot()['available']
    path.write_bytes(b'x'*(MAX_BYTES+1));assert not SignalDemoRecording(path).snapshot()['available']
    target=write(tmp_path,recorded);link=tmp_path/'link';link.symlink_to(target)
    assert not SignalDemoRecording(link).snapshot()['available']
    import os
    fifo=tmp_path/'fifo';os.mkfifo(fifo)
    assert not SignalDemoRecording(fifo).snapshot()['available']
