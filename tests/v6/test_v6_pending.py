"""Busy fleet and capacity retry under the same coordinator transaction."""
from concurrent.futures import ThreadPoolExecutor

import pytest

from citybrain.live.graph import LiveError, PilotGraph
from citybrain.v6.coordinator import Coordinator


@pytest.fixture
def c(tmp_path):
    coordinator=Coordinator(PilotGraph(),tmp_path/'pending.sqlite')
    with coordinator.change():
        coordinator.state['simulation']='RUNNING'
        coordinator.emit('TEST_READY')
    yield coordinator
    coordinator.db.close()


def incident(c,i):
    return c.report(dict(command='pending_'+str(i),confirmed=True,
                         coordinates=[c.example[0]+i*.000028,c.example[1]]))


def reply(c,m,action):
    o=m['offer']
    return c.action(m['id'],dict(action=action,offer=o['id'],ambulance=o['ambulance']))


def test_third_report_automatically_offered_on_release(c):
    first,second,third=[incident(c,i) for i in range(3)]
    assert third['state']=='QUEUED'
    released=first['offer']['ambulance']
    reply(c,first,'DECLINE')
    assert c.state['missions'][third['id']]['offer']['ambulance']==released
    assert c.state['missions'][first['id']]['state']=='QUEUED'
    reply(c,second,'DECLINE')
    assert c.state['missions'][first['id']]['offer']['ambulance']!=released
    assert len({m['offer']['id'] for m in c.state['missions'].values() if m['offer']})==2


def test_expiry_offers_exactly_one_waiter(c):
    first,second,third,fourth=[incident(c,i) for i in range(4)]
    reply(c,second,'ACCEPT')
    with c.change():
        c.state['time']=first['offer']['expires']
        c.expire()
    assert c.state['missions'][third['id']]['state']=='OFFERED'
    assert c.state['missions'][fourth['id']]['state']=='QUEUED'
    assert c.state['missions'][first['id']]['state']=='QUEUED'
    with pytest.raises(LiveError):
        reply(c,first,'ACCEPT')


def test_monitor_retry_closed_route_is_atomic(c):
    c.costs=lambda:{k:dict(blocked=True) for k in c.graph.edges}
    m=incident(c,0)
    assert m['state']=='UNAVAILABLE'
    c.costs=lambda:{}
    def retry(_):
        try:
            return c.action(m['id'],dict(action='RECHECK',revision=1))['state']
        except LiveError as exc:
            return exc.code
    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(retry,range(2)))==['OFFERED','REQUEST_CHANGED']
    assert sum(bool(a['offer']) for a in c.state['fleet'].values())==1
