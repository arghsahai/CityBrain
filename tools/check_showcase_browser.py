"""Actual four-role TEST UI lifecycle, both-leg disruptions and sanitized visual evidence."""
import argparse,json,sys,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.browser_controls import reveal_test_recovery,reveal_location_settings,reveal_receipt,reveal_role_access,choose_map_point
from citybrain.live.test_launcher import DemoSession
from citybrain.live.missions import Missions
from citybrain.live.graph import LiveError


def main():
 from playwright.sync_api import sync_playwright,expect
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--quick',action='store_true',help='Functional rehearsal at the default desktop viewport, without screenshot sweep');parser.add_argument('--routing-profile',choices=['pilot','retained-expanded-test'],default='pilot');parser.add_argument('--routing-bundle',type=Path);a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 errors=[];external=[];captures=[];transitions=[];disruptions=[]
 with DemoSession(0,routing_profile=a.routing_profile,routing_bundle=a.routing_bundle) as demo:
  s=demo.service;m=Missions(s);access=json.loads(demo.credentials_file.read_text());point=access['demonstration']['incident_coordinates'];incident_edge=access['demonstration']['incident_edge'];hid=access['hospital']['facility_id']
  thread=threading.Thread(target=demo.server.serve_forever,daemon=True);thread.start();base=access['urls']['control'].rsplit('/',1)[0]
  try:
   with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome',headless=True);context=browser.new_context(viewport={'width':1440,'height':1000})
    def restrict(route):
     if route.request.url.startswith(base+'/'):route.continue_()
     else:external.append(route.request.url.split('?')[0]);route.abort()
    context.route('**/*',restrict);pages={}
    for name in ('control','citizen','crew','hospital'):
     page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+'/'+name+'?fallback=1');page.wait_for_function('()=>state!==null');pages[name]=page
     if name!='citizen':
      try:page.fill('#token',access['operator' if name=='control' else name]['token']);page.locator('#login-form button[type=submit]').click()
      except Exception:raise RuntimeError('Private TEST sign-in failed') from None
      expect(page.locator('#role')).to_contain_text({'control':'OPERATOR','crew':'CREW','hospital':'HOSPITAL'}[name])
    op,citizen,crew,hospital=(pages[n] for n in ('control','citizen','crew','hospital'))
    def capture(page,name,target=None):
     if a.quick:
      assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');return
     for width in (390,430,800,1440):
      for theme in ('light','dark'):
       page.set_viewport_size({'width':width,'height':1000});page.evaluate('(theme)=>document.documentElement.dataset.theme=theme',theme)
       if target:
        page.evaluate("id=>{const node=document.querySelector(id),aside=document.querySelector('aside');if(innerWidth>800){scrollTo(0,0);aside.scrollTop+=node.getBoundingClientRect().top-aside.getBoundingClientRect().top;}else scrollTo(0,node.getBoundingClientRect().top+scrollY-12);}",target)
       else:page.evaluate("()=>{scrollTo(0,0);document.querySelector('aside').scrollTop=0;}")
       assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(name,width,theme)
       assert page.evaluate("()=>{const nodes=[...document.querySelectorAll('#fallback text')],boxes=nodes.map(n=>n.getBBox());return nodes.every((n,i)=>{const b=boxes[i];return b.x>=0&&b.x+b.width<=1000&&n.querySelector('title')&&!boxes.slice(i+1).some(c=>b.x<c.x+c.width&&b.x+b.width>c.x&&b.y<c.y+c.height&&b.y+b.height>c.y);});}"),(name,width,theme,'marker labels clipped or overlapping')
       filename=f'{name}-{width}-{theme}.png';page.screenshot(path=str(a.output/filename),animations='disabled',style='#citizen-id,#mission-choice,#mission-detail,#crew-issued-token{color:transparent!important;-webkit-text-fill-color:transparent!important;background:#64748b!important}');captures.append(filename)
    def refresh(page):
     page.click('#mission-refresh');page.wait_for_function('()=>!missionBusy&&refreshing===0')
    def action(page,name,state):
     with page.expect_response(lambda r:r.url.endswith('/mission-action')) as response:page.locator('[data-mission='+name+']').click()
     assert response.value.status==200,response.value.json()
     expect(page.locator('#mission-state')).to_have_text(state);
     if page is op:assert page.locator('#control-resources').is_visible()==(state=='VERIFIED')
     page.wait_for_function('()=>!missionBusy');transitions.append(state);print('UI state verified:',state,flush=True)
    def approve():
     refresh(op);expect(op.locator('#route-review-state')).to_contain_text('Review required');
     if not a.quick and 'control-route-review-390-light.png' not in captures:capture(op,'control-route-review','#mission-route-review')
     action(op,'APPROVE',m.get(key)['state']);refresh(crew)
     expect(crew.locator('#route-review-state')).to_contain_text('Approved path')
    def move(edge,coordinates):
     reveal_test_recovery(crew);crew.fill('#longitude',str(coordinates[0]));crew.fill('#latitude',str(coordinates[1]));crew.fill('#mission-edge',edge)
     with crew.expect_response(lambda r:r.url.endswith('/mission-position')) as response:crew.click('#mission-position')
     assert response.value.status==200,response.value.json();crew.wait_for_function('()=>!missionBusy');crew.locator('#crew-test-recovery > summary').click()
    expect(citizen.locator('#longitude')).to_be_hidden();expect(citizen.locator('#token')).to_be_hidden();choose_map_point(citizen,point);expect(citizen.locator('#citizen-location-summary')).to_contain_text('Location selected');capture(citizen,'citizen-report','#report');citizen.check('#confirm');citizen.locator('#report-form button[type=submit]').click();expect(citizen.locator('#citizen-state')).to_contain_text('REPORTED')
    key=citizen.input_value('#citizen-id');transitions.append('REPORTED');refresh(op);op.select_option('#mission-choice',key);refresh(op);reveal_test_recovery(op);op.fill('#mission-incident-edge',incident_edge);op.locator('#mission-advanced > summary').click();action(op,'VERIFY','VERIFIED')
    expect(op.locator('#assessment-card')).to_be_hidden();expect(op.locator('#control-transport')).to_be_hidden();expect(op.locator('[data-mission=ARRIVE]')).to_be_hidden();assert not op.locator('#mission-advanced').evaluate('(n)=>n.open')
    op.click('#mission-rank');expect(op.locator('[data-resource=TEST-1]')).to_be_visible();op.locator('[data-resource=TEST-1]').click();assert s.store.get('fleet','TEST-1')['available'];capture(op,'control-resources','#fleet-ranking');action(op,'ASSIGN','ASSIGNED')
    refresh(crew);reveal_test_recovery(crew);crew.fill('#mission-incident-edge',incident_edge);crew.locator('#crew-test-recovery > summary').click()
    expect(crew.locator('#longitude')).to_be_hidden();expect(crew.locator('#driver-reassess')).to_be_hidden();expect(crew.locator('#gps-stop')).to_be_visible();expect(crew.locator('#crew-location-settings')).to_be_visible()
    def depart(state):
     crew.click('#mission-route');crew.wait_for_function("()=>!missionBusy&&selectedMission?.recommendation?.status==='PENDING_OPERATOR_REVIEW'");approve();action(crew,'START',state)
    def disruption(leg):
     current=m.get(key);before=current['recommendation'];start=s.store.get('fleet','TEST-1')['position'];last=before['geometry'][-1];end=s.graph.snap(last['coordinates'][-1],last['edge']);costs=s._traffic()['costs'];chosen=None
     for edge in before['route'][1:-1]:
      try:alternative=s.graph.route(start,end,dict(costs,**{edge:{'blocked':True}}))
      except LiveError:continue
      if alternative['route']!=before['route']:chosen=edge;break
     assert chosen,'Retained fixture has no genuinely divertible road'
     refresh(op);
     if not op.locator('#mission-disruption-edge').is_visible():op.locator('#mission-disruption > summary').click()
     op.select_option('#mission-disruption-edge',chosen);op.select_option('#mission-disruption-condition','CLOSURE');op.click('#mission-disruption-apply');op.wait_for_function('()=>!missionBusy')
     changed=m.get(key);assert changed['recommendation']['route']!=before['route'] and chosen not in changed['recommendation']['route'];assert changed['hospital_id']==current['hospital_id']
     refresh(crew);expect(crew.locator('#route-review-state')).to_contain_text('Review required');expect(crew.locator('[data-mission=ARRIVE]')).to_be_disabled();capture(crew,'crew-'+leg+'-review','#mission-route-review')
     # Reopen controls must derive closed roads from the server after a real
     # tab reload/re-authentication, not only from volatile local selection.
     if leg=='incident':
      op.reload();op.wait_for_function('()=>state!==null')
      try:op.fill('#token',access['operator']['token']);op.locator('#login-form button[type=submit]').click()
      except Exception:raise RuntimeError('Private TEST reauthentication failed') from None
      expect(op.locator('#role')).to_contain_text('OPERATOR');op.select_option('#mission-choice',key);refresh(op)
      assert op.evaluate('reviewContext.closed===null')
      assert 'active TEST closure' in op.locator('#mission-disruption-edge').evaluate('(select,edge)=>[...select.options].find(o=>o.value===edge)?.textContent||""',chosen)
     # The old exact recommendation must not be approved after the diversion.
     response=op.request.post(base+'/api/live/mission-action',headers={'Authorization':'Bearer '+access['operator']['token']},data={'id':key,'action':'APPROVE','recommendation_id':before['id']});assert response.status==400
     approve();capture(crew,'crew-'+leg+'-navigation')
     refresh(op)
     if not op.locator('#mission-disruption-edge').is_visible():op.locator('#mission-disruption > summary').click()
     op.select_option('#mission-disruption-edge',chosen);op.select_option('#mission-disruption-condition','REOPEN');op.click('#mission-disruption-apply');op.wait_for_function('()=>!missionBusy');approve()
     disruptions.append({'leg':leg,'closure_changes_geometry':True,'stale_id_rejected':True,'reopening_reviewed':True,'hospital_preserved':True})
    depart('EN_ROUTE_TO_INCIDENT');disruption('incident')
    approved=m.get(key)['recommendation'];edge=approved['geometry'][1]['edge'];move(edge,s.graph.point_at(edge,.5));assert m.get(key)['recommendation']['id']==approved['id']
    last=m.get(key)['recommendation']['geometry'][-1];move(last['edge'],last['coordinates'][-1]);crew.check('#crew-confirmed');action(crew,'ARRIVE','AT_INCIDENT');capture(crew,'crew-assessment','#assessment-card')
    crew.fill('#patient-count','2');crew.select_option('#crew-urgency','URGENT');crew.check('#crew-oxygen');crew.check('#crew-qualified');action(crew,'ASSESS','ASSESSED');crew.click('#hospital-rank');expect(crew.locator('#hospital-candidates')).to_contain_text(access['hospital']['name']);crew.locator('#hospital-candidates button').first.click();expect(crew.locator('#mission-hospital')).to_have_value(hid);action(crew,'REQUEST_TRANSPORT','ASSESSED')
    expect(hospital.locator('#transport-requests')).to_contain_text('REQUESTED',timeout=10000);capture(hospital,'hospital-acceptance','#transport-inbox');hospital.check('#hospital-qualified');hospital.locator('[data-decision=ACCEPTED]').click();expect(hospital.locator('#transport-requests')).to_contain_text('ACCEPTED');expect(hospital.locator('#facility-reservations')).to_contain_text('2 beds reserved')
    refresh(crew);action(crew,'CONFIRM_HOSPITAL','HOSPITAL_CONFIRMED');depart('EN_ROUTE_TO_HOSPITAL');disruption('hospital')
    last=m.get(key)['recommendation']['geometry'][-1];move(last['edge'],last['coordinates'][-1]);crew.check('#crew-confirmed');crew.locator('[data-mission=ARRIVE]').click();expect(crew.locator('#mission-state')).to_have_text('No active TEST mission');assert m.get(key)['state']=='COMPLETED';transitions.append('COMPLETED');assert s.store.get('fleet','TEST-1')['available'] and s.store.get('fleet','TEST-1')['mission_id'] is None
    citizen.click('#citizen-check');expect(citizen.locator('#citizen-state')).to_contain_text('COMPLETED');capture(citizen,'citizen-completed','#receipt-panel');expect(hospital.locator('#facility-reservations')).to_contain_text('0 beds reserved',timeout=10000)
    public=m.public_timeline(key);assert set(public)<=set(['id','state','test','updated_at','events','partial'])
    assert not errors and not external,(errors,external)
    result=dict(routing_profile=a.routing_profile,directed_edges=len(s.graph.edges),shared_four_role_ui=True,transitions=transitions,both_leg_disruptions=disruptions,forward_progress_keeps_approval=True,explicit_arrivals=True,individual_hospital_acceptance=True,reservations_released=True,private_receipt_masked=True,screenshots=captures,widths=[1440] if a.quick else [390,430,800,1440],themes=['system-default'] if a.quick else ['light','dark'],page_errors=errors,external_requests=0,provider_requests=0)
    (a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='screenshots'},indent=2));browser.close()
  finally:demo.server.shutdown();thread.join()


if __name__=='__main__':main()
