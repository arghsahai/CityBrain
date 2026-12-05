"""Offline reference-loss recovery in crew/operator views; no automatic availability."""
import argparse
import json
from pathlib import Path
import secrets
import sys
import threading
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.browser_controls import reveal_test_recovery,reveal_location_settings,reveal_receipt,reveal_role_access,choose_map_point
from citybrain.chennai.network import PILOT
from citybrain.live.missions import Missions
from citybrain.live.server import Credentials,make_server
from citybrain.live.service import LiveService


def main():
    from playwright.sync_api import sync_playwright,expect
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False);service=LiveService();missions=Missions(service)
    path=next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()));point=service.graph.point_at(path[0],.5);keys=[];creds=[]
    for i,kind in enumerate(('OTHER_TEST','ROAD_HAZARD'),1):
        missions.fleet(dict(id=f'TEST-{i}',available=True,edge=path[0],coordinates=point))
        incident=service.submit(dict(test=True,confirmed=True,type=kind,coordinates=service.graph.point_at(path[10],.5)))
        key=missions.create(incident)['id'];missions.action(key,dict(action='VERIFY'));missions.action(key,dict(action='ASSIGN',ambulance_id=f'TEST-{i}',incident_edge=path[10]));keys.append(key)
        creds.append(missions.crew.enroll(dict(crew_id=f'TEST-CREW-{i}',ambulance_id=f'TEST-{i}'))['token'])
    missions.route(keys[0],dict(incident_edge=path[10]));missions.action(keys[0],dict(action='APPROVE',recommendation_id=missions.get(keys[0])['recommendation']['id']))
    operator=secrets.token_urlsafe(32);server=make_server(service,Credentials(operator),0);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f'http://127.0.0.1:{server.server_port}';errors=[];external=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome',headless=True);context=browser.new_context(viewport=dict(width=800,height=900))
            context.add_init_script("window.testIntervals=[];const interval=setInterval;window.setInterval=(...args)=>{const id=interval(...args);testIntervals.push(id);return id;};window.testWatch=null;Object.defineProperty(navigator,'geolocation',{value:{watchPosition(ok){testWatch=ok;return 1;},clearWatch(){testWatch=null;}}});")
            def restrict(route):
                if route.request.url.startswith(base+'/'):route.continue_()
                else:external.append(route.request.url.split('?')[0]);route.abort()
            context.route('**/*',restrict)
            def page_for(workspace,token):
                page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+'/'+workspace+'?fallback=1')
                page.fill('#token',token);page.locator('#token').press('Enter');expect(page.locator('#mission-panel')).to_be_visible()
                page.wait_for_function('()=>refreshing===0&&!missionBusy');page.evaluate('()=>testIntervals.forEach(clearInterval)');return page
            crew=page_for('crew',creds[0]);op=page_for('control',operator)
            expect(crew.locator('[data-mission=START]')).to_be_enabled()
            reveal_location_settings(crew)
            reveal_test_recovery(crew);crew.fill('#mission-edge',path[0]);crew.check('#gps-consent');crew.click('#gps-start');crew.wait_for_function('()=>gpsSession!==null')
            crew.evaluate('point=>testWatch({coords:{longitude:point[0],latitude:point[1],accuracy:5},timestamp:Date.now()})',point)
            expect(crew.locator('#gps-status')).to_contain_text('accuracy')
            service.store.delete('incidents',missions.get(keys[0])['incident_id'])
            crew.evaluate('()=>refresh()');expect(crew.locator('#mission-recovery')).to_contain_text('Navigation blocked')
            expect(crew.locator('[data-mission=START]')).to_be_disabled();expect(crew.locator('#mission-route')).to_be_disabled()
            assert crew.evaluate('gpsSession===null&&testWatch===null')
            assert not service.store.get('gps','TEST-CREW-1')['active']
            assert missions.get(keys[0])['state']=='ASSIGNED' and not missions.get(keys[0])['arrival_confirmations']
            op.click('#mission-refresh');op.select_option('#mission-choice',keys[1]);op.wait_for_function('(key)=>selectedMission?.id===key&&!missionBusy',arg=keys[1])
            reveal_test_recovery(op);op.fill('#mission-incident-edge',path[10]);op.click('#mission-route');op.wait_for_function("()=>selectedMission?.recommendation?.status==='PENDING_OPERATOR_REVIEW'&&!missionBusy")
            op.select_option('#mission-choice',keys[0]);op.wait_for_function('(key)=>selectedMission?.id===key&&!missionBusy',arg=keys[0])
            op.locator('[data-mission=CANCEL]').click();expect(op.locator('#mission-state')).to_have_text('CANCELLED');expect(op.locator('#mission-recovery')).to_have_text('')
            assert service.store.get('fleet','TEST-1')['available']  # Explicit authorized cancellation.
            second=page_for('crew',creds[1]);old=service.store.get('fleet','TEST-2')['updated_at']
            service.store.delete('missions',keys[1]);second.evaluate('()=>refresh()')
            expect(second.locator('#mission-state')).to_have_text('No active TEST mission')
            expect(second.locator('#mission-recovery')).to_contain_text('resource unavailable')
            row=service.store.get('fleet','TEST-2');assert not row['available'] and row['mission_id'] is None and row['updated_at']==old
            for width in (800,390):
                second.set_viewport_size(dict(width=width,height=900));assert second.evaluate('document.documentElement.scrollWidth<=innerWidth')
                second.locator('#mission-recovery').screenshot(path=str(args.output/f'retained-recovery-{width}.png'))
            reveal_test_recovery(second);second.fill('#longitude',str(point[0]));second.fill('#latitude',str(point[1]));second.fill('#mission-edge',path[0]);second.click('#fleet-save')
            expect(second.locator('#notice')).to_contain_text('MANUAL_TEST');expect(second.locator('#mission-recovery')).to_have_text('')
            assert service.store.get('fleet','TEST-2')['available']
            assert not errors and not external
            result=dict(missing_incident_blocks_navigation=True,sharing_stopped=True,healthy_queue_remains_usable=True,
                explicit_operator_cancellation=True,orphan_resource_stays_unavailable=True,old_position_timestamp_preserved=True,
                fresh_manual_update_required=True,arrival_not_inferred=True,widths=[800,390],page_errors=errors,external_requests=0,provider_requests=0)
            (args.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
    finally:server.shutdown();server.server_close();thread.join();service.store.close()


if __name__=='__main__':main()
