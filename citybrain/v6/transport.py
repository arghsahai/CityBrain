"""Fictional resource ledger. Call only inside Coordinator.change()."""
from copy import deepcopy
import secrets

from citybrain.live.graph import LiveError
from .assessment import RESOURCES, rank_facilities


def move(f, demand, source, target):
    for key, count in demand.items():
        row = f['resources'][key]
        if row[source] < count:
            raise LiveError('INVENTORY_CHANGED')
        row[source] -= count
        row[target] += count
    f['revision'] += 1


def report(c, f, body):
    """Staff report free units only. Booked and occupied units are separate."""
    rows = body.get('resources')
    if (not isinstance(rows, dict) or set(rows) != set(RESOURCES)
            or any(type(body.get(k)) is not bool for k in ('accepting', 'automatic'))):
        raise LiveError('INVALID_FACILITY_REPORT')
    for key, row in rows.items():
        if (not isinstance(row, dict) or set(row) != {'available', 'functional'}
                or type(row['available']) is not int or not 0 <= row['available'] <= 999
                or type(row['functional']) is not bool):
            raise LiveError('INVALID_FACILITY_REPORT')
        current = f['resources'][key]
        if not row['functional'] and (current['reserved'] or current['occupied']):
            raise LiveError('RESOURCE_IN_USE')
        current.update(row)
    now = c.state['time']
    f.update(accepting=body['accepting'], automatic=body['automatic'], reported_at=now,
             expires_at=now+1800, revision=f['revision']+1, source='TEST_STAFF_REPORT')
    c.emit('FACILITY_UPDATED', facility=f['id'])
    # Closing intake affects provisional requests only. Accepted trips stay protected.
    if not f['accepting']:
        for m in c.state['missions'].values():
            if m['state'] == 'REQUESTED' and m['transport']['facility'] == f['id']:
                release(c, m, 'CLOSED')


def allocate(c, m):
    now = c.state['time']
    facilities = c.state['facilities']
    assessment = m['assessment']
    ranking = rank_facilities(c.graph, m['end'], facilities, assessment['confirmed'], now, c.costs())
    assessment.update(recommendations=ranking, selected=None)
    m['state'] = 'NO_CAPACITY'
    m.pop('transport', None)
    for option in ranking['candidates']:
        if option['id'] in m.setdefault('attempted', []) or option['distance_m'] < 10:
            continue
        f = facilities[option['id']]
        move(f, ranking['demand'], 'available', 'reserved')
        m['attempted'].append(f['id'])
        m.update(state='REQUESTED', transport=dict(
            ticket=secrets.token_hex(12), revision=1, facility=f['id'], name=f['name'],
            demand=ranking['demand'], requested=now, expires=min(now+180, f['expires_at']),
            prepared=False, eta=option['eta_seconds'], handover_estimate=option['handover_seconds']))
        c.emit('HOSPITAL_REQUESTED', mission=m['id'], facility=f['id'])
        return
    c.emit('NO_SUITABLE_FACILITY', mission=m['id'])


def release(c, m, reason):
    t = m['transport']
    move(c.state['facilities'][t['facility']], t['demand'], 'reserved', 'available')
    c.emit('HOLD_'+reason, mission=m['id'], facility=t['facility'])
    m['last_outcome'] = reason
    if reason == 'SIMULATION_FAILED':
        # A dead simulator cannot retry, expire or accept a provisional hold.
        m.pop('transport')
    elif reason == 'CANCELLED':
        m.pop('transport')
        m['assessment'].update(phase='REVIEW', confirmed=None, recommendations=None, selected=None)
        m['assessment']['revision'] += 1
        m['state'] = 'AT_INCIDENT'
    else:
        allocate(c, m)


def accept(c, m, automatic=False):
    t = m['transport']
    f = c.state['facilities'][t['facility']]
    now = c.state['time']
    if now >= t['expires'] or not f['accepting']:
        release(c, m, 'EXPIRED')
        return 'HOLD_EXPIRED'
    try:
        route = c.graph.route(m['end'], f['position'], c.costs())
    except LiveError:
        release(c, m, 'ROUTE_LOST')
        return 'ROUTE_LOST'
    t.update(accepted=now, automatic=automatic, revision=t['revision']+1)
    # Reroute notices and congestion cooldowns belong to the previous leg.
    for key in ('route_notice', 'changed_at', 'checked_at'):
        m.pop(key, None)
    m.update(leg='hospital', incident_end=m['end'], incident_arrival=m['arrival'],
             arrival=None, route=route, route_verified=False, end=deepcopy(f['position']),
             state='STARTING', remaining_distance=sum(x['distance_m'] for x in route['components']),
             remaining_eta=route['eta_seconds'], instruction=None)
    c.emit('SIMULATED_AUTO_ACCEPT' if automatic else 'HOSPITAL_ACCEPTED',
           mission=m['id'], facility=f['id'])


def expire(c, m):
    t = m['transport']
    now = c.state['time']
    if now >= t['expires']:
        release(c, m, 'EXPIRED')
    elif c.state['facilities'][t['facility']]['automatic'] and now >= t['requested']+10:
        accept(c, m, automatic=True)


def check_revision(item, body):
    if type(body.get('revision')) is not int or body['revision'] != item['revision']:
        raise LiveError('REQUEST_CHANGED')


def decide(c, body):
    action = body.get('action')
    f = c.state['facilities'].get(body.get('facility'))
    if not f:
        raise LiveError('FACILITY_REQUIRED')
    if action == 'REPORT':
        check_revision(f, body)
        report(c, f, body)
        return
    m = c.state['missions'].get(body.get('mission'))
    t = m and m.get('transport')
    if not t or t['facility'] != f['id'] or body.get('ticket') != t['ticket']:
        raise LiveError('REQUEST_CHANGED')
    check_revision(t, body)
    if action in ('CANCEL', 'CONFIRM_HOSPITAL') and body.get('ambulance') != m['ambulance']:
        raise LiveError('ASSIGNED_TEST_CREW_REQUIRED')
    if m['state'] == 'REQUESTED':
        if action == 'ACCEPT':
            return accept(c, m)
        if action in ('DECLINE', 'CANCEL'):
            return release(c, m, 'DECLINED' if action == 'DECLINE' else 'CANCELLED')
    if action == 'PREPARE' and m['state'] in ('STARTING','EN_ROUTE','ARRIVAL_DETECTED','AT_HOSPITAL') and not t['prepared']:
        t['prepared'] = True
    elif (action == 'CONFIRM_HOSPITAL' and m['state'] == 'ARRIVAL_DETECTED'
          and m.get('leg') == 'hospital' and m['arrival']['source'] == 'SUMO_ARRIVED_ID'
          and m['arrival']['route_verified']):
        m['state'] = 'AT_HOSPITAL'
        t['crew_confirmed'] = c.state['time']
    elif action == 'HANDOVER' and m['state'] == 'AT_HOSPITAL' and t['prepared']:
        move(f, t['demand'], 'reserved', 'occupied')
        m.update(state='COMPLETED', completed=c.state['time'])
        c.state['fleet'][m['ambulance']].update(available=True, mission=None)
    else:
        raise LiveError('REQUEST_CHANGED')
    t['revision'] += 1
    c.emit('TRANSPORT_'+action, mission=m['id'], facility=f['id'])
