"""Geometry-derived TEST guidance; no navigation provider or field validation."""
import math


def heading(a,b):
    return math.degrees(math.atan2((b[0]-a[0])*math.cos(math.radians(a[1])),b[1]-a[1]))


def maneuver(before,after):
    change=(after-before+180)%360-180
    if abs(change)>=150:return 'Turn back'
    if change>30:return 'Turn right'
    if change < -30:return 'Turn left'
    return 'Continue'


def guidance(mission,ambulance,graph,now=None):
    route=mission.get('recommendation') or {}
    progress=mission.get('route_progress') or {}
    remaining=progress if progress and route.get('id') and progress.get('recommendation_id')==route.get('id') and route.get('status') in {'APPROVED','ACKNOWLEDGED'} else route
    active=mission['state'] in {'ASSIGNED','EN_ROUTE_TO_INCIDENT','HOSPITAL_CONFIRMED','EN_ROUTE_TO_HOSPITAL'}
    usable=active and bool(route.get('geometry')) and route.get('status')!='UNAVAILABLE'
    steps=[];previous=None
    if usable:
        for edge in remaining['geometry']:
            points=edge['coordinates']
            segments=[(a,b) for a,b in zip(points,points[1:]) if a!=b]
            if not segments:continue
            incoming=heading(*segments[0]);outgoing=heading(*segments[-1])
            name=graph.edges.get(edge['edge'],{}).get('name')
            label=name if name and name!=edge['edge'] else 'the mapped TEST road'
            steps.append(dict(edge=edge['edge'],instruction=('Start along' if previous is None else maneuver(previous,incoming))+' '+label))
            previous=outgoing
    hospital=route.get('hospital') or {}
    return dict(source='GEOMETRY_DERIVED_TEST',field_validated=False,
        warning='Approximate road-shape guidance; no lane, sign or legal-turn instruction validation. Use only for the parked TEST demonstration.',
        leg='HOSPITAL' if mission.get('hospital_id') else 'INCIDENT',
        destination=hospital.get('name') or mission.get('hospital_id') or 'Reported TEST incident',
        usable=usable,route_status=route.get('status','NO_ROUTE'),
        distance_m=sum(c['distance_m'] for c in remaining.get('components',[])) if usable else None,
        eta_seconds=remaining.get('eta_seconds') if usable else None,
        eta_provenance=remaining.get('eta_provenance') if usable else None,
        position=ambulance.get('position') if ambulance else None,
        position_source=ambulance.get('source') if ambulance else None,
        position_updated_at=ambulance.get('updated_at') if ambulance else None,
        device=ambulance.get('device') if ambulance else None,
        position_stale=bool(ambulance and ambulance.get('source')=='DEVICE_GPS_TEST' and now is not None and now-ambulance['device']['measured_epoch']>30),
        reason=route.get('reason'),decision=route.get('decision'),
        off_route_event=mission.get('off_route_event'),steps=steps)
