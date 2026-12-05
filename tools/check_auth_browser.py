"""Offline late-auth-response and basic keyboard regression; credentials never persisted."""
import argparse
import json
from pathlib import Path
import secrets
import sys
import threading
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.browser_controls import reveal_facility_editor,reveal_receipt,reveal_role_access
from citybrain.live.server import Credentials,make_server
from citybrain.live.service import LiveService


def main():
    from playwright.sync_api import sync_playwright,expect
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False);service=LiveService();operator,hospital=secrets.token_urlsafe(32),secrets.token_urlsafe(32)
    hid=service.directory[0]['id'];server=make_server(service,Credentials(operator,hospital,hid),0)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();base=f'http://127.0.0.1:{server.server_port}';errors=[];external=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome',headless=True);context=browser.new_context(viewport=dict(width=390,height=900))
            context.add_init_script('window.testIntervals=[];const interval=setInterval;window.setInterval=(...args)=>{const id=interval(...args);testIntervals.push(id);return id;};')
            def restrict(route):
                if route.request.url.startswith(base+'/'):route.continue_()
                else:external.append(route.request.url.split('?')[0]);route.abort()
            context.route('**/*',restrict)
            def page_for(workspace='control'):
                page=context.new_page();page.on('pageerror',lambda error:errors.append(str(error)));page.goto(base+'/'+workspace+'?fallback=1')
                page.wait_for_function('()=>state!==null&&refreshing===0');page.evaluate('()=>testIntervals.forEach(clearInterval)');return page
            def hold_first(page):
                page.evaluate("""()=>{window.realApi=api;let number=0;api=async(...args)=>{
                  const held=args[0]==='session'&&number++===0;
                  try{const result=await realApi(...args);if(held){window.authHeld=true;await new Promise(resolve=>window.releaseAuth=resolve);window.authDelivered=true;}return result;}
                  catch(error){if(held){window.authHeld=true;await new Promise(resolve=>window.releaseAuth=resolve);window.authDelivered=true;}throw error;}
                };}""")
            def submit(page,credential):reveal_role_access(page);page.fill('#token',credential);page.locator('#token').press('Enter')
            def release(page):page.evaluate('()=>releaseAuth()');page.wait_for_function('()=>window.authDelivered===true&&refreshing===0')
            page=page_for();hold_first(page);submit(page,operator);page.wait_for_function('()=>window.authHeld===true')
            page.locator('#logout').press('Enter');release(page)
            expect(page.locator('#role')).to_contain_text('PUBLIC');assert page.evaluate("token===''&&role===null")
            page=page_for('hospital');hold_first(page);submit(page,operator);page.wait_for_function('()=>window.authHeld===true')
            submit(page,hospital);expect(page.locator('#role')).to_contain_text('HOSPITAL');release(page)
            expect(page.locator('#role')).to_contain_text('HOSPITAL');expect(page.locator('#operator-panel')).to_be_hidden()
            reveal_facility_editor(page);expect(page.locator('#hospital-form')).to_be_visible();assert page.evaluate('(id)=>facility===id',hid)
            page=page_for('hospital');hold_first(page);submit(page,'INVALID-TEST-CREDENTIAL-'*2);page.wait_for_function('()=>window.authHeld===true')
            submit(page,hospital);expect(page.locator('#role')).to_contain_text('HOSPITAL');release(page)
            expect(page.locator('#role')).to_contain_text('HOSPITAL');assert page.evaluate("token!==''")
            page=page_for();reads=[];page.on('request',lambda r:reads.append(1) if r.url.endswith('/api/live/state') else None)
            hold_first(page);submit(page,operator);page.wait_for_function('()=>window.authHeld===true');page.locator('#logout').press('Enter')
            submit(page,operator);expect(page.locator('#role')).to_contain_text('OPERATOR');page.wait_for_function('()=>refreshing===0')
            before=len(reads);release(page);assert len(reads)==before
            # Hold the actual authenticated HTTP response (success AND failure),
            # then replace with the same credential: token equality is insufficient.
            for failure in (False,True):
                page=page_for();submit(page,operator);expect(page.locator('#role')).to_contain_text('OPERATOR')
                page.evaluate("""failure=>{const real=fetch;let first=true;
                  fetch=async(...args)=>{if(first&&String(args[0]).endsWith('/missions')){first=false;
                    const response=await real(...args);window.responseHeld=true;await new Promise(resolve=>window.releaseResponse=resolve);
                    return failure?new Response(JSON.stringify({error:'OLD_SESSION_REJECTED'}),{status:401}):response;}return real(...args);};
                  window.oldFinished=false;window.oldRead=missionWrite(async()=>{await api('missions');window.oldApplied=true;}).finally(()=>window.oldFinished=true);
                }""",failure)
                page.wait_for_function('()=>window.responseHeld===true');page.click('#logout');submit(page,operator)
                expect(page.locator('#role')).to_contain_text('OPERATOR');assert page.evaluate('!missionBusy');page.evaluate('()=>{window.replacementAction=missionWrite(()=>new Promise(resolve=>window.releaseReplacement=resolve));}');assert page.evaluate('missionBusy');expect(page.locator('#mission-progress')).to_be_visible();page.evaluate('()=>releaseResponse()')
                page.wait_for_function('()=>window.oldFinished===true')
                assert page.evaluate("role==='operator'&&token!==''&&!window.oldApplied&&missionBusy")
                expect(page.locator('#mission-progress')).to_be_visible();expect(page.locator('#notice')).not_to_contain_text('OLD_SESSION');page.evaluate('()=>releaseReplacement()');page.wait_for_function('()=>!missionBusy')
            # Receipt field and timeline must not survive page lifecycle restoration.
            page=page_for('citizen');reveal_receipt(page);page.fill('#citizen-id','PRIVATE-TEST-RECEIPT')
            page.evaluate("()=>{document.getElementById('citizen-state').textContent='PRIVATE';dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}));}")
            expect(page.locator('#citizen-id')).to_have_value('');expect(page.locator('#citizen-state')).to_be_empty()
            reveal_receipt(page);page.fill('#citizen-id','RESTORED-PRIVATE-TEST')
            page.evaluate("()=>dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
            expect(page.locator('#citizen-id')).to_have_value('')
            # Keyboard entry/exit and current invalid-credential feedback.
            page=page_for();submit(page,'INVALID-TEST-CREDENTIAL-'*2)
            expect(page.locator('#notice')).to_contain_text('Sign-in failed');expect(page.locator('#token')).to_be_focused()
            expect(page.locator('#token')).to_have_value('');expect(page.locator('#role')).to_contain_text('PUBLIC')
            startup=context.new_page();startup.on('pageerror',lambda error:errors.append(str(error)))
            startup.route('**/api/live/geography',lambda route:route.abort(),times=1)
            startup.goto(base+'/citizen?fallback=1');expect(startup.locator('#connection-retry')).to_be_visible()
            expect(startup.locator('#pilot')).to_be_disabled();expect(startup.locator('#tiles')).to_be_disabled()
            startup.locator('#connection-retry').focus();startup.keyboard.press('Enter')
            startup.wait_for_function('()=>geo!==null&&state!==null&&!connectionUnavailable')
            expect(startup.locator('#pilot')).to_be_enabled()
            page=context.new_page();page.on('pageerror',lambda error:errors.append(str(error)));page.goto(base+'/citizen?fallback=1')
            page.wait_for_function('()=>state!==null');page.keyboard.press('Tab');expect(page.locator('.skip-link')).to_be_focused()
            page.keyboard.press('Enter');expect(page.locator('#workspace-actions')).to_be_focused()
            page.keyboard.press('Tab');expect(page.locator('#location')).to_be_focused()
            page.locator('#citizen-coordinates > summary').focus();page.keyboard.press('Enter');page.keyboard.press('Tab');expect(page.locator('#longitude')).to_be_focused()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.locator('.skip-link').focus();page.screenshot(path=str(args.output/'keyboard-skip-390.png'))
            assert not errors,errors;assert not external,external
            result=dict(late_success_after_logout_ignored=True,replaced_role_not_overwritten=True,late_failure_does_not_clear_new_login=True,
                same_credential_relogin_ignores_old_response=True,all_api_same_token_aba_success_and_failure_discarded=True,replacement_action_lock_not_changed_by_old_completion=True,receipt_bfcache_fields_cleared=True,keyboard_form_submission=True,invalid_login_focus_and_clear=True,
                skip_map_to_actions_keyboard=True,startup_map_guard_and_keyboard_retry=True,width=390,page_errors=errors,external_requests=0,provider_requests=0)
            (args.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
    finally:server.shutdown();server.server_close();thread.join();service.store.close()


if __name__=='__main__':main()
