"""Distinguish an unreceived TEST report from a coalesced report after response loss."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil

from playwright.async_api import async_playwright
from tools.check_v6_browser import service


async def scenario(browser, output, case):
    with service(manual=True, speed=1) as (c, sim, url):
        if case != 'original':
            other = c.report(dict(command='another_report', coordinates=c.example, confirmed=True))
        tab = await browser.new_page(viewport=dict(width=390 if case == 'dropped' else 430, height=844))
        attempts, errors = [], []
        pending, send = asyncio.Event(), asyncio.Event()
        reading, deliver = asyncio.Event(), asyncio.Event()

        async def boundary(route):
            req = route.request
            if not req.url.startswith(url+'/'):
                errors.append('External request')
                return await route.abort()
            if req.url == url+'/api/v6/report':
                attempts.append(req.post_data_json['command'])
                if len(attempts) > 1:
                    return await route.continue_()
                pending.set()
                await send.wait()
                if case == 'wrong-reply':
                    return await route.fulfill(json=dict(other, report_command=other['command']))
                if case == 'dropped':
                    return await route.abort()
                response = await route.fetch()
                assert response.ok
                return await route.fulfill(status=200, content_type='application/json', body='{')
            if attempts and '/api/v6/state?' in req.url:
                assert attempts[0] not in req.url
                response = await route.fetch()
                reading.set()
                await deliver.wait()
                return await route.fulfill(response=response)
            await route.continue_()

        tab.on('pageerror', lambda error: errors.append(str(error)))
        await tab.route('**/*', boundary)
        try:
            await tab.goto(url+'/citizen')
            await tab.get_by_text('SUMO connected', exact=False).wait_for()
            for selector in ('#example', '#confirm', '#report'):
                await tab.locator(selector).click()
            await asyncio.wait_for(pending.wait(), 10)
            locked = await tab.locator('#change').is_disabled()
            send.set()
            await asyncio.wait_for(reading.wait(), 10)
            # The state read returns behind a newer event. Never rewind the clock.
            sim.tick()
            await tab.locator('#clock', has_text='0.5s').wait_for()
            assert not await tab.locator('#ack:enabled').count()
            deliver.set()
            await tab.locator('#ack:enabled').wait_for()
            await tab.locator('#report', has_text='Sending').wait_for(state='hidden')
            await tab.locator('#clock', has_text='0.5s').wait_for()
            tracked = await tab.locator('.timeline').is_visible()
            gated = not await tab.locator('#panel button:enabled').count()
            await tab.screenshot(path=output/(case+'.png'))
            await tab.locator('#ack').click()
            sim.tick()
            await tab.locator('#clock', has_text='1.0s').wait_for()
            assert not errors and not sim.terminal and len(c.snapshot()['missions']) == 1
            assert len(attempts) == 1
            found = attempts[0] in c.state['commands']
            assert found == (case in ('alias', 'original'))
            row = dict(case=case, registered=found, timeline=tracked, posts_before_retry=len(attempts),
                       locked_during_send=locked, gated_before_ack=gated)
            if not tracked and not found:
                assert await tab.locator('#report:enabled').is_visible()
                if case == 'dropped':
                    await tab.locator('#report').click()
                    await tab.locator('.timeline').wait_for()
                    assert len(attempts) == 2 and attempts[0] == attempts[1]
                    assert c.state['commands'][attempts[1]] == other['id']
                    assert len(c.snapshot()['missions']) == 1
                    row['manual_retry_reused_command'] = True
                else:
                    await tab.locator('#change').click()
                    await tab.locator('#example').wait_for()
            assert not errors
            return row
        finally:
            send.set()
            deliver.set()
            await tab.close()


async def main(output):
    output.mkdir(parents=True, exist_ok=False)
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        rows = [await scenario(browser, output, case) for case in ('dropped', 'alias', 'original', 'wrong-reply')]
        await browser.close()
    (output/'result.json').write_text(json.dumps(rows, indent=2)+'\n')
    print(rows)
    assert all(r['registered'] == r['timeline'] and r['locked_during_send'] and r['gated_before_ack']
               for r in rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    asyncio.run(main(parser.parse_args().output))
