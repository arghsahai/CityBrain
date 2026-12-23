"""First read failures must offer safe recovery without posting a TEST report."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil
from urllib.parse import urlsplit

from playwright.async_api import async_playwright
from tools.check_v6_browser import service


async def check(browser, base, output, role, failed, dark):
    ctx = await browser.new_context(viewport=dict(width=390, height=844),
                                    color_scheme='dark' if dark else 'light')
    blocked, errors = [], []
    page = await ctx.new_page()
    page.on('pageerror', lambda error: errors.append(str(error)))

    async def intercept(route):
        req = route.request
        if not req.url.startswith(base+'/') or req.method != 'GET':
            errors.append('Unexpected external request or write')
            return await route.abort()
        if urlsplit(req.url).path == '/api/v6/'+failed and not blocked:
            blocked.append(failed)
            return await route.fulfill(status=503, content_type='application/json', body='{}')
        await route.continue_()

    await ctx.route('**/*', intercept)
    await page.goto(base+'/'+role)
    await page.get_by_role('heading', name='Map unavailable').wait_for(timeout=12000)
    await page.screenshot(path=output/(role+'-failure.png'))
    retry = page.get_by_role('button', name='Retry connection')
    record = dict(role=role, failed=failed, retry=await retry.is_visible(),
                  locked=await page.locator('#recenter').is_disabled(), errors=errors)
    if record['retry']:
        await retry.click()
        await page.get_by_text('SUMO connected', exact=False).wait_for()
        await page.locator('#recenter:enabled').wait_for()
        await page.locator('#fallback path').first.wait_for(state='attached')
        assert not await retry.count()
        assert await page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        if role == 'citizen':
            await page.locator('#example').click()
            await page.locator('#confirm').wait_for()
        await page.screenshot(path=output/(role+'-ready.png'))
        record['recovered'] = True
    await ctx.close()
    assert blocked == [failed]
    return record


async def main(output):
    output.mkdir(parents=True, exist_ok=False)
    with service(speed=1) as (c, sim, base):
        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
            cases = []
            for role, failed in [('citizen', 'state'), ('crew', 'geography'),
                                 ('hospital', 'state'), ('control', 'geography')]:
                cases.append(await check(browser, base, output, role, failed, role in ('crew','hospital')))
            await browser.close()
        assert not c.snapshot()['missions'] and not sim.terminal
        (output/'result.json').write_text(json.dumps(cases, indent=2)+'\n')
        print(cases)
        assert all(case.get('recovered') and case['locked'] and not case['errors'] for case in cases)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    asyncio.run(main(parser.parse_args().output))
