"""Actual facility-save acknowledgments cannot overwrite newer drafts or replacement sessions."""
import argparse,json,sys,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from citybrain.live.test_launcher import DemoSession
from tools.browser_controls import reveal_facility_editor,reveal_role_access
from playwright.sync_api import sync_playwright,expect

parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--quick',action='store_true');a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False);errors=[];external=[];shots=[];passed=[]
with sync_playwright() as p:
 browser=p.chromium.launch(channel='chrome',headless=True)
 for mode in ['draft','replacement','uncertain']:
  with DemoSession(0) as d:
   access=json.loads(d.credentials_file.read_text());hid=access['hospital']['facility_id'];base=access['urls']['hospital'].rsplit('/',1)[0];thread=threading.Thread(target=d.server.serve_forever,daemon=True);thread.start();context=browser.new_context(viewport={'width':430,'height':1000});posts=[]
   def restrict(route):
    if route.request.url.startswith(base+'/'):
     if route.request.method=='POST' and route.request.url.endswith('/hospital'):posts.append(1)
     route.continue_()
    else:external.append(route.request.url.split('?')[0]);route.abort()
   context.route('**/*',restrict);page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
   def login():
    reveal_role_access(page)
    try:page.fill('#token',access['hospital']['token']);page.locator('#token').press('Enter')
    except Exception:raise RuntimeError('Private TEST sign-in failed') from None
    expect(page.locator('#role')).to_have_text('HOSPITAL');page.wait_for_function('()=>refreshing===0');reveal_facility_editor(page)
   def capture(name):
    if a.quick:return
    for width in [390,430,800,1440]:
     for theme in ['light','dark']:
      page.set_viewport_size({'width':width,'height':1000});page.evaluate('(t)=>document.documentElement.dataset.theme=t',theme);page.locator('#facility-save-status').scroll_into_view_if_needed();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');file=f'facility-{name}-{width}-{theme}.png';page.screenshot(path=str(a.output/file),animations='disabled');shots.append(file)
   try:
    page.goto(base+'/hospital?fallback=1');page.wait_for_function('()=>state!==null');login();page.fill('#beds','5')
    page.evaluate("""mode=>{const original=fetch;window.saveIndex=0;window.saveHeld={};window.saveRelease={};window.saveDelivered={};fetch=async(...args)=>{const r=await original(...args);if(String(args[0]).endsWith('/hospital')){const index=saveIndex++;if(mode==='uncertain'&&index===0)throw new TypeError('Simulated lost TEST save response');if(index===0||mode==='replacement'&&index===1){saveHeld[index]=true;await new Promise(resolve=>saveRelease[index]=resolve);}saveDelivered[index]=true;}return r;};}""",mode)
    page.click('#facility-save')
    if mode=='uncertain':
     expect(page.locator('#connection-message')).to_contain_text('outcome unknown');assert next(h for h in d.service.hospitals() if h['id']==hid)['status']['beds']==5;assert page.evaluate('uncertainWrite&&facilitySaveTicket===null');page.click('#connection-retry');expect(page.locator('#connection-reviewed')).to_be_visible();reveal_facility_editor(page);expect(page.locator('#facility-save')).to_be_disabled();before=len(posts);page.locator('#hospital-form').evaluate('(form)=>form.requestSubmit()');assert len(posts)==before;page.click('#connection-reviewed');expect(page.locator('#facility-save')).to_be_enabled();assert len(posts)==1;passed.append(mode);continue
    page.wait_for_function('()=>saveHeld[0]');expect(page.locator('#facility-save')).to_be_disabled();expect(page.locator('#hospital-form')).to_have_attribute('aria-busy','true');assert next(h for h in d.service.hospitals() if h['id']==hid)['status']['beds']==5
    if mode=='draft':
     capture('save-pending');page.fill('#beds','18');page.fill('#hospital-notes','Unsent TEST availability note');before=len(posts);page.locator('#hospital-form').evaluate('(form)=>form.requestSubmit()');assert len(posts)==before==1;page.evaluate('()=>saveRelease[0]()');page.wait_for_function('()=>facilitySaveTicket===null&&refreshing===0');expect(page.locator('#beds')).to_have_value('18');expect(page.locator('#hospital-notes')).to_have_value('Unsent TEST availability note');expect(page.locator('#hospital-notes')).to_be_focused();expect(page.locator('#facility-save-status')).to_contain_text('Newer edits are still unsaved');assert page.evaluate('hospitalFormDirty');assert next(h for h in d.service.hospitals() if h['id']==hid)['status']['beds']==5;capture('newer-draft');page.click('#facility-save');page.wait_for_function('()=>facilitySaveTicket===null&&!hospitalFormDirty&&refreshing===0');assert next(h for h in d.service.hospitals() if h['id']==hid)['status']['beds']==18;expect(page.locator('#facility-save-status')).to_have_text('Availability report saved.');capture('save-confirmed')
    else:
     page.click('#logout');login();page.fill('#beds','13');page.click('#facility-save');page.wait_for_function('()=>saveHeld[1]');page.evaluate('()=>saveRelease[0]()');page.wait_for_function('()=>saveDelivered[0]');assert page.evaluate('facilitySaveTicket!==null');expect(page.locator('#facility-save')).to_be_disabled();page.evaluate('()=>saveRelease[1]()');page.wait_for_function('()=>facilitySaveTicket===null&&refreshing===0');expect(page.locator('#beds')).to_have_value('13');assert next(h for h in d.service.hospitals() if h['id']==hid)['status']['beds']==13
    assert page.evaluate('localStorage.length+sessionStorage.length')==0;passed.append(mode)
   finally:context.close();d.server.shutdown();thread.join()
 assert not errors and not external,(errors,external)
 result=dict(actual_acknowledged_reports=True,scenarios=passed,newer_draft_focus_and_authoritative_saved_value_preserved=True,duplicate_save_blocked=True,explicit_new_save=True,same_token_generation_old_response_cannot_release_new_save=True,unknown_outcome_requires_refresh_ack=True,no_automatic_save_replay=True,screenshots=shots,widths=[390,430,800,1440],themes=['light','dark'],page_errors=errors,external_requests=0,provider_requests=0);(a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
