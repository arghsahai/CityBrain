import pytest
from citybrain.live.assessment import assessment,suitable
from citybrain.live.graph import LiveError

BASE=dict(patient_count=2,icu=False,trauma=False,qualified=True)


def test_legacy_assessment_defaults_and_explicit_requirements():
    a=assessment(BASE,'test-time')
    assert a['transport_required'] and a['urgency']=='UNKNOWN' and a['assessed_at']=='test-time'
    a=assessment(dict(BASE,required_capabilities=['OXYGEN','ICU'],urgency='URGENT',logistics=['STRETCHER']),'now')
    assert a['icu'] and not a['trauma']
    assert not suitable(dict(accepting=True,beds=2,icu=True),a)
    assert suitable(dict(accepting=True,beds=2,icu=True,capabilities=['OXYGEN']),a)
    assert not suitable(dict(accepting=True,beds=1,icu=True,capabilities=['OXYGEN']),a)
    assert not suitable(None,a)


@pytest.mark.parametrize('changes',[dict(patient_count=True),dict(urgency=[]),dict(urgency='diagnosis'),dict(transport_required='yes'),dict(required_capabilities=['UNKNOWN']),dict(required_capabilities=['ICU','ICU']),dict(logistics='name'),dict(name='patient'),dict(qualified=False)])
def test_assessment_rejects_unstructured_or_invalid_values(changes):
    with pytest.raises(LiveError):assessment(dict(BASE,**changes),'now')
