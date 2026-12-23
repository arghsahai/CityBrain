"""Exercise both arrival action orders with two connected tabs and actual SUMO."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil

from playwright.async_api import async_playwright
from tools.check_v6_browser import service


def arrive(c, sim, key):
    for _ in range(650):
        sim.tick()
        assert not sim.terminal
        m = c.state['missions'][key]
        if m['state'] == 'ARRIVAL_DETECTED':
            assert m['arrival']['route_verified'] and m['arrival']['source'] == 'SUMO_ARRIVED_ID'
            return
    raise AssertionError('No measured arrival')


def journey(c, sim):
    m = c.report(dict(command='arrival_revision', confirmed=True, coordinates=c.example))
    key, offer = m['id'], m['offer']
    ambulance = offer['ambulance']
    c.action(key, dict(action='ACCEPT', offer=offer['id'], ambulance=ambulance))
    arrive(c, sim, key)
    c.action(key, dict(action='CONFIRM_ARRIVAL'))
    c.assess(key, dict(action='PROPOSE', ambulance=ambulance, revision=0,
                       patients=[dict(text='bleeding')]))
    m = c.assess(key, dict(action='CONFIRM', ambulance=ambulance, revision=1, reviewed=True,
                            requirements=[['bed', 'trauma']], transport=True))
    t = m['transport']
    c.hospital(dict(action='ACCEPT', mission=key, facility=t['facility'],
                    ticket=t['ticket'], revision=t['revision']))
    arrive(c, sim, key)
    return key


async def run(output):
    output.mkdir(parents=True, exist_ok=False)
    cases, errors = [], []
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        for first in ('hospital', 'crew'):
            with service(manual=True, speed=1) as (c, sim, url):
                key = journey(c, sim)
                ctx = await browser.new_context(viewport=dict(width=390, height=844))
                async def local(route):
                    if route.request.url.startswith(url + '/'):
                        return await route.continue_()
                    errors.append('External request')
                    await route.abort()

                await ctx.route('**/*', local)
                pages = {}
                for role in ('crew', 'hospital'):
                    page = pages[role] = await ctx.new_page()
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    await page.goto(url + '/' + role)
                    await page.get_by_text('SUMO connected', exact=False).wait_for()
                selectors = dict(crew='#hospital-arrive', hospital='[id^=PREPARE-]')
                for role, selector in selectors.items():
                    await pages[role].locator(selector).wait_for()
                case = dict(first=first, actions=[])
                cases.append(case)
                for role in (first, 'crew' if first == 'hospital' else 'hospital', 'handover'):
                    page = pages['hospital' if role == 'handover' else role]
                    selector = selectors.get(role, '[id^=HANDOVER-]')
                    current = c.snapshot()['missions'][key]['transport']['revision']
                    async with page.expect_response(url + '/api/v6/hospital') as event:
                        await page.locator(selector).click()
                    response = await event.value
                    sent, result = response.request.post_data_json, await response.json()
                    case['actions'].append(dict(action=sent['action'], expected=current,
                                                sent=sent['revision'], status=response.status,
                                                error=result.get('error')))
                    if not response.ok:
                        break
                    if role == first:
                        # Ensure the second tab has received a later shared-clock event.
                        sim.tick()
                        now = c.snapshot()['time']
                        other = pages['crew' if first == 'hospital' else 'hospital']
                        await other.locator('#clock', has_text=f'{now:.1f}s').wait_for()
                case['state'] = c.snapshot()['missions'][key]['state']
                if case['state'] == 'COMPLETED':
                    crew = pages['crew']
                    await crew.get_by_text('Handover complete · Ready for dispatch').wait_for()
                    ambulance = c.state['missions'][key]['ambulance']
                    case['pose_source'] = c.state['fleet'][ambulance]['source']
                    case['shows_arrival'] = await crew.get_by_text('Last confirmed SUMO arrival', exact=False).is_visible()
                    await crew.screenshot(path=output/(first+'-complete.png'))
                await ctx.close()
        await browser.close()
    data = dict(cases=cases, errors=errors)
    (output/'result.json').write_text(json.dumps(data, indent=2)+'\n')
    print(data)
    assert not errors
    for case in cases:
        assert case['state'] == 'COMPLETED' and len(case['actions']) == 3
        assert case['pose_source'] == 'SUMO_ARRIVED_ENDPOINT' and case['shows_arrival']
        assert all(a['status'] == 200 and a['sent'] == a['expected'] for a in case['actions'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    asyncio.run(run(parser.parse_args().output))
