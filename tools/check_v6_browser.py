"""Actual local V6/SUMO acceptance. Output is synthetic evidence, never historical results."""
import argparse,asyncio,json,shutil,tempfile,threading,time
from contextlib import contextmanager
from pathlib import Path
from playwright.async_api import TimeoutError as BrowserTimeout, async_playwright
from citybrain.live.graph import PilotGraph
from citybrain.v6.coordinator import Coordinator
from citybrain.v6.simulation import Simulation
from citybrain.v6.server import make_server

async def confirm_incident(crew, coordinator, diagnostic, timeout=90000):
    """Record gate state on timeout, without logging requests or private observations."""
    try:
        await crew.locator('#arrive').click(timeout=timeout)
    except BrowserTimeout:
        state = coordinator.snapshot()
        info = {
            'simulation': state['simulation'],
            'time': state['time'],
            'missions': [m['state'] for m in state['missions'].values()],
            'arrival_sources': [(m.get('arrival') or {}).get('source') for m in state['missions'].values()],
        }
        if not crew.is_closed():
            info['screen'] = await crew.evaluate("""() => {
                const get = id => document.getElementById(id);
                return {
                    online: navigator.onLine,
                    connected: get('connection').textContent.includes('SUMO connected'),
                    clock: get('clock').textContent,
                    arrivalDisabled: get('arrive')?.disabled ?? null,
                    acknowledgmentDisabled: get('ack')?.disabled ?? null,
                    noticeVisible: !get('notice').hidden
                };
            }""")
        diagnostic.write_text(json.dumps(info, indent=2)+'\n')
        raise


@contextmanager
def service(speed=5,offer=600,*,manual=False,traffic=None,priority=False,server_factory=make_server):
 with tempfile.TemporaryDirectory(prefix='v6-browser-') as d:
  c=Coordinator(PilotGraph(),Path(d)/'test.sqlite',offer_seconds=offer);sim=Simulation(c,d,speed=speed,traffic=traffic,priority=priority);server=server_factory(c,0);t=threading.Thread(target=server.serve_forever,daemon=True)
  try:
   sim.start(background=not manual);t.start();yield c,sim,f'http://127.0.0.1:{server.server_port}'
  finally:
   server.closing.set();server.shutdown();server.server_close();sim.close();t.join();c.db.close()

async def until(fn,timeout=60):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  if fn():return
  await asyncio.sleep(.1)
 raise AssertionError('Timed out waiting for actual backend condition')

async def main(output):
 output.mkdir(parents=True,exist_ok=False);results=[];errors=[];outside=[]
 async with async_playwright() as p:
  launch=dict(headless=True)
  if shutil.which('chromium'):launch.update(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
  browser=await p.chromium.launch(**launch)
  async def context(width=390,dark=False):
   ctx=await browser.new_context(viewport=dict(width=width,height=844 if width<650 else 1000),color_scheme='dark' if dark else 'light')
   async def boundary(route):
    if route.request.url.startswith(('http://127.0.0.1:','blob:','data:')):await route.continue_()
    else:outside.append(route.request.url);await route.abort()
   await ctx.route('**/*',boundary);ctx.on('page',lambda pg:pg.on('pageerror',lambda e:errors.append(str(e))))
   return ctx
  async def shot(pg,name):
   await pg.bring_to_front();await pg.wait_for_timeout(500);assert await pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),name+' horizontal overflow'
   await pg.screenshot(path=str(output/(name+'.png')))
  # 15-step real citizen/crew workflow in separate browser contexts.
  with service() as (c,sim,url):
   citizen_ctx=await context();crew_ctx=await context();citizen=await citizen_ctx.new_page();crew=await crew_ctx.new_page();await citizen.goto(url+'/citizen');await crew.goto(url+'/crew')
   await citizen.get_by_role('button',name='Try the suggested TEST location').wait_for();await crew.get_by_role('heading',name='Ready when needed.').wait_for();await citizen.get_by_text('· offline 2D map',exact=True).wait_for()
   await shot(citizen,'01-citizen-map-mobile')
   await citizen.get_by_role('button',name='Try the suggested TEST location').click()
   selected=citizen.get_by_role('img',name='Selected TEST incident',exact=True);box=await selected.bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2;scene=await citizen.locator('#fallback').inner_html()
   await citizen.mouse.move(x,y);await citizen.mouse.wheel(0,-400);await citizen.wait_for_timeout(100)
   assert await citizen.locator('#fallback').inner_html()!=scene,'Wheel must zoom the map'
   box2=await selected.bounding_box();assert abs(box2['x']-box['x'])<1 and abs(box2['y']-box['y'])<1,'Wheel zoom must retain its geographic cursor anchor'
   await citizen.get_by_role('button',name='Recenter map').click();box=await selected.bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2;scene=await citizen.locator('#fallback').inner_html()
   touch=await citizen_ctx.new_cdp_session(citizen);await touch.send('Emulation.setTouchEmulationEnabled',dict(enabled=True,maxTouchPoints=2))
   def touches(distance):return [dict(x=x-distance,y=y,id=1),dict(x=x+distance,y=y,id=2)]
   await touch.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=touches(35)));await touch.send('Input.dispatchTouchEvent',dict(type='touchMove',touchPoints=touches(65)));await touch.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]));await citizen.wait_for_timeout(100)
   assert await citizen.locator('#fallback').inner_html()!=scene,'Emulated two-finger pinch must zoom'
   assert await selected.count()==1,'Pinch must not create or erase incident pins'
   box2=await selected.bounding_box();assert abs(box2['x']-box['x'])<2 and abs(box2['y']-box['y'])<2,'Pinch midpoint anchor moved'
   await touch.send('Emulation.setTouchEmulationEnabled',dict(enabled=False));await touch.detach();await citizen.get_by_role('button',name='Recenter map').click()
   assert not c.snapshot()['missions'];results.append(dict(workflow='Wheel cursor anchoring, emulated two-finger pinch, recenter and no accidental reports',passed=True))
   await citizen.reload();await citizen.get_by_role('button',name='Try the suggested TEST location').wait_for()
   # Begin the independent physical map-click/report journey after resetting page-local selection.
   await citizen.get_by_role('button',name='Try the suggested TEST location').click();marker=citizen.get_by_role('img',name='Selected TEST incident',exact=True);await marker.wait_for();await citizen.wait_for_timeout(700);box=await marker.bounding_box();await citizen.mouse.click(box['x']+box['width']/2+18,box['y']+box['height']/2)
   await citizen.get_by_role('heading',name='Is this the right place?').wait_for();await shot(citizen,'02-citizen-pin-mobile');await citizen.get_by_role('button',name='Confirm this location').click();await citizen.get_by_role('button',name='Send TEST report').click()
   await until(lambda:len(c.snapshot()['missions'])==1);m=next(iter(c.snapshot()['missions'].values()));key=m['id'];assert m['state']=='OFFERED';assert m['coordinates']!=c.example,'Manual map click did not move the pin'
   chosen=m['offer']['ambulance'];await crew.get_by_label('Select TEST ambulance').select_option(chosen);await crew.locator('#ambulance').blur();await crew.get_by_role('button',name='Accept & navigate').wait_for();await shot(crew,'03-crew-offer-mobile');await shot(citizen,'04-citizen-tracking-mobile')
   await crew.get_by_role('button',name='Accept & navigate').click();await until(lambda:c.snapshot()['missions'][key].get('route_verified'));await crew.get_by_text('Route read-back verified',exact=True).wait_for();await until(lambda:c.snapshot()['fleet'][chosen].get('source')=='ACTUAL_SUMO');poses=set()
   for _ in range(5):
    s=c.snapshot();poses.add(tuple(s['fleet'][chosen]['position']['coordinates']));await asyncio.sleep(.25)
   assert len(poses)>2;assert c.snapshot()['missions'][key]['remaining_distance']>0
   await shot(crew,'05-crew-navigation-mobile');await crew.set_viewport_size(dict(width=1440,height=1000));await crew.wait_for_timeout(500);await shot(crew,'06-crew-navigation-desktop')
   await citizen.set_viewport_size(dict(width=1440,height=1000));await shot(citizen,'07-citizen-tracking-desktop');assert await citizen.get_by_role('img',name=c.state['fleet'][chosen]['name'],exact=True).count()==1
   await until(lambda:c.snapshot()['missions'][key]['state']=='ARRIVAL_DETECTED',90);await crew.get_by_role('button',name='Confirm incident arrival').wait_for();await crew.set_viewport_size(dict(width=390,height=844));await shot(crew,'08-crew-arrival-mobile');await crew.get_by_role('button',name='Confirm incident arrival').click();await crew.get_by_role('heading',name='At the TEST incident.').wait_for();assert c.snapshot()['missions'][key]['arrival']['source']=='SUMO_ARRIVED_ID'
   await citizen.get_by_role('heading',name='Crew confirmed arrival').wait_for();await citizen_ctx.set_offline(True);await citizen.get_by_text('Disconnected · actions paused',exact=True).wait_for();await citizen_ctx.set_offline(False);await citizen.get_by_text('SUMO connected',exact=False).wait_for();assert len(c.snapshot()['missions'])==1
   # Responsive dark rendering, meaningful completed state; no new simulated data.
   await crew.emulate_media(color_scheme='dark');await shot(crew,'09-crew-confirmed-dark');await crew.set_viewport_size(dict(width=430,height=900));assert await crew.evaluate('document.documentElement.scrollWidth<=innerWidth');await crew.set_viewport_size(dict(width=800,height=1000));assert await crew.evaluate('document.documentElement.scrollWidth<=innerWidth')
   sim.connection.close();await until(lambda:c.snapshot()['simulation']=='FAILED_SAFE');frozen=c.snapshot()['time'];await crew.get_by_role('alert').get_by_text('Simulator stopped.',exact=False).wait_for();await asyncio.sleep(.3);assert c.snapshot()['time']==frozen;assert not await crew.locator('button.primary:enabled').count()
   await citizen_ctx.close();await crew_ctx.close();results.append(dict(workflow='15-step actual SUMO journey, shared citizen/crew state, reconnect, responsive and terminal failure',passed=True,route_verified=True,distinct_measured_positions=len(poses),arrival='SUMO_ARRIVED_ID',clock=frozen))
  # New session is deliberate failure recovery; uncertain committed accept must gate later writes.
  with service(speed=20) as (c,sim,url):
   ctx=await context(dark=True);cit=await ctx.new_page();crew=await ctx.new_page();await cit.goto(url+'/citizen');await cit.get_by_role('button',name='Try the suggested TEST location').click();await cit.get_by_role('button',name='Confirm this location').click();await cit.get_by_role('button',name='Send TEST report').click();await until(lambda:bool(c.snapshot()['missions']));m=next(iter(c.snapshot()['missions'].values()));await crew.goto(url+'/crew');await crew.get_by_label('Select TEST ambulance').select_option(m['offer']['ambulance']);await crew.locator('#ambulance').blur()
   async def lose_response(route):
    response=await route.fetch();assert response.status==200;await route.abort()
   await ctx.route('**/api/v6/action',lose_response);await crew.get_by_role('button',name='Accept & navigate').click();await crew.get_by_role('button',name='I reviewed the refreshed state').wait_for();await ctx.unroute('**/api/v6/action',lose_response)
   await until(lambda:c.snapshot()['missions'][m['id']]['state']=='ARRIVAL_DETECTED',60);await crew.get_by_role('button',name='Confirm incident arrival').wait_for();assert await crew.get_by_role('button',name='Confirm incident arrival').is_disabled();assert c.db.execute("SELECT count(*) FROM events WHERE type='AMBULANCE_ACCEPTED'").fetchone()[0]==1
   # Intentionally exercise the timeout diagnostic on a known, gated arrival.
   probe=output/'expected-gate.json'
   try:
    await confirm_incident(crew,c,probe,timeout=300)
   except BrowserTimeout:
    captured=json.loads(probe.read_text())
    assert captured['missions']==['ARRIVAL_DETECTED'] and captured['arrival_sources']==['SUMO_ARRIVED_ID']
    assert captured['screen']['arrivalDisabled'] is True and captured['screen']['acknowledgmentDisabled'] is False
   else:
    raise AssertionError('Unacknowledged arrival was actionable')
   await crew.get_by_role('button',name='I reviewed the refreshed state').click();await crew.get_by_role('button',name='Confirm incident arrival').click();await crew.get_by_role('heading',name='At the TEST incident.').wait_for();await ctx.close();results.append(dict(workflow='Fresh restart and lost committed accept response requires refreshed-state acknowledgment before arrival write',passed=True))
  # Real-clock timeout and decline fallback; fallback renderer and unsupported-location error.
  with service(speed=5,offer=20) as (c,sim,url):
   ctx=await context();pg=await ctx.new_page();await pg.goto(url+'/citizen');await pg.get_by_text('· offline 2D map',exact=True).wait_for();await pg.get_by_role('button',name='Try the suggested TEST location').click();await pg.get_by_role('button',name='Confirm this location').click();await pg.get_by_role('button',name='Send TEST report').click();await until(lambda:bool(c.snapshot()['missions']));m=next(iter(c.snapshot()['missions'].values()));first=m['offer']['ambulance'];await until(lambda:c.snapshot()['missions'][m['id']].get('offer',{}).get('ambulance')!=first,15);m=c.snapshot()['missions'][m['id']];assert m['state']=='OFFERED';second=m['offer']['ambulance'];assert second!=first
   crew=await ctx.new_page();await crew.goto(url+'/crew');await crew.get_by_label('Select TEST ambulance').select_option(second);await crew.locator('#ambulance').blur();await crew.get_by_role('button',name='Decline').click();await until(lambda:c.snapshot()['missions'][m['id']]['state']=='UNAVAILABLE');assert c.snapshot()['simulation']=='RUNNING';await pg.get_by_role('heading',name='No supported ambulance route').wait_for();await ctx.close();results.append(dict(workflow='Actual SUMO clock offer timeout, second-resource notification, decline exhaustion, offline 2D renderer',passed=True))
  # Explicit consent, unsupported-location recovery and no restored page-local report.
  with service() as (c,sim,url):
   ctx=await context();await ctx.grant_permissions(['geolocation']);await ctx.set_geolocation(dict(longitude=0,latitude=0));pg=await ctx.new_page();pg.on('dialog',lambda dialog:dialog.accept());await pg.goto(url+'/citizen');await pg.get_by_role('button',name='Use my location').click();await pg.get_by_role('alert').get_by_text('outside the TEST area',exact=False).wait_for()
   assert not await pg.locator('#confirm').count() and not c.snapshot()['missions']
   # Keep exercising the server guard independently of the early device check.
   response=await ctx.request.post(url+'/api/v6/report',data=dict(command='outside_test',coordinates=[0,0],confirmed=True),
                                   headers={'X-CityBrain-Test':'local-only','X-CityBrain-Session':c.snapshot()['session_id']})
   assert response.status==400 and (await response.json())['error']=='OUTSIDE_ROUTING_PILOT'
   assert not c.snapshot()['missions']
   await ctx.set_geolocation(dict(longitude=c.example[0],latitude=c.example[1]));await pg.get_by_role('button',name='Use my location').click();await pg.get_by_role('heading',name='Is this the right place?').wait_for();await pg.get_by_role('button',name='Confirm this location').click();await pg.get_by_role('button',name='Send TEST report').click();await until(lambda:len(c.snapshot()['missions'])==1)
   await pg.goto(url+'/control');await pg.go_back();await pg.get_by_role('heading',name='Where is help needed?').wait_for();assert await pg.get_by_role('img',name='Reported TEST incident',exact=True).count()==0;assert await pg.get_by_role('img',name='Ambulance 1',exact=True).count()==0;assert len(c.snapshot()['missions'])==1;await ctx.close();results.append(dict(workflow='Consented location, outside-coverage rejection, directed recovery, navigation clears private report selection',passed=True))
  assert not errors,errors;assert not outside,outside;await browser.close()
 report=dict(status='PASS',workflows=results,page_errors=errors,external_requests=outside,screenshots=sorted(p.name for p in output.glob('*.png')))
 (output/'results.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--output',required=True,type=Path);args=parser.parse_args();asyncio.run(main(args.output))
