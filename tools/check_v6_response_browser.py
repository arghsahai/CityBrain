"""Actual committed report/accept with damaged response bodies; no mutation replay."""
import argparse,asyncio,json,shutil
from pathlib import Path
from playwright.async_api import async_playwright
from tools.check_v6_browser import service,until

async def main(output):
 output.mkdir(parents=True,exist_ok=False);results=[];errors=[]
 async with async_playwright() as p:
  args=dict(headless=True)
  if shutil.which('chromium'):args.update(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
  browser=await p.chromium.launch(**args)
  for action in ['report','accept']:
   for damage in ['invalid','truncated','shape','decode-interrupted']:
    with service(speed=20,offer=600) as (c,sim,url):
     ctx=await browser.new_context(viewport=dict(width=390,height=844));page=await ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
     async def boundary(route):
      if route.request.url.startswith(url+'/'):await route.continue_()
      else:raise AssertionError('Unexpected external request')
     await ctx.route('**/*',boundary)
     await page.goto(url+'/citizen');await page.get_by_role('button',name='Try the suggested TEST location').click();await page.get_by_role('button',name='Confirm this location').click()
     if action=='accept':
      await page.get_by_role('button',name='Send TEST report').click();await until(lambda:len(c.snapshot()['missions'])==1)
      m=next(iter(c.snapshot()['missions'].values()));assert m.get('offer'), (action,damage,m,c.snapshot()['simulation']);chosen=m['offer']['ambulance'];await page.goto(url+'/crew');await page.get_by_label('Select TEST ambulance').select_option(chosen)
     path='report' if action=='report' else 'action';committed=[]
     async def corrupt(route):
      r=await route.fetch();assert r.status==200;committed.append(await r.json())
      bad={'invalid':'not-json','truncated':'{"id":','shape':'{"id":23}','decode-interrupted':'{"damagedBody":true}'}[damage]
      await route.fulfill(status=200,content_type='application/json',body=bad)
     await ctx.route('**/api/v6/'+path,corrupt)
     if damage=='decode-interrupted':
      await page.evaluate("""() => {const original=window.fetch;window.fetch=async (...args)=>{const r=await original(...args);if(args[1]?.method==='POST'){r.json=async()=>{await r.text();throw new TypeError('Response body interrupted after headers');};}return r;};}""")
     if action=='accept':
      await page.locator('#accept:enabled').focus()
      remaining=await page.locator('#offer-seconds').inner_text()
      await page.wait_for_function("start=>Number(document.querySelector('#offer-seconds')?.textContent)<start",arg=int(remaining))
      assert await page.locator('#accept:focus').count()==1,'Countdown dropped keyboard focus'
     await page.get_by_role('button',name='Send TEST report' if action=='report' else 'Accept & navigate').click()
     await until(lambda:bool(committed))
     ack=page.get_by_role('button',name='I reviewed the refreshed state')
     await page.locator('#ack:enabled').wait_for()
     protected=await ack.count()==1
     if protected:
      await ack.wait_for();assert await ack.is_enabled()
      if action=='accept':
       await until(lambda:next(iter(c.snapshot()['missions'].values()))['state']=='ARRIVAL_DETECTED',90)
       await page.get_by_role('button',name='Confirm incident arrival').wait_for()
       assert await page.get_by_role('button',name='Confirm incident arrival').is_disabled()
      assert await page.locator('#panel button').evaluate_all('(buttons)=>buttons.every(b=>b.disabled)')
      assert len(committed)==1
      await page.screenshot(path=str(output/(action+'-'+damage+'.png')))
      await ack.click();assert await ack.count()==0
     assert len(c.snapshot()['missions'])==1
     if action=='accept':assert len([a for a in c.snapshot()['fleet'].values() if not a['available']])==1
     results.append(dict(action=action,damage=damage,committed=True,uncertain_ack_required=protected,missions=1))
     await ctx.close()
  await browser.close()
 result=dict(status='PASS' if all(x['uncertain_ack_required'] for x in results) and not errors else 'FAIL',cases=results,page_errors=errors)
 (output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));assert result['status']=='PASS'
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args();asyncio.run(main(a.output))
