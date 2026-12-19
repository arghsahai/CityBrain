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
    with service() as (c,_,url):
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
            await browser.close()
            print('PASS: TEST closure removed, single automatic offer and synchronized citizen/monitor')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    asyncio.run(main(parser.parse_args().output))
