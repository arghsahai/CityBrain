"""Live crew assessment changes must reach a focused editor without replaying a draft."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil

from playwright.async_api import async_playwright
from tools.check_v6_browser import service


async def main(output):
    output.mkdir(parents=True, exist_ok=False)
    errors, writes = [], []
    with service(speed=1, manual=True) as (c, sim, url):
        mission = c.report(dict(command='crew_draft', coordinates=c.example, confirmed=True))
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

        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])

            async def page(role, width):
                tab = await browser.new_page(viewport=dict(width=width, height=844))
                tab.on('pageerror', lambda e: errors.append(str(e)))

                async def intercept(route):
                    request = route.request
                    if not request.url.startswith(url+'/'):
                        errors.append('External request')
                        return await route.abort()
                    if width == 390 and request.method == 'POST':
                        writes.append(request.post_data_json['action'])
                    await route.continue_()

                await tab.route('**/*', intercept)
                await tab.goto(url+'/'+role)
                return tab

            crew = await page('crew', 390)
            peer = await page('crew', 800)
            hospital = await page('hospital', 430)
            reader = await page('crew', 1440)
            await reader.locator('textarea').fill('head injury')

            async def step():
                sim.tick()
                assert not sim.terminal
                await crew.locator('#clock', has_text=f"{c.state['time']:.1f}s").wait_for()

            draft = crew.locator('textarea')
            await draft.fill('possible fracture')
            await step()
            assert await draft.evaluate("el=>el===document.activeElement && el.value==='possible fracture'")
            await peer.locator('textarea').fill('bleeding')
            await peer.locator('#propose-assessment').click()
            await peer.locator('#crew-review:enabled').wait_for()
            await step()
            conflict = await crew.locator('#retain-draft').is_visible()
            saved = 'possible fracture' in await crew.locator('#panel').inner_text()
            await crew.screenshot(path=output/'conflict.png')

            # Losing a retained proposal before the server sees it must leave
            # the original local draft available after an explicit review.
            dropped = []

            async def drop(route):
                dropped.append(route.request.post_data_json['revision'])
                await route.abort()

            await reader.route('**/api/v6/assessment', drop)
            await reader.locator('#retain-draft').click()
            await reader.locator('#ack:enabled').wait_for()
            assert c.snapshot()['missions'][key]['assessment']['revision'] == 1
            assert not await reader.locator('#retain-draft:enabled').count()
            await reader.locator('#ack').click()
            await step()
            await reader.locator('#clock', has_text=f"{c.state['time']:.1f}s").wait_for()
            recovered = (await reader.locator('#retain-draft:enabled').is_visible()
                         and 'head injury' in await reader.locator('#panel').inner_text())
            await reader.screenshot(path=output/'dropped.png')
            await reader.unroute('**/api/v6/assessment', drop)

            # An identical peer proposal changes the revision but not the text
            # of the conflict. An explicit retain must use the current binding.
            if not conflict:
                await draft.blur()
                await step()
            await crew.locator('#retain-draft').wait_for()
            c.assess(key, dict(action='PROPOSE', ambulance='TEST-1', revision=1,
                               patients=[dict(text='bleeding')]))
            await step()
            async with crew.expect_response(url+'/api/v6/assessment') as event:
                await crew.locator('#retain-draft').click()
            response = await event.value
            revision = response.request.post_data_json['revision']
            await step()
            await peer.locator('#clock', has_text=f"{c.state['time']:.1f}s").wait_for()
            await peer.locator('#crew-review:enabled').wait_for()
            await peer.locator('#crew-review').check()
            review_enabled = await peer.locator('#request-hospital').is_enabled()
            if not review_enabled:
                await peer.reload()
                await peer.locator('#crew-review').check()
            await peer.locator('#request-hospital').click()
            await peer.locator('#cancel-hold:enabled').wait_for()
            await step()
            held = await crew.locator('#cancel-hold:enabled').is_visible()
            facility = c.state['missions'][key]['transport']['facility']
            if facility != 'F-2':
                await hospital.locator('#facility').select_option(facility)
            await hospital.locator('[id^=ACCEPT-]').click()
            for _ in range(10):
                await step()
                if c.state['missions'][key].get('route_verified') and c.state['missions'][key]['state']=='EN_ROUTE':
                    break
            m = c.state['missions'][key]
            assert m['leg'] == 'hospital' and m['state'] == 'EN_ROUTE' and m['route_verified']
            navigation = await crew.get_by_text('Route read-back verified', exact=True).is_visible()
            await reader.locator('#clock', has_text=f"{c.state['time']:.1f}s").wait_for()
            live = await reader.get_by_text('Route read-back verified', exact=True).is_visible()
            await reader.screenshot(path=output/'navigation.png')
            result = dict(dropped=dropped, recovered=recovered, focused_conflict=conflict, retained=saved, sent_revision=revision,
                          response=response.status, held=held, navigation=navigation,
                          peer_review_enabled=review_enabled, focused_navigation=live, writes=writes, errors=errors)
            await browser.close()
    (output/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(result)
    assert dropped == [1] and recovered
    assert conflict and saved and revision == 2 and response.ok and held and navigation
    assert review_enabled and live and not errors and writes == ['PROPOSE']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    asyncio.run(main(parser.parse_args().output))
