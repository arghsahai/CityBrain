"""Deterministically step an actual owned four-tab TEST session through priority."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil
from playwright.async_api import async_playwright
from tools.check_v6_browser import service, until


async def run(output, interrupt=False):
    output.mkdir(parents=True, exist_ok=False)
    errors=[]
    with service(manual=True,traffic='normal',priority=True,speed=1) as (c,sim,url):
        async def through(condition):
            for i in range(500):
                sim.tick()
                assert not sim.terminal
                if condition():
                    return
                if i%10==0:
                    await asyncio.sleep(.01)
            raise AssertionError('Expected actual SUMO state not observed')

        await through(lambda:c.state['time']==20)
        async with async_playwright() as p:
            b=await p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
            async def role(name,width):
                tab=await b.new_page(viewport=dict(width=width,height=900))
                tab.on('pageerror',lambda e:errors.append(str(e)))
                async def local(route):
                    if route.request.url.startswith(url+'/'):
                        await route.continue_()
                    else:
                        errors.append('External request')
                        await route.abort()
                await tab.route('**/*',local)
                await tab.goto(url+'/'+name)
                return tab
            citizen,crew,hospital,control=await asyncio.gather(
                role('citizen',390),role('crew',430),role('hospital',800),role('control',1440))
            for button in ('example','confirm','report'):
                await citizen.locator('#'+button).click()
            await crew.locator('#accept').click()
            def mission():
                return next(iter(c.snapshot()['missions'].values()))
            await until(lambda:mission()['state']=='STARTING')
            await through(lambda:mission()['state']=='ARRIVAL_DETECTED')
            await crew.locator('#arrive').click()
            await crew.locator('textarea').fill('bleeding')
            for selector in ('#propose-assessment','#crew-review','#request-hospital'):
                await crew.locator(selector).click()
            await hospital.locator('[id^=ACCEPT-]').click()
            await hospital.locator('[id^=PREPARE-]').click()
            await until(lambda:mission()['transport']['prepared'])
            await through(lambda:sim.corridor.mode=='PRIORITY')
            await control.get_by_role('heading',name='Single movement priority').wait_for()
            await crew.get_by_text('Single movement priority',exact=False).wait_for()
            for tab,name in [(crew,'crew'),(control,'control')]:
                assert await tab.evaluate("document.documentElement.scrollWidth<=innerWidth && document.querySelector('#panel').scrollWidth<=document.querySelector('#panel').clientWidth+1")
                await tab.screenshot(path=str(output/(name+'.png')))
            if interrupt:
                sim.corridor.io.inject_failure = True
                sim.tick()
                assert sim.terminal and c.snapshot()['simulation'] == 'FAILED_SAFE'
                frozen = sim.connection.simulation.getTime()
                sim.tick()
                assert sim.connection.simulation.getTime() == frozen
                texts = {}
                for tab, name in [(citizen, 'citizen'), (crew, 'crew'), (hospital, 'hospital'), (control, 'control')]:
                    await tab.locator('#connection', has_text='Simulator stopped').wait_for(timeout=8000)
                    assert not await tab.locator('#fallback g[stroke-width="5"] path').count()
                    texts[name] = await tab.locator('#panel').inner_text()
                    await tab.screenshot(path=output/('stopped-'+name+'.png'))
                assert 'TEST journey paused' in texts['citizen'], texts['citizen']
                assert 'Navigation paused' in texts['crew']
                assert 'Transport paused' in texts['hospital'] and '0 TEST patient' not in texts['hospital']
                assert 'Intake stopped' in texts['hospital'] and '1 reserved' in texts['hospital']
                assert 'Dispatch stopped' in texts['control']
                assert 'restoration unverified' in texts['control']
                assert 'Single movement priority' not in await control.locator('.mission').inner_text()
                assert not await control.locator('.lamp').count()
                assert sim.corridor.restorations == sim.corridor.passages == 0
                assert not errors and not mission().get('junction') and not mission()['arrival']
                result = dict(status='PASS', stopped=frozen, restorations=sim.corridor.restorations,
                              passages=sim.corridor.passages, errors=errors)
                (output/'result.json').write_text(json.dumps(result, indent=2)+'\n')
                await b.close()
                return
            await through(lambda:sim.corridor.restorations==1)
            await control.get_by_text('Normal program restored',exact=False).wait_for()
            await control.set_viewport_size(dict(width=390,height=844))
            await control.emulate_media(color_scheme='dark')
            await control.screenshot(path=str(output/'restored.png'))
            await through(lambda:mission()['state']=='ARRIVAL_DETECTED')
            await crew.locator('#hospital-arrive').click()
            await hospital.locator('[id^=HANDOVER-]').click()
            await citizen.get_by_text('TEST journey complete').wait_for()
            assert mission()['state']=='COMPLETED' and sim.corridor.passages==1 and not errors
            result=dict(status='PASS',clock='stepped owned SUMO',completed=c.state['time'],
                        history=sim.corridor.history,traffic=c.state['traffic'],errors=errors)
            (output/'result.json').write_text(json.dumps(result,indent=2)+'\n')
            print(result)
            await b.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--interrupt', action='store_true', help='Inject loss of signal read-back during priority')
    args = parser.parse_args()
    asyncio.run(run(args.output, args.interrupt))
