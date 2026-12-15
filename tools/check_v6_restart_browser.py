"""Actual disposable SUMO/server replacement: explicit recovery, no replay or stale reply."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil
import tempfile
import threading
from playwright.async_api import async_playwright
from citybrain.live.graph import PilotGraph
from citybrain.v6.coordinator import Coordinator
from citybrain.v6.server import make_server
from citybrain.v6.simulation import Simulation


class Owned:
    def __init__(self, port=0, prior=False):
        self.tmp = tempfile.TemporaryDirectory(prefix='v6-restart-check-')
        self.c = Coordinator(PilotGraph(), Path(self.tmp.name) / 'test.sqlite')
        self.sim = Simulation(self.c, self.tmp.name, speed=1)
        self.server = make_server(self.c, port)
        self.port = self.server.server_port
        self.closed = False
        self.sim.start()
        if prior:
            # Test-only old event history; never fabricated movement or arrival.
            with self.c.change():
                for _ in range(1000):
                    self.c.emit('TEST_PRIOR_ACTIVITY')
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def close(self):
        if self.closed:
            return
        self.closed = True
        self.server.closing.set()
        self.server.shutdown()
        self.server.server_close()
        self.sim.close()
        self.thread.join()
        self.c.db.close()
        self.tmp.cleanup()


async def main(output):
    output.mkdir(parents=True, exist_ok=False)
    old = Owned(prior=True)
    new = None
    release = asyncio.Event()
    committed = asyncio.Event()
    delivered = asyncio.Event()
    errors = []
    external = []
    try:
        async with async_playwright() as p:
            options = dict(headless=True)
            if shutil.which('chromium'):
                options.update(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
            browser = await p.chromium.launch(**options)
            ctx = await browser.new_context(viewport=dict(width=390, height=844))
            base = f'http://127.0.0.1:{old.port}'
            async def boundary(route):
                if route.request.url.startswith(base + '/'):
                    await route.continue_()
                else:
                    external.append(route.request.url)
                    await route.abort()
            await ctx.route('**/*', boundary)
            page = await ctx.new_page()
            page.on('pageerror', lambda e: errors.append(str(e)))
            crew=await ctx.new_page();crew.on('pageerror',lambda e:errors.append(str(e)))
            await crew.goto(base+'/crew')
            await crew.get_by_role('heading',name='Ready when needed.').wait_for()
            async def delayed(route):
                response = await route.fetch()
                assert response.status == 200
                committed.set()
                await release.wait()
                await route.fulfill(response=response)
                delivered.set()
            await ctx.route('**/api/v6/report', delayed)
            await page.goto(base + '/citizen')
            await page.get_by_role('button', name='Try the suggested TEST location').click()
            await page.get_by_role('button', name='Confirm this location').click()
            await page.get_by_role('button', name='Send TEST report').click()
            await asyncio.wait_for(committed.wait(), 5)
            assert len(old.c.snapshot()['missions']) == 1
            old_version = old.c.snapshot()['version']
            old_session = old.c.snapshot()['session_id']
            old.close()
            new = Owned(old.port)
            await page.get_by_role('heading', name='TEST session restarted.').wait_for(timeout=12000)
            assert new.c.snapshot()['version'] < old_version
            assert not new.c.snapshot()['missions']
            rejected=await ctx.request.post(base+'/api/v6/report',headers={'X-CityBrain-Test':'local-only','X-CityBrain-Session':old_session},data=dict(command='stale_session_attempt',coordinates=new.c.example,confirmed=True))
            assert rejected.status==409 and (await rejected.json())['error']=='TEST_SESSION_CHANGED'
            assert not new.c.snapshot()['missions']
            assert await page.get_by_role('img', name='Reported TEST incident', exact=True).count() == 0
            assert await page.get_by_role('button', name='Send TEST report').count() == 0
            # Exercise controls/gestures while view/state are absent, on both roles.
            await crew.get_by_role('heading',name='TEST session restarted.').wait_for(timeout=12000)
            for target in [page,crew]:
                for name in ['Zoom in','Zoom out','Recenter map']:assert await target.get_by_role('button',name=name,exact=True).is_disabled()
                await target.evaluate("""() => {
                for (const id of ['zoom-in','zoom-out','recenter']) document.getElementById(id).click();
                const svg=document.getElementById('fallback');
                for (const key of ['ArrowLeft','+','-']) svg.dispatchEvent(new KeyboardEvent('keydown',{key,bubbles:true}));
                svg.dispatchEvent(new PointerEvent('pointerdown',{pointerId:42,button:0,clientX:100,clientY:200}));
                svg.dispatchEvent(new PointerEvent('pointermove',{pointerId:42,clientX:120,clientY:230}));
                svg.dispatchEvent(new PointerEvent('pointercancel',{pointerId:42}));
                svg.dispatchEvent(new WheelEvent('wheel',{deltaY:-100,bubbles:true}));
            }""")
            await page.wait_for_timeout(100)
            assert not errors, ('M1-RECOVERY-002', errors)
            await page.screenshot(path=str(output / 'restart-recovery.png'))
            release.set()
            await asyncio.wait_for(delivered.wait(), 3)
            await page.wait_for_timeout(100)
            await page.get_by_role('heading', name='TEST session restarted.').wait_for()
            assert not new.c.snapshot()['missions'], 'Old action must not replay into replacement session'
            await ctx.unroute('**/api/v6/report', delayed)
            await page.get_by_role('button', name='Open fresh TEST session').click()
            await page.get_by_role('heading', name='Where is help needed?').wait_for()
            assert not new.c.snapshot()['missions']
            await page.get_by_role('button',name='Zoom in',exact=True).wait_for()
            assert await page.get_by_role('button',name='Zoom in',exact=True).is_enabled()
            await page.get_by_role('button',name='Zoom in',exact=True).click()
            await page.screenshot(path=str(output / 'fresh-session.png'))
            # Initial page load keeps map controls inactive while geography is pending.
            init=await ctx.new_page();init.on('pageerror',lambda e:errors.append(str(e)))
            ready=asyncio.Event()
            async def geography(route):
                await ready.wait();await route.continue_()
            await init.route('**/api/v6/geography',geography)
            await init.goto(base+'/citizen',wait_until='commit')
            await init.get_by_role('button',name='Zoom in',exact=True).wait_for()
            assert await init.get_by_role('button',name='Zoom in',exact=True).is_disabled()
            await init.evaluate("document.getElementById('fallback').dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowLeft'}))")
            ready.set();await init.get_by_role('heading',name='Where is help needed?').wait_for();await init.close()
            # A new report is created only after explicit recovery and a new user action.
            await page.get_by_role('button', name='Try the suggested TEST location').click()
            await page.get_by_role('button', name='Confirm this location').click()
            await page.get_by_role('button', name='Send TEST report').click()
            await page.get_by_role('heading', name='Finding your ambulance').wait_for()
            assert len(new.c.snapshot()['missions']) == 1
            assert not errors and not external, (errors, external)
            await browser.close()
        result = dict(status='PASS',actual_owned_sumo=True,inactive_map_controls_guarded=True,citizen_and_crew_recovery=True,initialization_guarded=True,high_old_version=old_version,lower_new_version_detected=True,old_report_cleared=True,late_committed_response_ignored=True,no_write_replay=True,stale_session_write_rejected=True,explicit_reload_required=True,new_report_only_after_user_action=True,page_errors=errors,external_requests=external)
        (output / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
        print(json.dumps(result, indent=2))
    finally:
        release.set()
        old.close()
        if new:
            new.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    asyncio.run(main(args.output))
