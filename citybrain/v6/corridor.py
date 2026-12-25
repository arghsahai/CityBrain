"""One reviewed retained junction, only within V6's owned simulation."""
from hashlib import sha256
import xml.etree.ElementTree as ET

from citybrain.chennai.network import NET
from citybrain.signal_priority.demo import SimulationIO

TLS = 'cluster_1945600982_308878067'
NETWORK = '56df2c21ece2915a6c7c98c498b5f387336f73e498d7d19c30f9f280a6212433'
RED = 'r' * 14


def require(ok):
    if not ok:
        raise RuntimeError('Pilot corridor read-back or contract failure')


def review(conn):
    require(sha256(NET.read_bytes()).hexdigest() == NETWORK)
    xml = ET.parse(NET)
    node = xml.find(f'junction[@id="{TLS}"]')
    require(len(node.findall('request')) == 14 and not xml.findall('edge[@function="crossing"]'))
    links = conn.trafficlight.getControlledLinks(TLS)
    require(len(links) == 14)
    for x in xml.findall(f'connection[@tl="{TLS}"]'):
        group = links[int(x.get('linkIndex'))]
        require(len(group)==1 and tuple(group[0]) == (
            x.get('from')+'_'+x.get('fromLane'), x.get('to')+'_'+x.get('toLane'), x.get('via')))
    phases = [(int(p.get('duration')),p.get('state')) for p in xml.findall(f'tlLogic[@id="{TLS}"]/phase')]
    programs = conn.trafficlight.getAllProgramLogics(TLS)
    require(len(programs)==1 and programs[0].programID=='0' and
            [(p.duration,p.state) for p in programs[0].phases] == phases)
    for req in node.findall('request'):
        i = int(req.get('index'))
        foes = req.get('foes')[::-1]
        require(len(foes)==14)
        for _, colors in phases:
            if colors[i]=='G':
                require(all(colors[j]!='G' for j,flag in enumerate(foes) if flag=='1'))
    return phases, [group[0] for group in links]


class Corridor:
    def __init__(self, conn, enabled):
        self.phases, self.links = review(conn)
        self.io = SimulationIO(conn,TLS)
        self.point = list(conn.simulation.convertGeo(*conn.junction.getPosition(TLS)))
        self.conn = conn
        self.enabled = enabled
        self.mode = 'NORMAL'
        self.expected = self.owner = None
        self.cooldown = self.last = 0
        self.history = []
        self.used = set()
        self.passages = self.grants = self.restorations = 0
        self.internal = [lane for lane in conn.lane.getIDList() if lane.startswith(':'+TLS+'_')]

    def record(self, now, event):
        actual = self.io.read()
        if self.expected:
            require(actual['state']==self.expected and actual['program']=='online')
        self.history.append(dict(time=now,event=event,state=actual['state']))
        self.history = self.history[-24:]

    def change(self, now, mode, colors):
        require(len(colors)==14 and colors.count('G')<=1 and not set(colors)-set('Gyr'))
        self.io.write(colors)
        actual = self.io.read()
        require(actual['program']=='online' and actual['state']==colors)
        self.mode, self.since, self.expected = mode, now, colors
        self.record(now,mode)

    def approach(self, key):
        v = self.conn.vehicle
        route = tuple(v.getRoute(key))
        for junction,index,distance,_ in v.getNextTLS(key):
            if junction != TLS or not 0<=index<14 or not 0<=distance<=350:
                continue
            incoming, outgoing, _ = self.links[index]
            pair = (incoming.rsplit('_',1)[0], outgoing.rsplit('_',1)[0])
            rest = route[v.getRouteIndex(key):]
            if pair not in zip(rest,rest[1:]):
                continue
            queue = self.conn.lane.getLastStepHaltingNumber(incoming)
            eta = distance/max(5,v.getSpeed(key)) + 2*queue
            return dict(key=key,route=route,index=index,eta=eta,queue=queue,distance=distance,
                        blocked=self.blocked(outgoing))

    def blocked(self, lane):
        domain = self.conn.lane
        return (domain.getLastStepOccupancy(lane)>=.65 or
                any(self.conn.vehicle.getLanePosition(k)<15 and self.conn.vehicle.getSpeed(k)<1
                    for k in domain.getLastStepVehicleIDs(lane)))

    def clear(self):
        # Counts follow vehicle fronts. A tail can still occupy the via
        # after SUMO assigns the front to the receiving lane.
        lanes = self.conn.lane
        return all(lanes.getLastStepVehicleNumber(lane) == 0 and
                   lanes.getLastStepOccupancy(lane) == 0 for lane in self.internal)

    def restore(self, now):
        # Rejoin the original cycle at its counterfactual phase. Newly enabled
        # greens receive at least the normal minimum, never a fractional flash.
        duration = sum(d for d,_ in self.phases)
        elapsed = (now - self.offset) % duration
        for index,(length,colors) in enumerate(self.phases):
            if elapsed < length:
                break
            elapsed -= length
        remaining = max(5 if 'y' in colors else 10, length-elapsed)
        self.io.restore(index,remaining)
        actual = self.io.read()
        require(actual['program']=='0' and actual['phase']==index and actual['state']==colors
                and abs(actual['next_switch']-now-remaining)<1e-6)
        self.restorations += 1
        self.expected = self.owner = None
        self.mode = 'NORMAL'
        self.cooldown = now+duration
        self.record(now,'RESTORED')

    def tick(self, now, missions):
        require(0<now-self.last<=.5 and not self.conn.person.getIDList())
        self.last = now
        actual = self.io.read()
        approaches = {}
        for key,m in missions.items():
            m.pop('junction',None)
            if m['state']!='EN_ROUTE':
                continue
            request = self.approach(key)
            if request:
                approaches[key]=request
                m['junction']={k:request[k] for k in ('eta','queue','blocked')}
        if self.mode=='NORMAL':
            i = actual['phase']
            length, colors = self.phases[i]
            require(actual['program']=='0' and actual['state']==colors)
            elapsed = length - (actual['next_switch']-now)
            candidates = sorted(approaches.values(),key=lambda r:(r['eta'],missions[r['key']]['created'],r['key']))
            for r in candidates:
                signature = (r['key'],r['route'],r['index'])
                if (not self.enabled or now<self.cooldown or 'y' in colors or elapsed<10
                        or signature in self.used or r['blocked'] or r['eta']>16
                        or colors[r['index']]=='G'):
                    continue
                self.offset = now-elapsed-sum(d for d,_ in self.phases[:i])
                self.owner = r
                self.used.add(signature)
                self.cancelled = self.passed = False
                self.record(now,'REQUESTED')
                self.change(now,'CLEARING',''.join('y' if x in 'gG' else 'r' for x in colors))
                break
        else:
            require(actual['state']==self.expected and actual['program']=='online')
            elapsed = now-self.since
            key,index = self.owner['key'],self.owner['index']
            request = approaches.get(key)
            outgoing = self.links[index][1]
            present = missions.get(key,{}).get('state')=='EN_ROUTE'
            lane = self.conn.vehicle.getLaneID(key) if present else None
            unchanged = present and tuple(self.conn.vehicle.getRoute(key))==self.owner['route']
            if not self.passed and not self.cancelled and unchanged and lane==outgoing:
                self.passed=True
                self.passages+=1
                self.record(now,'PASSED')
            if (not self.cancelled and not self.passed and
                    (not unchanged or self.blocked(outgoing) or
                     (lane not in self.internal and (not request or request['index']!=index)))):
                self.cancelled=True
                self.record(now,'CANCELLED')
            if self.mode=='CLEARING' and elapsed>=5:
                self.change(now,'ALL_RED',RED)
            elif self.mode=='ALL_RED' and elapsed>=2 and self.clear():
                if self.cancelled or self.passed or not request:
                    self.restore(now)
                else:
                    self.change(now,'PRIORITY',RED[:index]+'G'+RED[index+1:])
                    self.grants+=1
            elif self.mode=='PRIORITY' and elapsed>=10:
                self.change(now,'RETURN_YELLOW',self.expected.replace('G','y'))
            elif self.mode=='RETURN_YELLOW' and elapsed>=5:
                self.change(now,'RETURN_RED',RED)
            elif self.mode=='RETURN_RED' and elapsed>=2 and self.clear():
                self.restore(now)
            elif self.mode in ('ALL_RED','RETURN_RED') and elapsed>=12:
                raise RuntimeError('Occupied junction could not be cleared')
        for k in approaches:
            missions[k]['junction']['phase']=self.mode if self.owner and self.owner['key']==k else 'NORMAL'
        actual=self.io.read()
        if self.expected:
            require(actual['program']=='online' and actual['state']==self.expected)
        else:
            require(actual['program']=='0' and self.phases[actual['phase']][1]==actual['state'])
        return dict(mode=self.mode,enabled=self.enabled,signals=actual['state'],
                    coordinates=self.point, pending=len(approaches),
                    history=self.history,grants=self.grants,restorations=self.restorations,passages=self.passages)
