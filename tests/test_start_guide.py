"""First-use page is public navigation/information, never authority or credential disclosure."""
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from test_live_http import api,OP,HOSP


def test_start_guide_matches_actual_profile_and_has_no_private_credentials(api):
    call,s,_=api
    with urlopen(call.base+'/start',timeout=3) as response:
        text=response.read().decode();assert response.headers['Cache-Control']=='no-store'
        assert response.headers['X-CityBrain-Routing-Fingerprint']==s.routing_context['fingerprint']
        assert "script-src 'self'" in response.headers['Content-Security-Policy']
    assert s.graph.profile['label'] in text and f'{len(s.graph.edges):,} directed TEST roads' in text
    assert all(f'href="/{role}"' in text for role in ['control','citizen','crew','hospital'])
    assert OP not in text and HOSP not in text and 'PRIVATE-TEST-access.json' not in text and '<form' not in text
    assert s.store.rows('incidents')==s.store.rows('missions')==[]
    assert call('mission-action',dict(id='unknown',action='CANCEL'))[0]==401

def test_start_guide_escapes_profile_text_and_preserves_host_guards(api):
    call,s,_=api;s.graph.profile['label']='<img src=x onerror="unsafe()">'
    with urlopen(call.base+'/start',timeout=3) as response:text=response.read().decode()
    assert '&lt;img src=x onerror=&quot;unsafe()&quot;&gt;' in text and '<img src=x onerror=' not in text
    try:urlopen(Request(call.base+'/start',headers={'Host':'foreign.example'}),timeout=3)
    except HTTPError as response:assert response.code==403
    else:raise AssertionError('Start page weakened Host guard')
