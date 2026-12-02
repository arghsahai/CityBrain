"""Read-only safety contract for the isolated three-junction SUMO fixture.

This module validates and observes. It never issues signal interventions.
"""
import hashlib
import math
from pathlib import Path
import secrets
import subprocess
import xml.etree.ElementTree as ET

FIXTURE=Path(__file__).resolve().parents[2]/'simulation/priority_demo'
JUNCTIONS={'J1','J2','J3'}
MIN_GREEN=10
YELLOW=3
ALL_RED=1
MAX_PRIORITY=10
# Reviewed twelve-link foe matrix for this fixed, no-turnaround four-arm fixture.
FOES_SHA256='d683758e9b7638180bee2b5e2cd2f0d78b13577b473f1df27dc66e1a99b7285c'


class ContractError(ValueError):
    pass


def check(condition,message):
    if not condition:raise ContractError(message)


def safe_output(directory):
    target=Path(directory).resolve()
    check(not target.is_relative_to(Path(__file__).resolve().parents[2]),'Demo output must be outside the repository and historical evidence')
    return target


def build(directory):
    directory=safe_output(directory);directory.mkdir(parents=True,exist_ok=True)
    target=directory/'priority-demo.net.xml'
    check(not target.exists(),'Refusing to overwrite a generated network')
    subprocess.run(['netconvert','--node-files',str(FIXTURE/'demo.nod.xml'),'--edge-files',str(FIXTURE/'demo.edg.xml'),
        '--tls.default-type','static','--tls.green.time','15','--tls.yellow.time',str(YELLOW),
        '--tls.allred.time',str(ALL_RED),'--no-turnarounds','--output-file',str(target)],check=True,capture_output=True,timeout=30)
    return target


def validate(network):
    network=Path(network);root=ET.parse(network).getroot();programs=root.findall('tlLogic')
    check(len(programs)==3 and {t.get('id') for t in programs}==JUNCTIONS,'Expected isolated J1/J2/J3 programs only')
    result=[]
    for program in programs:
        key=program.get('id');check(program.get('type')=='static' and program.get('programID')=='0','Unreviewed program type or ID')
        junction=root.find(f"junction[@id='{key}']");check(junction is not None,'Missing controlled junction')
        connections=[c for c in root.findall('connection') if c.get('tl')==key]
        count=len(connections);indices=[int(c.get('linkIndex')) for c in connections]
        check(count==12 and sorted(indices)==list(range(count)),'Movement mapping must have twelve unique links')
        movements={int(c.get('linkIndex')):[c.get('from')+'_'+c.get('fromLane'),c.get('to')+'_'+c.get('toLane'),c.get('via')] for c in connections}
        requests=junction.findall('request')
        check(len(requests)==count and sorted(int(q.get('index')) for q in requests)==list(range(count)),'Missing conflict request mapping')
        foes={int(q.get('index')):q.get('foes','') for q in requests}
        check(all(len(bits)==count and set(bits)<={'0','1'} for bits in foes.values()),'Invalid conflict matrix')
        check(hashlib.sha256('\n'.join(foes[i] for i in range(count)).encode()).hexdigest()==FOES_SHA256,'Conflict matrix differs from reviewed isolated geometry')
        conflicts=lambda a,b:foes[a][count-1-b]=='1'
        check(all(not conflicts(i,i) and all(conflicts(i,j)==conflicts(j,i) for j in range(count)) for i in range(count)),'Conflict matrix must be symmetric without self conflicts')
        phases=[]
        for phase in program.findall('phase'):
            duration=float(phase.get('duration'));state=phase.get('state','')
            check(math.isfinite(duration) and duration>0 and len(state)==count and set(state)<={'r','G','g','y'},'Invalid phase state or duration')
            protected=[i for i,s in enumerate(state) if s=='G']
            check(all(not conflicts(i,j) for i in protected for j in protected),'Conflicting protected greens')
            phases.append(dict(duration=duration,state=state))
        check(len(phases)==6 and sum(any(c in 'Gg' for c in p['state']) for p in phases)==2,'Expected two normal greens with yellow and all-red clearance')
        for index,phase in enumerate(phases):
            state=phase['state']
            if any(c in 'Gg' for c in state):
                check(phase['duration']>=MIN_GREEN,'Minimum green violated')
                yellow=phases[(index+1)%len(phases)];red=phases[(index+2)%len(phases)]
                expected=''.join('y' if c in 'Gg' else 'r' for c in state)
                check(yellow['state']==expected and yellow['duration']>=YELLOW,'Yellow clearance violated')
                check(red['state']=='r'*count and red['duration']>=ALL_RED,'All-red clearance violated')
        # Proposed priority grants exactly one controlled movement. Other links,
        # including every foe, must remain red; no proposed state is actuated.
        priority={str(i):''.join('G' if j==i else 'r' for j in range(count)) for i in range(count)}
        result.append(dict(id=key,movements=movements,foes=foes,normal_phases=phases,proposed_single_movement_priority=priority))
    return dict(scope='ISOLATED_SUMO_ONLY',network_sha256=hashlib.sha256(network.read_bytes()).hexdigest(),
        source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in FIXTURE.glob('*.xml')},
        minimum_green_seconds=MIN_GREEN,yellow_seconds=YELLOW,all_red_seconds=ALL_RED,
        maximum_priority_seconds=MAX_PRIORITY,interventions_enabled=False,junctions=result)


def probe(network,contract,seconds=45):
    """Verify mapping and normal-program observations through actual TraCI."""
    import traci
    check(hashlib.sha256(Path(network).read_bytes()).hexdigest()==contract['network_sha256'],'Network changed after contract validation')
    check(type(seconds) is int and 1<=seconds<=120,'Probe duration out of bounds')
    label='priority-contract-'+secrets.token_hex(8);connection=None
    try:
        traci.start(['sumo','-n',str(network),'--no-step-log','true','--duration-log.disable','true'],label=label,doSwitch=False)
        connection=traci.getConnection(label)
        check(set(connection.trafficlight.getIDList())==JUNCTIONS,'Runtime junction mapping differs')
        for junction in contract['junctions']:
            key=junction['id'];actual=connection.trafficlight.getControlledLinks(key)
            check(len(actual)==len(junction['movements']),'Runtime movement count differs')
            for index,links in enumerate(actual):
                check(len(links)==1 and list(links[0])==junction['movements'][index],'Runtime controlled link differs')
            programs=connection.trafficlight.getAllProgramLogics(key)
            check(len(programs)==1,'Unexpected runtime program')
            actual_phases=[dict(duration=p.duration,state=p.state) for p in programs[0].phases]
            check(actual_phases==junction['normal_phases'],'Runtime phases differ')
        seen={key:set() for key in JUNCTIONS};seen_phases={key:set() for key in JUNCTIONS}
        for _ in range(seconds):
            connection.simulationStep()
            for junction in contract['junctions']:
                key=junction['id'];phase=connection.trafficlight.getPhase(key);state=connection.trafficlight.getRedYellowGreenState(key)
                check(state==junction['normal_phases'][phase]['state'],'Normal program read-back differs')
                seen[key].add(state);seen_phases[key].add(phase)
        return dict(source='ACTUAL_ISOLATED_SUMO_TRACI',state='NORMAL',observed_seconds=seconds,
            observed_states={k:sorted(v) for k,v in seen.items()},observed_phases={k:sorted(v) for k,v in seen_phases.items()},signal_interventions=0,
            controller_implemented=False,restoration_tested=False,matched_priority_comparison_performed=False)
    finally:
        if connection is not None:connection.close()
