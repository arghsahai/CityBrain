"""Trigger a deterministic closed-road exception and recover through Monitor."""
import argparse
import asyncio
from pathlib import Path
import shutil

from playwright.async_api import async_playwright
from tools.check_v6_browser import service, until


async def main(output):
    output.mkdir(parents=True,exist_ok=False)
    errors=[]
    with service(manual=True) as (c,sim,url):
        c.costs=lambda:{e:dict(blocked=True) for e in c.graph.edges}
        async with async_playwright() as p:
            browser=await p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
            ctx=await browser.new_context(viewport=dict(width=390,height=844))
            ctx.on('page', lambda page:page.on('pageerror',lambda e:errors.append(str(e))))
            monitor=await ctx.new_page()
            citizen=await ctx.new_page()
            await monitor.goto(url+'/control')
            await citizen.goto(url+'/citizen')
            for button in ('example','confirm','report'):
                await citizen.locator('#'+button).click()
            retry=monitor.get_by_role('button',name='Recheck legal dispatch routes')
            await retry.wait_for()
            await monitor.get_by_text('Needs attention').wait_for()
            assert await monitor.get_by_role('img',name='Reported TEST incident').count()==1
            await monitor.screenshot(path=str(output/'closed.png'))
            c.costs=lambda:{}
            await retry.click()
            await citizen.get_by_text('Finding your ambulance').wait_for()
            await monitor.get_by_text('Waiting for crew').wait_for()
            await until(lambda:len(c.snapshot()['missions'])==1)
            assert sum(bool(a['offer']) for a in c.snapshot()['fleet'].values())==1
            assert await retry.count()==0 and not errors
            await monitor.screenshot(path=str(output/'recovered.png'))
            crew=await ctx.new_page()
            await crew.goto(url+'/crew')
            accept=crew.locator('#accept')
            await accept.wait_for()
            c.costs=lambda:{e:dict(blocked=True) for e in c.graph.edges}
            await accept.click()
            notice=crew.get_by_text('The offered route closed.',exact=False)
            await notice.wait_for()
            await retry.wait_for()
            sim.tick()
            assert not sim.terminal and not sim.active
            await crew.screenshot(path=str(output/'offer-lost.png'))
            c.costs=lambda:{}
            await retry.click()
            await accept.wait_for()
            assert not await notice.count()
            await accept.click()
            await until(lambda:any(m['state']=='STARTING' for m in c.snapshot()['missions'].values()))
            sim.tick()
            await crew.get_by_text('Route read-back verified',exact=True).wait_for()
            key,=sim.active
            old=sim.connection.vehicle.getRoute(key)
            c.costs=lambda:{old[2]:dict(blocked=True)}
            sim.tick()
            assert not sim.terminal and old[2] not in sim.connection.vehicle.getRoute(key)
            await crew.get_by_text('Route updated · verified in SUMO',exact=True).wait_for()
            await citizen.get_by_text('Help is on the TEST route').wait_for()
            assert await crew.evaluate('document.documentElement.scrollWidth<=innerWidth')
            await crew.screenshot(path=str(output/'diverted.png'))
            assert not errors
            await browser.close()
            print('PASS: recovered dispatch, stale offer withdrawn, new acceptance and verified SUMO diversion')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    asyncio.run(main(parser.parse_args().output))
