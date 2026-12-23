"""Check idle crew framing and manual camera retention against the retained roads."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil

from playwright.async_api import async_playwright

from tools.check_v6_browser import service
from tools.check_v6_ledger_browser import ALIGNMENT


async def main(output):
    output.mkdir(parents=True, exist_ok=False)
    records, errors = [], []
    with service(speed=1, manual=True) as (c, sim, url):
        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])

            async def local(route):
                if route.request.url.startswith(url + '/') and route.request.method == 'GET':
                    return await route.continue_()
                errors.append('External request or unexpected write')
                await route.abort()

            for width in (390, 430, 800, 1440):
                height = 844 if width < 650 else 960
                tab = await browser.new_page(viewport=dict(width=width, height=height),
                                             color_scheme='dark' if width in (430, 1440) else 'light')
                await tab.route('**/*', local)
                tab.on('pageerror', lambda error: errors.append(str(error)))
                await tab.goto(url + '/crew')
                await tab.get_by_role('heading', name='Ready when needed.').wait_for()
                for index in (1, 2):
                    if index == 2:
                        await tab.locator('#ambulance').select_option('TEST-2')
                        await tab.locator('#ambulance').blur()
                    await tab.get_by_text('SUMO connected', exact=False).wait_for()
                    marker = tab.get_by_role('img', name=f'Ambulance {index}', exact=True)
                    await marker.wait_for(state='attached')
                    offsets = await marker.evaluate(ALIGNMENT)
                    visible = await marker.evaluate("""m=>{
                        const b=m.getBoundingClientRect();
                        return b.left>0 && b.top>0 && b.right<innerWidth && b.bottom<innerHeight &&
                          m.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2));
                    }""")
                    records.append(dict(width=width, ambulance=index, visible=visible, road=offsets['road']))
                    await tab.screenshot(path=output/f'{width}-{index}.png')
                if width == 390:
                    initial = await marker.get_attribute('transform')
                    await tab.mouse.move(130, 200)
                    await tab.mouse.down()
                    await tab.mouse.move(195, 200, steps=5)
                    await tab.mouse.up()
                    moved = await marker.get_attribute('transform')
                    assert moved != initial
                    sim.tick()
                    await tab.locator('#clock', has_text='0.5s').wait_for()
                    assert await marker.get_attribute('transform') == moved
                    await tab.locator('#recenter').click()
                    assert await marker.evaluate('m=>m.getBoundingClientRect().left>0')
                await tab.close()
            await browser.close()
        assert not c.snapshot()['missions'] and not sim.terminal
    (output/'result.json').write_text(json.dumps(records, indent=2)+'\n')
    print(records)
    assert not errors
    assert all(item['visible'] and item['road'] is not None and item['road'] < 1 for item in records)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    asyncio.run(main(parser.parse_args().output))
