"""Offline stale-view conflicts in separate operator tabs; no action replay."""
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
    args.output.mkdir(parents=True,exist_ok=False);service=LiveService();missions=Missions(service)
    path=next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()));keys=[]
    for i,kind in enumerate(('OTHER_TEST','ROAD_HAZARD'),1):
        missions.fleet(dict(id=f'TEST-{i}',available=True,edge=path[0],coordinates=service.graph.point_at(path[0],.5)))
        incident=service.submit(dict(test=True,confirmed=True,type=kind,coordinates=service.graph.point_at(path[10],.5)))
        key=missions.create(incident)['id'];missions.action(key,dict(action='VERIFY'));keys.append(key)
    credential=secrets.token_urlsafe(32);server=make_server(service,Credentials(credential),0)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();base=f'http://127.0.0.1:{server.server_port}';errors=[];external=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome',headless=True);context=browser.new_context(viewport=dict(width=800,height=900))
            context.add_init_script('window.testIntervals=[];const interval=setInterval;window.setInterval=(...args)=>{const id=interval(...args);testIntervals.push(id);return id;};')
            def restrict(route):
                if route.request.url.startswith(base+'/'):route.continue_()
                else:external.append(route.request.url.split('?')[0]);route.abort()
            context.route('**/*',restrict)
            def operator(key):
                page=context.new_page();page.on('pageerror',lambda error:errors.append(str(error)));page.goto(base+'/control?fallback=1')
                page.fill('#token',credential);page.locator('#login-form button[type=submit]').click();expect(page.locator('#mission-panel')).to_be_visible()
                page.evaluate('()=>testIntervals.forEach(clearInterval)')  # Deliberately retain an obsolete view.
                page.select_option('#mission-choice',key);expect(page.locator('#mission-state')).to_have_text('VERIFIED')
                page.wait_for_function('()=>!missionBusy&&refreshing===0');reveal_test_recovery(page);page.fill('#fleet-id','TEST-1');page.fill('#mission-incident-edge',path[10]);return page
            first,second=operator(keys[0]),operator(keys[1])
            first.locator('[data-mission=ASSIGN]').click();expect(first.locator('#mission-state')).to_have_text('ASSIGNED')
            second.locator('[data-mission=ASSIGN]').click();expect(second.locator('#notice')).to_contain_text('Current state refreshed')
            expect(second.locator('#notice')).to_contain_text('AMBULANCE_UNAVAILABLE_OR_UNREACHABLE')
            assert missions.get(keys[1])['ambulance_id'] is None
            second.click('#mission-rank');expect(second.locator('#fleet-ranking')).to_contain_text('TEST-2')
            expect(second.locator('#fleet-ranking')).not_to_contain_text('TEST-1')
            second.fill('#fleet-id','TEST-2');second.locator('[data-mission=ASSIGN]').click();expect(second.locator('#mission-state')).to_have_text('ASSIGNED')
            assert missions.get(keys[0])['ambulance_id']=='TEST-1' and missions.get(keys[1])['ambulance_id']=='TEST-2'
            first.click('#mission-route');first.wait_for_function("()=>selectedMission?.recommendation?.status==='PENDING_OPERATOR_REVIEW'&&!missionBusy&&refreshing===0")
            second.select_option('#mission-choice',keys[0]);second.click('#mission-refresh')
            second.wait_for_function("()=>selectedMission?.recommendation?.status==='PENDING_OPERATOR_REVIEW'&&!missionBusy&&refreshing===0")
            original=missions.get(keys[0])['recommendation']['id']
            missions.position(keys[0],dict(edge=path[1],coordinates=service.graph.point_at(path[1],.5)))
            current=missions.get(keys[0])['recommendation']['id'];assert current!=original
            assert second.evaluate('(id)=>selectedMission.recommendation.id===id',original)
            second.locator('[data-mission=APPROVE]').click();expect(second.locator('#notice')).to_contain_text('RECOMMENDATION_CHANGED_REVIEW_AGAIN')
            assert missions.get(keys[0])['recommendation']['status']=='PENDING_OPERATOR_REVIEW'
            assert not any(e['action']=='APPROVE' for e in missions.get(keys[0])['history'])
            first.click('#mission-refresh');first.wait_for_function('(id)=>selectedMission?.recommendation?.id===id&&!missionBusy&&refreshing===0',arg=current)
            first.locator('[data-mission=APPROVE]').click();first.wait_for_function("()=>selectedMission?.recommendation?.status==='APPROVED'")
            second.locator('[data-mission=APPROVE]').click();expect(second.locator('#notice')).to_contain_text('INVALID_RECOMMENDATION_TRANSITION')
            expect(second.locator('[data-mission=APPROVE]')).to_be_disabled()
            assert sum(e['action']=='APPROVE' for e in missions.get(keys[0])['history'])==1
            for width in (800,390):
                second.set_viewport_size(dict(width=width,height=900));assert second.evaluate('document.documentElement.scrollWidth<=innerWidth')
                second.locator('#notice').screenshot(path=str(args.output/f'conflict-{width}.png'))
            assert not errors,errors;assert not external,external
            result=dict(separate_operator_tabs=True,polling_paused_to_hold_stale_view=True,unavailable_assignment_refreshed=True,
                explicit_alternate_assignment=True,changed_route_requires_new_review=True,duplicate_approval_not_applied=True,
                action_not_replayed=True,widths=[800,390],page_errors=errors,external_requests=0,provider_requests=0)
            (args.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
    finally:server.shutdown();server.server_close();thread.join();service.store.close()


if __name__=='__main__':main()
