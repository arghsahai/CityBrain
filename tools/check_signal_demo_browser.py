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
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    comparison=matched_demo(args.output/'simulation')
    assert comparison['valid_comparison']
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
            expect(page.locator('#signal-demo-junctions')).to_contain_text('RESTORED')
            expect(page.locator('#signal-demo-junctions')).to_contain_text('program 0')
            expect(page.locator('#signal-demo-metrics')).to_contain_text('background mean time loss')
            page.locator('#signal-demo-panel summary').click()
            expect(page.locator('#signal-demo-events')).to_contain_text('SIMULATED_PRIORITY_ACTIVE')
            for width in (800,390):
                page.set_viewport_size(dict(width=width,height=1000));assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                page.locator('#signal-demo-panel').screenshot(path=str(args.output/f'signal-demo-{width}.png'))
            page.click('#logout');expect(page.locator('#signal-demo-panel')).to_be_hidden()
            expect(page.locator('#signal-demo-events')).to_have_text('')
            assert not errors,errors;assert not external,external
            result=dict(source='REAL_SUMO_RECORDING_DISPLAYED_AS_DECLARED_LOCAL_REPLAY',restoration_readback_displayed=True,
                no_browser_actuation=True,logout_clears_recording=True,widths=[800,390],page_errors=errors,external_requests=external,provider_requests=0)
            (args.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
    finally:server.shutdown();server.server_close();thread.join();service.store.close()


if __name__=='__main__':main()
