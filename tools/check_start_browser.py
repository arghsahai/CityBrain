"""Real two-profile first-use guide, private-data absence, theme and keyboard navigation."""
import argparse,json,sys,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from citybrain.live.test_launcher import DemoSession

parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--routing-bundle',type=Path,required=True);parser.add_argument('--quick',action='store_true');a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False);errors=[];external=[];posts=[];shots=[];profiles=[]
from playwright.sync_api import sync_playwright,expect
with sync_playwright() as p:
 browser=p.chromium.launch(channel='chrome',headless=True)
 for profile in ['pilot','retained-expanded-test']:
  with DemoSession(0,routing_profile=profile,routing_bundle=a.routing_bundle if profile!='pilot' else None) as d:
   access=json.loads(d.credentials_file.read_text());base=access['urls']['control'].rsplit('/',1)[0];thread=threading.Thread(target=d.server.serve_forever,daemon=True);thread.start();context=browser.new_context(viewport={'width':390,'height':1000})
   def restrict(route):
    if route.request.url.startswith(base+'/'):
     if route.request.method=='POST':posts.append(1)
     route.continue_()
    else:external.append(route.request.url.split('?')[0]);route.abort()
   context.route('**/*',restrict);page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
   try:
    page.goto(base+'/start');expect(page.locator('#start-network-title')).to_have_text(d.service.graph.profile['label']);expect(page.locator('#start-road-count')).to_have_text(f'{len(d.service.graph.edges):,} directed TEST roads');assert page.locator('.start-cards a').count()==4
    content=page.content();assert all(access[name]['token'] not in content for name in ('operator','crew','hospital'));assert 'PRIVATE-TEST-access.json' not in content and page.locator('input').count()==0
    page.click('#start-theme');assert page.evaluate("document.documentElement.dataset.theme==='dark'");page.click('#start-theme');assert page.evaluate("document.documentElement.dataset.theme==='light'")
    page.locator('.skip-link').focus();page.keyboard.press('Enter');expect(page.locator('#start-main')).to_be_focused();page.keyboard.press('Tab');expect(page.locator('a[href="tel:108"]')).to_be_focused();page.keyboard.press('Tab');expect(page.locator('#start-control')).to_be_focused()
    if not a.quick:
     for width in (390,430,800,1440):
      for theme in ('light','dark'):
       page.set_viewport_size({'width':width,'height':1000});page.evaluate('(t)=>document.documentElement.dataset.theme=t',theme);page.evaluate('scrollTo(0,0)');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');name=f'start-{profile}-{width}-{theme}.png';page.screenshot(path=str(a.output/name),full_page=True,animations='disabled');shots.append(name)
    page.locator('#start-control').focus();page.keyboard.press('Enter');page.wait_for_function("()=>typeof state!=='undefined'&&state!==null");expect(page.locator('#role')).to_contain_text('PUBLIC');expect(page.locator('#operator-panel')).to_be_hidden();assert d.service.store.rows('missions')==d.service.store.rows('incidents')==[] and not posts;assert page.evaluate('localStorage.length+sessionStorage.length')==0;profiles.append(profile)
   finally:context.close();d.server.shutdown();thread.join()
 assert not errors and not external and not posts,(errors,external)
 result=dict(profiles=profiles,actual_profile_and_count=True,no_credential_or_file_path_in_page=True,navigation_does_not_grant_role=True,keyboard_skip_and_entry=True,theme_toggle=True,no_state_mutations_or_browser_storage=True,screenshots=shots,widths=[390,430,800,1440],themes=['light','dark'],page_errors=errors,external_requests=0,provider_requests=0);(a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
