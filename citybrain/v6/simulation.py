"""Own exactly one disposable SUMO process; reviewed opt-in TEST corridor, no external TraCI connection."""
import secrets,threading,json
from . import demand
from .corridor import Corridor
from citybrain.live.guidance import heading,maneuver
from pathlib import Path
from citybrain.chennai.network import NET,PILOT

class Simulation:
    def __init__(self,coordinator,directory,speed=5,traffic=None,priority=False,seed=42,record_trips=False,dynamic=True):
        if not .1<=speed<=20:raise ValueError('Simulation speed must be .1–20')
        if traffic is not None and traffic not in demand.PERIOD or priority and not traffic:
            raise ValueError('Choose a TEST traffic scenario for priority')
        self.traffic=traffic
        self.priority=priority
        self.seed=seed
        self.record_trips=record_trips
        self.dynamic=dynamic
        self.corridor=None
        self.observed={}
        self.c=coordinator;self.directory=Path(directory);self.speed=speed;self.connection=None;self.thread=None;self.stopping=threading.Event();self.active={};self.terminal=False;self.log=None
    def start(self,background=True):
        import traci
        routes=self.directory/'v6.rou.xml';routes.write_text('<routes><vType id="v6-ambulance" vClass="passenger" sigma="0" speedFactor="1" length="5"/>'+demand.flows(self.traffic)+'</routes>')
        label='v6-'+secrets.token_hex(8)
        self.log=open(self.directory/'sumo.log','w')
        metrics=['--tripinfo-output',str(self.directory/'trips.xml'),'--tripinfo-output.write-unfinished','true'] if self.record_trips else []
        traci.start(['sumo',*metrics,'--seed',str(self.seed),'-n',str(NET),'-r',str(routes),'--step-length','.5','--no-step-log','true','--duration-log.disable','true','--time-to-teleport','-1','--no-warnings','true'],label=label,doSwitch=False,stdout=self.log)
        self.connection=traci.getConnection(label)
        if self.traffic:
            try:
                self.corridor=Corridor(self.connection,self.priority)
            except Exception:
                self.close()
                raise
            base=self.c.costs
            self.c.costs=lambda:{**self.observed,**base()}
            roads=next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()))
            def snap(i,fraction):
                return self.c.graph.snap(self.c.graph.point_at(roads[i],fraction),roads[i])
            with self.c.change():
                self.c.state['scenario']=self.traffic
                self.c.example=self.c.graph.point_at(roads[31],.6)
                for a in self.c.state['fleet'].values():
                    a['position']=snap(27,a['position']['fraction'])
                for f,i in zip(self.c.state['facilities'].values(),(33,38,40)):
                    f['position']=snap(i,.6)
        with self.c.change():self.c.state.update(simulation='RUNNING',simulation_speed=self.speed);self.c.emit('SIMULATION_STARTED',source='OWNED_SUMO',speed=self.speed)
        if background:
            self.thread=threading.Thread(target=self.run,daemon=True);self.thread.start()
    def run(self):
        while not self.stopping.is_set() and not self.terminal:
            self.tick();self.stopping.wait(.5/self.speed)
    def tick(self):
        if self.terminal or self.stopping.is_set():return
        try:
            with self.c.change():
                if self.c.state['simulation']!='RUNNING':return
                conn=self.connection
                # A hard road closure also applies in fixed-cost comparison arms.
                costs=self.c.costs()
                if any(row.get('blocked') for row in costs.values()):
                    for key,tracking in self.active.items():
                        demand.check_closures(self.c,conn,self.c.state['missions'][key],tracking,self.corridor,costs)
                for m in self.c.state['missions'].values():
                    if m['state']=='STARTING' and m['id'] not in self.active:
                        a=self.c.state['fleet'][m['ambulance']];path=m['route']['route'];route_id=m['id']+'-'+m.get('leg','incident')
                        diverted=any(costs.get(edge,{}).get('blocked') for edge in path)
                        if diverted:
                            m['route']=self.c.graph.route(a['position'],m['end'],costs)
                            path=m['route']['route']
                        conn.route.add(route_id,path)
                        conn.vehicle.add(m['id'],route_id,typeID='v6-ambulance',depart='now',departPos=str(a['position']['fraction']*self.c.graph.edges[path[0]]['length']),arrivalPos=str(m['end']['fraction']*self.c.graph.edges[path[-1]]['length']),arrivalSpeed='0')
                        self.active[m['id']]=dict(inserted=self.c.state['time'],observed=False,diverted=diverted)
                conn.simulationStep();self.c.state['time']=conn.simulation.getTime()
                if conn.simulation.getStartingTeleportIDList() or conn.simulation.getEndingTeleportIDList():raise RuntimeError('Teleport invalidates execution')
                present=set(conn.vehicle.getIDList());arrived=set(conn.simulation.getArrivedIDList())
                if self.traffic:
                    self.observed,self.c.state['traffic']=demand.observe(conn,self.c.graph,self.c.state['time'])
                for key,tracking in list(self.active.items()):
                    m=self.c.state['missions'][key];a=self.c.state['fleet'][m['ambulance']]
                    if key in present:
                        observed=list(conn.vehicle.getRoute(key))
                        if observed!=m['route']['route']:raise RuntimeError('Route read-back mismatch')
                        if not tracking['observed']:
                            tracking['observed']=True;m.update(state='EN_ROUTE',route_verified=True);self.c.emit('ROUTE_ASSIGNED',mission=key,verification='EXACT_SUMO_READBACK')
                            if tracking['diverted']:
                                demand.record_diversion(self.c,m)
                        xy=conn.vehicle.getPosition(key);point=list(self.c.graph.net.convertXY2LonLat(*xy));road=conn.vehicle.getRoadID(key);index=conn.vehicle.getRouteIndex(key)
                        a.update(position=dict(coordinates=point,edge=road),source='ACTUAL_SUMO',speed_mps=conn.vehicle.getSpeed(key),measured_at=self.c.state['time'])
                        if self.dynamic and (not self.corridor or not self.corridor.owner or self.corridor.owner['key']!=key):
                            demand.reassess(self.c,conn,m,road,index)
                            index=conn.vehicle.getRouteIndex(key)
                        distance=conn.vehicle.getDrivingDistance(key,m['route']['route'][-1],m['end']['fraction']*self.c.graph.edges[m['end']['edge']]['length'])
                        if distance<0:raise RuntimeError('Unreachable physical route endpoint')
                        total=sum(x['distance_m'] for x in m['route']['components']);m['remaining_distance']=distance;m['remaining_eta']=distance*m['route']['eta_seconds']/max(total,.01)
                        edge=m['route']['route'][max(0,index)];name=self.c.graph.edges[edge]['name'];m['instruction']='Continue along '+(name if name!=edge else 'the mapped TEST road')
                        if index+1<len(m['route']['route']):
                            following=self.c.graph.edges[m['route']['route'][index+1]];a_points=self.c.graph.edges[edge]['coordinates'];b_points=following['coordinates']
                            m['instruction']=maneuver(heading(a_points[-2],a_points[-1]),heading(b_points[0],b_points[1]))+' onto '+(following['name'] if following['name']!=m['route']['route'][index+1] else 'the next TEST road')
                        self.c.emit('POSITION_UPDATED',mission=key,source='ACTUAL_SUMO')
                    elif key in arrived and tracking['observed']:
                        m.update(state='ARRIVAL_DETECTED',remaining_distance=0,remaining_eta=0,arrival=dict(source='SUMO_ARRIVED_ID',time=self.c.state['time'],route_verified=True))
                        a.update(position=m['end'].copy(),source='SUMO_ARRIVED_ENDPOINT',speed_mps=0)
                        self.c.emit('HOSPITAL_ARRIVAL_DETECTED' if m.get('leg')=='hospital' else 'INCIDENT_ARRIVAL_DETECTED',mission=key,source='SUMO_ARRIVED_ID');del self.active[key]
                    elif tracking['observed'] or self.c.state['time']-tracking['inserted']>30:raise RuntimeError('Vehicle disappeared or insertion timed out')
                if self.corridor:
                    self.c.state['corridor']=self.corridor.tick(self.c.state['time'],self.c.state['missions'])
                self.c.expire();self.c.emit('SIMULATION_CLOCK',source='ACTUAL_SUMO')
        except Exception:
            self.terminal=True;self.c.fail()
    def close(self):
        self.stopping.set()
        if self.thread:self.thread.join(timeout=10)
        if self.connection:
            try:self.connection.close()
            except Exception:pass
            self.connection=None
        if self.log:self.log.close();self.log=None
