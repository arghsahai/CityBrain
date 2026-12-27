"""Consented simulated locations, local coverage checks and stale callback isolation."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil

from playwright.async_api import async_playwright
from tools.check_v6_browser import service


async def main(output):
    output.mkdir(parents=True, exist_ok=False)
    errors, writes, rows = [], [], []
    with service(manual=True, speed=1) as (c, sim, url):
        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
            ctx = await browser.new_context(permissions=['geolocation'], geolocation=dict(latitude=0, longitude=0),
                                            viewport=dict(width=390, height=844), has_touch=True)
            async def local(route):
                if not route.request.url.startswith(url+'/'):
                    errors.append('Unexpected external request')
                    return await route.abort()
                if route.request.method == 'POST':
                    writes.append(route.request.post_data_json['coordinates'])
                await route.continue_()

            await ctx.route('**/*', local)
            tab = await ctx.new_page()
            tab.on('pageerror', lambda e: errors.append(str(e)))
            consent = False
            tab.on('dialog', lambda dialog: asyncio.create_task(dialog.accept() if consent else dialog.dismiss()))
            await tab.goto(url+'/citizen')
            await tab.locator('#locate').click()
            assert await tab.locator('#example').is_visible()
            consent = True
            await tab.locator('#locate').click()
            await tab.locator('#confirm, #notice:not([hidden])').first.wait_for()
            rows.append(dict(confirmation=await tab.locator('#confirm').is_visible(),
                             notice=await tab.locator('#notice').inner_text(),
                             suggested=await tab.locator('#example').is_visible()))
            await tab.screenshot(path=output/'outside.png')
            (output/'result.json').write_text(json.dumps(rows, indent=2)+'\n')
            assert not rows[0]['confirmation'] and rows[0]['suggested'] and 'outside' in rows[0]['notice']
            assert not await tab.get_by_role('img', name='Selected TEST incident').count()
            assert not writes and not c.snapshot()['missions']
            await tab.locator('#example').click()
            await tab.locator('#confirm').wait_for()
            assert not await tab.locator('#notice').is_visible()
            await tab.screenshot(path=output/'suggested.png')
            await tab.reload()
            await tab.locator('#locate').wait_for()
            # Delay the device callback past the user's manual selection.
            await tab.evaluate('navigator.geolocation.getCurrentPosition = fn => { window.delayed=fn; }')
            await tab.locator('#locate').click()
            await tab.wait_for_function('typeof window.delayed==="function"')
            await tab.locator('#example').click()
            await tab.evaluate('window.delayed({coords:{longitude:0,latitude:0}})')
            assert not await tab.locator('#notice').is_visible()
            await tab.locator('#confirm').click()
            assert not writes
            await tab.locator('#report').click()
            await tab.locator('.timeline').wait_for()
            assert writes == [c.example] and len(c.snapshot()['missions']) == 1
            rows.append(dict(late_location_ignored=True, confirmed_example=True, posts=len(writes)))
            await browser.close()
        assert not errors and not sim.terminal
    (output/'result.json').write_text(json.dumps(rows, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    asyncio.run(main(parser.parse_args().output))
