"""A transient SSE refusal must not require reloading any TEST workspace."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil
from urllib.parse import urlsplit

from playwright.async_api import async_playwright
from tools.check_v6_browser import service


async def main(output):
    output.mkdir(parents=True, exist_ok=False)
    errors, writes = [], []
    roles = ('citizen', 'crew', 'hospital', 'control')
    with service(speed=1, manual=True) as (c, sim, url):
        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
            counts = dict.fromkeys(roles, 0)
            release = asyncio.Event()

            async def open_tab(role):
                tab = await browser.new_page(viewport=dict(width=390 if role in roles[:2] else 1440, height=844))
                tab.on('pageerror', lambda e: errors.append(str(e)))

                async def intercept(route):
                    request = route.request
                    if not request.url.startswith(url+'/'):
                        errors.append('Unexpected external request')
                        return await route.abort()
                    if request.method == 'POST':
                        writes.append(role)
                    if urlsplit(request.url).path == '/api/v6/events':
                        counts[role] += 1
                        if counts[role] == 1:
                            return await route.fulfill(status=503, json={'error': 'STREAM_LIMIT'})
                        await release.wait()
                    await route.continue_()

                await tab.route('**/*', intercept)
                await tab.goto(url+'/'+role)
                await tab.locator('#connection', has_text='Disconnected').wait_for()
                return tab

            try:
                tabs = dict(zip(roles, await asyncio.gather(*(open_tab(role) for role in roles))))
                mission = c.report(dict(command='event_refusal', coordinates=c.example, confirmed=True))
                assert mission['offer']['ambulance'] == 'TEST-1'
                sim.tick()
                await tabs['citizen'].locator('#example').click()
                assert await tabs['citizen'].locator('#confirm').is_disabled()
                assert await tabs['hospital'].locator('#facility').is_disabled()
                release.set()
                for _ in range(60):
                    if all(n >= 2 for n in counts.values()):
                        break
                    await asyncio.sleep(.1)
                sim.tick()
                records = {}
                for role, tab in tabs.items():
                    if counts[role] >= 2:
                        await tab.locator('#clock', has_text='1.0s').wait_for(timeout=5000)
                    records[role] = dict(attempts=counts[role], clock=await tab.locator('#clock').inner_text(),
                                         connected='SUMO connected' in await tab.locator('#connection').inner_text())
                    await tab.screenshot(path=output/(role+'.png'))
                records['crew']['offer'] = await tabs['crew'].locator('#accept:enabled').is_visible()
                records['citizen']['kept_pin'] = await tabs['citizen'].locator('#confirm:enabled').is_visible()
                result = dict(roles=records, writes=writes, errors=errors)
                (output/'result.json').write_text(json.dumps(result, indent=2)+'\n')
                print(result)
                assert not errors and not writes and not sim.terminal
                assert all(row['connected'] and row['attempts']==2 for row in records.values())
                assert records['crew']['offer'] and records['citizen']['kept_pin']
            finally:
                release.set()
                await browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    asyncio.run(main(parser.parse_args().output))
