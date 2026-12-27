"""Hit-test small screens and compare actual taps to the rendered TEST pin."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil

from playwright.async_api import async_playwright
from tools.check_v6_browser import service
from tools.check_v6_ledger_browser import ALIGNMENT

SIZES = [(320, 568), (360, 640), (375, 667), (390, 844), (430, 932), (568, 320), (667, 375), (844, 390), (800, 960)]
CHECK = """() => {
    const rect = s => document.querySelector(s).getBoundingClientRect();
    const blocked = [...document.querySelectorAll('.map-tools button,.top nav a')].filter(node=>{
        const r=node.getBoundingClientRect();
        return !node.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
    }).map(n=>n.id||n.textContent);
    const panel=rect('#panel'), svg=rect('#fallback');
    return {blocked, overflow: Math.max(document.documentElement.scrollWidth-innerWidth,
        document.documentElement.scrollHeight-innerHeight, panel.bottom-rect(".map-footer").top),
        mapHeight:svg.height};
}"""


async def main(output):
    output.mkdir(parents=True, exist_ok=False)
    results, errors = [], []
    with service(manual=True, speed=1) as (c, sim, url):
        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])

            async def local(route):
                if route.request.url.startswith(url+'/'):
                    return await route.continue_()
                errors.append('Unexpected external request')
                await route.abort()

            page = await browser.new_page(has_touch=True, is_mobile=True)
            await page.route('**/*', local)
            page.on('pageerror', lambda e: errors.append(str(e)))
            for w, h in SIZES:
                await page.set_viewport_size(dict(width=w, height=h))
                await page.emulate_media(color_scheme='dark' if w in (360, 667) else 'light')
                await page.goto(url+'/citizen')
                await page.locator('#example').wait_for()
                row = dict(width=w, height=h, citizen=await page.evaluate(CHECK))
                await page.screenshot(path=output/f'citizen-{w}.png')
                # Use a visible area of the map, in client coordinates.
                x, y = (w-135, 154) if w > h else (127, 154)
                assert await page.evaluate('([x,y])=>!!document.elementFromPoint(x,y)?.closest("#fallback")',[x,y])
                await page.touchscreen.tap(x, y)
                marker = page.get_by_role('img', name='Selected TEST incident')
                await marker.wait_for(state='attached', timeout=3000)
                box = await marker.bounding_box()
                row['tap_error_px'] = round(max(abs(box['x']+box['width']/2-x),
                                                abs(box['y']+box['height']/2-y)), 2)
                await page.screenshot(path=output/f'pin-{w}.png')
                await page.locator('#confirm:enabled').click()
                row['confirmation'] = await page.evaluate(CHECK)
                results.append(row)
            assert not c.state['missions']
            await page.goto(url+'/crew')
            await page.locator('#ambulance').wait_for()
            mission = c.report(dict(command='compact_view', coordinates=c.example, confirmed=True))
            await page.locator('#accept').click()
            for _ in range(5):
                sim.tick()
            assert c.state['missions'][mission['id']]['route_verified']
            await page.locator('.navigation .maneuver').wait_for()
            for row in results:
                w, h = row['width'], row['height']
                await page.set_viewport_size(dict(width=w, height=h))
                await page.emulate_media(color_scheme='dark' if w in (360, 667) else 'light')
                await page.wait_for_function("w=>document.querySelector('#fallback').viewBox.baseVal.width===w", arg=w)
                row['navigation'] = await page.evaluate(CHECK)
                marker = page.get_by_role('img', name='Ambulance 1', exact=True)
                row['alignment'] = await marker.evaluate(ALIGNMENT)
                row['visible'] = await marker.evaluate("""m=>{
                    const b=m.getBoundingClientRect();
                    return m.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2));
                }""")
                await page.screenshot(path=output/f'crew-{w}.png')
            await browser.close()
        assert not sim.terminal
    (output/'result.json').write_text(json.dumps(results, indent=2)+'\n')
    assert not errors
    for r in results:
        assert r['tap_error_px'] < 1 and r['visible']
        assert r['alignment']['road'] < 2 and r['alignment']['route'] < 2
        for key in ('citizen','confirmation','navigation'):
            assert not r[key]['blocked'] and r[key]['overflow'] <= 1 and r[key]['mapHeight'] == r['height']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    asyncio.run(main(parser.parse_args().output))
