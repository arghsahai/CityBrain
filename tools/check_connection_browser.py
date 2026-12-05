"""Offline fault injection: disconnect, timeout, uncertain write and startup recovery."""
import argparse
import json
from pathlib import Path
import secrets
import sys
import threading
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.browser_controls import reveal_test_recovery
from citybrain.chennai.network import PILOT
from citybrain.live.missions import Missions
from citybrain.live.server import Credentials,make_server
from citybrain.live.service import LiveService


def main():
    from playwright.sync_api import sync_playwright,expect
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    service=LiveService();missions=Missions(service)
    path=next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()))
    point=service.graph.point_at(path[0],.5)
    missions.fleet(dict(id='TEST-RECOVERY',available=True,edge=path[0],coordinates=point))
    def incident(kind='OTHER_TEST'):return missions.create(service.submit(dict(test=True,confirmed=True,type=kind,coordinates=service.graph.point_at(path[10],.5))))['id']
    key=incident();missions.action(key,dict(action='VERIFY'));missions.action(key,dict(action='ASSIGN',ambulance_id='TEST-RECOVERY',incident_edge=path[10]))
    credential=missions.crew.enroll(dict(crew_id='TEST-CREW-RECOVERY',ambulance_id='TEST-RECOVERY'))['token']
    operator=secrets.token_urlsafe(32);server=make_server(service,Credentials(operator),0)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f'http://127.0.0.1:{server.server_port}';errors=[];external=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome',headless=True);context=browser.new_context(viewport=dict(width=390,height=900))
            def restrict(route):
                if route.request.url.startswith(base+'/'):route.continue_()
                else:external.append(route.request.url.split('?')[0]);route.abort()
            context.route('**/*',restrict)
            def page_for(workspace,token):
                page=context.new_page();page.on('pageerror',lambda error:errors.append(str(error)));page.goto(base+'/'+workspace+'?fallback=1')
                page.fill('#token',token);page.locator('#login-form button[type=submit]').click();expect(page.locator('#mission-panel')).to_be_visible();return page
            crew=page_for('crew',credential)
            context.set_offline(True);crew.evaluate('()=>refresh()')
            expect(crew.locator('#connection-message')).to_contain_text('Connection unavailable')
            expect(crew.locator('#mission-panel')).to_be_hidden()
            assert crew.evaluate("token!==''&&role===null&&selectedMission===null&&gpsSession===null")
            assert crew.evaluate("document.getElementById('report-form').inert")
            assert crew.evaluate("async()=>{try{await api('mission-action',{id:'never-send',action:'START'});return false;}catch(e){return e.message.includes('Retry connection');}}")
            assert crew.evaluate('document.documentElement.scrollWidth<=innerWidth')
            crew.locator('#connection-status').screenshot(path=str(args.output/'disconnected-390.png'))
            context.set_offline(False);crew.click('#connection-retry')
            expect(crew.locator('#role')).to_contain_text('CREW');expect(crew.locator('#mission-state')).to_have_text('ASSIGNED')
            expect(crew.locator('#connection-message')).to_contain_text('Connection restored')
            assert crew.evaluate('gpsSession===null&&!document.getElementById("gps-consent").checked')
            # Real 8-second AbortController deadline; no fake success/replayed write.
            assert crew.evaluate("""async()=>{
              const original=fetch;fetch=(url,options)=>new Promise((resolve,reject)=>options.signal.addEventListener('abort',()=>reject(new DOMException('Timed out','AbortError'))));
              try{await refresh();return connectionUnavailable&&document.getElementById('notice').textContent.includes('timed out');}
              finally{fetch=original;}
            }""")
            crew.click('#connection-retry');expect(crew.locator('#mission-state')).to_have_text('ASSIGNED')
            # Server commits ASSIGN, then browser loses the response. No automatic retry.
            report=incident('ROAD_HAZARD');missions.action(report,dict(action='VERIFY'));missions.fleet(dict(id='TEST-UNCERTAIN',available=True,edge=path[0],coordinates=point));op=page_for('control',operator);op.select_option('#mission-choice',report);reveal_test_recovery(op);op.fill('#fleet-id','TEST-UNCERTAIN');op.fill('#mission-incident-edge',path[10])
            op.click('#mission-refresh');expect(op.locator('#mission-state')).to_have_text('VERIFIED')
            dropped=[]
            def drop_response(route):
                response=route.fetch();assert response.status==200;dropped.append(1);route.abort()
            op.route('**/api/live/mission-action',drop_response)
            op.locator('[data-mission=ASSIGN]').click()
            expect(op.locator('#connection-message')).to_contain_text('Action outcome unknown')
            assert missions.get(report)['state']=='ASSIGNED' and len(dropped)==1
            op.unroute('**/api/live/mission-action',drop_response);op.click('#connection-retry')
            expect(op.locator('#role')).to_contain_text('OPERATOR')
            op.select_option('#mission-choice',report);op.click('#mission-refresh');expect(op.locator('#mission-state')).to_have_text('ASSIGNED')
            assert len(dropped)==1
            expect(op.locator('#connection-message')).to_contain_text('Review the uncertain action')
            # Refreshed state alone is insufficient: both wrapper and actual control block.
            writes=[];op.on('request',lambda r:writes.append(r.url) if r.method=='POST' else None)
            assert op.evaluate("""async()=>{try{await api('mission-action',{id:selectedMission.id,action:'CANCEL'});return false;}catch(e){return e.message.includes('explicitly acknowledge');}}""")
            op.locator('[data-mission=CANCEL]').click()
            assert not writes and missions.get(report)['state']=='ASSIGNED'
            op.click('#connection-reviewed');expect(op.locator('#connection-status')).to_be_hidden();assert len(dropped)==1
            assert op.evaluate('!uncertainWrite')
            # Direct map actions use the same unavailable/write-uncertainty guard.
            context.set_offline(True);op.evaluate("point=>directed(()=>api('position',{source:'USER_SELECTED',coordinates:point}))",point)
            expect(op.locator('#connection-message')).to_contain_text('Action outcome unknown')
            assert op.evaluate('role===null&&selectedMission===null')
            context.set_offline(False);op.click('#connection-retry');expect(op.locator('#role')).to_contain_text('OPERATOR')
            # An initial geography failure must leave retry/polling usable.
            startup=context.new_page();startup.on('pageerror',lambda error:errors.append(str(error)))
            startup.route('**/api/live/geography',lambda route:route.abort(),times=1)
            startup.goto(base+'/citizen?fallback=1');expect(startup.locator('#connection-retry')).to_be_visible()
            startup.click('#connection-retry');startup.wait_for_function('()=>geo!==null&&state!==null&&!connectionUnavailable')
            # A revoked credential is removed, rather than retried forever.
            missions.crew.revoke('TEST-CREW-RECOVERY');crew.evaluate('()=>refresh()')
            expect(crew.locator('#role')).to_contain_text('PUBLIC');assert crew.evaluate("token===''&&selectedMission===null")
            assert not errors,errors;assert not external,external
            result=dict(disconnected_views_cleared=True,tab_memory_reauthentication=True,writes_blocked_until_current_state=True,
                timeout_seconds=8,uncertain_committed_write_not_replayed=True,second_mutation_blocked_until_acknowledgment=True,direct_map_failure_clears_views=True,startup_geography_retry=True,
                reconnect_does_not_restart_location=True,revoked_credential_cleared=True,width=390,
                page_errors=errors,external_requests=0,provider_requests=0)
            (args.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
    finally:server.shutdown();server.server_close();thread.join();service.store.close()


if __name__=='__main__':main()
