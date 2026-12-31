"""Keep one crew subscription open and silent past an actual SUMO offer expiry."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil
import threading

from playwright.async_api import async_playwright
from citybrain.v6.server import make_server
from tools.check_v6_browser import service, until


async def main(output):
    output.mkdir(parents=True, exist_ok=False)
    release, sent, retry = threading.Event(), threading.Event(), threading.Event()
    writes, errors = [], []

    def stalled_server(c, port):
        server = make_server(c, port)

        class Handler(server.RequestHandlerClass):
            def do_GET(self):
                if not self.path.startswith('/api/v6/events?'):
                    return super().do_GET()
                self.boundary()
                if sent.is_set():
                    retry.set()
                    release.wait(30)
                    return super().do_GET()
                self.send_response(200)
                self.response_headers('text/event-stream')
                self.end_headers()
                snapshot = c.snapshot('crew', 'TEST-1')
                self.wfile.write(('data: '+json.dumps(snapshot)+'\n\n').encode())
                self.wfile.flush()
                sent.set()
                release.wait(30)

        server.RequestHandlerClass = Handler
        return server

    with service(speed=1, manual=True, offer=10, server_factory=stalled_server) as (c, sim, url):
        mission = c.report(dict(command='silent_offer', coordinates=c.example, confirmed=True))
        assert mission['offer']['ambulance'] == 'TEST-1'
        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
            tab = await browser.new_page(viewport=dict(width=390, height=844), color_scheme='dark')
            tab.on('pageerror', lambda e: errors.append(str(e)))

            async def local(route):
                if not route.request.url.startswith(url+'/'):
                    errors.append('Nonlocal request')
                    return await route.abort()
                if route.request.method == 'POST':
                    writes.append('POST')
                await route.continue_()

            await tab.route('**/*', local)
            try:
                await tab.goto(url+'/crew')
                await until(sent.is_set, 5)
                await tab.locator('#accept:enabled').wait_for()
                for _ in range(22):
                    sim.tick()
                    assert not sim.terminal
                assert c.snapshot()['missions'][mission['id']]['offer']['ambulance'] == 'TEST-2'
                for _ in range(125):
                    if retry.is_set():
                        break
                    await asyncio.sleep(.1)
                data = dict(retry=retry.is_set(), stale_action=await tab.locator('#accept:enabled').is_visible(),
                            paused='Disconnected' in await tab.locator('#connection').inner_text(),
                            stale_route=bool(await tab.locator('#fallback g[stroke-width="5"] path').count()),
                            live_indicator=bool(await tab.locator('.map-tag.connected').count()),
                            server_time=c.state['time'], writes=writes, errors=errors)
                await tab.screenshot(path=output/'during.png')
                if retry.is_set():
                    release.set()
                    await tab.locator('#clock', has_text='11.0s').wait_for(timeout=5000)
                    await tab.get_by_text('Ready when needed.', exact=True).wait_for()
                    assert not await tab.locator('#accept').count()
                    await tab.locator('#ambulance').select_option('TEST-2')
                    await tab.locator('#accept:enabled').wait_for()
                    data['seconds_left'] = await tab.locator('#offer-seconds').inner_text()
                    await tab.screenshot(path=output/'reassigned.png')
            finally:
                release.set()
                await browser.close()
    (output/'result.json').write_text(json.dumps(data, indent=2)+'\n')
    print(data)
    assert data['retry'] and data['paused'] and not data['stale_action']
    assert not data['stale_route'] and not data['live_indicator']
    assert data['seconds_left'] == '9' and not writes and not errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    asyncio.run(main(parser.parse_args().output))
