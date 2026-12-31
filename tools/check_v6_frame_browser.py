"""An incomplete event cannot establish a replacement session or advance the clock."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil
import threading

from playwright.async_api import async_playwright
from citybrain.v6.server import make_server
from tools.check_v6_browser import service, until


async def scenario(browser, output, case):
    inject, resume, done, delivered = (threading.Event() for _ in range(4))
    errors, writes = [], []

    def damaged_server(c, port):
        server = make_server(c, port)

        class Handler(server.RequestHandlerClass):
            def do_GET(self):
                if not self.path.startswith('/api/v6/events?'):
                    return super().do_GET()
                self.boundary()
                self.send_response(200)
                self.response_headers('text/event-stream')
                self.end_headers()

                def event(data):
                    self.wfile.write(('data: '+json.dumps(data)+'\n\n').encode())
                    self.wfile.flush()

                event(c.snapshot('citizen'))
                if not inject.wait(15):
                    return
                frame = c.snapshot('citizen')
                if case == 'identity':
                    del frame['session_id']
                else:
                    del frame['fleet']
                    frame['version'] += 100
                    frame['time'] += 100
                event(frame)
                if resume.wait(15):
                    try:
                        event(c.snapshot('citizen'))
                    except OSError:
                        pass
                    delivered.set()
                done.wait(15)

        server.RequestHandlerClass = Handler
        return server

    with service(manual=True, speed=1, server_factory=damaged_server) as (c, sim, url):
        tab = await browser.new_page(viewport=dict(width=390, height=844))
        tab.on('pageerror', lambda e: errors.append(str(e)))

        async def guard(route):
            if not route.request.url.startswith(url+'/'):
                errors.append('External request')
                return await route.abort()
            if route.request.method == 'POST':
                writes.append('POST')
            await route.continue_()

        await tab.route('**/*', guard)
        try:
            await tab.goto(url+'/citizen')
            await tab.locator('#example').click()
            await tab.locator('#confirm:enabled').wait_for()
            inject.set()
            await tab.wait_for_function("""() => !document.querySelector('#confirm:enabled')
                || document.querySelector('#clock').textContent.includes('100.0s')""", timeout=5000)
            paused = await tab.locator('#confirm:disabled').is_visible()
            restarted = await tab.locator('#new-session').is_visible()
            clock = await tab.locator('#clock').inner_text()
            await tab.screenshot(path=output/(case+'-paused.png'))
            sim.tick()
            resume.set()
            await until(delivered.is_set, 5)
            for _ in range(25):
                if '0.5s' in await tab.locator('#clock').inner_text():
                    break
                await asyncio.sleep(.1)
            recovered = ('0.5s' in await tab.locator('#clock').inner_text()
                         and await tab.locator('#confirm:enabled').is_visible())
            await tab.screenshot(path=output/(case+'-resumed.png'))
            assert not c.snapshot()['missions']
            return dict(case=case, paused=paused, restarted=restarted, clock=clock,
                        recovered=recovered, writes=writes, errors=errors)
        finally:
            done.set()
            inject.set()
            resume.set()
            await tab.close()


async def main(output):
    output.mkdir(parents=True, exist_ok=False)
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        results = [await scenario(browser, output, case) for case in ('identity', 'version')]
        await browser.close()
    (output/'result.json').write_text(json.dumps(results, indent=2)+'\n')
    print(results)
    for row in results:
        assert row['paused'] and not row['restarted'] and row['clock'] == '· 0.0s'
        assert row['recovered'] and not row['writes'] and not row['errors']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    asyncio.run(main(parser.parse_args().output))
