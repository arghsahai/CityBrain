"""Offline public receipt races/timeouts. No report replay or role credential on reads."""
import argparse
import json
from pathlib import Path
import secrets
import sys
import threading
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.browser_controls import reveal_test_recovery,reveal_location_settings,reveal_receipt,reveal_role_access,choose_map_point
from citybrain.live.missions import Missions
from citybrain.live.server import Credentials,make_server
from citybrain.live.service import LiveService


def main():
    from playwright.sync_api import sync_playwright,expect
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False);service=LiveService();missions=Missions(service);keys=[]
    point=service.graph.point_at(next(iter(service.graph.edges)),.5)
    for kind in ('OTHER_TEST','ROAD_HAZARD'):
        report=service.submit(dict(test=True,confirmed=True,type=kind,coordinates=point));keys.append(missions.create(report)['id'])
    missions.action(keys[1],dict(action='VERIFY'))
    operator=secrets.token_urlsafe(32);server=make_server(service,Credentials(operator),0)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();base=f'http://127.0.0.1:{server.server_port}'
    errors=[];external=[];read_credentials=[];reports=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome',headless=True);context=browser.new_context(viewport=dict(width=390,height=900))
            context.add_init_script('window.testIntervals=[];const interval=setInterval;window.setInterval=(...args)=>{const id=interval(...args);testIntervals.push(id);return id;};')
            def restrict(route):
                if route.request.url.startswith(base+'/'):route.continue_()
                else:external.append(route.request.url.split('?')[0]);route.abort()
            context.route('**/*',restrict)
            def request(row):
                if '/api/live/mission-timeline?' in row.url:read_credentials.append('authorization' in row.headers)
                if row.method=='POST' and row.url.endswith('/api/live/incidents'):reports.append(1)
            def page_for():
                page=context.new_page();page.on('pageerror',lambda error:errors.append(str(error)));page.on('request',request)
                page.goto(base+'/citizen?fallback=1');page.wait_for_function('()=>state!==null&&refreshing===0')
                page.evaluate('()=>testIntervals.forEach(clearInterval)');return page
            def hold(page,fail=False):
                page.evaluate("""fail=>{window.realReceiptApi=api;let first=true;api=async(path,...args)=>{
                  const held=path.startsWith('mission-timeline?')&&first;if(held)first=false;
                  const result=await realReceiptApi(path,...args);
                  if(held){window.receiptHeld=true;await new Promise(resolve=>window.releaseReceipt=resolve);window.receiptDelivered=true;if(fail)throw new Error('Injected obsolete failure');}
                  return result;
                };}""",fail)
            def check(page,key):reveal_receipt(page);page.fill('#citizen-id',key);page.locator('#citizen-id').press('Enter')
            empty=page_for();empty.check('#confirm');empty.locator('#report-form button[type=submit]').click();expect(empty.locator('#longitude')).to_be_visible();expect(empty.locator('#longitude')).to_be_focused();assert not reports
            choose_map_point(empty,point);expect(empty.locator('.map-title p')).to_have_text('Selected TEST map point · review before reporting');empty.locator('#citizen-coordinates > summary').click()
            for width in (390,430,800,1440):
                for theme in ('light','dark'):
                    empty.set_viewport_size(dict(width=width,height=1000));empty.evaluate('t=>document.documentElement.dataset.theme=t',theme)
                    empty.evaluate("()=>{const n=document.getElementById('report'),aside=document.querySelector('aside');if(innerWidth>800){scrollTo(0,0);aside.scrollTop+=n.getBoundingClientRect().top-aside.getBoundingClientRect().top;}else scrollTo(0,n.getBoundingClientRect().top+scrollY-12);}")
                    assert empty.evaluate('document.documentElement.scrollWidth<=innerWidth');empty.screenshot(path=str(args.output/f'citizen-simple-{width}-{theme}.png'),animations='disabled')
            empty.close()
            page=page_for();hold(page);check(page,keys[0]);page.wait_for_function('()=>window.receiptHeld===true')
            missions.action(keys[0],dict(action='VERIFY'))
            check(page,keys[1]);expect(page.locator('#citizen-state')).to_contain_text('VERIFIED')
            check(page,keys[0]);expect(page.locator('#citizen-state')).to_contain_text('VERIFIED')
            page.evaluate('()=>releaseReceipt()');page.wait_for_function('()=>window.receiptDelivered===true')
            expect(page.locator('#citizen-state')).to_contain_text('VERIFIED')
            page=page_for();hold(page,fail=True);check(page,keys[0]);page.wait_for_function('()=>window.receiptHeld===true')
            check(page,keys[1]);expect(page.locator('#citizen-state')).to_contain_text('VERIFIED')
            page.evaluate('()=>releaseReceipt()');page.wait_for_function('()=>window.receiptDelivered===true')
            expect(page.locator('#citizen-state')).to_contain_text('VERIFIED')
            page=page_for();hold(page);check(page,keys[0]);page.wait_for_function('()=>window.receiptHeld===true')
            page.click('#citizen-clear');page.evaluate('()=>releaseReceipt()');page.wait_for_function('()=>window.receiptDelivered===true')
            expect(page.locator('#citizen-id')).to_have_value('');expect(page.locator('#citizen-state')).to_have_text('')
            expect(page.locator('#citizen-timeline')).to_have_text('');expect(page.locator('#receipt-panel')).to_have_attribute('aria-busy','false')
            # Timeout/retry uses the actual shared eight-second deadline.
            page=page_for();reveal_role_access(page);page.fill('#token',operator);page.locator('#token').press('Enter');expect(page.locator('#role')).to_contain_text('OPERATOR')
            reveal_receipt(page);page.fill('#citizen-id',keys[0])
            assert page.evaluate("""async()=>{const original=fetch;fetch=(url,options)=>String(url).includes('mission-timeline?')?new Promise((resolve,reject)=>options.signal.addEventListener('abort',()=>reject(new DOMException('Timeout','AbortError')))):original(url,options);
              try{await refreshReceipt(true);return document.getElementById('citizen-state').textContent.includes('Status unavailable')&&receiptRequest===null;}
              finally{fetch=original;}}
            """)
            expect(page.locator('#citizen-timeline')).to_have_text('')
            for width in (390,800):
                page.set_viewport_size(dict(width=width,height=900));assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                page.locator('#citizen-state').screenshot(path=str(args.output/f'receipt-retry-{width}.png'))
            page.click('#citizen-check');expect(page.locator('#citizen-state')).to_contain_text('VERIFIED')
            context.set_offline(True);page.evaluate('()=>refreshReceipt(true)')
            expect(page.locator('#citizen-state')).to_contain_text('Status unavailable');expect(page.locator('#citizen-timeline')).to_have_text('')
            context.set_offline(False);page.click('#citizen-check');expect(page.locator('#citizen-state')).to_contain_text('VERIFIED')
            page.click('#logout');expect(page.locator('#citizen-id')).to_have_value('');expect(page.locator('#citizen-timeline')).to_have_text('')
            assert read_credentials and not any(read_credentials)
            assert not reports and not external and not errors
            result=dict(late_success_and_aba_ignored=True,late_failure_ignored=True,forget_cancels_pending_read=True,
                timeout_seconds=8,retry_after_timeout_and_outage=True,public_reads_omit_authorization=True,logout_forgets_receipt=True,
                keyboard_receipt_check=True,report_post_requests=0,widths=[390,800],page_errors=errors,external_requests=0,provider_requests=0)
            (args.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
    finally:server.shutdown();server.server_close();thread.join();service.store.close()


if __name__=='__main__':main()
