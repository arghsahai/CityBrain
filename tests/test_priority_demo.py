import math
import pytest
from citybrain.signal_priority.demo import matched_demo,run_arm,demand
from citybrain.signal_priority.contract import build,validate


@pytest.mark.parametrize('seed',[17,1,42])
def test_matched_actual_sumo_priority_and_restoration(tmp_path,seed):
    result=matched_demo(tmp_path/'matched',seed=seed)
    assert result['valid_comparison']
    assert result['normal']['seed']==result['priority']['seed']==seed
    assert all(math.isfinite(result[arm]['background_mean_time_loss_seconds']) for arm in ('normal','priority'))
    assert result['normal']['intervention_count']==0
    assert result['priority']['intervention_count']>0
    assert result['priority']['restoration_success'] and result['priority']['ambulance_arrived']
    assert result['normal']['background_completed']==result['priority']['background_completed']==90
    assert all(c['state'] in {'NORMAL','RESTORED'} for c in result['priority']['controllers'])
    states={e['state'] for c in result['priority']['controllers'] for e in c['events']}
    assert {'CLEARANCE','SIMULATED_PRIORITY_ACTIVE','RESTORING','RESTORED'}<=states
    assert result['priority']['agent_advisory']['advisory_only'] is True


def test_actual_route_change_cancels_before_grant(tmp_path):
    network=build(tmp_path);contract=validate(network);routes=tmp_path/'demand.rou.xml';demand(routes)
    result=run_arm(tmp_path/'cancel',network,contract,routes,priority=True,route_change=True)
    assert result['terminal']=='COMPLETED' and result['ambulance_arrived']
    assert result['restoration_success']
    assert any(e['reason']=='ROUTE_CHANGED_OR_VEHICLE_UNOBSERVED' for c in result['controllers'] for e in c['events'])


def test_actual_readback_failure_aborts_without_restoration_claim(tmp_path):
    network=build(tmp_path);contract=validate(network);routes=tmp_path/'demand.rou.xml';demand(routes)
    result=run_arm(tmp_path/'failure',network,contract,routes,priority=True,inject_readback_failure=True)
    assert result['terminal']=='FAILED_SAFE' and result['simulation_aborted_on_failure']
    assert not result['restoration_success'] and not result['ambulance_arrived']
    assert any(c['state']=='FAILED_SAFE' and not c['restoration_verified'] for c in result['controllers'])


def test_unobserved_vehicle_is_not_passage_or_success(tmp_path):
    network=build(tmp_path);contract=validate(network);routes=tmp_path/'demand.rou.xml';demand(routes)
    result=run_arm(tmp_path/'disappearance',network,contract,routes,priority=True,remove_vehicle_at=16)
    assert result['terminal']=='COMPLETED' and not result['ambulance_arrived']
    assert result['restoration_success']
    first=next(c for c in result['controllers'] if c['junction']=='J1')
    assert first['reason']=='ROUTE_CHANGED_OR_VEHICLE_UNOBSERVED'
    assert not any(e['reason']=='PASSAGE_OBSERVED_ON_EXPECTED_OUTGOING_LANE' for e in first['events'])


def test_actual_route_change_during_active_grant_clears_before_restoration(tmp_path):
    network=build(tmp_path);contract=validate(network);routes=tmp_path/'demand.rou.xml';demand(routes)
    result=run_arm(tmp_path/'active-cancel',network,contract,routes,priority=True,route_change_on_grant=True)
    first=next(c for c in result['controllers'] if c['junction']=='J1')
    assert result['terminal']=='COMPLETED' and result['ambulance_arrived'] and result['restoration_success']
    assert first['interventions']==1 and first['restoration_verified']
    states={e['state']:e for e in first['events']}
    assert states['SIMULATED_PRIORITY_ACTIVE']['time']==14
    assert states['RESTORING']['time']==24 and states['RESTORED']['time']==28
    assert states['RESTORING']['reason']=='ROUTE_CHANGED_OR_VEHICLE_UNOBSERVED'
    assert first['readback']['program']=='0'


def test_actual_active_grant_readback_failure_stops_owned_simulation(tmp_path):
    network=build(tmp_path);contract=validate(network);routes=tmp_path/'demand.rou.xml';demand(routes)
    result=run_arm(tmp_path/'active-failure',network,contract,routes,priority=True,readback_failure_at=15)
    first=next(c for c in result['controllers'] if c['junction']=='J1')
    assert first['interventions']==1
    assert result['terminal']=='FAILED_SAFE' and result['simulation_aborted_on_failure']
    assert not result['restoration_success'] and not result['ambulance_arrived']
    assert first['state']=='FAILED_SAFE' and not first['restoration_verified']
    assert any(e['state']=='SIMULATED_PRIORITY_ACTIVE' for e in first['events'])
    assert not any(e['state']=='RESTORED' for e in first['events'])


def test_failed_controller_stops_later_controllers_in_same_step(tmp_path,monkeypatch):
    from citybrain.signal_priority.controller import PriorityController
    original=PriorityController.tick
    calls=[];failed=[]
    def tracked(self,now,request):
        assert not failed, 'Controller tick after terminal failure'
        calls.append(now)
        result=original(self,now,request)
        if self.state=='FAILED_SAFE':failed.append(now)
        return result
    monkeypatch.setattr(PriorityController,'tick',tracked)
    network=build(tmp_path);contract=validate(network);routes=tmp_path/'demand.rou.xml';demand(routes)
    result=run_arm(tmp_path/'cross-controller-failure',network,contract,routes,priority=True,readback_failure_at=15)
    assert failed==[15] and max(calls)==15
    assert result['terminal']=='FAILED_SAFE' and result['simulation_aborted_on_failure']
    assert not result['restoration_success']
    import json
    frames=[json.loads(line) for line in (tmp_path/'cross-controller-failure/telemetry.jsonl').read_text().splitlines()]
    assert frames[-1]['simulation_time']==15


@pytest.mark.parametrize('flags',[[],['--matched-demo'],['--enable-simulated-priority']])
def test_diagnostic_cli_requires_paired_explicit_flags(tmp_path,monkeypatch,flags):
    import sys
    from citybrain.signal_priority.__main__ import main
    target=tmp_path/'not-created'
    monkeypatch.setattr(sys,'argv',['signal-priority','--output',str(target),'--scenario','readback-failure',*flags])
    with pytest.raises(SystemExit) as error:main()
    assert error.value.code==2 and not target.exists()
