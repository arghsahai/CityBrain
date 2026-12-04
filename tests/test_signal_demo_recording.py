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


def test_actual_motion_projection_has_bounded_recorded_geometry_and_samples(tmp_path,recorded):
    projected=SignalDemoRecording(write(tmp_path,recorded)).snapshot()
    assert projected['available']
    replay=projected['replay'];assert replay['geometry']['units']=='SIMULATION_METRES'
    for name in ('normal','priority'):
        frames=replay['arms'][name];assert 1<len(frames)<=400
        poses=[f['ambulance']['coordinates'] for f in frames if f['ambulance']]
        assert len(poses)>10 and poses[0]!=poses[-1]
        assert all(a['time']<b['time'] for a,b in zip(frames,frames[1:]))
    assert any(j['state']=='SIMULATED_PRIORITY_ACTIVE' for f in replay['arms']['priority'] for j in f['junctions'])
    assert all(j['state']=='NORMAL' for f in replay['arms']['normal'] for j in f['junctions'])


@pytest.mark.parametrize('change',['time_order','outside','frame_limit','physical_units','normal_grant','false_frame_restoration','replay_secret'])
def test_replay_validation_and_minimal_projection(tmp_path,recorded,change):
    row=deepcopy(recorded)
    if change=='time_order':row['priority']['frames'][1]['time']=row['priority']['frames'][0]['time']
    elif change=='outside':next(f for f in row['priority']['frames'] if f['ambulance'])['ambulance']['coordinates']=[9999,9999]
    elif change=='frame_limit':row['priority']['frames']=[row['priority']['frames'][0]]*401
    elif change=='physical_units':row['geometry']['units']='WGS84_PHYSICAL_TRAFFIC'
    elif change=='false_frame_restoration':row['priority']['frames'][0]['junctions'][0].update(state='RESTORED',readback=None)
    elif change=='normal_grant':row['normal']['frames'][0]['junctions'][0]['state']='SIMULATED_PRIORITY_ACTIVE'
    else:row['priority']['frames'][0]['credential']='PRIVATE-DO-NOT-RETURN'
    projected=SignalDemoRecording(write(tmp_path,row)).snapshot()
    if change=='replay_secret':assert projected['available'] and 'PRIVATE-DO-NOT-RETURN' not in json.dumps(projected)
    else:assert not projected['available']
    if change=='outside':
        next(f for f in row['priority']['frames'] if f['ambulance'])['ambulance']['coordinates']=[10**1000,10**1000]
        assert not SignalDemoRecording(write(tmp_path,row)).snapshot()['available']


def test_legacy_comparison_without_frames_retains_metrics(tmp_path,recorded):
    row=deepcopy(recorded);row.pop('geometry')
    for name in ('normal','priority'):row[name].pop('frames')
    projected=SignalDemoRecording(write(tmp_path,row)).snapshot()
    assert projected['available'] and projected['replay'] is None


def test_disposable_launcher_can_load_readonly_actual_recording(tmp_path,recorded):
    from citybrain.live.test_launcher import DemoSession
    recording=write(tmp_path,recorded)
    with DemoSession(0,parent=tmp_path,recording=recording) as demo:
        public=demo.service.state()['signal_demo'];private=demo.service.state(operator=True)['signal_demo']
        assert public is None and private['available'] and private['replay']
        assert private['source']=='DECLARED_LOCAL_SIMULATION_REPLAY'
    assert recording.exists()  # Launcher owns its session, not the supplied recording.
