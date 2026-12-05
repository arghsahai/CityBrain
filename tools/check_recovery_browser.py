"""Offline crew permission/lifecycle recovery. Device callbacks are explicitly emulated."""
import argparse
import json
from pathlib import Path
import secrets
import sys
import threading
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.browser_controls import reveal_test_recovery,reveal_location_settings,reveal_receipt,reveal_role_access,choose_map_point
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
    incident=service.submit(dict(test=True,confirmed=True,type='OTHER_TEST',coordinates=service.graph.point_at(path[10],.5)))
    key=missions.create(incident)['id'];missions.action(key,dict(action='VERIFY'))
    missions.action(key,dict(action='ASSIGN',ambulance_id='TEST-RECOVERY',incident_edge=path[10]))
    credential=missions.crew.enroll(dict(crew_id='TEST-CREW-RECOVERY',ambulance_id='TEST-RECOVERY'))['token']
    server=make_server(service,Credentials(secrets.token_urlsafe(32)),0);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f'http://127.0.0.1:{server.server_port}';errors=[];external=[];positions=[]
    def wait_inactive(page):
        for _ in range(100):
            row=service.store.get('gps','TEST-CREW-RECOVERY')
            if row and not row['active']:return
            page.wait_for_timeout(50)  # Pump Playwright so routed keepalive can reach the server.
        raise AssertionError('Device session not stopped')
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome',headless=True)
            def prepare(context):
                def restrict(route):
                    if route.request.url.startswith(base+'/'):route.continue_()
                    else:external.append(route.request.url.split('?')[0]);route.abort()
                context.route('**/*',restrict)
                page=context.new_page();page.on('pageerror',lambda error:errors.append(str(error)))
                page.on('request',lambda request:positions.append(1) if request.url.endswith('/gps-position') else None)
                page.goto(base+'/crew?fallback=1');page.fill('#token',credential);page.locator('#login-form button[type=submit]').click()
                expect(page.locator('#mission-state')).to_have_text('ASSIGNED')
                return page
            denied=browser.new_context(viewport=dict(width=390,height=900));denied.grant_permissions([],origin=base)
            page=prepare(denied)
            assert page.evaluate("async()=> (await navigator.permissions.query({name:'geolocation'})).state")=='denied'
            reveal_location_settings(page)
            page.click('#gps-start');expect(page.locator('#notice')).to_contain_text('consent required')
            assert service.store.get('gps','TEST-CREW-RECOVERY') is None
            reveal_location_settings(page)
            page.check('#gps-consent');page.click('#gps-start')
            expect(page.locator('#gps-status')).to_contain_text('permission denied')
            expect(page.locator('#gps-consent')).not_to_be_checked()
            assert page.evaluate('gpsWatch===null&&gpsSession===null');wait_inactive(page)
            assert service.store.get('fleet','TEST-RECOVERY')['source']=='MANUAL_TEST'
            page.screenshot(path=str(args.output/'permission-denied-390.png'),full_page=True);denied.close()
            context=browser.new_context(viewport=dict(width=800,height=900))
            context.add_init_script("""window.testWatches=[];Object.defineProperty(navigator,'geolocation',{value:{
              watchPosition(ok,error){const id=testWatches.length;testWatches.push({ok,error,cleared:false});return id;},
              clearWatch(id){testWatches[id].cleared=true;}
            }});""")
            page=prepare(context)
            def start():
                reveal_location_settings(page)
                page.check('#gps-consent');page.click('#gps-start');page.wait_for_function('()=>gpsSession!==null')
            start();page.evaluate("point=>testWatches[0].ok({coords:{longitude:point[0],latitude:point[1],accuracy:5},timestamp:Date.now()})",point)
            expect(page.locator('#gps-status')).to_contain_text('accuracy')
            page.click('#gps-stop');page.wait_for_function('()=>!missionBusy');start()
            sent=len(positions)
            assert page.evaluate("point=>{const before=document.getElementById('gps-status').textContent;testWatches[0].error({code:1});testWatches[0].ok({coords:{longitude:point[0],latitude:point[1],accuracy:5},timestamp:Date.now()});return document.getElementById('gps-status').textContent===before&&testWatches[0].cleared&&gpsSession!==null;}",point)
            assert len(positions)==sent
            page.click('#gps-stop');page.wait_for_function('()=>!missionBusy')
            page.evaluate("""()=>{window.realApi=api;api=async(path,...args)=>{const result=await realApi(path,...args);if(path==='gps-start'){window.startPending=true;await new Promise(resolve=>window.releaseStart=resolve);}return result;};}""")
            reveal_location_settings(page)
            page.check('#gps-consent');page.click('#gps-start');page.wait_for_function('()=>window.startPending===true')
            page.click('#gps-stop');expect(page.locator('#gps-consent')).not_to_be_checked();page.evaluate('releaseStart()');page.wait_for_function('()=>!missionBusy')
            assert page.evaluate('gpsWatch===null&&gpsSession===null&&testWatches.length===2');wait_inactive(page)
            page.evaluate('()=>{api=realApi;}');start()
            # Early navigation cleanup is useful even if later pagehide delivery
            # is omitted. This dispatch is test-only; real reload is checked next.
            assert page.evaluate("()=>{const event=new Event('beforeunload',{cancelable:true});dispatchEvent(event);return !event.defaultPrevented&&gpsWatch===null&&gpsSession===null&&testWatches[2].cleared;}")
            wait_inactive(page)
            page.wait_for_function('()=>!missionBusy');page.evaluate("()=>dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
            assert page.evaluate('gpsSession===null&&testWatches.length===3')
            start()
            page.reload();expect(page.locator('#role')).to_contain_text('PUBLIC');expect(page.locator('#mission-panel')).to_be_hidden()
            assert page.evaluate("token===''&&gpsSession===null&&testWatches.length===0");wait_inactive(page)
            assert not errors,errors;assert not external,external
            result=dict(actual_browser_permission_denial=True,explicit_consent_required=True,denial_stops_watch_and_session=True,
                emulated_old_callbacks_ignored=True,pending_start_cancelled_and_compensated=True,reload_clears_credentials=True,
                early_navigation_stop_without_prompt=True,no_automatic_resume=True,actual_reload_keepalive_stop_observed=True,widths=[390,800],page_errors=errors,external_requests=0,provider_requests=0)
            (args.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
    finally:server.shutdown();server.server_close();thread.join();service.store.close()


if __name__=='__main__':main()
