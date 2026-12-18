"""Bounded synthetic TEST observation extraction and advisory facility matching.

Illustrative English rules, not medical protocols, diagnosis or treatment.
No provider/LLM, reservation, hospital acceptance or second-leg execution.
"""
from collections import Counter
from copy import deepcopy
import re
from citybrain.live.graph import LiveError

RESOURCES = {
    'bed': 'Bed', 'icu': 'ICU place', 'functional_ventilator': 'Functional ventilator',
    'oxygen': 'Oxygen unit', 'trauma': 'Trauma team', 'orthopaedics': 'Orthopaedics',
    'imaging': 'Imaging', 'respiratory_specialist': 'Respiratory specialist',
    'emergency_surgery': 'Emergency surgery', 'supplies': 'Reported supplies',
}
RULES = {
    'bleeding': (r'(?:heavy |severe )?bleeding', ['trauma', 'supplies']),
    'breathing': (r'breathing difficulty|difficulty breathing|shortness of breath', ['oxygen', 'respiratory_specialist']),
    'fracture': (r'(?:suspected )?fracture|broken (?:arm|leg|bone)', ['orthopaedics', 'imaging']),
    'head': (r'head injury', ['trauma', 'imaging']),
    'burn': (r'burns?', ['trauma', 'supplies']),
    'unconscious': (r'unconscious|unresponsive', ['trauma']),
}
LABELS = {'bleeding': 'Bleeding', 'breathing': 'Breathing difficulty', 'fracture': 'Reported fracture', 'head': 'Head injury', 'burn': 'Burn', 'unconscious': 'Unresponsive'}


def extract_patient(body):
    if not isinstance(body, dict) or set(body) - {'text', 'chips'}:
        raise LiveError('INVALID_TEST_PATIENT')
    text = body.get('text', '')
    chips = body.get('chips', [])
    if not isinstance(text, str) or len(text) > 400 or not isinstance(chips, list) or len(chips) > len(RULES) or any(not isinstance(x,str) or x not in RULES for x in chips):
        raise LiveError('INVALID_TEST_OBSERVATIONS')
    observations = {key: {'present'} for key in chips}
    warnings = []
    normalized = text.lower().replace('’', "'")
    # Negation does not cross explicit clause boundaries. Patient association is
    # the separate patient card, never guessed from free-text pronouns.
    parts=re.split(r'([.;!?,\n]|\b(?:but|however|and)\b)', normalized)
    for index in range(0,len(parts),2):
        clause=parts[index];question=index+1<len(parts) and parts[index+1]=='?'
        residue = clause
        for key, (pattern, _) in RULES.items():
            pattern=r'\b(?:'+pattern+r')\b'
            for match in re.finditer(pattern, clause):
                before = clause[:match.start()]
                if question or re.search(r'\b(possible|possibly|suspected|maybe|unknown|uncertain|unsure)\b', before):
                    status = 'uncertain'
                elif re.search(r'\b(no|not|without|denies)\b', before):
                    status = 'absent'
                else:
                    status = 'present'
                if match.group().startswith('suspected '):status = 'uncertain'
                observations.setdefault(key, set()).add(status)
            residue = re.sub(pattern, ' ', residue)
        residue = re.sub(r"\b(no|not|without|denies|possible|possibly|suspected|maybe|unknown|uncertain|unsure|patient|has|have|is|a|an|the|and|or|with|reports|observed|test)\b", ' ', residue)
        if re.search(r'[a-z0-9]', residue):warnings.append('Unsupported wording: qualified crew review required; no requirement inferred from this wording.')
    if not text.strip() and not chips:warnings.append('No observations supplied. Crew must review before confirming requirements.')
    rows = []
    proposed = {'bed'}
    for key in sorted(observations):
        statuses = observations[key]
        status = next(iter(statuses)) if len(statuses) == 1 else 'conflicting'
        if status == 'present':proposed.update(RULES[key][1])
        if status in {'uncertain', 'conflicting'}:warnings.append('Uncertain or contradictory observation: '+LABELS[key]+'. Crew review required.')
        rows.append(dict(code=key,label=LABELS[key],status=status))
    return dict(text=text,chips=list(chips),observations=rows,proposed=sorted(proposed),warnings=sorted(set(warnings)))


def propose(patients):
    if not isinstance(patients, list) or not 1 <= len(patients) <= 4:
        raise LiveError('TEST_PATIENT_COUNT_1_TO_4')
    return [dict(label=f'TEST patient {i+1}', **extract_patient(p)) for i,p in enumerate(patients)]


def confirmed_requirements(patients, requirements, reviewed):
    if reviewed is not True:raise LiveError('CREW_REVIEW_REQUIRED')
    if not isinstance(requirements, list) or len(requirements) != len(patients):
        raise LiveError('PATIENT_REQUIREMENTS_MISMATCH')
    clean=[]
    for row in requirements:
        if not isinstance(row, list) or any(not isinstance(x,str) or x not in RESOURCES for x in row):
            raise LiveError('UNKNOWN_TEST_REQUIREMENT')
        if 'bed' not in row:raise LiveError('ONE_BED_PER_TEST_PATIENT_REQUIRED')
        clean.append(sorted(set(row)))
    return clean


def seed_facilities(graph, roads):
    profiles = [
        ('F-1','TEST Community A',14,dict(bed=4,oxygen=2,orthopaedics=1,imaging=1)),
        ('F-2','TEST Trauma B',20,dict(bed=6,icu=2,functional_ventilator=1,oxygen=4,trauma=3,orthopaedics=2,imaging=2,respiratory_specialist=2,emergency_surgery=1,supplies=4)),
        ('F-3','TEST Critical C',28,dict(bed=8,icu=3,functional_ventilator=2,oxygen=5,trauma=3,orthopaedics=2,imaging=2,respiratory_specialist=2,emergency_surgery=2,supplies=5)),
    ]
    return {key:dict(id=key,name=name,position=graph.snap(graph.point_at(roads[index],.6),roads[index]),source='FICTIONAL_TEST_PROFILE',reported_at=0.,expires_at=1800.,accepting=True,revision=0,automatic=False,
        resources={r:dict(available=capacity.get(r,0),reserved=0,occupied=0,functional=True) for r in RESOURCES}) for key,name,index,capacity in profiles}


def rank_facilities(graph, start, facilities, requirements, now, costs):
    demand=Counter(r for patient in requirements for r in patient)
    candidates=[];excluded=[]
    for f in facilities.values():
        reasons=[]
        if f.get('accepting') is not True:reasons.append('Not reporting acceptance availability')
        if not isinstance(f.get('reported_at'),(int,float)) or not isinstance(f.get('expires_at'),(int,float)) or not f['reported_at'] <= now < f['expires_at']:
            reasons.append('Report expired or freshness unknown')
        for key,needed in sorted(demand.items()):
            r=f['resources'].get(key,{})
            if r.get('functional') is not True or type(r.get('available')) is not int or r['available'] < needed:
                reasons.append(f'{RESOURCES[key]}: need {needed}; fresh functional available capacity insufficient or unknown')
        try:route=graph.route(start,f['position'],costs)
        except LiveError:route=None;reasons.append('No legal supported directed route')
        identity=dict(id=f['id'],name=f['name'],source=f['source'],reported_at=f.get('reported_at'),expires_at=f.get('expires_at'),resources=deepcopy(f['resources']),position=deepcopy(f['position']))
        if reasons:excluded.append(dict(**identity,reasons=reasons));continue
        # Fictional intake delay: one minute plus 30s per committed bed.
        handover = 60 + 30 * sum(f['resources']['bed'][k] for k in ('reserved','occupied'))
        candidates.append(dict(**identity,handover_seconds=handover,eta_seconds=route['eta_seconds'],distance_m=sum(c['distance_m'] for c in route['components']),provenance=deepcopy(route['eta_provenance']),reason='Meets every crew-confirmed TEST resource count; ordered by legal travel plus fictional intake delay.'))
    candidates.sort(key=lambda x:(x['eta_seconds']+x['handover_seconds'],x['id']));excluded.sort(key=lambda x:x['id'])
    return dict(candidates=candidates,excluded=excluded,demand=dict(demand),ranked_at=now,advisory_only=True,field_validated=False)
