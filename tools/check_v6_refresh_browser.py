"""Stall only the post-accept state read while owned SUMO and SSE keep running."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil

from playwright.async_api import async_playwright
from tools.check_v6_browser import service, until


async def journey(browser, output, damaged):
    with service(manual=True, speed=1) as (c, sim, url):
        ctx = await browser.new_context(viewport=dict(width=390, height=844))
        errors, actions = [], []
        pending, release = asyncio.Event(), asyncio.Event()

        async def intercept(route):
            request = route.request
            if not request.url.startswith(url + '/'):
                errors.append('External request')
                return await route.abort()
            if request.url.endswith('/api/v6/action'):
                actions.append(request.post_data_json['action'])
                if damaged and len(actions) == 1:
                    response = await route.fetch()
                    assert response.ok
                    return await route.fulfill(status=200, content_type='application/json', body='{')
            if actions and '/api/v6/state?' in request.url and not pending.is_set():
                pending.set()
                await release.wait()
                return await route.abort()
            await route.continue_()

        await ctx.route('**/*', intercept)
        crew = await ctx.new_page()
        crew.on('pageerror', lambda error: errors.append(str(error)))
        try:
            await crew.goto(url + '/crew')
            await crew.get_by_role('heading', name='Ready when needed.').wait_for()
            m = c.report(dict(command='refresh_probe', confirmed=True, coordinates=c.example))
            key = m['id']
            await crew.locator('#accept').click()
            await asyncio.wait_for(pending.wait(), 15)
            for _ in range(600):
                sim.tick()
                assert not sim.terminal
                if c.state['missions'][key]['state'] == 'ARRIVAL_DETECTED':
                    break
            arrival = c.state['missions'][key]['arrival']
            assert arrival['source'] == 'SUMO_ARRIVED_ID' and arrival['route_verified']
            button = crew.locator('#arrive')
            await button.wait_for()
            # Wait past the state-read deadline. Keep the intercepted GET outstanding.
            await crew.wait_for_timeout(9300)
            ack = crew.locator('#ack')
            if damaged:
                assert await button.is_disabled()
                await crew.screenshot(path=output/'before-ack.png')
                await ack.click(timeout=4000)
            name = 'damaged' if damaged else 'intact'
            record = dict(arrival=arrival, damaged=damaged, pending_get=not release.is_set(),
                          connected='SUMO connected' in await crew.locator('#connection').inner_text(),
                          confirm_enabled=await button.is_enabled(), actions=list(actions))
            print(name, record, flush=True)
            await crew.screenshot(path=output/(name+'.png'))
            (output/(name+'.json')).write_text(json.dumps(record, indent=2)+'\n')
            assert record['connected'] and record['confirm_enabled']
            assert actions == ['ACCEPT'] and await ack.count() == 0
            release.set()
            await button.click()
            await until(lambda: c.snapshot()['missions'][key]['state'] == 'AT_INCIDENT')
            await crew.get_by_role('heading', name='At the TEST incident.').wait_for()
            assert actions == ['ACCEPT', 'CONFIRM_ARRIVAL'] and not errors
        finally:
            release.set()
            await ctx.close()


async def run(output):
    output.mkdir(parents=True, exist_ok=False)
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        for damaged in (False, True):
            await journey(browser, output, damaged)
        await browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    asyncio.run(run(parser.parse_args().output))
