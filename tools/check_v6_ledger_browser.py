"""Check a lost hospital route and first-leg map alignment with owned SUMO."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil

from playwright.async_api import async_playwright
from tools.check_v6_browser import service, until


# SVG units are CSS pixels in the full-viewport map. Sample the visible
# polylines independently of the application's projection calculations.
ALIGNMENT = """marker => {
    const {e:x, f:y} = marker.transform.baseVal.consolidate().matrix;
    function gap(width) {
        let best = Infinity;
        for (const path of marker.ownerSVGElement.querySelectorAll('g[stroke-width="'+width+'"] path')) {
            const b = path.getBBox();
            if (x < b.x-10 || x > b.x+b.width+10 || y < b.y-10 || y > b.y+b.height+10) continue;
            const length = path.getTotalLength();
            for (let i = 0; i <= Math.ceil(length); i++) {
                const p = path.getPointAtLength(i);
                best = Math.min(best, Math.hypot(p.x-x,p.y-y));
            }
        }
        return best;
    }
    return {road:gap(7), route:gap(5), in_view:x>=0 && y>=0 && x<innerWidth && y<innerHeight};
}"""


async def main(output):
    output.mkdir(parents=True, exist_ok=False)
    errors, offsets = [], {}
    with service(manual=True, speed=1) as (c, sim, url):
        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
            ctx = await browser.new_context(viewport=dict(width=390, height=844))

            async def local(route):
                if route.request.url.startswith(url+'/'):
                    return await route.continue_()
                errors.append('External request')
                await route.abort()

            await ctx.route('**/*', local)
            pages = {}
            for role in ('citizen', 'crew', 'control', 'hospital'):
                page = pages[role] = await ctx.new_page()
                page.on('pageerror', lambda e: errors.append(str(e)))
                await page.goto(url+'/'+role)
                await page.get_by_text('SUMO connected', exact=False).wait_for()
                assert 'TEST' in await page.locator('body').inner_text()
            for button in ('example', 'confirm', 'report'):
                await pages['citizen'].locator('#'+button).click()
            crew, hospital = pages['crew'], pages['hospital']
            await crew.locator('#accept').click()
            await until(lambda: any(m['state']=='STARTING' for m in c.snapshot()['missions'].values()))
            for _ in range(10):
                sim.tick()
            key, = sim.active
            state = c.snapshot()
            vehicle = state['fleet'][state['missions'][key]['ambulance']]
            assert vehicle['source'] == 'ACTUAL_SUMO'
            await crew.get_by_text('Route read-back verified', exact=True).wait_for()
            for role in ('crew', 'control', 'citizen'):
                tab = pages[role]
                await tab.locator('#fallback g[stroke-width="5"] path').first.wait_for(state='attached')
                marker = tab.get_by_role('img', name=vehicle['name'], exact=True)
                offset = offsets[role] = await marker.evaluate(ALIGNMENT)
                assert offset['in_view'] and all(offset[k] is not None and offset[k] <= 5
                                                 for k in ('road', 'route')), offsets
                await tab.screenshot(path=output/(role+'-alignment.png'))
            for _ in range(650):
                if c.state['missions'][key]['state'] == 'ARRIVAL_DETECTED':
                    break
                sim.tick()
                assert not sim.terminal
            await crew.locator('#arrive').click()
            await crew.locator('textarea').fill('heavy bleeding')
            await crew.locator('#propose-assessment').click()
            await crew.locator('#crew-review').check()
            await crew.locator('#request-hospital').click()
            accept = hospital.locator('[id^=ACCEPT-]')
            await accept.wait_for()
            facility = c.state['facilities']['F-2']
            c.costs = lambda: {facility['position']['edge']: dict(blocked=True)}
            async with hospital.expect_response(url+'/api/v6/hospital') as event:
                await accept.click()
            response = await event.value
            body = await response.json()
            assert response.status == 409 and body['error'] == 'ROUTE_LOST' and body['applied'] is False
            await hospital.get_by_text('No transport was accepted.', exact=False).wait_for()
            await accept.wait_for(state='detached')
            assert not await hospital.locator('#ack, [id^=PREPARE-]').count()
            assert not any(r['reserved'] for r in facility['resources'].values())
            assert c.snapshot()['missions'][key]['transport']['facility'] == 'F-3'
            for width in (390, 430, 800, 1440):
                await hospital.set_viewport_size(dict(width=width, height=844))
                assert await hospital.evaluate('''() => {
                    const notice = document.querySelector('#notice').getBoundingClientRect();
                    const tools = document.querySelector('.map-tools').getBoundingClientRect();
                    return (notice.right <= tools.left || notice.bottom <= tools.top)
                        && document.documentElement.scrollWidth <= innerWidth;
                }'''), width
                if width == 390:
                    await hospital.screenshot(path=output/'lost-hospital-route.png')
            assert not errors, errors
            await browser.close()
            result = dict(status='PASS', offsets_css_px=offsets, http=response.status,
                          outcome=body['error'], replacement='F-3', errors=errors)
            (output/'result.json').write_text(json.dumps(result, indent=2)+'\n')
            print(result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    asyncio.run(main(parser.parse_args().output))
