from citybrain.signal_priority.demo import matched_demo,run_arm,demand
from citybrain.signal_priority.contract import build,validate


def test_matched_actual_sumo_priority_and_restoration(tmp_path):
    result=matched_demo(tmp_path/'matched')
    assert result['valid_comparison']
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
