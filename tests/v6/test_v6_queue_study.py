import pytest

from tools.study_v6_queue import classify, compare, eligibility


def test_discharge_budget_never_overrides_blockage_or_late_approach():
    assert eligibility(4, [2, 2.5, 2], 12, False) == ('eligible', 2)
    assert eligibility(4, [2.5, 2, 3], 12, False) == ('decline', 2.5)
    assert eligibility(5, [], 12, False) == ('decline', 2)
    assert eligibility(0, [], 17, False)[0] == 'defer'
    assert eligibility(0, [], 8, True)[0] == 'defer'


def test_restoration_is_not_passage_and_late_exits_are_separate():
    def trace(extra=()):
        events = [('CLEARING',0), ('ALL_RED',5), ('PRIORITY',7), *extra,
                  ('RETURN_YELLOW',17), ('RETURN_RED',22), ('RESTORED',24)]
        return [dict(event=e,time=t) for e,t in sorted(events, key=lambda pair: pair[1])]
    assert classify(trace()) == ['ineffective']
    assert classify(trace([('PASSED',16)])) == ['successful']
    assert classify(trace([('PASSED',18)])) == ['ineffective']
    assert classify(trace([('CANCELLED',13)])) == ['aborted']
    with pytest.raises(RuntimeError, match='Restoration missing'):
        classify(trace()[:-1])
    short = trace()
    short[1]['time'] = 4
    with pytest.raises(RuntimeError, match='Short yellow'):
        classify(short)


def test_owned_pair_rejects_infeasible_queue_before_interruption():
    row, pair = compare('pilot', 'queue', 43)
    assert row['existing'] == 'ineffective' and row['candidate'] == 'no request'
    assert pair['existing']['grant_checks'] == 1
    assert pair['candidate']['eligibility'][-1]['choice'] == 'decline'
    assert pair['candidate']['eligibility'][-1]['headways_s']
    assert not pair['candidate']['signal_events']
    assert row['ambulance_s_saved'] < 0 and row['extra_background_s'] < 0
