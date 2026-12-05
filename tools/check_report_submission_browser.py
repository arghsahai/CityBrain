"""Actual committed/delayed citizen reports, newer drafts, sessions, lifecycle and uncertainty."""
import argparse,json,sys,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from citybrain.live.test_launcher import DemoSession
from tools.browser_controls import choose_map_point,reveal_role_access,open_disclosure


def main():
 from playwright.sync_api import sync_playwright,expect
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--quick',action='store_true');a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False);errors=[];external=[];shots=[];passed=[]
 with sync_playwright() as p:
  browser=p.chromium.launch(channel='chrome',headless=True)
  for mode in ('ordered','replacement','pagehide','uncertain'):
   with DemoSession(0) as d:
    access=json.loads(d.credentials_file.read_text());base=access['urls']['citizen'].rsplit('/',1)[0];point=access['demonstration']['incident_coordinates'];thread=threading.Thread(target=d.server.serve_forever,daemon=True);thread.start();context=browser.new_context(viewport={'width':430,'height':1000});posts=[]
    def restrict(route):
     if route.request.url.startswith(base+'/'):
      if route.request.method=='POST' and route.request.url.endswith('/incidents'):posts.append(1)
      route.continue_()
     else:external.append(route.request.url.split('?')[0]);route.abort()
    context.route('**/*',restrict);page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    try:
     page.goto(base+'/citizen?fallback=1');page.wait_for_function('()=>state!==null');choose_map_point(page,point);page.check('#confirm')
     page.evaluate("""mode=>{const original=fetch;window.reportKeys=[];window.heldReports={};window.deliveredReports={};window.releaseReports={};window.holdIndices=mode==='replacement'?[0,1]:[0];fetch=async(...args)=>{const response=await original(...args);if(String(args[0]).endsWith('/incidents')){const index=reportKeys.length;reportKeys.push((await response.clone().json()).mission_id||null);if(mode==='uncertain'&&index===0)throw new TypeError('Simulated lost TEST response');if(holdIndices.includes(index)){heldReports[index]=true;await new Promise(resolve=>releaseReports[index]=resolve);}deliveredReports[index]=true;}return response;};}""",mode)
     def capture(name):
      if a.quick:return
      for width in (390,430,800,1440):
       for theme in ('light','dark'):
        page.set_viewport_size({'width':width,'height':1000});page.evaluate('(t)=>document.documentElement.dataset.theme=t',theme);page.locator('#report-status').scroll_into_view_if_needed();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');file=f'citizen-{name}-{width}-{theme}.png';page.screenshot(path=str(a.output/file),animations='disabled',style='#citizen-id{color:transparent!important;-webkit-text-fill-color:transparent!important;background:#64748b!important}');shots.append(file)
     page.click('#report-submit')
     if mode=='uncertain':
      expect(page.locator('#report-status')).to_contain_text('unknown');assert not page.locator('#report-status').evaluate('(node)=>!!node.closest("[inert]")');expect(page.locator('#report-submit')).to_be_disabled();assert len(d.service.store.rows('incidents'))==1 and page.evaluate('uncertainWrite&&reportPending===null');assert page.input_value('#citizen-id')=='';capture('uncertain-outcome');page.click('#connection-retry');expect(page.locator('#connection-reviewed')).to_be_visible();expect(page.locator('#report-submit')).to_be_disabled();before=len(posts);page.locator('#report-form').evaluate('(form)=>form.requestSubmit()');assert len(posts)==before;page.click('#connection-reviewed');expect(page.locator('#report-submit')).to_be_enabled();assert len(posts)==1 and len(d.service.store.rows('incidents'))==1;passed.append(mode);continue
     page.wait_for_function('()=>heldReports[0]===true');assert len(d.service.store.rows('incidents'))==1;expect(page.locator('#report-submit')).to_be_disabled();expect(page.locator('#report-form')).to_have_attribute('aria-busy','true')
     if mode=='ordered':
      expect(page.locator('#report-status')).to_contain_text('No confirmation');capture('sending');page.select_option('#incident-type','ROAD_HAZARD');choose_map_point(page,d.service.graph.point_at(access['demonstration']['incident_edge'],.7));page.check('#confirm');open_disclosure(page,'#citizen-detail');page.fill('#description','Unsent TEST draft');before=len(posts);page.locator('#report-form').evaluate('(form)=>form.requestSubmit()');assert len(posts)==before==1;page.evaluate('()=>releaseReports[0]()');page.wait_for_function('()=>reportPending===null');assert page.evaluate("document.getElementById('citizen-id').value===reportKeys[0]");expect(page.locator('#description')).to_have_value('Unsent TEST draft');expect(page.locator('#description')).to_be_focused();expect(page.locator('#incident-type')).to_have_value('ROAD_HAZARD');expect(page.locator('#report-status')).to_contain_text('Newer edits');capture('recorded-draft-preserved');page.click('#report-submit');page.wait_for_function('()=>reportKeys.length===2&&reportPending===null');assert page.evaluate("document.getElementById('citizen-id').value===reportKeys[1]") and len(d.service.store.rows('incidents'))==2;page.check('#confirm');page.click('#report-submit');expect(page.locator('#report-status')).to_contain_text('nearby TEST report');assert len(d.service.store.rows('incidents'))==2;assert page.evaluate("document.getElementById('citizen-id').value===reportKeys[1]");capture('duplicate-recovery')
     elif mode=='replacement':
      reveal_role_access(page)
      try:page.fill('#token',access['operator']['token']);page.locator('#token').press('Enter')
      except Exception:raise RuntimeError('Private TEST authentication failed') from None
      expect(page.locator('#role')).to_have_text('OPERATOR');page.click('#logout');page.select_option('#incident-type','ROAD_HAZARD');page.check('#confirm');page.click('#report-submit');page.wait_for_function('()=>heldReports[1]===true');page.evaluate('()=>releaseReports[0]()');page.wait_for_function('()=>deliveredReports[0]===true');expect(page.locator('#report-submit')).to_be_disabled();assert page.evaluate('reportPending!==null') and page.input_value('#citizen-id')=='';page.evaluate('()=>releaseReports[1]()');page.wait_for_function('()=>reportPending===null');assert page.evaluate("document.getElementById('citizen-id').value===reportKeys[1]")
     else:
      page.evaluate("()=>dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}))");page.evaluate('()=>releaseReports[0]()');page.wait_for_function('()=>deliveredReports[0]===true');assert page.input_value('#citizen-id')=='';page.evaluate("()=>dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))");assert page.input_value('#citizen-id')=='';expect(page.locator('#report-status')).not_to_contain_text('recorded')
     passed.append(mode)
    finally:context.close();d.server.shutdown();thread.join()
  assert not errors and not external,(errors,external)
  result=dict(actual_committed_reports=True,scenarios=passed,second_submit_blocked_while_pending=True,newer_draft_and_focus_preserved=True,explicit_second_submission=True,duplicate_error_keeps_receipt=True,old_session_completion_cannot_clear_new_pending=True,pagehide_discards_late_receipt=True,uncertain_write_requires_refresh_and_ack=True,no_automatic_resubmission=True,screenshots=shots,widths=[390,430,800,1440],themes=['light','dark'],page_errors=errors,external_requests=0,provider_requests=0);(a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
if __name__=='__main__':main()
