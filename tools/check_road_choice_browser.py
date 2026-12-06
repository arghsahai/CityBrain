"""Actual ambiguous mission400 recovery, no replay, context/session fences and keyboard."""
import argparse,json,sys,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from citybrain.live.test_launcher import DemoSession
from citybrain.live.missions import Missions
from citybrain.live.graph import LiveError
from tools.browser_controls import reveal_test_recovery

def main():
 from playwright.sync_api import sync_playwright,expect
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--routing-profile',choices=['pilot','retained-expanded-test'],default='pilot');parser.add_argument('--routing-bundle',type=Path);parser.add_argument('--capture-role',choices=['control','crew','none'],default='control',help='Capture only changed role states; none keeps functional checks');a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 with DemoSession(0,routing_profile=a.routing_profile,routing_bundle=a.routing_bundle) as d:
  s=d.service;m=Missions(s);point=[80.150910641336,12.854580815477245];keys=[]
  for kind in ('OTHER_TEST','ROAD_HAZARD'):
   incident=s.submit(dict(test=True,confirmed=True,type=kind,coordinates=point));key=m.create(incident)['id'];m.action(key,dict(action='VERIFY'));keys.append(key)
  try:s.graph.snap(point)
  except LiveError as e:assert str(e)=='AMBIGUOUS_DIRECTION_SELECT_EDGE';candidates=e.detail
  assert len(candidates)>1
  access=json.loads(d.credentials_file.read_text());base=access['urls']['control'].rsplit('/',1)[0];thread=threading.Thread(target=d.server.serve_forever,daemon=True);thread.start();errors=[];external=[];posts=[];shots=[]
  try:
   with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',headless=True);context=b.new_context(viewport={'width':430,'height':1000});context.add_init_script('window.testIntervals=[];const interval=setInterval;window.setInterval=(...args)=>{const id=interval(...args);testIntervals.push(id);return id;};')
    def restrict(route):
     if route.request.url.startswith(base+'/'):
      if route.request.method=='POST':posts.append(route.request.url.rsplit('/',1)[-1])
      route.continue_()
     else:external.append(route.request.url.split('?')[0]);route.abort()
    context.route('**/*',restrict);page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+'/control?fallback=1')
    def login():
     try:page.fill('#token',access['operator']['token']);page.locator('#login-form button[type=submit]').click()
     except Exception:raise RuntimeError('Private TEST sign-in failed') from None
     expect(page.locator('#role')).to_contain_text('OPERATOR');page.wait_for_function('()=>!missionBusy&&refreshing===0');page.evaluate('()=>testIntervals.forEach(clearInterval)')
    login();page.select_option('#mission-choice',keys[0]);page.wait_for_function('()=>!missionBusy');page.click('#mission-rank');expect(page.locator('#mission-road-choice')).to_be_visible();expect(page.locator('#mission-road-candidate')).to_be_focused();expect(page.locator('#mission-road-confirm')).to_be_disabled();assert m.get(keys[0])['ambulance_id'] is None
    assert page.locator('#mission-road-candidate option').count()==len(candidates)+1
    page.click('#mission-road-dismiss');expect(page.locator('#mission-rank')).to_be_focused();page.click('#mission-rank');expect(page.locator('#mission-road-choice')).to_be_visible()
    before=len(posts);page.select_option('#mission-road-candidate',candidates[0]['edge']);assert len(posts)==before;expect(page.locator('.road-choice-preview')).to_have_count(1);expect(page.locator('.road-choice-preview')).to_have_attribute('marker-end','url(#road-choice-arrow)');expect(page.locator('#mission-road-summary')).to_contain_text('not device heading')
    for width in ((390,430,800,1440) if a.capture_role=='control' else ()):
     for theme in ('light','dark'):
      page.set_viewport_size({'width':width,'height':1000});page.evaluate('(theme)=>document.documentElement.dataset.theme=theme',theme);page.locator('#mission-road-choice').scroll_into_view_if_needed();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
      name=f'control-road-choice-{width}-{theme}.png';page.screenshot(path=str(a.output/name),animations='disabled',style='#mission-choice,#mission-detail{color:transparent!important;-webkit-text-fill-color:transparent!important}');shots.append(name)
    page.locator('#mission-road-confirm').focus();page.keyboard.press('Enter');assert len(posts)==before;expect(page.locator('#mission-incident-edge')).to_have_value(candidates[0]['edge']);expect(page.locator('#mission-incident-edge')).to_be_focused();expect(page.locator('#mission-road-choice')).to_be_hidden();page.click('#mission-rank');expect(page.locator('#fleet-ranking .resource-card')).to_have_count(2);assert m.get(keys[0])['ambulance_id'] is None
    # A candidate cannot carry into a different selected mission.
    page.fill('#mission-incident-edge','');page.click('#mission-rank');expect(page.locator('#mission-road-choice')).to_be_visible();page.select_option('#mission-road-candidate',candidates[1]['edge']);page.select_option('#mission-choice',keys[1]);expect(page.locator('#mission-road-choice')).to_be_hidden();expect(page.locator('#mission-incident-edge')).to_have_value('')
    # Delay an actual known400, replace session with the same token, then deliver it.
    page.evaluate("""()=>{const real=api;window.holdRoad=true;api=async(...args)=>{try{return await real(...args);}catch(e){if(holdRoad&&args[0]==='mission-rank'){holdRoad=false;window.roadHeld=true;await new Promise(r=>window.releaseRoad=r);}throw e;}};}""")
    page.click('#mission-rank');page.wait_for_function('()=>window.roadHeld');page.select_option('#mission-choice',keys[0]);page.wait_for_function('(key)=>selectedMission?.id===key',arg=keys[0]);assert page.evaluate('missionBusy');expect(page.locator('[data-mission=ASSIGN]')).to_be_disabled();page.evaluate('()=>releaseRoad()');page.wait_for_function('()=>!missionBusy');expect(page.locator('#mission-road-choice')).to_be_hidden()
    page.evaluate('()=>{window.roadHeld=false;window.holdRoad=true;}');page.click('#mission-rank');page.wait_for_function('()=>window.roadHeld');page.click('#logout');login();page.evaluate('()=>releaseRoad()');page.wait_for_function('()=>!missionBusy');expect(page.locator('#mission-road-choice')).to_be_hidden();expect(page.locator('#role')).to_contain_text('OPERATOR')
    # Actual explicit assignment then ambiguous manual position: selection never posts.
    page.select_option('#mission-choice',keys[0]);page.wait_for_function('()=>!missionBusy');page.evaluate("()=>{document.querySelector('#mission-advanced').open=true;}");page.fill('#mission-incident-edge',candidates[0]['edge']);page.click('#mission-rank');page.locator('[data-resource=TEST-1]').click();page.locator('[data-mission=ASSIGN]').click();expect(page.locator('#mission-state')).to_have_text('ASSIGNED')
    page.fill('#longitude',str(point[0]));page.fill('#latitude',str(point[1]));page.fill('#mission-edge','');old=s.store.get('fleet','TEST-1')['position'];page.click('#mission-position');expect(page.locator('#mission-road-choice')).to_be_visible();before=len(posts);page.select_option('#mission-road-candidate',candidates[0]['edge']);page.click('#mission-road-confirm');assert len(posts)==before and s.store.get('fleet','TEST-1')['position']==old;page.click('#mission-position');page.wait_for_function('()=>!missionBusy');assert s.store.get('fleet','TEST-1')['position']['edge']==candidates[0]['edge']
    # Coordinate changes invalidate a pending selection; logout clears candidates.
    page.fill('#mission-edge','');page.click('#mission-position');expect(page.locator('#mission-road-choice')).to_be_visible();page.fill('#longitude',str(point[0]+.000001));expect(page.locator('#mission-road-choice')).to_be_hidden();page.fill('#longitude',str(point[0]));page.click('#mission-position');expect(page.locator('#mission-road-choice')).to_be_visible();page.click('#logout');expect(page.locator('#mission-road-choice')).to_be_hidden();expect(page.locator('#mission-road-candidate')).to_have_text('')
    # Crew's real ambiguous position recovery must retain its own heading;
    # presentation refresh must never rename a nested recovery title.
    crew=context.new_page();crew.on('pageerror',lambda e:errors.append(str(e)));crew.goto(base+'/crew?fallback=1');crew.wait_for_function('()=>state!==null')
    try:crew.fill('#token',access['crew']['token']);crew.locator('#token').press('Enter')
    except Exception:raise RuntimeError('Private TEST crew sign-in failed') from None
    expect(crew.locator('#role')).to_contain_text('CREW');crew.wait_for_function('()=>!missionBusy&&refreshing===0');crew.evaluate('()=>testIntervals.forEach(clearInterval)')
    reveal_test_recovery(crew);crew.fill('#longitude',str(point[0]));crew.fill('#latitude',str(point[1]));crew.fill('#mission-edge','');crew.click('#mission-position');expect(crew.locator('#mission-road-choice')).to_be_visible()
    for width in ((390,430,800,1440) if a.capture_role=='crew' else ()):
     for theme in ('light','dark'):
      crew.set_viewport_size({'width':width,'height':1000});crew.evaluate('(theme)=>document.documentElement.dataset.theme=theme',theme);crew.locator('#mission-road-choice').scroll_into_view_if_needed();assert crew.evaluate('document.documentElement.scrollWidth<=innerWidth')
      name=f'crew-road-choice-{width}-{theme}.png';crew.screenshot(path=str(a.output/name),animations='disabled',style='#mission-choice,#mission-detail{color:transparent!important;-webkit-text-fill-color:transparent!important}');shots.append(name)
    expect(crew.locator('#road-choice-title')).to_have_text('Choose the intended TEST road')
    expect(crew.locator('#mission-panel > h2')).to_have_text('Current TEST mission');crew.click('#mission-refresh');crew.wait_for_function('()=>!missionBusy');expect(crew.locator('#road-choice-title')).to_have_text('Choose the intended TEST road');expect(crew.locator('#mission-panel > h2')).to_have_text('Current TEST mission')
    before=len(posts);crew.select_option('#mission-road-candidate',candidates[0]['edge']);assert len(posts)==before;crew.click('#mission-road-dismiss');expect(crew.locator('#mission-position')).to_be_focused();assert len(posts)==before
    assert not errors and not external,(errors,external)
    result=dict(routing_profile=a.routing_profile,directed_edges=len(s.graph.edges),actual_ambiguous_400=True,actual_candidates=True,geometry_highlight=True,selection_never_replays_or_assigns=True,explicit_rank_retry=True,explicit_manual_position_retry=True,mission_and_coordinate_change_clear=True,delayed_400_after_mission_switch_discarded=True,same_token_auth_generation_discards_old_400=True,logout_clears=True,keyboard_recovery=True,crew_recovery_title_scoped=True,mission_title_stable_on_refresh=True,screenshots=shots,captured_role=a.capture_role,widths=[390,430,800,1440] if a.capture_role!='none' else [430],themes=['light','dark'] if a.capture_role!='none' else ['system-default'],page_errors=errors,external_requests=0,provider_requests=0)
    (a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));b.close()
  finally:d.server.shutdown();thread.join()
if __name__=='__main__':main()
