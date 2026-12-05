"""Offline read-only control-center display of a real isolated SUMO recording."""
import argparse
import json
from pathlib import Path
import secrets
import sys
import threading
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from citybrain.signal_priority.demo import matched_demo
from citybrain.live.signal_demo import SignalDemoRecording
from citybrain.live.service import LiveService
from citybrain.live.server import Credentials,make_server


def main():
    from playwright.sync_api import sync_playwright,expect
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--scenario',choices=['matched','route-change','readback-failure'],default='matched');args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    comparison=matched_demo(args.output/'simulation',scenario=args.scenario)
    assert comparison['valid_comparison']==(args.scenario=='matched')
    service=LiveService();service.signal_demo=SignalDemoRecording(args.output/'simulation/comparison.json')
    token=secrets.token_urlsafe(32);server=make_server(service,Credentials(token),0)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f'http://127.0.0.1:{server.server_port}';errors=[];external=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome',headless=True);context=browser.new_context(viewport=dict(width=1440,height=1000))
            def restrict(route):
                if route.request.url.startswith(base+'/'):route.continue_()
                else:external.append(route.request.url.split('?')[0]);route.abort()
            context.route('**/*',restrict);page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(base+'/control?fallback=1');expect(page.locator('#signal-demo-panel')).to_be_hidden()
            page.fill('#token',token);page.locator('#login-form button[type=submit]').click()
            expect(page.locator('#signal-demo-panel')).to_be_visible()
            expect(page.locator('#signal-demo-source')).to_contain_text('DECLARED_LOCAL_SIMULATION_REPLAY')
            expect(page.locator('#signal-demo-source')).to_contain_text('Not a live controller')
            if args.scenario=='readback-failure':
                expect(page.locator('#signal-demo-junctions')).to_contain_text('FAILED_SAFE')
                expect(page.locator('#signal-demo-junctions')).to_contain_text('Restoration NOT VERIFIED')
            else:
                expect(page.locator('#signal-demo-junctions')).to_contain_text('RESTORED')
                expect(page.locator('#signal-demo-junctions')).to_contain_text('program 0')
            if args.scenario!='matched':
                metrics=page.locator('#signal-demo-metrics').inner_text()
                assert 'Comparison unavailable' in metrics and 'Do not infer a travel benefit' in metrics
                assert all(value not in metrics for value in ('null','undefined','→'))
            expect(page.locator('#signal-demo-metrics')).to_contain_text('background mean time loss')
            expect(page.locator('#signal-playback')).to_be_visible()
            page.locator('#signal-playback-time').fill('15');expect(page.locator('#signal-playback-status')).to_contain_text('saved t=15')
            expect(page.locator('#signal-playback-states')).to_contain_text('FAILED_SAFE' if args.scenario=='readback-failure' else 'SIMULATED_PRIORITY_ACTIVE')
            page.evaluate('()=>refresh()');expect(page.locator('#signal-playback-time')).to_have_value('15')
            page.select_option('#signal-playback-arm','normal');page.locator('#signal-playback-time').fill('15');expect(page.locator('#signal-playback-states')).not_to_contain_text('SIMULATED_PRIORITY_ACTIVE')
            page.select_option('#signal-playback-arm','priority');page.locator('#signal-playback-time').fill('15')
            page.click('#signal-playback-toggle');expect(page.locator('#signal-playback-toggle')).to_contain_text('Pause');page.click('#signal-playback-toggle')
            if args.scenario=='route-change':
                page.locator('#signal-playback-time').fill('24');expect(page.locator('#signal-playback-states')).to_contain_text('Route changed or vehicle was unobserved')
            elif args.scenario=='readback-failure':
                page.locator('#signal-playback-time').fill('15');expect(page.locator('#signal-playback-states')).to_contain_text('1 s before this frame')
                expect(page.locator('#signal-playback-states')).to_contain_text('Owned simulation stopped; restoration is not verified')
            page.locator('#signal-demo-panel summary').click()
            expect(page.locator('#signal-demo-events')).to_contain_text('SIMULATED_PRIORITY_ACTIVE')
            reason={'matched':'Passage recorded on the expected outgoing lane','route-change':'Route changed or vehicle was unobserved','readback-failure':'Controller failed safe'}[args.scenario]
            expect(page.locator('#signal-demo-events')).to_contain_text(reason)
            for width in (390,430,800,1440):
                page.set_viewport_size(dict(width=width,height=1000));assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                for theme in ('light','dark'):
                    page.evaluate('(theme)=>document.documentElement.dataset.theme=theme',theme)
                    page.evaluate("()=>{const section=document.getElementById('signal-playback'),aside=document.querySelector('aside');if(innerWidth>800){scrollTo(0,0);aside.scrollTop+=section.getBoundingClientRect().top-aside.getBoundingClientRect().top;}else scrollTo(0,section.getBoundingClientRect().top+scrollY-12);}")
                    contrast=page.evaluate(r"""()=>['theme-toggle','map-zoom-in','signal-playback-toggle'].map(id=>{const style=getComputedStyle(document.getElementById(id)),lum=color=>{const c=color.match(/[\d.]+/g).slice(0,3).map(n=>Number(n)/255).map(n=>n<=.04045?n/12.92:((n+.055)/1.055)**2.4);return .2126*c[0]+.7152*c[1]+.0722*c[2];},a=lum(style.color),b=lum(style.backgroundColor);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);})""")
                    assert min(contrast)>=4.5,(width,theme,contrast)
                    page.screenshot(path=str(args.output/f'signal-{args.scenario}-{width}-{theme}.png'),animations='disabled')
            page.click('#logout');expect(page.locator('#signal-demo-panel')).to_be_hidden()
            expect(page.locator('#signal-demo-events')).to_have_text('');expect(page.locator('#signal-playback')).to_be_hidden();assert page.evaluate('replayTimer===null&&replayData===null')
            assert not errors,errors;assert not external,external
            result=dict(source='REAL_SUMO_RECORDING_DISPLAYED_AS_DECLARED_LOCAL_REPLAY',scenario=args.scenario,restoration_readback_displayed=args.scenario!='readback-failure',terminal_failure_no_restoration_claim=args.scenario=='readback-failure',safe_transition_reasons=True,
                actual_position_and_signal_playback=True,normal_priority_selectable=True,poll_keeps_scrubber=True,pause_and_logout_cleanup=True,no_browser_actuation=True,logout_clears_recording=True,widths=[390,430,800,1440],themes=['light','dark'],page_errors=errors,external_requests=external,provider_requests=0)
            (args.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
    finally:server.shutdown();server.server_close();thread.join();service.store.close()


if __name__=='__main__':main()
