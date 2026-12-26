"""Live offer delivery with keyboard focus and cancelled touch input."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil

from playwright.async_api import async_playwright
from tools.check_v6_browser import service, until


async def main(output):
    output.mkdir(parents=True, exist_ok=False)
    records, errors = [], []
    with service(speed=1, manual=True, offer=10) as (c, sim, url):
        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])

            async def local(route):
                if route.request.url.startswith(url+'/'):
                    return await route.continue_()
                errors.append('Non-local request')
                await route.abort()

            tabs = {}
            for kind, width in [('focus', 1440), ('cancel', 390), ('switch', 430)]:
                tab = await browser.new_page(viewport=dict(width=width, height=900),
                                             color_scheme='dark' if width == 430 else 'light')
                await tab.route('**/*', local)
                tab.on('pageerror', lambda error: errors.append(str(error)))
                await tab.goto(url+'/crew')
                await tab.get_by_role('heading', name='Ready when needed.').wait_for()
                await tab.get_by_text('SUMO connected', exact=False).wait_for()
                tabs[kind] = tab
            await tabs['focus'].locator('#ambulance').focus()
            await tabs['cancel'].locator('#panel').evaluate("""panel=>{
                for (const type of ['pointerdown','pointercancel'])
                    panel.dispatchEvent(new PointerEvent(type,{pointerId:5,pointerType:'touch',bubbles:true}));
            }""")
            mission = c.report(dict(command='selector_probe', coordinates=c.example, confirmed=True))
            assert mission['offer']['ambulance'] == 'TEST-1'
            sim.tick()
            await tabs['switch'].locator('#accept:enabled').wait_for()
            for kind in ('focus', 'cancel'):
                tab = tabs[kind]
                await tab.locator('#clock', has_text='0.5s').wait_for()
                records.append(dict(case=kind, offer=await tab.locator('#accept:enabled').is_visible()))
                await tab.screenshot(path=output/(kind+'.png'))
            tab = tabs['switch']
            await tab.locator('#ambulance').focus()
            await tab.keyboard.press('ArrowDown')
            await tab.wait_for_function("document.querySelector('#ambulance')?.value==='TEST-2'")
            await tab.get_by_text('SUMO connected', exact=False).wait_for()
            sim.tick()
            await tab.locator('#clock', has_text='1.0s').wait_for()
            stale = await tab.locator('#accept').is_visible()
            await tab.screenshot(path=output/'switch.png')
            for _ in range(20):
                sim.tick()
            await tab.locator('#clock', has_text='11.0s').wait_for()
            assert c.snapshot()['missions'][mission['id']]['offer']['ambulance'] == 'TEST-2'
            records.append(dict(case='switch', stale=stale, offer=await tab.locator('#accept:enabled').is_visible(),
                                countdown=await tab.locator('#offer-seconds').all_text_contents()))
            await tab.screenshot(path=output/'reassigned.png')
            if not stale and records[-1]['offer']:
                assert await tab.locator("#ambulance:focus").count() == 1
                await tab.locator('#accept').focus()
                for _ in range(2):
                    sim.tick()
                await tab.locator('#clock', has_text='12.0s').wait_for()
                assert await tab.locator('#accept:focus').count() == 1
                await tab.keyboard.press('Enter')
                await until(lambda: c.snapshot()['missions'][mission['id']]['state'] == 'STARTING', 5)
                assert c.snapshot()['missions'][mission['id']]['ambulance'] == 'TEST-2'
                records[-1]['accepted'] = 'TEST-2'
            await browser.close()
        assert not sim.terminal
    (output/'result.json').write_text(json.dumps(records, indent=2)+'\n')
    print(records)
    assert not errors and all(r['offer'] for r in records)
    assert not stale and records[-1]['countdown'] == ['9'] and records[-1]['accepted'] == 'TEST-2'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    asyncio.run(main(parser.parse_args().output))
