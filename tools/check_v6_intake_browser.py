"""Compare the idle hospital view with the actual one-bed TEST eligibility gate."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil

from playwright.async_api import async_playwright
from citybrain.v6.assessment import rank_facilities
from tools.check_v6_browser import service


async def main(output):
    output.mkdir(parents=True, exist_ok=False)
    rows, errors = [], []
    with service(speed=1, manual=True) as (c, sim, url):
        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
            tab = await browser.new_page(viewport=dict(width=390, height=844))
            tab.on('pageerror', lambda e: errors.append(str(e)))

            async def local(route):
                if route.request.url.startswith(url+'/'):
                    return await route.continue_()
                errors.append('Unexpected external request')
                await route.abort()

            await tab.route('**/*', local)
            await tab.goto(url+'/hospital')
            await tab.locator('#facility:enabled').wait_for()
            start = c.destinations(c.example)[0]

            async def check(case, expected, eligible):
                s = c.snapshot()
                ranked = rank_facilities(c.graph, start, s['facilities'], [['bed']], s['time'], c.costs())
                included = any(f['id'] == 'F-2' for f in ranked['candidates'])
                assert included == eligible
                heading = await tab.locator('#panel h1').inner_text()
                rows.append(dict(case=case, one_bed_candidate=included, expected=expected, heading=heading,
                                 open_label='Open to requests' in await tab.locator('#panel').inner_text()))
                await tab.screenshot(path=output/(case+'.png'))

            async def publish(accepting=True, beds=6, functional=True):
                await tab.locator('#inventory summary').click()
                await tab.locator('[name=accepting]').set_checked(accepting)
                await tab.locator('[name=bed]').fill(str(beds))
                await tab.locator('[name=ok-bed]').set_checked(functional)
                async with tab.expect_response(url+'/api/v6/hospital') as event:
                    await tab.locator('#save-report').click()
                assert (await event.value).ok
                await tab.locator('#facility:enabled').wait_for()

            await check('ready', 'Ready for requests', True)
            await tab.context.set_offline(True)
            await tab.locator('#facility:disabled').wait_for()
            await check('offline', 'Waiting for connection', True)
            await tab.context.set_offline(False)
            await tab.locator('#facility:enabled').wait_for()
            await publish(accepting=False)
            await check('paused', 'Intake paused', False)
            await publish(beds=0)
            await check('full', 'No free beds', False)
            await publish(functional=False)
            await check('unavailable', 'Beds unavailable', False)
            await publish()
            # Shorten just this disposable fixture's validity to one real SUMO step.
            with c.change():
                c.state['facilities']['F-2']['expires_at'] = .5
            sim.tick()
            await tab.locator('#clock', has_text='0.5s').wait_for()
            await check('expired', 'Availability expired', False)
            await publish()
            await check('renewed', 'Ready for requests', True)
            c.fail()
            await tab.locator('#connection', has_text='Simulator stopped').wait_for()
            await check('stopped', 'Intake stopped', True)
            await browser.close()
        assert not errors and not c.state['missions']
    (output/'result.json').write_text(json.dumps(rows, indent=2)+'\n')
    assert all(r['expected'] == r['heading'] and r['open_label'] == (r['case'] in ('ready','renewed'))
               for r in rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    asyncio.run(main(parser.parse_args().output))
