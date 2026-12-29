"""Recover unsaved TEST stock safely and detect visually identical ledger updates."""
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
        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])

            async def local(route):
                request = route.request
                if not request.url.startswith(url+'/'):
                    errors.append('Non-local request')
                    return await route.abort()
                if request.method == 'POST':
                    writes.append(request.post_data_json['revision'])
                await route.continue_()

            async def hospital(width):
                page = await browser.new_page(viewport=dict(width=width, height=900))
                await page.route('**/*', local)
                page.on('pageerror', lambda e: errors.append(str(e)))
                await page.goto(url+'/hospital')
                await page.locator('#facility:enabled').wait_for()
                return page

            tab, peer = await hospital(390), await hospital(1440)
            summary = tab.locator('#inventory summary')
            bed = tab.locator('[name=bed]')
            await summary.click()
            await bed.fill('5')
            await tab.locator('[name=automatic]').check()
            await tab.locator('[name=ok-oxygen]').uncheck()
            await tab.context.set_offline(True)
            await tab.locator('#resources fieldset:disabled').wait_for(state='attached')
            retained = await bed.is_visible()
            if not retained:
                await summary.click()
            assert await bed.is_disabled()
            await tab.context.set_offline(False)
            await tab.locator('#facility:enabled').wait_for()
            draft = await tab.locator('#resources').evaluate("""form=>({
              beds:form.elements.bed.value, automatic:form.elements.automatic.checked,
              oxygen:form.elements['ok-oxygen'].checked, accepting:form.elements.accepting.checked,
              blank:form.querySelectorAll('input[type=number]:invalid').length
            })""")
            assert not writes and c.state['facilities']['F-2']['revision'] == 0
            await tab.locator('#inventory summary').scroll_into_view_if_needed()
            await tab.screenshot(path=output/'reconnected.png')

            # Identical values and report times, but the server revision advances.
            await peer.locator('#inventory summary').click()
            async with peer.expect_response(url+'/api/v6/hospital') as event:
                await peer.locator('#save-report').click()
            assert (await event.value).ok
            assert c.state['facilities']['F-2']['revision'] == 1
            sim.tick()
            await tab.locator('#clock', has_text='0.5s').wait_for()
            revision = await tab.locator('#resources').get_attribute('data-revision')
            conflict = await tab.get_by_text('Inventory changed.', exact=False).is_visible()
            await tab.screenshot(path=output/'peer-update.png')
            assert writes == [0]
            if revision == '1' and conflict:
                await summary.click()
                assert await bed.input_value() == '6'
                assert not await tab.locator('[name=automatic]').is_checked()
                assert await tab.locator('[name=ok-oxygen]').is_checked()
                await bed.fill('4')
                async with tab.expect_response(url+'/api/v6/hospital') as updated:
                    await tab.locator('#save-report').click()
                assert (await updated.value).ok
                assert c.state['facilities']['F-2']['resources']['bed']['available'] == 4
                await peer.locator('#resources[data-revision="2"]').wait_for(state='attached')
            await browser.close()
        assert not errors and not sim.terminal
    result = dict(open_offline=retained, reconnected=draft, peer_revision=revision,
                  conflict=conflict, submitted_revisions=writes)
    (output/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(result)
    assert retained and draft == dict(beds='5', automatic=True, oxygen=False, accepting=True, blank=0)
    assert revision == '1' and conflict and writes == [0, 1]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    asyncio.run(main(parser.parse_args().output))
