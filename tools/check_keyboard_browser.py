"""Offline keyboard paths and identity-preserving facility inbox updates."""
import argparse
import json
from pathlib import Path
import secrets
import sys
import threading
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.browser_controls import reveal_facility_editor
from citybrain.chennai.network import PILOT
from citybrain.live.missions import Missions
from citybrain.live.server import Credentials,make_server
from citybrain.live.service import LiveService


def main():
    from playwright.sync_api import sync_playwright,expect
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False);service=LiveService();m=Missions(service)
    path=next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()));keys=[]
    for i,kind in enumerate(('OTHER_TEST','ROAD_HAZARD'),1):
        m.fleet(dict(id=f'TEST-{i}',available=True,edge=path[0],coordinates=service.graph.point_at(path[0],.5)))
        key=m.create(service.submit(dict(test=True,confirmed=True,type=kind,coordinates=service.graph.point_at(path[10],.5))))['id']
        m.action(key,dict(action='VERIFY'));m.action(key,dict(action='ASSIGN',ambulance_id=f'TEST-{i}',incident_edge=path[10]));m.route(key,dict(incident_edge=path[10]))
        rid=m.get(key)['recommendation']['id'];m.action(key,dict(action='APPROVE',recommendation_id=rid));m.action(key,dict(action='START',recommendation_id=rid))
        end=m.get(key)['recommendation']['geometry'][-1];m.position(key,dict(edge=end['edge'],coordinates=end['coordinates'][-1]));m.action(key,dict(action='ARRIVE',confirmed=True))
        m.action(key,dict(action='ASSESS',assessment=dict(patient_count=1,icu=False,trauma=False,qualified=True,required_capabilities=['OXYGEN'])));keys.append(key)
    hid=service.directory[0]['id'];service.hospital_update(hid,dict(accepting=True,beds=3,capabilities=['OXYGEN']),'qualified-test-staff')
    m.action(keys[0],dict(action='REQUEST_TRANSPORT',hospital_id=hid));first=m.get(keys[0])['transport_request_id']
    crew=m.crew.enroll(dict(crew_id='TEST-CREW-KEYBOARD',ambulance_id='TEST-1'))['token']
    operator,hospital=secrets.token_urlsafe(32),secrets.token_urlsafe(32);server=make_server(service,Credentials(operator,hospital,hid),0)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();base=f'http://127.0.0.1:{server.server_port}';errors=[];external=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome',headless=True);context=browser.new_context(viewport=dict(width=390,height=900))
            context.add_init_script('window.testIntervals=[];const interval=setInterval;window.setInterval=(...args)=>{const id=interval(...args);testIntervals.push(id);return id;};')
            def restrict(route):
                if route.request.url.startswith(base+'/'):route.continue_()
                else:external.append(route.request.url.split('?')[0]);route.abort()
            context.route('**/*',restrict)
            def login(workspace,credential):
                page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+'/'+workspace+'?fallback=1')
                page.fill('#token',credential);page.locator('#token').press('Enter');page.wait_for_function('()=>role!==null&&refreshing===0')
                page.evaluate('()=>testIntervals.forEach(clearInterval)');return page
            staff=login('hospital',hospital);card=staff.locator(f'[data-request="{first}"]');button=card.locator('[data-decision=ACCEPTED]')
            card.locator('summary').focus();staff.keyboard.press('Enter');button.focus()
            m.action(keys[1],dict(action='REQUEST_TRANSPORT',hospital_id=hid));staff.evaluate('()=>refreshTransportInbox()')
            expect(button).to_be_focused();expect(card.locator('details')).to_have_attribute('open','')
            reveal_facility_editor(staff);staff.locator('#beds').focus();staff.keyboard.press('Control+A');staff.keyboard.insert_text('4')
            m.action(keys[1],dict(action='CANCEL_TRANSPORT',qualified=True));staff.evaluate('()=>refreshTransportInbox()')
            expect(staff.locator('#beds')).to_be_focused();expect(staff.locator('#beds')).to_have_value('4')
            staff.locator('#hospital-form button[type=submit]').focus();staff.keyboard.press('Enter')
            expect(staff.locator('#facility-save-status')).to_contain_text('Availability report saved');assert service.store.get('hospital',hid)['beds']==4
            staff.locator('#hospital-qualified').focus();staff.keyboard.press('Space');expect(staff.locator('#hospital-qualified')).to_be_checked()
            button.focus();staff.keyboard.press('Enter');expect(card).to_contain_text('ACCEPTED');expect(card).to_be_focused()
            expect(card.locator('details')).to_have_attribute('open','')
            # Expired requests retain focus on their own readable card, not a different action.
            m.action(keys[1],dict(action='REQUEST_TRANSPORT',hospital_id=hid));second=m.get(keys[1])['transport_request_id']
            staff.evaluate('()=>refreshTransportInbox()');next_card=staff.locator(f'[data-request="{second}"]');next_card.locator('[data-decision=ACCEPTED]').focus()
            with m.transaction():
                row=service.store.get('transports',second);row['expires_at']=service.now()-1;m.save('transports',row)
            staff.evaluate('()=>refreshTransportInbox()');expect(next_card).to_contain_text('EXPIRED');expect(next_card).to_be_focused()
            driver=login('crew',crew);driver.locator('#driver-edit-position').focus();driver.keyboard.press('Enter')
            expect(driver.locator('#longitude')).to_be_focused()
            current=service.store.get('fleet','TEST-1')['position']['coordinates']
            driver.keyboard.press('Control+A');driver.keyboard.insert_text(str(current[0]));driver.keyboard.press('Tab');expect(driver.locator('#latitude')).to_be_focused()
            driver.keyboard.press('Control+A');driver.keyboard.insert_text(str(current[1]));driver.keyboard.press('Tab');expect(driver.locator('#position-return')).to_be_focused()
            driver.keyboard.press('Enter');expect(driver.locator('#driver-guidance')).to_be_focused()
            driver.locator('#mission-position').focus();driver.keyboard.press('Enter');driver.wait_for_function('()=>!missionBusy')
            assert service.store.get('fleet','TEST-1')['source']=='MANUAL_TEST'
            op=login('control',operator);op.select_option('#mission-choice',keys[0]);op.wait_for_function('(key)=>selectedMission?.id===key&&!missionBusy',arg=keys[0])
            op.locator('[data-mission=CANCEL]').focus();op.keyboard.press('Enter');expect(op.locator('#mission-state')).to_have_text('CANCELLED')
            for width in (390,800):
                driver.set_viewport_size(dict(width=width,height=900));assert driver.evaluate('document.documentElement.scrollWidth<=innerWidth')
                driver.locator('#driver-edit-position').focus();driver.locator('#driver-edit-position').screenshot(path=str(args.output/f'keyboard-position-{width}.png'))
            assert not errors and not external
            result=dict(facility_focus_survives_new_request=True,open_history_preserved=True,unsaved_edit_focus_not_stolen=True,
                keyboard_staff_report_and_qualified_accept=True,accepted_and_expired_card_focus=True,crew_coordinate_roundtrip_keyboard=True,
                manual_position_and_operator_cancel_keyboard=True,widths=[390,800],page_errors=errors,external_requests=0,provider_requests=0)
            (args.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
    finally:server.shutdown();server.server_close();thread.join();service.store.close()


if __name__=='__main__':main()
