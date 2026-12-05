"""Actual compact-account, explicit switching, focus, pending and reconnect regressions."""
import argparse,json,sys,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from citybrain.live.test_launcher import DemoSession
from citybrain.live.missions import Missions
from tools.browser_controls import reveal_role_access

def main():
 from playwright.sync_api import sync_playwright,expect
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--quick',action='store_true',help='Run assertions without redundant screenshot captures');parser.add_argument('--capture-roles',nargs='+',choices=['citizen','crew','hospital','control'],default=['citizen','crew','hospital','control']);a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 with DemoSession(0) as d:
  access=json.loads(d.credentials_file.read_text());base=access['urls']['control'].rsplit('/',1)[0];s=d.service;m=Missions(s)
  incident=s.submit(dict(test=True,confirmed=True,type='OTHER_TEST',coordinates=access['demonstration']['incident_coordinates']));key=m.create(incident)['id'];m.action(key,dict(action='VERIFY'));m.action(key,dict(action='ASSIGN',ambulance_id='TEST-1',incident_edge=access['demonstration']['incident_edge']))
  thread=threading.Thread(target=d.server.serve_forever,daemon=True);thread.start();errors=[];external=[];shots=[]
  try:
   with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',headless=True);context=b.new_context(viewport={'width':430,'height':1000})
    def restrict(route):
     if route.request.url.startswith(base+'/'):route.continue_()
     else:external.append(route.request.url.split('?')[0]);route.abort()
    context.route('**/*',restrict)
    def submit(page,credential):
     reveal_role_access(page)
     try:page.fill('#token',credential);page.locator('#token').press('Enter')
     except Exception:raise RuntimeError('Private TEST sign-in failed') from None
    for workspace,role in [('citizen','operator'),('crew','crew'),('hospital','hospital'),('control','operator')]:
     page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+'/'+workspace+'?fallback=1');page.wait_for_function('()=>state!==null');submit(page,access[role]['token']);expect(page.locator('#role')).to_contain_text(role.upper());page.wait_for_function('()=>refreshing===0');expect(page.locator('#role')).to_be_focused();expect(page.locator('#token')).to_be_hidden();expect(page.locator('#logout')).to_be_visible();assert not page.locator('#logout').evaluate('(n)=>!!n.closest("details")')
     if role=='crew':expect(page.locator('#account-scope')).to_contain_text('TEST-1')
     if role=='hospital':expect(page.locator('#account-scope')).to_contain_text(access['hospital']['name'])
     # Keyboard disclosure, polling/focus retention and clearing an unused secret.
     page.locator('#account-switch > summary').focus();page.keyboard.press('Enter');expect(page.locator('#token')).to_be_visible();page.fill('#token','UNSUBMITTED-TEST-SECRET');page.evaluate('()=>refresh()');page.wait_for_function('()=>refreshing===0');expect(page.locator('#token')).to_have_value('UNSUBMITTED-TEST-SECRET');expect(page.locator('#token')).to_be_focused();page.click('#account-switch-close');expect(page.locator('#token')).to_have_value('');expect(page.locator('#account-switch > summary')).to_be_focused();expect(page.locator('#token')).to_be_hidden()
     for width in (390,430,800,1440):
      for theme in ('light','dark'):
       page.set_viewport_size({'width':width,'height':1000});page.evaluate('(t)=>document.documentElement.dataset.theme=t',theme);page.locator('#access-panel').scroll_into_view_if_needed();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
       if a.quick or workspace not in a.capture_roles:continue
       name=f'{workspace}-account-{width}-{theme}.png';page.screenshot(path=str(a.output/name),animations='disabled',style='#mission-choice,#mission-detail,#citizen-id{color:transparent!important;-webkit-text-fill-color:transparent!important}');shots.append(name)
     if workspace=='control':op=page
     else:page.close()
    submit(op,access['hospital']['token']);expect(op.locator('#role')).to_contain_text('HOSPITAL');expect(op.locator('#operator-panel')).to_be_hidden();expect(op.locator('#token')).to_be_hidden();expect(op.locator('#logout')).to_be_visible()
    submit(op,'INVALID-TEST-ONLY-'*3);expect(op.locator('#notice')).to_contain_text('Sign-in failed');expect(op.locator('#role')).to_contain_text('PUBLIC');expect(op.locator('#token')).to_be_focused();expect(op.locator('#token')).to_have_value('')
    # Hold a real HTTP authentication response, cancel and re-use the same credential.
    op.evaluate("""()=>{const real=fetch;let first=true;fetch=async(...args)=>{const r=await real(...args);if(first&&String(args[0]).endsWith('/session')){first=false;window.accountHeld=true;await new Promise(resolve=>window.releaseAccount=resolve);}return r;};}""")
    submit(op,access['operator']['token']);op.wait_for_function('()=>window.accountHeld');expect(op.locator('#account-state')).to_contain_text('Signing in');op.click('#logout');expect(op.locator('#token')).to_be_focused();submit(op,access['operator']['token']);expect(op.locator('#role')).to_have_text('OPERATOR');op.evaluate('()=>releaseAccount()');op.wait_for_function('()=>authPendingGeneration===null&&refreshing===0');expect(op.locator('#role')).to_have_text('OPERATOR');expect(op.locator('#token')).to_be_hidden()
    context.set_offline(True);op.evaluate('()=>{void refresh();}');expect(op.locator('#connection-retry')).to_be_visible();expect(op.locator('#logout')).to_be_visible();expect(op.locator('#role')).to_contain_text('PUBLIC');context.set_offline(False);op.click('#connection-retry');expect(op.locator('#role')).to_have_text('OPERATOR');expect(op.locator('#token')).to_be_hidden();op.click('#logout');expect(op.locator('#token')).to_be_focused();assert op.evaluate('localStorage.length+sessionStorage.length')==0
    assert not errors and not external,(errors,external)
    result=dict(compact_four_role_scope=True,explicit_account_switch=True,logout_outside_disclosures=True,unused_token_cleared=True,polling_preserves_edit_and_focus=True,invalid_login_reveals_and_focuses=True,pending_logout_same_token_old_response_ignored=True,offline_reauthentication=True,keyboard_switch_close=True,screenshots=shots,widths=[390,430,800,1440],themes=['light','dark'],page_errors=errors,external_requests=0,provider_requests=0)
    (a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));b.close()
  finally:d.server.shutdown();thread.join()
if __name__=='__main__':main()
