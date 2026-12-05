"""Actual disposable facility requests: grouping, decisions, expiry, editor and privacy."""
import argparse,json,sys,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from citybrain.live.test_launcher import DemoSession
from citybrain.live.missions import Missions
from citybrain.live.transport import Transport

def main():
 from playwright.sync_api import sync_playwright,expect
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 errors=[];external=[];shots=[]
 with DemoSession(0) as demo:
  s=demo.service;m=Missions(s);t=Transport(m);access=json.loads(demo.credentials_file.read_text());hid=access['hospital']['facility_id'];point=access['demonstration']['incident_coordinates'];edge=access['demonstration']['incident_edge'];keys=[]
  for n,kind in enumerate(['ROAD_COLLISION','ROAD_HAZARD'],1):
   key=m.create(s.submit(dict(test=True,confirmed=True,type=kind,coordinates=point)))['id'];keys.append(key)
   for action,fields in [('VERIFY',{}),('ASSIGN',dict(ambulance_id='TEST-'+str(n),incident_edge=edge))]:m.action(key,dict(action=action,**fields))
   m.route(key,dict(incident_edge=edge));r=m.get(key)['recommendation'];m.action(key,dict(action='APPROVE',recommendation_id=r['id']));m.action(key,dict(action='START',recommendation_id=r['id']))
   last=m.get(key)['recommendation']['geometry'][-1];m.position(key,dict(edge=last['edge'],coordinates=last['coordinates'][-1]));m.action(key,dict(action='ARRIVE',confirmed=True,recommendation_id=m.get(key)['recommendation']['id']))
   m.action(key,dict(action='ASSESS',assessment=dict(patient_count=1,qualified=True,icu=False,trauma=False,transport_required=True,required_capabilities=['OXYGEN'])));m.action(key,dict(action='REQUEST_TRANSPORT',hospital_id=hid))
  old=m.get(keys[0])['transport_request_id'];t.decide(old,hid,dict(decision='DECLINED',qualified=True));m.action(keys[0],dict(action='REQUEST_TRANSPORT',hospital_id=hid));first=m.get(keys[0])['transport_request_id'];second=m.get(keys[1])['transport_request_id']
  thread=threading.Thread(target=demo.server.serve_forever,daemon=True);thread.start();base=access['urls']['hospital'].rsplit('/',1)[0]
  try:
   with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',headless=True);page=b.new_page(viewport=dict(width=1440,height=1000));page.on('pageerror',lambda e:errors.append(str(e)))
    def route(r):
     if r.request.url.startswith(base+'/'):r.continue_()
     else:external.append(r.request.url.split('?')[0]);r.abort()
    page.route('**/*',route);page.goto(base+'/hospital?fallback=1');page.fill('#token',access['hospital']['token']);page.locator('#login-form button[type=submit]').click();expect(page.locator('#role')).to_contain_text('HOSPITAL');expect(page.locator('[data-transport-heading=incoming]')).to_have_text('Incoming requests · 2')
    expect(page.locator('#beds')).to_be_hidden();expect(page.locator('#hospitals')).to_be_hidden();assert page.locator('#transport-requests > [data-request]').count()==3
    def capture(name,target):
     for width in (390,430,800,1440):
      for theme in ('light','dark'):
       page.set_viewport_size(dict(width=width,height=1000));page.evaluate('t=>document.documentElement.dataset.theme=t',theme)
       page.evaluate("selector=>{const n=document.querySelector(selector),aside=document.querySelector('aside');if(innerWidth>800){scrollTo(0,0);aside.scrollTop+=n.getBoundingClientRect().top-aside.getBoundingClientRect().top;}else scrollTo(0,n.getBoundingClientRect().top+scrollY-12);}",target)
       assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
       filename=f'{name}-{width}-{theme}.png';page.screenshot(path=str(a.output/filename),animations='disabled');shots.append(filename)
    capture('hospital-incoming','[data-transport-heading=incoming]')
    card=page.locator('[data-request="'+first+'"]');card.locator('[data-decision=ACCEPTED]').click();expect(page.locator('#notice')).to_contain_text('QUALIFIED_TRANSPORT_DECISION_REQUIRED');assert s.store.get('transports',first)['state']=='REQUESTED'
    page.check('#hospital-qualified');card.locator('[data-decision=ACCEPTED]').click();expect(page.locator('[data-transport-heading=accepted]')).to_have_text('Accepted transports · 1');expect(page.locator('#facility-reservations')).to_contain_text('1 beds reserved');capture('hospital-accepted','[data-transport-heading=accepted]')
    with m.transaction():
     row=s.store.get('transports',second);row['expires_at']=s.now()-1;m.save('transports',row)
    page.evaluate('()=>refreshTransportInbox()');expect(page.locator('[data-transport-heading=history]')).to_have_text('Request history · 2');expect(page.locator('#hospital-qualified')).to_be_hidden();capture('hospital-history','[data-transport-heading=history]')
    groups=page.locator('#transport-requests > [data-request]').evaluate_all('(nodes)=>nodes.map(n=>n.dataset.transportGroup)');assert groups==['accepted','history','history']
    page.locator('#facility-editor > summary').focus();page.keyboard.press('Enter');expect(page.locator('#beds')).to_be_visible();page.fill('#beds','3');page.evaluate('()=>refresh()');expect(page.locator('#beds')).to_have_value('3')
    page.click('#logout');expect(page.locator('#hospital-panel')).to_be_hidden();expect(page.locator('#transport-requests')).to_have_text('');assert not page.locator('#facility-editor').evaluate('(n)=>n.open')
    assert not errors and not external
    result=dict(actual_disposable_requests=True,grouped_logical_dom_order=True,qualified_individual_decision_required=True,capacity_reserved=True,controlled_expiry_recorded_by_server=True,dirty_editor_preserved=True,logout_private_state_cleared=True,screenshots=shots,widths=[390,430,800,1440],themes=['light','dark'],page_errors=errors,external_requests=0,provider_requests=0)
    (a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));b.close()
  finally:demo.server.shutdown();thread.join()
if __name__=='__main__':main()
