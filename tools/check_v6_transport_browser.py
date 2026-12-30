"""Shared four-workspace M3 journey using only disposable local SUMO."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil

from playwright.async_api import async_playwright
from tools.check_v6_browser import confirm_incident, service, until


async def main(output):
    output.mkdir(parents=True,exist_ok=False)
    errors, external = [], []
    with service(speed=6,offer=600) as (c,sim,url):
        async with async_playwright() as p:
            browser=await p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
            async def page(role):
                ctx=await browser.new_context(viewport=dict(width=390,height=844))
                async def local(route):
                    if route.request.url.startswith(url+'/'):
                        await route.continue_()
                    else:
                        external.append(route.request.url)
                        await route.abort()
                await ctx.route('**/*',local)
                tab=await ctx.new_page()
                tab.on('pageerror',lambda e:errors.append(str(e)))
                await tab.goto(url+'/'+role)
                return tab

            async def shot(tab,name,width=390,dark=False):
                await tab.set_viewport_size(dict(width=width,height=844 if width<650 else 970))
                await tab.emulate_media(color_scheme='dark' if dark else 'light')
                await tab.wait_for_timeout(200)
                assert await tab.evaluate("document.documentElement.scrollWidth<=innerWidth && document.querySelector('#panel').scrollWidth<=document.querySelector('#panel').clientWidth+1")
                await tab.screenshot(path=str(output/(name+'.png')))

            landscape = []
            async def compact(tab, role, width, height):
                await tab.set_viewport_size(dict(width=width, height=height))
                await tab.wait_for_function("w=>document.querySelector('#fallback').viewBox.baseVal.width===w", arg=width)
                if role == 'hospital':
                    # Scroll the request sheet, and check clickability without deciding yet.
                    await tab.locator('[id^=ACCEPT-]').click(trial=True, timeout=5000)
                await tab.screenshot(path=output/f'{role}-{width}.png')
                dimensions = await tab.evaluate("""() => {
                    const sheet=document.querySelector('#panel'),map=document.querySelector('#fallback');
                    const controls=[...document.querySelectorAll('nav a,.map-tools button')];
                    return {mapHeight:map.getBoundingClientRect().height, overflow:sheet.scrollWidth-sheet.clientWidth,
                        pageHeight:document.documentElement.scrollHeight,
                        reachable:controls.every(node=>{
                            const b=node.getBoundingClientRect();
                            return node.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2));
                        })};
                }""")
                assert dimensions['mapHeight'] == dimensions['pageHeight'] == height, dimensions
                assert dimensions['overflow'] <= 1 and dimensions['reachable'], dimensions
                landscape.append(dict(role=role, width=width, height=height, **dimensions))

            citizen,crew,hospital,monitor=await asyncio.gather(*(page(r) for r in ('citizen','crew','hospital','control')))
            await hospital.locator('#inventory summary').click()
            await hospital.locator('[name=bed]').fill('5')
            await hospital.locator('#save-report').click()
            await until(lambda:c.snapshot()['facilities']['F-2']['resources']['bed']['available']==5)
            for btn in ('example','confirm','report'):
                await citizen.locator('#'+btn).click()
            await crew.locator('#accept').click()
            await confirm_incident(crew, c, output/'arrival-timeout.json')
            await crew.locator('textarea').fill('heavy bleeding')
            await crew.locator('#propose-assessment').click()
            await crew.locator('#crew-review').check()
            await crew.locator('#request-hospital').click()
            await hospital.get_by_text('Incoming request',exact=True).wait_for()
            key=next(iter(c.snapshot()['missions']))
            assert 'heavy bleeding' not in await hospital.locator('body').inner_text()
            assert 'Bleeding (present)' in await hospital.locator('body').inner_text()
            for width in [390,430,800,1440]:
                await shot(hospital,'incoming-'+str(width),width,width==800)
            for w,h in ((568,320), (844,390)):
                await compact(hospital,'hospital',w,h)
            assert c.snapshot()['missions'][key]['state']=='REQUESTED'
            await hospital.context.set_offline(True)
            await hospital.get_by_text('Disconnected · actions paused',exact=True).wait_for()
            assert await hospital.locator('[id^=ACCEPT-]').is_disabled()
            await hospital.context.set_offline(False)
            await hospital.get_by_text('SUMO connected',exact=False).wait_for()
            async def damaged(route):
                response=await route.fetch()
                assert response.ok
                await route.fulfill(status=200,content_type='application/json',body='{')
            await hospital.route('**/api/v6/hospital',damaged)
            await hospital.locator('[id^=ACCEPT-]').click()
            # The committed acceptance starts the second leg, even while the
            # hospital is reviewing a damaged reply. Observe it immediately.
            def mission():
                return c.snapshot()['missions'][key]

            await until(lambda:mission()['state']=='EN_ROUTE')
            assert mission()['leg']=='hospital' and mission()['route_verified']
            vehicle=mission()['ambulance']
            poses=set()
            for _ in range(5):
                ambulance=c.snapshot()['fleet'][vehicle]
                assert ambulance['source']=='ACTUAL_SUMO'
                poses.add(tuple(ambulance['position']['coordinates']))
                await asyncio.sleep(.2)
            assert len(poses)>1
            await hospital.locator('#ack:enabled').wait_for()
            prepare=hospital.locator('[id^=PREPARE-]')
            assert await prepare.is_disabled()
            await hospital.unroute('**/api/v6/hospital',damaged)
            await shot(crew,'hospital-leg',390,True)
            await shot(monitor,'monitor',1440)
            for w,h in ((568,320), (844,390)):
                await compact(monitor,'control',w,h)

            # Deliberately acknowledge late. Arrival must be independently
            # measured, and neither preparation nor handover may be inferred.
            await crew.locator('#hospital-arrive').wait_for(timeout=90000)
            arrived=mission()
            assert arrived['state']=='ARRIVAL_DETECTED'
            assert arrived['arrival']['source']=='SUMO_ARRIVED_ID' and arrived['arrival']['route_verified']
            assert not arrived['transport']['prepared'] and await prepare.is_disabled()
            await hospital.locator('#ack').click()
            await prepare.click()
            await until(lambda:mission()['transport']['prepared'])
            assert mission()['state']=='ARRIVAL_DETECTED'
            assert await hospital.locator('[id^=HANDOVER-]').count()==0
            await crew.locator('#hospital-arrive').click(timeout=90000)
            await hospital.locator('[id^=HANDOVER-]').click()
            await crew.get_by_text('Handover complete · Ready for dispatch').wait_for()
            await citizen.get_by_text('TEST journey complete').wait_for()
            await shot(hospital,'handover',430)
            m=c.snapshot()['missions'][key]
            assert m['state']=='COMPLETED' and c.snapshot()['fleet'][m['ambulance']]['available']
            assert c.snapshot()['facilities']['F-2']['resources']['bed']['occupied']==1
            assert not errors and not external,(errors,external)
            await browser.close()
            result=dict(status='PASS',landscape=landscape,arrival=m['arrival'],incident=m['incident_arrival'],
                        measured_hospital_positions=len(poses),completed=m['completed'],
                        disconnect_and_uncertain_accept=True,arrival_before_ack=True,
                        accepted=arrived['transport']['accepted'],occupied_beds=1,errors=errors,external=external)
            (output/'result.json').write_text(json.dumps(result,indent=2)+'\n')
            print(result)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    asyncio.run(main(parser.parse_args().output))
