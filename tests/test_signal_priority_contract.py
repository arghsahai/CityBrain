import xml.etree.ElementTree as ET
import pytest
from citybrain.signal_priority.contract import build,validate,probe,ContractError


@pytest.fixture
def network(tmp_path):return build(tmp_path)


def test_isolated_contract_and_actual_traci_readback(network):
    contract=validate(network)
    assert len(contract['junctions'])==3 and not contract['interventions_enabled']
    for junction in contract['junctions']:
        assert len(junction['movements'])==12
        assert all(state.count('G')==1 and state.count('r')==11 for state in junction['proposed_single_movement_priority'].values())
    observed=probe(network,contract)
    assert observed['signal_interventions']==0 and observed['state']=='NORMAL'
    assert all(len(states)==5 for states in observed['observed_states'].values())
    assert all(phases==list(range(6)) for phases in observed['observed_phases'].values())
    assert not observed['restoration_tested']


@pytest.mark.parametrize('change',['green','yellow','allred','movement','foes','program'])
def test_contract_rejects_unreviewed_or_unsafe_network_changes(network,change):
    tree=ET.parse(network);root=tree.getroot();program=root.find('tlLogic');phases=program.findall('phase')
    if change=='green':phases[0].set('duration','1')
    elif change=='yellow':phases[1].set('duration','1')
    elif change=='allred':phases[2].set('state','G'+'r'*11)
    elif change=='movement':next(c for c in root.findall('connection') if c.get('tl')==program.get('id')).set('linkIndex','99')
    elif change=='foes':root.find("junction[@id='J1']/request").set('foes','1'*12)
    else:program.set('type','actuated')
    tree.write(network)
    with pytest.raises(ContractError):validate(network)


def test_probe_refuses_changed_network_without_launching_sumo(network):
    contract=validate(network);network.write_text(network.read_text()+'\n')
    with pytest.raises(ContractError,match='changed after'):probe(network,contract)


def test_demo_output_cannot_write_inside_repository():
    from citybrain.signal_priority.contract import FIXTURE
    with pytest.raises(ContractError,match='outside the repository'):build(FIXTURE/'generated-test-output')
    assert not (FIXTURE/'generated-test-output').exists()
