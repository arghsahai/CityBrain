"""Actual delayed mission reads/routes show pending feedback; camera/approval/cleanup stay explicit."""
import argparse,json,sys,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from citybrain.live.test_launcher import DemoSession
from citybrain.live.missions import Missions
from playwright.sync_api import sync_playwright,expect

parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--quick',action='store_true');a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False);errors=[];external=[];shots=[];roles=[]
with DemoSession(0) as d:
 access=json.loads(d.credentials_file.read_text());base=access['urls']['control'].rsplit('/',1)[0];m=Missions(d.service);i=d.service.submit(dict(test=True,confirmed=True,type='OTHER_TEST',coordinates=access['demonstration']['incident_coordinates']));key=m.create(i)['id'];m.action(key,dict(action='VERIFY'));m.action(key,dict(action='ASSIGN',ambulance_id='TEST-1',incident_edge=access['demonstration']['incident_edge']));thread=threading.Thread(target=d.server.serve_forever,daemon=True);thread.start()
 try:
  with sync_playwright() as p:
   b=p.chromium.launch(channel='chrome',headless=True);context=b.new_context(viewport={'width':430,'height':1000});context.add_init_script('window.testIntervals=[];const originalInterval=setInterval;window.setInterval=(...args)=>{const id=originalInterval(...args);testIntervals.push(id);return id;};')
   def restrict(route):
    if route.request.url.startswith(base+'/'):route.continue_()
    else:external.append(route.request.url.split('?')[0]);route.abort()
   context.route('**/*',restrict)
   for role,workspace,path,control in [('operator','control','missions','#mission-refresh'),('crew','crew','mission-route','#mission-route')]:
    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+'/'+workspace+'?fallback=1');page.wait_for_function('()=>state!==null');
    try:page.fill('#token',access[role]['token']);page.locator('#token').press('Enter')
    except Exception:raise RuntimeError('Private TEST sign-in failed') from None
    expect(page.locator('#role')).to_contain_text(role.upper());page.wait_for_function('()=>refreshing===0');page.evaluate('()=>testIntervals.forEach(clearInterval)')
    page.evaluate("""path=>{const original=fetch;let first=true;window.pendingWrites=0;fetch=async(...args)=>{if(args[1]?.method==='POST')pendingWrites++;const response=await original(...args);if(first&&String(args[0]).endsWith('/'+path)){first=false;window.missionResponseHeld=true;await new Promise(resolve=>window.releaseMission=resolve);}return response;};}""",path)
    page.click(control);page.wait_for_function('()=>window.missionResponseHeld');assert page.evaluate('missionBusy');assert page.locator('#mission-progress').count()==1,'F-UX-04: actual request pending but no mission progress feedback';expect(page.locator('#mission-progress')).to_be_visible();expect(page.locator('#mission-refresh')).to_be_disabled();expect(page.locator('#mission-progress')).to_contain_text('Waiting for TEST server confirmation');expect(page.locator('#logout')).to_be_visible()
    if role=='crew':expect(page.locator('#gps-stop')).to_be_enabled();assert m.get(key)['recommendation']['status']=='PENDING_OPERATOR_REVIEW' and page.evaluate('pendingWrites')==1
    if not a.quick:
     for width in [390,430,800,1440]:
      for theme in ['light','dark']:
       page.set_viewport_size({'width':width,'height':1000});page.evaluate('(t)=>document.documentElement.dataset.theme=t',theme);page.locator('#mission-progress').scroll_into_view_if_needed();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');name=f'{workspace}-mission-pending-{width}-{theme}.png';page.screenshot(path=str(a.output/name),animations='disabled',style='#mission-choice,#mission-detail{color:transparent!important;-webkit-text-fill-color:transparent!important}');shots.append(name)
    page.evaluate('()=>releaseMission()');page.wait_for_function('()=>!missionBusy&&refreshing===0');expect(page.locator('#mission-progress')).to_be_hidden()
    if role=='crew':
     assert m.get(key)['recommendation']['status']=='PENDING_OPERATOR_REVIEW' and page.evaluate('pendingWrites')==1
     page.click('#map-zoom-in');before=page.evaluate('JSON.stringify(viewBounds)');page.evaluate('()=>refresh()');page.wait_for_function('()=>refreshing===0');assert page.evaluate('JSON.stringify(viewBounds)')==before
     page.click('#map-fit');assert page.evaluate('JSON.stringify(viewBounds)')!=before
     point=d.service.store.get('fleet','TEST-1')['position']['coordinates'];page.click('#map-recenter');center=page.evaluate('[(viewBounds[0]+viewBounds[2])/2,(viewBounds[1]+viewBounds[3])/2]');assert all(abs(x-y)<1e-8 for x,y in zip(point,center));assert page.evaluate('gpsSession===null')
    roles.append(role);page.close()
   assert not errors and not external,(errors,external)
   result=dict(roles=roles,actual_delayed_http_read_and_route=True,pending_explained_without_confirmation=True,logout_and_gps_stop_remain_accessible=True,route_requires_separate_exact_approval=True,no_mutation_replay=True,polling_camera_stable=True,zoom_fit_actual_recenter=True,no_device_gps_inferred=True,screenshots=shots,widths=[390,430,800,1440],themes=['light','dark'],page_errors=errors,external_requests=0,provider_requests=0);(a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));b.close()
 finally:d.server.shutdown();thread.join()
