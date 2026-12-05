"""Offline rendered role/state viewport evidence; secrets masked, no external calls."""
import argparse,json,secrets,sys,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.browser_controls import reveal_test_recovery,reveal_location_settings,reveal_receipt,reveal_role_access,choose_map_point
from citybrain.chennai.network import PILOT
from citybrain.live.missions import Missions
from citybrain.live.server import Credentials,make_server
from citybrain.live.service import LiveService


def main():
    from playwright.sync_api import sync_playwright,expect
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    service=LiveService();
    from citybrain.signal_priority.demo import matched_demo
    from citybrain.live.signal_demo import SignalDemoRecording
    matched_demo(a.output/'isolated-sumo');service.signal_demo=SignalDemoRecording(a.output/'isolated-sumo/comparison.json')
    missions=Missions(service);operator,hospital=secrets.token_urlsafe(32),secrets.token_urlsafe(32);hid=service.directory[0]['id']
    path=next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()))
    def report(kind='ROAD_COLLISION'):return missions.create(service.submit(dict(test=True,confirmed=True,type=kind,coordinates=service.graph.point_at(path[10],.5))))['id']
    for i,edge in enumerate((path[0],path[1])):missions.fleet(dict(id=f'TEST-{i+1}',available=True,edge=edge,coordinates=service.graph.point_at(edge,.5)))
    credential=missions.crew.enroll(dict(crew_id='TEST-CREW-VISUAL',ambulance_id='TEST-1'))['token']
    key=report();missions.action(key,dict(action='VERIFY'));missions.action(key,dict(action='ASSIGN',ambulance_id='TEST-1',incident_edge=path[10]))
    missions.route(key,dict(incident_edge=path[10]));rec=missions.get(key)['recommendation']['id'];missions.action(key,dict(action='APPROVE',recommendation_id=rec));missions.action(key,dict(action='START',recommendation_id=rec))
    rank_key=report('OTHER_TEST');missions.action(rank_key,dict(action='VERIFY'))
    service.hospital_update(hid,dict(accepting=True,beds=4,icu=True,trauma=True,capabilities=['OXYGEN']),'TEST-FACILITY')
    server=make_server(service,Credentials(operator,hospital,hid),0);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();base=f'http://127.0.0.1:{server.server_port}'
    errors=[];external=[];captures=[]
    try:
      with sync_playwright() as p:
        browser=p.chromium.launch(channel='chrome',headless=True);context=browser.new_context(viewport=dict(width=1440,height=1000))
        context.add_init_script('window.testIntervals=[];const interval=setInterval;window.setInterval=(...args)=>{const id=interval(...args);testIntervals.push(id);return id;};')
        def restrict(route):
            if route.request.url.startswith(base+'/'):route.continue_()
            else:external.append(route.request.url.split('?')[0]);route.abort()
        context.route('**/*',restrict)
        pages={}
        for role,token in [('citizen',None),('crew',credential),('hospital',hospital),('control',operator)]:
            page=context.new_page();page.on('pageerror',lambda error:errors.append(str(error)));page.goto(base+'/'+role+'?fallback=1');page.wait_for_function('()=>state!==null&&refreshing===0');page.evaluate('testIntervals.forEach(clearInterval)')
            if token:page.fill('#token',token);page.locator('#login-form button[type=submit]').click();page.wait_for_function('()=>role!==null&&refreshing===0')
            pages[role]=page
        def capture(page,name,target=None):
            for width in (390,430,800,1440):
              for theme in ('light','dark'):
                page.set_viewport_size(dict(width=width,height=1000 if width>800 else 900));page.emulate_media(color_scheme=theme)
                page.evaluate('(theme)=>document.documentElement.dataset.theme=theme',theme)
                if target:page.locator(target).scroll_into_view_if_needed()
                else:page.evaluate("()=>{scrollTo(0,0);document.querySelector('aside').scrollTop=0;}")
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(name,width,theme)
                filename=f'{name}-{width}-{theme}.png';page.screenshot(path=str(a.output/filename),animations='disabled',style='#citizen-id,#mission-choice,#mission-detail,#crew-issued-token{color:transparent!important;-webkit-text-fill-color:transparent!important;background:#64748b!important}')
                captures.append(filename)
        citizen=pages['citizen'];location=service.graph.point_at(path[10],.5);choose_map_point(citizen,location);capture(citizen,'citizen-report')
        citizen.select_option('#incident-type','ROAD_HAZARD');citizen.check('#confirm');citizen.locator('#report-form button[type=submit]').click();expect(citizen.locator('#citizen-state')).to_contain_text('REPORTED');capture(citizen,'citizen-timeline','#receipt-panel')
        crew=pages['crew'];crew.click('#map-fit');before=crew.evaluate('viewBounds');crew.click('#map-zoom-in');zoomed=crew.evaluate('viewBounds');assert zoomed[2]-zoomed[0]<before[2]-before[0];crew.evaluate('()=>refresh()');assert crew.evaluate('viewBounds')==zoomed;crew.click('#map-fit');capture(crew,'crew-navigation')
        op=pages['control'];op.select_option('#mission-choice',rank_key);op.click('#mission-refresh');reveal_test_recovery(op);op.fill('#mission-incident-edge',path[10]);op.click('#mission-rank');expect(op.locator('#fleet-ranking')).to_contain_text('TEST-2');op.locator('[data-resource]').first.click();expect(op.locator('[data-resource]').first).to_have_attribute('aria-pressed','true');assert missions.get(rank_key)['state']=='VERIFIED';assert op.evaluate('resourceFocus?.source==="MANUAL_TEST"');capture(op,'control-resources','#fleet-ranking')
        op.select_option('#mission-choice',key);op.click('#mission-refresh');capture(op,'control-route');capture(op,'sumo-recording','#signal-demo-panel')
        end=missions.get(key)['recommendation']['geometry'][-1];missions.position(key,dict(coordinates=end['coordinates'][-1],edge=end['edge']));missions.action(key,dict(action='ARRIVE',confirmed=True,recommendation_id=missions.get(key)['recommendation']['id']))
        crew.evaluate('refresh()');capture(crew,'crew-assessment','#mission-panel')
        missions.action(key,dict(action='ASSESS',assessment=dict(patient_count=1,icu=False,trauma=False,qualified=True,urgency='URGENT',transport_required=True,required_capabilities=['OXYGEN'],logistics=[])))
        missions.action(key,dict(action='REQUEST_TRANSPORT',hospital_id=hid));facility=pages['hospital'];facility.evaluate('refresh()');expect(facility.locator('#transport-requests')).to_contain_text('REQUESTED');capture(facility,'hospital-acceptance','#transport-inbox')
        assert op.evaluate('!document.getElementById("fleet-ranking").textContent.includes("[object Object]")');
        assert not errors,errors;assert not external,external
        result=dict(screenshots=captures,widths=[390,430,800,1440],themes=['light','dark'],page_errors=errors,external_requests=0,provider_requests=0,receipt_and_issued_credentials_masked=True)
        (a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(screenshot_count=len(captures),page_errors=errors,external_requests=0)));browser.close()
    finally:server.shutdown();server.server_close();thread.join();service.store.close()


if __name__=='__main__':main()
