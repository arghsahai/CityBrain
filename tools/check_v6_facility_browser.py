"""Facility switches must drop old markers and actions before the next state read."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil

from playwright.async_api import async_playwright
from tools.check_v6_browser import service, until


async def main(output):
    output.mkdir(parents=True, exist_ok=False)
    errors, writes = [], []
    waiting, release = asyncio.Event(), asyncio.Event()
    with service(speed=1, manual=True) as (c, sim, url):
        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
            tab = await browser.new_page(viewport=dict(width=390, height=844))
            tab.on('pageerror', lambda e: errors.append(str(e)))

            async def intercept(route):
                request = route.request
                if not request.url.startswith(url+'/'):
                    errors.append('External request')
                    return await route.abort()
                if request.method == 'POST':
                    writes.append(request.post_data_json['action'])
                if '/api/v6/state?' in request.url and 'facility=F-1' in request.url:
                    waiting.set()
                    await release.wait()
                await route.continue_()

            await tab.route('**/*', intercept)
            try:
                await tab.goto(url+'/hospital')
                await tab.locator('#facility:enabled').wait_for()
                m = c.report(dict(command='scope_check', coordinates=c.example, confirmed=True))
                key, offer = m['id'], m['offer']
                unit = offer['ambulance']
                c.action(key, dict(action='ACCEPT', offer=offer['id'], ambulance=unit))
                for _ in range(600):
                    sim.tick()
                    assert not sim.terminal
                    if c.state['missions'][key]['state'] == 'ARRIVAL_DETECTED':
                        break
                assert c.state['missions'][key]['arrival']['source'] == 'SUMO_ARRIVED_ID'
                c.action(key, dict(action='CONFIRM_ARRIVAL'))
                c.assess(key, dict(action='PROPOSE', ambulance=unit, revision=0, patients=[dict(text='bleeding')]))
                c.assess(key, dict(action='CONFIRM', ambulance=unit, revision=1, reviewed=True,
                                   requirements=[['bed','trauma']], transport=True))
                assert c.state['missions'][key]['transport']['facility'] == 'F-2'
                accept = tab.locator('[id^=ACCEPT-]')
                await accept.wait_for()
                marker = tab.get_by_role('img', name=c.state['fleet'][unit]['name'], exact=True)
                assert await marker.count() == 1
                await tab.screenshot(path=output/'incoming.png')
                await tab.locator('#facility').select_option('F-1')
                await asyncio.wait_for(waiting.wait(), 5)
                await tab.locator('#zoom-in').click()
                await tab.locator('#recenter').click()
                display = await tab.locator('#panel').inner_text()
                data = dict(old_markers=await marker.count(), old_actions=await accept.count(),
                            old_summary='Bleeding' in display, premature_ready='Ready for requests' in display,
                            waiting='Waiting for facility data' in display)
                assert not writes
                await tab.screenshot(path=output/'switch.png')
                release.set()
                await tab.locator('#facility:enabled').wait_for()
                assert not await marker.count() and not await accept.count()
                await tab.get_by_text('Ready for requests', exact=True).wait_for()
                await tab.locator('#facility').select_option('F-2')
                await accept.click()
                await until(lambda: c.state['missions'][key]['state'] == 'STARTING', 5)
                assert writes == ['ACCEPT']
                data['return_acceptances'] = len(writes)
            finally:
                release.set()
                await browser.close()
    (output/'result.json').write_text(json.dumps(data, indent=2)+'\n')
    print(data)
    assert not errors and data['waiting'] and not data['premature_ready']
    assert not data['old_markers'] and not data['old_actions'] and not data['old_summary']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    asyncio.run(main(parser.parse_args().output))
