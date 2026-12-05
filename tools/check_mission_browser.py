"""Reproducible offline TEST mission browser walkthrough. No provider requests."""
import argparse,json,secrets,sys,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from citybrain.live.service import LiveService
from citybrain.live.server import Credentials,make_server
from citybrain.live.traffic import OfflineTraffic
from citybrain.chennai.network import PILOT

def main():
 from playwright.sync_api import sync_playwright,expect
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
 s=LiveService();s.traffic=OfflineTraffic(s.graph);op,staff=secrets.token_urlsafe(32),secrets.token_urlsafe(32);hid=s.directory[0]['id']
 server=make_server(s,Credentials(op,staff,hid),0);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();base=f'http://127.0.0.1:{server.server_port}'
 path=next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()));errors=[];states=[]
 try:
  with sync_playwright() as p:
   browser=p.chromium.launch(channel='chrome',headless=True);context=browser.new_context(viewport=dict(width=1440,height=1000))
   context.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base+'/') else route.abort())
   page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+'/?fallback=1')
   def point(edge,coords):
    page.fill('#longitude',str(coords[0]));page.fill('#latitude',str(coords[1]))
    if page.locator('#mission-edge').is_visible():page.fill('#mission-edge',edge)
   point(path[10],s.graph.point_at(path[10],.5));page.check('#confirm');page.locator('#report-form button[type=submit]').click();expect(page.locator('#report-status')).to_contain_text('TEST report recorded')
   page.click('#citizen-check');expect(page.locator('#citizen-state')).to_contain_text('REPORTED');states.append('REPORTED');receipt=page.input_value('#citizen-id')
   page.fill('#token',op);page.locator('#login-form button[type=submit]').click();expect(page.locator('#role')).to_have_text('OPERATOR');expect(page.locator('#citizen-id')).to_have_value('');page.click('#mission-refresh');page.fill('#mission-incident-edge',path[10])
   def action(action,state):
    with page.expect_response(lambda response: response.url.endswith('/mission-action')) as response:
     page.locator('[data-mission="'+action+'"]').click()
    assert response.value.status==200
    expect(page.locator('#mission-state')).to_have_text(state);states.append(state)
   action('VERIFY','VERIFIED')
   point(path[0],s.graph.point_at(path[0],.5))
   for key in ('TEST-1','TEST-2'):
    page.fill('#fleet-id',key);page.click('#fleet-save');expect(page.locator('#notice')).to_contain_text('MANUAL_TEST')
   page.fill('#fleet-id','TEST-1');page.click('#mission-rank');expect(page.locator('#fleet-ranking')).to_contain_text('available, unassigned and legally reachable')
   action('ASSIGN','ASSIGNED');page.click('#mission-route');page.wait_for_function('() => selectedMission?.recommendation!=null');action('APPROVE','ASSIGNED');action('START','EN_ROUTE_TO_INCIDENT')
   def move_to_end():
    m=s.store.rows('missions')[0];end=m['recommendation']['geometry'][-1];point(end['edge'],end['coordinates'][-1]);page.click('#mission-position');return m
   move_to_end();page.check('#crew-confirmed');action('ARRIVE','AT_INCIDENT');page.check('#crew-qualified');action('ASSESS','ASSESSED')
   response=page.request.post(base+'/api/live/hospital',data=dict(hospital_id=hid,accepting=True,beds=2),headers={'Authorization':'Bearer '+staff});assert response.status==200
   page.fill('#mission-hospital',hid);action('REQUEST_TRANSPORT','ASSESSED')
   pending=s.store.rows('transports')[0]
   response=page.request.post(base+'/api/live/transport-decision',data=dict(id=pending['id'],decision='ACCEPTED',qualified=True),headers={'Authorization':'Bearer '+staff});assert response.status==200
   page.click('#mission-refresh');action('CONFIRM_HOSPITAL','HOSPITAL_CONFIRMED');page.click('#mission-route');action('APPROVE','HOSPITAL_CONFIRMED');action('START','EN_ROUTE_TO_HOSPITAL')
   m=s.store.rows('missions')[0];edge=m['recommendation']['geometry'][4];point(edge['edge'],edge['coordinates'][-1]);page.click('#mission-position');page.click('#mission-refresh');assert s.store.rows('missions')[0]['recommendation']['status']!='UNAVAILABLE'
   # A current route closure must lead to a connected alternative toward the SAME hospital.
   m=s.store.rows('missions')[0];e=m['recommendation'];changed=False
   remaining=m.get('route_progress',{}).get('geometry',e['geometry'])
   for edge in [part['edge'] for part in remaining[1:-1]]:
    response=page.request.post(base+'/api/live/traffic-test',data=dict(edge=edge,condition='CLOSURE'),headers={'Authorization':'Bearer '+op});assert response.status==200
    page.click('#mission-refresh');current=s.store.rows('missions')[0]
    if current['recommendation']['status']=='PENDING_OPERATOR_REVIEW' and edge not in current['recommendation']['route'] and current['recommendation']['route']!=e['route']:
     assert current['hospital_id']==hid;changed=True;break
    page.request.post(base+'/api/live/traffic-test',data=dict(edge=edge,condition='REOPEN'),headers={'Authorization':'Bearer '+op});page.click('#mission-refresh')
   assert changed,'No validated second-leg diversion'
   action('APPROVE','EN_ROUTE_TO_HOSPITAL');move_to_end();action('ARRIVE','COMPLETED')
   for width in (800,390):
    page.set_viewport_size(dict(width=width,height=900));assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(args.output/f'mission-{width}.png'),full_page=True)
   page.fill('#citizen-id',receipt);page.click('#citizen-check');expect(page.locator('#citizen-state')).to_contain_text('COMPLETED')
   assert not errors,errors
   result=dict(states=states,second_leg_diversion=True,confirmed_hospital_preserved=True,source='SYNTHETIC_TEST',receipt_cleared_on_role_change=True,receipt_explicitly_reentered=True,page_errors=errors,provider_requests=0)
   (args.output/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));browser.close()
 finally:
  server.shutdown();server.server_close();thread.join();s.traffic.close();s.store.close()
if __name__=='__main__':main()
