"""Controlled, reproducible background demand for the retained TEST network."""
from citybrain.live.graph import LiveError

PERIOD = {'normal':20, 'moderate':6, 'heavy':2.5, 'queue':1.5}
PATHS = (
    ('24160185#17','24160185#18','24160185#19'),
    ('1432762714#2','1432762714#9'),
    ('30424374#16','30424374#17','30424374#18','24160185#19'),
)
EDGES = sorted({e for path in PATHS for e in path})


def flows(scenario):
    if not scenario:
        return ''
    period=PERIOD[scenario]
    return ''.join(f'<flow id="bg{i}" begin="0" end="1800" period="{period if i<2 else period*3}" '
                   f'departLane="best"><route edges="{" ".join(path)}"/></flow>'
                   for i,path in enumerate(PATHS))


def observe(conn, graph, now):
    costs={}
    occupied=queue=0
    for edge in EDGES:
        number=conn.edge.getLastStepVehicleNumber(edge)
        if not number:
            continue
        speed=conn.edge.getLastStepMeanSpeed(edge)
        halted=conn.edge.getLastStepHaltingNumber(edge)
        occupied=max(occupied,conn.edge.getLastStepOccupancy(edge))
        queue+=halted
        e=graph.edges[edge]
        free=e['length']/e['speed']
        costs[edge]=dict(seconds=max(free,min(free*4,e['length']/max(speed,1)))+halted*2,
                         source='MEASURED_SUMO',source_time=f'SUMO {now}s',freshness='SIMULATION_STEP')
    return costs,dict(queue=queue,peak_occupancy=occupied,measured_at=now,
                      background=sum(x.startswith('bg') for x in conn.vehicle.getIDList()))


def reassess(c,conn,m,road,index):
    """Replan only on external road segments. Never infer route application."""
    v=conn.vehicle
    now=c.state['time']
    if (road not in c.graph.edges or now-m.get('checked_at',-100)<10
            or now-m.get('changed_at',-100)<45):
        return
    m['checked_at']=now
    costs=c.costs()
    path=m['route']['route'][index:]
    if not any(e in costs for e in path[1:]):
        return
    fraction=v.getLanePosition(m['id'])/c.graph.edges[road]['length']
    if not 0<=fraction<.95:
        return
    start=dict(edge=road,fraction=fraction)
    try:
        candidate=c.graph.route(start,m['end'],costs)
    except LiveError:
        if any(costs.get(e,{}).get('blocked') for e in path[1:]):
            raise RuntimeError('Blocked route without a legal diversion')
        m['route_notice']='No alternative · monitoring congestion'
        return
    if candidate['route']==path:
        m.pop('route_notice',None)
        return
    def cost(i,e):
        factor=(1-fraction if i==0 else m['end']['fraction'] if i==len(path)-1 else 1)
        edge=c.graph.edges[e]
        row=costs.get(e,{})
        if row.get('blocked'):
            return float('inf')
        return factor*row.get('seconds',edge['length']/edge['speed'])
    old=sum(cost(i,e) for i,e in enumerate(path))
    if candidate['eta_seconds']+10>=old*.85:
        return
    v.setRoute(m['id'],candidate['route'])
    if list(v.getRoute(m['id']))!=candidate['route']:
        raise RuntimeError('Reroute read-back failed')
    m.update(route=candidate,changed_at=now,route_notice='Route updated · verified in SUMO')
    c.emit('ROUTE_CHANGED',mission=m['id'],source='EXACT_SUMO_READBACK')
