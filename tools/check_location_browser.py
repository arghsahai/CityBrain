"""Offline one-shot location lifecycle; fixes are emulated, denial is real Chromium."""
import argparse
import json
from pathlib import Path
import secrets
import sys
import threading
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.browser_controls import reveal_test_recovery,reveal_location_settings,reveal_receipt,reveal_role_access,choose_map_point
from citybrain.live.server import Credentials,make_server
from citybrain.live.service import LiveService


def main():
    from playwright.sync_api import sync_playwright,expect
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False);service=LiveService();edges=list(service.graph.edges)
    a=service.graph.point_at(edges[0],.5);b=service.graph.point_at(edges[10],.5);assert a!=b
    server=make_server(service,Credentials(secrets.token_urlsafe(32)),0);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f'http://127.0.0.1:{server.server_port}';errors=[];external=[];reports=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome',headless=True)
            def prepare(context):
                def restrict(route):
                    if route.request.url.startswith(base+'/'):route.continue_()
                    else:external.append(route.request.url.split('?')[0]);route.abort()
                context.route('**/*',restrict)
                page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
                page.on('request',lambda r:reports.append(1) if r.method=='POST' and r.url.endswith('/api/live/incidents') else None)
                page.goto(base+'/citizen?fallback=1');page.wait_for_function('()=>state!==null&&refreshing===0')
                reveal_test_recovery(page);page.fill('#longitude',str(a[0]));page.fill('#latitude',str(a[1]));return page
            denied=browser.new_context(viewport=dict(width=390,height=900));denied.grant_permissions([],origin=base)
            page=prepare(denied);assert page.evaluate("async()=> (await navigator.permissions.query({name:'geolocation'})).state")=='denied'
            page.click('#location');expect(page.locator('#location-status')).to_contain_text('permission denied')
            expect(page.locator('#location-cancel')).to_be_hidden();expect(page.locator('#location')).to_be_enabled();denied.close()
            context=browser.new_context(viewport=dict(width=390,height=900))
            context.add_init_script("window.testLocations=[];Object.defineProperty(navigator,'geolocation',{value:{getCurrentPosition(ok,error,options){testLocations.push({ok,error,options});}}});")
            page=prepare(context);assert page.evaluate('testLocations.length===0')
            def start():
                before=page.evaluate('testLocations.length');page.click('#location');assert page.evaluate('testLocations.length')==before+1;return before
            def fix(index,point):page.evaluate('(args)=>testLocations[args.index].ok({coords:{longitude:args.point[0],latitude:args.point[1],accuracy:5},timestamp:Date.now()})',dict(index=index,point=point))
            def at(point):assert page.evaluate("point=>Math.abs(Number(document.getElementById('longitude').value)-point[0])<1e-6&&Math.abs(Number(document.getElementById('latitude').value)-point[1])<1e-6",point)
            page.check('#confirm');old=start();expect(page.locator('#confirm')).not_to_be_checked()
            page.evaluate('point=>selectPoint(point)',a);fix(old,b);at(a)
            old=start();page.fill('#longitude',str(a[0]));page.fill('#latitude',str(a[1]));page.evaluate('index=>testLocations[index].error({code:1})',old)
            expect(page.locator('#location-status')).to_have_text('');at(a)
            old=start();page.locator('#location-cancel').press('Enter');expect(page.locator('#location')).to_be_focused()
            new=start();fix(old,b);assert page.evaluate('locationSelection!==null');fix(new,b);at(b)
            expect(page.locator('#location-status')).to_contain_text('reported accuracy')
            page.check('#confirm');page.fill('#longitude',str(a[0]));expect(page.locator('#confirm')).not_to_be_checked()
            page.fill('#latitude',str(a[1]))
            for kind in ('nan','stale','outside'):
                index=start()
                page.evaluate("""args=>{const coords={longitude:args.point[0],latitude:args.point[1],accuracy:5};let timestamp=Date.now();
                  if(args.kind==='nan')coords.longitude=NaN;else if(args.kind==='stale')timestamp-=31000;else coords.longitude=0;
                  testLocations[args.index].ok({coords,timestamp});}""",dict(kind=kind,index=index,point=b))
                expect(page.locator('#location-status')).to_contain_text('outside' if kind=='outside' else 'invalid or stale');at(a)
            index=start();expect(page.locator('#location-status')).to_contain_text('timed out',timeout=16000)
            assert page.evaluate('locationSelection===null');fix(index,b);at(a)
            index=start();reveal_role_access(page);page.click('#logout');fix(index,b);at(a);assert page.evaluate('locationSelection===null')
            index=start();page.locator('#location-cancel').press('Enter');fix(index,b);at(a)
            for width in (390,800):
                page.set_viewport_size(dict(width=width,height=900));assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                page.locator('#location-status').screenshot(path=str(args.output/f'location-cancel-{width}.png'))
            page.reload();page.wait_for_function('()=>state!==null');assert page.evaluate('testLocations.length===0&&locationSelection===null')
            assert not errors and not external and not reports
            result=dict(actual_permission_denial=True,manual_pin_and_edits_cancel_old_callbacks=True,replacement_ignores_old_fix=True,
                invalid_stale_and_outside_fixes_rejected=True,selection_deadline_seconds=12,late_timeout_and_logout_results_ignored=True,
                coordinate_edits_clear_confirmation=True,keyboard_cancel=True,reload_never_requests_location=True,
                fixes_are_emulated=True,report_post_requests=0,widths=[390,800],page_errors=errors,external_requests=0,provider_requests=0)
            (args.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
    finally:server.shutdown();server.server_close();thread.join();service.store.close()


if __name__=='__main__':main()
