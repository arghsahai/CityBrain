"""Structured human TEST assessment and staff-reported facility suitability."""
from .graph import LiveError

CAPABILITIES={'ICU','TRAUMA','OXYGEN','ISOLATION'}
LOGISTICS={'STRETCHER','WHEELCHAIR','MULTIPLE_VEHICLES'}


def choices(value,allowed,error):
    if not isinstance(value,list) or len(value)>len(allowed) or any(not isinstance(v,str) or v not in allowed for v in value) or len(set(value))!=len(value):
        raise LiveError(error)
    return sorted(value)


def assessment(body,at):
    required={'patient_count','icu','trauma','qualified'}
    optional={'urgency','transport_required','required_capabilities','logistics'}
    if not isinstance(body,dict) or not required<=set(body) or set(body)-required-optional:
        raise LiveError('QUALIFIED_STRUCTURED_ASSESSMENT_REQUIRED')
    if type(body['patient_count']) is not int or not 1<=body['patient_count']<=100 or any(type(body[k]) is not bool for k in ('icu','trauma','qualified')) or not body['qualified']:
        raise LiveError('QUALIFIED_STRUCTURED_ASSESSMENT_REQUIRED')
    urgency=body.get('urgency','UNKNOWN');transport=body.get('transport_required',True)
    if not isinstance(urgency,str) or urgency not in {'UNKNOWN','ROUTINE','URGENT','CRITICAL'} or type(transport) is not bool:
        raise LiveError('INVALID_TEST_TRANSPORT_ASSESSMENT')
    capabilities=choices(body.get('required_capabilities',[]),CAPABILITIES,'INVALID_REQUIRED_CAPABILITIES')
    capabilities=sorted(set(capabilities)|({'ICU'} if body['icu'] else set())|({'TRAUMA'} if body['trauma'] else set()))
    return dict(patient_count=body['patient_count'],icu='ICU' in capabilities,trauma='TRAUMA' in capabilities,
        qualified=True,urgency=urgency,transport_required=transport,required_capabilities=capabilities,
        logistics=choices(body.get('logistics',[]),LOGISTICS,'INVALID_LOGISTICS'),assessed_at=at,
        source='QUALIFIED_CREW_TEST_REPORT')


def reported_capabilities(status):
    if not status:return set()
    return set(status.get('capabilities',[]))|({'ICU'} if status.get('icu') is True else set())|({'TRAUMA'} if status.get('trauma') is True else set())


def suitable(status,requirements):
    needed=set(requirements.get('required_capabilities',[]))|({'ICU'} if requirements.get('icu') else set())|({'TRAUMA'} if requirements.get('trauma') else set())
    return bool(status and requirements.get('transport_required',True) and status.get('accepting') is True
        and type(status.get('beds')) is int and status['beds']>=requirements.get('patient_count',1)
        and needed<=reported_capabilities(status))
