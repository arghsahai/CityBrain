"""Offline control simplification: stage context, fleet focus, keyboard recovery and logout privacy."""
import argparse,json,sys,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from citybrain.live.test_launcher import DemoSession

def main():
 from playwright.sync_api import sync_playwright,expect
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 errors=[];external=[];shots=[]
 with DemoSession(0) as demo:
  access=json.loads(demo.credentials_file.read_text());thread=threading.Thread(target=demo.server.serve_forever,daemon=True);thread.start();base=access['urls']['control'].rsplit('/',1)[0]
  try:
   with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',headless=True);page=b.new_page(viewport={'width':1440,'height':1000})
    page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else (external.append(r.request.url.split('?')[0]),r.abort())[-1]);page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+'/control?fallback=1')
    expect(page.locator('#fleet-workspace')).to_be_hidden()
    page.fill('#token',access['operator']['token']);page.locator('#login-form button[type=submit]').click();expect(page.locator('#role')).to_contain_text('OPERATOR');page.wait_for_function('()=>!missionBusy&&refreshing===0')
    assert page.locator('.operations-nav a').all_text_contents()==['Incidents','Active missions','Fleet','Hospitals','Traffic','Simulation']
    expect(page.locator('#control-empty')).to_be_visible();expect(page.locator('#control-resources')).to_be_hidden();expect(page.locator('#assessment-card')).to_be_hidden();expect(page.locator('#control-transport')).to_be_hidden();expect(page.locator('#longitude')).to_be_hidden()
    def capture(name,target):
     for width in (390,430,800,1440):
      for theme in ('light','dark'):
       page.set_viewport_size({'width':width,'height':1000});page.evaluate('t=>document.documentElement.dataset.theme=t',theme)
       page.evaluate("id=>{const n=document.querySelector(id),aside=document.querySelector('aside');if(innerWidth>800){scrollTo(0,0);aside.scrollTop+=n.getBoundingClientRect().top-aside.getBoundingClientRect().top;}else scrollTo(0,n.getBoundingClientRect().top+scrollY-12);}",target)
       assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
       filename=f'{name}-{width}-{theme}.png';page.screenshot(path=str(a.output/filename),animations='disabled',style='#mission-choice,#mission-detail,#citizen-id,#crew-issued-token{color:transparent!important;-webkit-text-fill-color:transparent!important;background:#64748b!important}');shots.append(filename)
    capture('control-empty','#mission-panel')
    point=demo.service.store.get('fleet','TEST-1')['position']['coordinates'];page.locator('[data-fleet-resource=TEST-1]').click()
    center=page.evaluate('[(viewBounds[0]+viewBounds[2])/2,(viewBounds[1]+viewBounds[3])/2]');assert all(abs(x-y)<1e-8 for x,y in zip(point,center));assert demo.service.store.get('fleet','TEST-1')['available']
    capture('control-fleet','#fleet-workspace')
    page.locator('#mission-advanced > summary').focus();page.keyboard.press('Enter');expect(page.locator('#longitude')).to_be_visible()
    page.locator('#fleet-enrolment > summary').focus();page.keyboard.press('Enter');expect(page.locator('#crew-enroll')).to_be_visible();expect(page.locator('#crew-issued-token')).to_have_value('')
    page.click('#logout');expect(page.locator('#fleet-workspace')).to_be_hidden();expect(page.locator('#fleet-resources')).to_have_text('');assert not page.locator('#mission-advanced').evaluate('(n)=>n.open') and not page.locator('#fleet-enrolment').evaluate('(n)=>n.open')
    assert not errors and not external
    r=dict(six_sections=True,stage_empty_context=True,numeric_recovery_closed_by_default=True,actual_reported_fleet_focus_without_assignment=True,keyboard_recovery_and_enrolment=True,logout_clears_private_fleet=True,screenshots=shots,widths=[390,430,800,1440],themes=['light','dark'],page_errors=errors,external_requests=0,provider_requests=0)
    (a.output/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));b.close()
  finally:demo.server.shutdown();thread.join()
if __name__=='__main__':main()
