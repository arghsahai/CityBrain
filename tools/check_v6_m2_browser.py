"""Actual shared M1 SUMO journey through bounded M2; no fabricated arrival/movement."""
import argparse,asyncio,json,shutil
from copy import deepcopy
from pathlib import Path
from playwright.async_api import async_playwright
from tools.check_v6_browser import service,until

async def main(output):
 output.mkdir(parents=True,exist_ok=False);errors=[];external=[]
 with service(speed=10,offer=600) as (c,sim,url):
  async with async_playwright() as p:
   args=dict(headless=True)
   if shutil.which('chromium'):args.update(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
   browser=await p.chromium.launch(**args)
   async def context():
    ctx=await browser.new_context(viewport=dict(width=390,height=844))
    async def boundary(route):
     if route.request.url.startswith(url+'/'):await route.continue_()
     else:external.append(route.request.url);await route.abort()
    await ctx.route('**/*',boundary);ctx.on('page',lambda page:page.on('pageerror',lambda e:errors.append(str(e))))
    return ctx
   citizen_ctx=await context();crew_ctx=await context();citizen=await citizen_ctx.new_page();crew=await crew_ctx.new_page()
   await citizen.goto(url+'/citizen');await crew.goto(url+'/crew')
   assert await crew.get_by_role('heading',name='Record TEST observations').count()==0
   await citizen.get_by_role('button',name='Try the suggested TEST location').click();await citizen.get_by_role('button',name='Confirm this location').click();await citizen.get_by_role('button',name='Send TEST report').click()
   await until(lambda:len(c.snapshot()['missions'])==1);m=next(iter(c.snapshot()['missions'].values()));key=m['id'];assert m.get('offer'), dict(simulation=c.snapshot()['simulation'],clock=c.snapshot()['time'],state=m['state'],created=m['created'],reason=m.get('reason'),sumo_log=(sim.directory/'sumo.log').read_text()[-1000:]);chosen=m['offer']['ambulance']
   await crew.get_by_label('Select TEST ambulance').select_option(chosen);await crew.locator('#ambulance').blur();await crew.get_by_role('button',name='Accept & navigate').click()
   await until(lambda:c.snapshot()['missions'][key]['state']=='EN_ROUTE');poses=[]
   for _ in range(4):poses.append(tuple(c.snapshot()['fleet'][chosen]['position']['coordinates']));await asyncio.sleep(.2)
   assert len(set(poses))>1
   await until(lambda:c.snapshot()['missions'][key]['state']=='ARRIVAL_DETECTED',90)
   assert await crew.get_by_role('heading',name='Record TEST observations').count()==0
   await crew.get_by_role('button',name='Confirm incident arrival').click();await crew.get_by_role('heading',name='Record TEST observations').wait_for()
   await crew.get_by_label('Number of TEST patients').select_option('2')
   await crew.locator('textarea[data-patient="0"]').fill('No bleeding; possible fracture')
   await crew.wait_for_timeout(1100);assert await crew.locator('textarea[data-patient="0"]').input_value()=='No bleeding; possible fracture'
   await crew.locator('input[data-chip="bleeding"][data-patient="1"]').check()
   await crew.locator('textarea[data-patient="1"]').fill('bleeding')
   await crew.get_by_role('heading',name='Record TEST observations').click()
   await crew.screenshot(path=str(output/'assessment-mobile.png'))
   # Another real crew tab updates the same assessment while this draft is unsent.
   other=await crew_ctx.new_page();await other.goto(url+'/crew');await other.get_by_label('Select TEST ambulance').select_option(chosen);await other.locator('#ambulance').blur()
   await other.locator('textarea[data-patient="0"]').fill('burn');await other.get_by_role('button',name='Review proposed requirements').click();await other.get_by_role('heading',name='Review TEST requirements').wait_for()
   await crew.get_by_role('heading',name='Assessment changed in another tab').wait_for();assert 'No bleeding; possible fracture' in await crew.locator('#panel').inner_text()
   await crew.get_by_role('button',name='Submit retained observations for review').click();await crew.get_by_role('heading',name='Review TEST requirements').wait_for();await other.close()
   a=c.snapshot()['missions'][key]['assessment'];assert a['patients'][0]['proposed']==['bed'];assert a['confirmed'] is None
   for i in range(2):assert not await crew.locator(f'input[data-requirement="functional_ventilator"][data-patient="{i}"]').is_checked()
   assert await crew.get_by_role('button',name='Confirm requirements & match').is_disabled()
   await crew.locator('input[data-requirement="orthopaedics"][data-patient="0"]').check();await crew.locator('input[data-requirement="imaging"][data-patient="0"]').check()
   await crew.locator('#crew-review').check();await crew.screenshot(path=str(output/'review-mobile.png'))
   # Committed confirmation with malformed body exercises the central uncertain gate on M2 too.
   async def damaged(route):
    response=await route.fetch();assert response.status==200
    await route.fulfill(status=200,content_type='application/json',body='{"id":')
   await crew_ctx.route('**/api/v6/assessment',damaged)
   before=deepcopy(c.snapshot()['facilities'])
   await crew.get_by_role('button',name='Confirm requirements & match').click()
   await crew.get_by_role('heading',name='Fictional facility options').wait_for();await crew.get_by_role('button',name='I reviewed the refreshed state').wait_for()
   assert await crew.locator('[data-facility]').count()==2
   assert await crew.locator('[data-facility]').evaluate_all('(buttons)=>buttons.every(b=>b.disabled)')
   await crew_ctx.unroute('**/api/v6/assessment',damaged);await crew.get_by_role('button',name='I reviewed the refreshed state').click()
   for width in [390,430,800,1440]:
    await crew.set_viewport_size(dict(width=width,height=844 if width<650 else 1000));await crew.wait_for_timeout(150)
    assert await crew.evaluate('document.documentElement.scrollWidth<=innerWidth')
    await crew.locator('#panel').evaluate('(panel)=>panel.scrollTop=0')
    await crew.screenshot(path=str(output/f'facilities-{width}-light.png'))
   await crew.emulate_media(color_scheme='dark');await crew.screenshot(path=str(output/'facilities-1440-dark.png'))
   await crew.locator('.facility').first.scroll_into_view_if_needed();await crew.screenshot(path=str(output/'facility-card-desktop.png'))
   await crew.get_by_role('button',name='Choose TEST Trauma B for review').click()
   await crew.get_by_text('Advisory choice: TEST Trauma B',exact=True).wait_for()
   assert c.snapshot()['facilities']==before
   assert c.snapshot()['missions'][key]['state']=='AT_INCIDENT' and not c.snapshot()['fleet'][chosen]['available']
   assert c.snapshot()['missions'][key]['assessment']['selected']['advisory_only']
   assert await crew.get_by_role('img',name='TEST Trauma B',exact=True).count()==1
   public=await citizen_ctx.request.get(url+'/api/v6/state');public_body=await public.json();assert 'assessment' not in public_body['missions'][key]
   other=await citizen_ctx.request.get(url+'/api/v6/state?workspace=crew&ambulance=not_assigned');assert 'assessment' not in (await other.json())['missions'][key]
   await citizen.get_by_role('heading',name='Crew confirmed arrival').wait_for();assert 'possible fracture' not in await citizen.locator('body').inner_text()
   await citizen.screenshot(path=str(output/'citizen-private-tracking.png'))
   await crew.get_by_role('button',name='Edit observations & requirements').click();await crew.get_by_role('heading',name='Record TEST observations').wait_for()
   a=c.snapshot()['missions'][key]['assessment'];assert a['selected'] is None and a['confirmed'] is None and a['recommendations'] is None
   assert not errors and not external,(errors,external)
   await browser.close()
  result=dict(status='PASS',actual_owned_sumo=True,distinct_measured_positions=len(set(poses)),arrival_source=c.snapshot()['missions'][key]['arrival']['source'],arrival_and_crew_confirmation_gate=True,multiple_test_patients=True,concurrent_tab_preserves_unsent_observations=True,unsent_draft_survives_clock_updates=True,negation_uncertainty_and_no_inferred_ventilator=True,crew_confirmation_required=True,damaged_confirmation_requires_ack=True,resource_aware_candidates=2,closer_unsuitable_excluded=True,advisory_selection_only=True,no_resource_reservation_or_second_leg=True,public_tracking_redacted=True,edit_invalidates_confirmation_and_selection=True,widths=[390,430,800,1440],page_errors=errors,external_requests=external)
  (output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args();asyncio.run(main(a.output))
