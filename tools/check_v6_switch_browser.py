"""Switch back to an assigned ambulance while its scoped transport read is delayed."""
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
        mission = c.report(dict(command='crew_scope', coordinates=c.example, confirmed=True))
        key, offer = mission['id'], mission['offer']
        assert offer['ambulance'] == 'TEST-1'
        c.action(key, dict(action='ACCEPT', offer=offer['id'], ambulance='TEST-1'))
        for _ in range(600):
            sim.tick()
            assert not sim.terminal
            if c.state['missions'][key]['state'] == 'ARRIVAL_DETECTED':
                break
        assert c.state['missions'][key]['arrival']['source'] == 'SUMO_ARRIVED_ID'
        c.action(key, dict(action='CONFIRM_ARRIVAL'))
        c.assess(key, dict(action='PROPOSE', ambulance='TEST-1', revision=0, patients=[dict(text='bleeding')]))
        c.assess(key, dict(action='CONFIRM', ambulance='TEST-1', revision=1, reviewed=True,
                           requirements=[['bed','trauma']], transport=True))
        assert c.state['missions'][key]['state'] == 'REQUESTED'
        assert 'transport' not in c.snapshot('crew', 'TEST-2')['missions'][key]

        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
            tab = await browser.new_page(viewport=dict(width=390, height=844))
            tab.on('pageerror', lambda e: errors.append(str(e)))
            delay = False

            async def intercept(route):
                request = route.request
                if not request.url.startswith(url+'/'):
                    errors.append('External request')
                    return await route.abort()
                if request.method == 'POST':
                    writes.append(request.post_data_json['action'])
                if delay and '/api/v6/state?' in request.url and 'ambulance=TEST-1' in request.url:
                    waiting.set()
                    await release.wait()
                await route.continue_()

            await tab.route('**/*', intercept)
            try:
                await tab.goto(url+'/crew')
                await tab.locator('#cancel-hold:enabled').wait_for()
                await tab.locator('#ambulance').select_option('TEST-2')
                await tab.get_by_text('Ready when needed.', exact=True).wait_for()
                await tab.get_by_text('SUMO connected', exact=False).wait_for()
                assert not await tab.locator('#cancel-hold').count()
                delay = True
                await tab.locator('#ambulance').select_option('TEST-1')
                try:
                    await asyncio.wait_for(waiting.wait(), 3)
                except asyncio.TimeoutError:
                    pass
                panel = await tab.locator('#panel').inner_text()
                result = dict(read_started=waiting.is_set(), false_idle='Ready when needed.' in panel,
                              waiting='Waiting for crew data' in panel, errors=errors, writes=writes)
                await tab.screenshot(path=output/'pending.png')
                assert not writes and not await tab.locator('#cancel-hold').count()
                release.set()
                if waiting.is_set():
                    await tab.locator('#cancel-hold:enabled').wait_for()
                    await tab.get_by_text('TEST Trauma B', exact=True).wait_for()
                    sim.tick()
                    await tab.locator('#clock', has_text=f"{c.state['time']:.1f}s").wait_for()
                    await tab.set_viewport_size(dict(width=1440, height=900))
                    await tab.screenshot(path=output/'restored.png')
                    await tab.locator('#cancel-hold').click()
                    await until(lambda: c.state['missions'][key]['state'] == 'AT_INCIDENT', 5)
                    assert not any(r['reserved'] for r in c.state['facilities']['F-2']['resources'].values())
                    result['released'] = True

                    # Repeat the hold in the same tab. Ending our own reservation
                    # must not be mistaken for a competing edit by another crew.
                    await tab.locator('#crew-review:enabled').wait_for()
                    assert not await tab.locator('#crew-review').is_checked()
                    await tab.locator('#crew-review').check()
                    await tab.locator('#request-hospital').click()
                    await tab.locator('#cancel-hold:enabled').wait_for()
                    assert c.state['facilities']['F-2']['resources']['bed']['reserved'] == 1
                    await tab.locator('#cancel-hold').click()
                    await tab.locator('#crew-review:enabled, #retain-draft:enabled').wait_for()
                    assert not any(r['reserved'] for r in c.state['facilities']['F-2']['resources'].values())
                    result['false_conflict'] = await tab.locator('#retain-draft').is_visible()
                    result['review_required'] = (await tab.locator('#crew-review').is_visible()
                                                 and not await tab.locator('#crew-review').is_checked()
                                                 and await tab.locator('#request-hospital').is_disabled())
                    await tab.screenshot(path=output/'cancelled.png')
            finally:
                release.set()
                await browser.close()
    (output/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(result)
    assert not errors and result['read_started'] and result['waiting'] and not result['false_idle']
    assert writes == ['CANCEL', 'CONFIRM', 'CANCEL'] and result['released']
    assert not result['false_conflict'] and result['review_required']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    asyncio.run(main(parser.parse_args().output))
