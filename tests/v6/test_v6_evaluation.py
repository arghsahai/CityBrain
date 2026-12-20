import pytest
from tools.evaluate_v6 import metrics, run


def test_metrics_require_completed_real_trips(tmp_path):
    path=tmp_path/'malformed.xml'
    path.write_text('<tripinfos><tripinfo id="one" arrival="-1"/></tripinfos>')
    with pytest.raises(ValueError,match='Both measured'):
        metrics(path)


def test_matched_normal_arms_have_common_inputs_and_real_readback():
    a=run('A','normal',42)
    integrated=run('V6','normal',42)
    baseline=a['metrics']
    row=integrated['metrics']
    assert baseline['response_s']==row['response_s']>0
    assert baseline['facility']==row['facility']=='TEST Trauma B'
    assert baseline['unsuitable_first_choice']==1 and not row['unsuitable_first_choice']
    assert not baseline['grants'] and row['grants']==row['restored']==row['passages']==1
    assert not a['junction_samples']
    exit_sample=integrated['junction_samples'][-1]
    assert exit_sample['mode']=='PRIORITY' and exit_sample['on_expected_exit']
    for result in (a,integrated):
        m=result['metrics']
        assert len(result['ambulance_trips'])==2 and len(result['decision_ms'])>=8
        assert m['distance_m']>0 and m['background_loss_s']>0
        assert m['booking_conflicts']==m['conflict_steps']==0


def test_queue_late_exit_does_not_inflate_confirmed_passages():
    result = run('V6', 'queue', 44)
    row = result['metrics']
    assert row['grants'] == row['restored'] == 1 and row['passages'] == 0
    samples = result['junction_samples']
    start = next(s for s in samples if s['mode'] == 'PRIORITY')
    end = next(s for s in samples if s['mode'] == 'RETURN_YELLOW')
    assert start['vehicles_ahead'] > end['vehicles_ahead'] > 0
    assert start['distance_m'] > end['distance_m'] > 0
    restored = next(e['time'] for e in result['signal_events'] if e['event'] == 'RESTORED')
    assert samples[-1]['on_expected_exit'] and samples[-1]['mode'] == 'NORMAL'
    assert samples[-1]['time'] > restored
    assert all(not s['on_expected_exit'] for s in samples[:-1])
