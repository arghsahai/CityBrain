"""Owned-process, isolated SUMO demonstration. Never connects to an external host."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import secrets
import time
import xml.etree.ElementTree as ET
from citybrain.agents.signal_agent import SignalAgent
from .contract import build,validate,check,JUNCTIONS,safe_output
from .controller import PriorityController

AMBULANCE='TEST-AMBULANCE'
ROUTE=['W_J1','J1_J2','J2_J3','J3_E']


class SimulationIO:
    def __init__(self,connection,key,inject_failure=False,failure_at=None):
        self.connection=connection;self.key=key;self.inject_failure=inject_failure;self.failure_at=failure_at;self.written=False
    def read(self):
        if self.written and (self.inject_failure or self.failure_at is not None and self.connection.simulation.getTime()>=self.failure_at):raise ConnectionError('INJECTED_SIMULATION_READBACK_FAILURE')
        tls=self.connection.trafficlight
        return dict(program=tls.getProgram(self.key),phase=tls.getPhase(self.key),
            state=tls.getRedYellowGreenState(self.key),next_switch=tls.getNextSwitch(self.key))
    def write(self,state):
        self.connection.trafficlight.setRedYellowGreenState(self.key,state);self.written=True
    def restore(self,phase,remaining):
        tls=self.connection.trafficlight;tls.setProgram(self.key,'0');tls.setPhase(self.key,phase);tls.setPhaseDuration(self.key,remaining)


def verify_runtime(connection,contract):
    check(set(connection.trafficlight.getIDList())==JUNCTIONS,'Unexpected runtime signal set')
    for spec in contract['junctions']:
        links=connection.trafficlight.getControlledLinks(spec['id'])
        check(len(links)==len(spec['movements']),'Runtime link count mismatch')
        for index,group in enumerate(links):check(len(group)==1 and list(group[0])==spec['movements'][index],'Runtime movement mapping mismatch')
        programs=connection.trafficlight.getAllProgramLogics(spec['id'])
        check(len(programs)==1 and programs[0].programID=='0','Unreviewed runtime programs')
        check([dict(state=p.state,duration=p.duration) for p in programs[0].phases]==spec['normal_phases'],'Runtime phase mismatch')


def demand(path):
    root=ET.Element('routes')
    ET.SubElement(root,'vType',id='test-ambulance',vClass='emergency',accel='2.6',decel='4.5',sigma='0',speedFactor='1',length='5',maxSpeed='13.89')
    ET.SubElement(root,'vType',id='background',vClass='passenger',sigma='0.5',speedFactor='1',length='5',maxSpeed='13.89')
    ET.SubElement(root,'route',id='corridor',edges=' '.join(ROUTE))
    for i in (1,2,3):
        for d,end in [('N','S'),('S','N')]:ET.SubElement(root,'route',id=f'{d}{i}',edges=f'{d}{i}_J{i} J{i}_{end}{i}')
    ET.SubElement(root,'vehicle',id=AMBULANCE,type='test-ambulance',route='corridor',depart='0',departSpeed='max')
    for departure in range(0,120,8):
        for i in (1,2,3):
            for d in ('N','S'):ET.SubElement(root,'vehicle',id=f'background-{d}{i}-{departure}',type='background',route=f'{d}{i}',depart=str(departure),departSpeed='max')
    ET.ElementTree(root).write(path,encoding='unicode',xml_declaration=True)


def observation(connection,spec,owned=None):
    if AMBULANCE not in connection.vehicle.getIDList():return None
    vehicle=connection.vehicle;route=list(vehicle.getRoute(AMBULANCE));lane=vehicle.getLaneID(AMBULANCE);road=vehicle.getRoadID(AMBULANCE)
    if owned:
        index=owned['movement'];movement=spec['movements'][index]
        if lane==movement[1]:stage='PASSED'
        elif road.startswith(':'+spec['id']+'_'):stage='INTERNAL'
        elif lane==movement[0]:stage='APPROACH'
        else:stage='UNOBSERVED'
        return dict(owned,route=route,stage=stage)
    next_tls=next((row for row in vehicle.getNextTLS(AMBULANCE) if row[0]==spec['id'] and 0<=row[2]<=80),None)
    if next_tls is None:return None
    _,index,distance,state=next_tls;movement=spec['movements'].get(index)
    if not movement or lane!=movement[0]:return None
    position=vehicle.getRouteIndex(AMBULANCE)
    if position+1>=len(route) or route[position]!=movement[0].rsplit('_',1)[0] or route[position+1]!=movement[1].rsplit('_',1)[0]:return None
    return dict(vehicle=AMBULANCE,route=route,junction=spec['id'],movement=index,
        incoming=movement[0],outgoing=movement[1],distance=distance,stage='APPROACH',signal=state)


def run_arm(directory,network,contract,routes,priority=False,seed=17,route_change=False,pace=0,inject_readback_failure=False,remove_vehicle_at=None,route_change_on_grant=False,readback_failure_at=None):
    import traci
    directory=safe_output(directory);directory.mkdir(parents=True,exist_ok=False)
    check(hashlib.sha256(Path(network).read_bytes()).hexdigest()==contract['network_sha256'],'Network changed after validation')
    check(0<=pace<=0.5,'Invalid pacing')
    label='priority-demo-'+secrets.token_hex(8);connection=None;controllers={};failed=False
    advisory=SignalAgent().recommend(ROUTE,{'roads':{edge:dict(to=edge.split('_')[-1]) for edge in ROUTE}})
    advised={r.target for r in advisory.recommendations if r.action=='REQUEST_SIGNAL_PRIORITY'}
    metric={key:dict(approach_time=None,passage_time=None,stopped_seconds=0) for key in JUNCTIONS};tracking={}
    teleports=set();arrived=set();terminal=None;route_changed=False;playback=[]
    try:
        traci.start(['sumo','-n',str(network),'-r',str(routes),'--seed',str(seed),'--step-length','1',
            '--no-step-log','true','--duration-log.disable','true','--tripinfo-output',str(directory/'tripinfo.xml')],label=label,doSwitch=False)
        connection=traci.getConnection(label);verify_runtime(connection,contract)
        if priority:controllers={spec['id']:PriorityController(spec,SimulationIO(connection,spec['id'],inject_failure=inject_readback_failure and spec['id']=='J1',failure_at=readback_failure_at if spec['id']=='J1' else None)) for spec in contract['junctions']}
        with (directory/'telemetry.jsonl').open('x') as telemetry:
            for step in range(400):
                now=connection.simulation.getTime()
                if remove_vehicle_at is not None and now==remove_vehicle_at and AMBULANCE in connection.vehicle.getIDList():connection.vehicle.remove(AMBULANCE)
                if route_change and now==12 and AMBULANCE in connection.vehicle.getIDList():
                    check(connection.vehicle.getRoadID(AMBULANCE)=='W_J1','Route-change scenario moved beyond reviewed approach')
                    connection.vehicle.setRoute(AMBULANCE,['W_J1','J1_N1'])
                vehicle=connection.vehicle
                pose=dict(coordinates=list(vehicle.getPosition(AMBULANCE)),speed_mps=vehicle.getSpeed(AMBULANCE)) if AMBULANCE in vehicle.getIDList() else None
                for spec in contract['junctions']:
                    key=spec['id'];controller=controllers.get(key)
                    sampled=observation(connection,spec,tracking.get(key))
                    if sampled and key not in tracking:tracking[key]=sampled.copy();metric[key]['approach_time']=now
                    if sampled and sampled['stage']=='PASSED' and metric[key]['passage_time'] is None:metric[key]['passage_time']=now
                    if sampled and sampled['stage']=='APPROACH' and connection.vehicle.getSpeed(AMBULANCE)<0.1:metric[key]['stopped_seconds']+=1
                    if controller:
                        owned=controller.request if controller.state not in {'NORMAL','RESTORED'} else None
                        request=observation(connection,spec,owned)
                        if not owned and request and (key not in advised or request.get('signal') not in {'r','y'}):request=None
                        controller.tick(now,request)
                        if controller.state=='FAILED_SAFE':
                            # A terminal failure aborts this owned process immediately:
                            # no later controller may write and no simulation step follows.
                            failed=True;break
                        if route_change_on_grant and not route_changed and key=='J1' and controller.state=='SIMULATED_PRIORITY_ACTIVE':
                            # Inject immediately after activation, before advancing SUMO into
                            # the junction. Never ask for an impossible mid-junction turn.
                            check(connection.vehicle.getRoadID(AMBULANCE)=='W_J1','Active-change injection left reviewed approach')
                            connection.vehicle.setRoute(AMBULANCE,['W_J1','J1_N1']);route_changed=True
                frame=dict(schema=1,source='ACTUAL_ISOLATED_SUMO_TRACI',scope='ISOLATED_SUMO_ONLY',arm='priority' if priority else 'normal',
                    network_sha256=contract['network_sha256'],simulation_time=now,ambulance=pose,
                    junctions=[c.telemetry() for c in controllers.values()] if priority else [dict(junction=k,state='NORMAL',source='ISOLATED_SUMO_CONTROLLER',interventions=0,restoration_verified=False,events=[],readback=SimulationIO(connection,k).read(),readback_time=now) for k in sorted(JUNCTIONS)])
                playback.append(dict(time=now,ambulance=pose,junctions=[dict(
                    **{key:row.get(key) for key in ('junction','state','readback','readback_time')},
                    reason=row['events'][-1]['reason'] if row['events'] and row['events'][-1]['state']==row['state'] else row.get('reason')) for row in frame['junctions']]))
                telemetry.write(json.dumps(frame,allow_nan=False)+'\n');telemetry.flush()
                if failed:terminal='FAILED_SAFE';break
                if step>0 and connection.simulation.getMinExpectedNumber()==0 and all(c.state in {'NORMAL','RESTORED'} for c in controllers.values()):
                    terminal='COMPLETED';break
                connection.simulationStep()
                arrived.update(connection.simulation.getArrivedIDList());teleports.update(connection.simulation.getStartingTeleportIDList())
                if pace:time.sleep(pace)
            else:terminal='TIME_LIMIT'
    finally:
        if connection is not None:connection.close()
    trips={row.get('id'):row.attrib for row in ET.parse(directory/'tripinfo.xml').getroot().findall('tripinfo')}
    ambulance=trips.get(AMBULANCE);background=[row for key,row in trips.items() if key!=AMBULANCE]
    result=dict(source='ACTUAL_ISOLATED_SUMO_TRACI',arm='priority' if priority else 'normal',seed=seed,terminal=terminal,
        ambulance_arrived=AMBULANCE in arrived and AMBULANCE not in teleports,teleports=sorted(teleports),
        ambulance_travel_seconds=float(ambulance['duration']) if ambulance else None,
        ambulance_stopped_seconds=sum(r['stopped_seconds'] for r in metric.values()),junction_metrics=metric,
        intervention_count=sum(c.interventions for c in controllers.values()),
        restoration_required=any(c.snapshot is not None for c in controllers.values()),
        restoration_success=not failed and all(c.snapshot is None or c.state=='RESTORED' and c.restore_verified for c in controllers.values()),
        background_expected=90,background_completed=len(background),
        background_mean_time_loss_seconds=sum(float(r['timeLoss']) for r in background)/len(background) if background else None,
        frames=playback,controllers=[c.telemetry() for c in controllers.values()],agent_advisory=asdict(advisory),
        simulation_aborted_on_failure=failed,route_change_scenario=route_change,injected_readback_failure=inject_readback_failure,removed_vehicle_at=remove_vehicle_at,route_change_on_grant=route_change_on_grant,readback_failure_at=readback_failure_at)
    (directory/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    return result


def matched_demo(directory,seed=17,pace=0,scenario='matched'):
    check(scenario in {'matched','route-change','readback-failure'},'Unknown isolated scenario')
    directory=safe_output(directory);directory.mkdir(parents=True,exist_ok=False)
    network=build(directory);contract=validate(network);routes=directory/'demand.rou.xml';demand(routes)
    normal=run_arm(directory/'normal',network,contract,routes,seed=seed)
    priority=run_arm(directory/'priority',network,contract,routes,priority=True,seed=seed,pace=pace,
        route_change_on_grant=scenario=='route-change',readback_failure_at=15 if scenario=='readback-failure' else None)
    valid=scenario=='matched' and all(r['terminal']=='COMPLETED' and r['ambulance_arrived'] and not r['teleports'] and r['background_completed']==r['background_expected'] for r in (normal,priority)) and priority['restoration_success']
    import sumolib
    net=sumolib.net.readNet(str(network))
    geometry=dict(units='SIMULATION_METRES',bounds=list(net.getBoundary()),roads=[list(map(list,e.getShape())) for e in net.getEdges()],junctions=[dict(id=key,coordinates=list(net.getNode(key).getCoord())) for key in sorted(JUNCTIONS)])
    result=dict(schema=1,geometry=geometry,source='ACTUAL_ISOLATED_SUMO_TRACI',scope='ISOLATED_SUMO_ONLY',
        network_sha256=contract['network_sha256'],demand_sha256=hashlib.sha256(routes.read_bytes()).hexdigest(),
        matched_seed=seed,scenario=scenario,valid_comparison=valid,normal=normal,priority=priority,
        travel_difference_seconds=(normal['ambulance_travel_seconds']-priority['ambulance_travel_seconds']) if valid else None,
        warning='One synthetic matched pair, not Chennai/field evidence. No universal benefit or zero-stop guarantee.' if scenario=='matched' else 'Actual isolated fault/cancellation recording; not a comparable performance pair, live control or field evidence.')
    (directory/'comparison.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    return result
