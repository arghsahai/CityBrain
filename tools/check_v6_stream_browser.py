"""Detect periodic false disconnections during a healthy four-workspace session."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil
from playwright.async_api import async_playwright
from tools.check_v6_browser import service


async def run(output):
    output.mkdir(parents=True,exist_ok=False)
    with service(speed=1) as (c,sim,url):
        async with async_playwright() as p:
            browser=await p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
            async def view(role):
                tab=await browser.new_page()
                await tab.goto(url+'/'+role)
                await tab.get_by_text('SUMO connected',exact=False).wait_for()
                await tab.evaluate("""() => {
                  const label=document.querySelector('#connection');
                  window.disconnects=0;
                  new MutationObserver(()=>{
                    if(label.textContent.includes('Disconnected'))window.disconnects++;
                  }).observe(label,{childList:true,subtree:true,characterData:true});
                }""")
                return tab
            roles=['citizen','crew','hospital','control']
            tabs=await asyncio.gather(*(view(role) for role in roles))
            start=c.snapshot()['time']
            await asyncio.sleep(36)
            elapsed=c.snapshot()['time']-start
            failures={role:await tab.evaluate('window.disconnects') for role,tab in zip(roles,tabs)}
            assert not sim.terminal and elapsed>10
            await browser.close()
            data=dict(disconnected_notices=failures,elapsed_simulation=elapsed,seconds_observed=36)
            (output/'result.json').write_text(json.dumps(data,indent=2)+'\n')
            print(data)
            assert not any(failures.values()),'Healthy stream interrupted'


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    asyncio.run(run(parser.parse_args().output))
