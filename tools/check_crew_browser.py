"""Offline V5 scoped crew browser regression, with separate operator/crew tabs."""
import argparse
import json
from pathlib import Path
import secrets
import sys
import threading

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.browser_controls import reveal_facility_editor,reveal_test_recovery,reveal_location_settings,reveal_receipt,reveal_role_access,choose_map_point
from citybrain.chennai.network import PILOT
from citybrain.live.missions import Missions
from citybrain.live.server import Credentials, make_server
from citybrain.live.service import LiveService


def main():
    from playwright.sync_api import expect, sync_playwright
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    service = LiveService()
    missions = Missions(service)
    operator, hospital = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
    hid = service.directory[0]['id']
    server = make_server(service, Credentials(operator, hospital, hid), 0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f'http://127.0.0.1:{server.server_port}'
    path = next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()))
    errors, external = [], []
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel='chrome', headless=True)
            context = browser.new_context(viewport=dict(width=1440, height=1000))

            def restrict(route):
                if route.request.url.startswith(base+'/'):
                    route.continue_()
                else:
                    external.append(route.request.url.split('?')[0])
                    route.abort()

            context.route('**/*', restrict)
            op, crew = context.new_page(), context.new_page()
            for page in (op, crew):
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.goto(base+('/control?fallback=1' if page is op else '/crew?fallback=1'))

            def login(page, token, role):
                page.fill('#token', token)
                page.locator('#login-form button[type=submit]').click()
                expect(page.locator('#role')).to_contain_text(role)
                expect(page.locator('#mission-panel')).to_be_visible()

            hospital_page=context.new_page();hospital_page.goto(base+'/hospital?fallback=1')
            hospital_page.fill('#token',hospital);hospital_page.locator('#login-form button[type=submit]').click()
            reveal_facility_editor(hospital_page);expect(hospital_page.locator('#hospital-form')).to_be_visible()

            def point(page, edge, coordinates):
                reveal_test_recovery(page)
                page.fill('#longitude', str(coordinates[0]))
                page.fill('#latitude', str(coordinates[1]))
                page.fill('#mission-edge', edge)

            login(op, operator, 'OPERATOR')
            point(op, path[0], service.graph.point_at(path[0], .5))
            op.click('#fleet-save')
            expect(op.locator('#notice')).to_contain_text('MANUAL_TEST')
            op.locator('#fleet-enrolment > summary').click()
            op.click('#crew-enroll')
            expect(op.locator('#crew-issued-token')).not_to_have_value('')
            credential = op.input_value('#crew-issued-token')
            op.click('#crew-show-token')
            expect(op.locator('#crew-issued-token')).to_have_attribute('type', 'text')
            op.click('#crew-clear-token')
            expect(op.locator('#crew-issued-token')).to_have_value('')
            expect(op.locator('#crew-issued-token')).to_have_attribute('type', 'password')
            login(crew, credential, 'CREW · TEST-1')
            expect(crew.locator('#crew-admin')).to_be_hidden()
            expect(crew.locator('#report')).to_be_hidden()
            expect(crew.locator('#workspace-title')).to_have_text('Ambulance crew')
            expect(op.locator('#workspace-title')).to_have_text('CityBrain control center')
            expect(crew.locator('[data-mission="APPROVE"]')).to_be_hidden()
            expect(crew.locator('[data-mission="ASSIGN"]')).to_be_hidden()
            expect(crew.locator('#fleet-id')).to_have_attribute('readonly', '')
            point(crew, path[0], service.graph.point_at(path[0], .5))
            crew.click('#fleet-unavailable')
            expect(crew.locator('#notice')).to_contain_text('MANUAL_TEST')
            assert not service.store.get('fleet', 'TEST-1')['available']
            with crew.expect_response(lambda response: response.url.endswith('/fleet')) as result:
                crew.click('#fleet-save')
            assert result.value.status == 200, result.value.json()
            assert service.store.get('fleet', 'TEST-1')['available']

            incident = service.submit(dict(test=True, confirmed=True, type='OTHER_TEST',
                                           coordinates=service.graph.point_at(path[10], .5)))
            key = missions.create(incident)['id']
            op.click('#mission-refresh')
            expect(op.locator('#mission-state')).to_have_text('REPORTED')
            reveal_test_recovery(op)
            op.fill('#mission-incident-edge', path[10])
            op.locator('[data-mission="VERIFY"]').click()
            expect(op.locator('#mission-state')).to_have_text('VERIFIED')
            op.locator('[data-mission="ASSIGN"]').click()
            expect(op.locator('#mission-state')).to_have_text('ASSIGNED')
            crew.click('#mission-refresh')
            expect(crew.locator('#mission-state')).to_have_text('ASSIGNED')
            reveal_test_recovery(crew);crew.fill('#mission-incident-edge', path[10])
            context.grant_permissions(['geolocation'], origin=base)
            location=service.graph.point_at(path[0], .5)
            context.set_geolocation(dict(longitude=location[0],latitude=location[1],accuracy=5))
            reveal_location_settings(crew)
            crew.check('#gps-consent');crew.click('#gps-start')
            crew.wait_for_function("() => selectedMission?.guidance?.position_source==='DEVICE_GPS_TEST'")
            expect(crew.locator('#gps-status')).to_contain_text('accuracy')
            crew.click('#gps-stop')
            expect(crew.locator('#gps-consent')).not_to_be_checked()

            def action(name, state):
                crew.locator(f'[data-mission="{name}"]').click()
                expect(crew.locator('#mission-state')).to_have_text(state)

            def depart(expected):
                crew.click('#mission-route')
                crew.wait_for_function("() => selectedMission?.recommendation?.status==='PENDING_OPERATOR_REVIEW'")
                op.click('#mission-refresh')
                op.locator('[data-mission="APPROVE"]').click()
                op.wait_for_function("() => selectedMission?.recommendation?.status==='APPROVED'")
                crew.click('#mission-refresh')
                crew.wait_for_function("() => selectedMission?.recommendation?.status==='APPROVED'")
                action('START', expected)
                expect(crew.locator('#driver-metrics')).to_contain_text('remaining')
                expect(crew.locator('#driver-steps li').first).to_contain_text('Start along')
                expect(crew.locator('[data-mission="START"]')).to_be_disabled()
                reveal_location_settings(crew)
                crew.click('#driver-reassess')
                crew.wait_for_function("()=>selectedMission?.recommendation?.status==='PENDING_OPERATOR_REVIEW'")
                expect(crew.locator('[data-mission=ARRIVE]')).to_be_disabled()
                op.click('#mission-refresh');op.locator('[data-mission=APPROVE]').click()
                crew.click('#mission-refresh');crew.wait_for_function("()=>selectedMission?.recommendation?.status==='APPROVED'")

            def move_to_end():
                end = missions.get(key)['recommendation']['geometry'][-1]
                point(crew, end['edge'], end['coordinates'][-1])
                with crew.expect_response(lambda response: response.url.endswith('/mission-position')) as result:
                    crew.click('#mission-position')
                assert result.value.status == 200, result.value.json()
                crew.check('#crew-confirmed')

            depart('EN_ROUTE_TO_INCIDENT')
            move_to_end(); action('ARRIVE', 'AT_INCIDENT')
            crew.check('#crew-qualified');crew.select_option('#crew-urgency','URGENT');crew.check('#crew-oxygen');action('ASSESS', 'ASSESSED')
            response = op.request.post(base+'/api/live/hospital',
                                       data=dict(hospital_id=hid, accepting=True, beds=2,capabilities=['OXYGEN']),
                                       headers={'Authorization': 'Bearer '+hospital})
            assert response.status == 200
            crew.click('#hospital-rank')
            expect(crew.locator('#hospital-candidates')).to_contain_text(service.directory[0]['name'])
            crew.locator('#hospital-candidates button').first.click()
            expect(crew.locator('#mission-hospital')).to_have_value(hid)
            action('REQUEST_TRANSPORT','ASSESSED')
            expect(hospital_page.locator('#transport-requests')).to_contain_text('REQUESTED',timeout=10000)
            hospital_page.check('#hospital-qualified')
            hospital_page.locator('[data-decision="ACCEPTED"]').click()
            expect(hospital_page.locator('#transport-requests')).to_contain_text('ACCEPTED')
            expect(crew.locator('#transport-status')).to_contain_text('ACCEPTED',timeout=10000)
            action('CONFIRM_HOSPITAL', 'HOSPITAL_CONFIRMED')
            depart('EN_ROUTE_TO_HOSPITAL')
            for width in (800, 390):
                crew.set_viewport_size(dict(width=width, height=900))
                assert crew.evaluate('document.documentElement.scrollWidth<=innerWidth')
                crew.screenshot(path=str(args.output/f'crew-{width}.png'), full_page=True)
            move_to_end()
            crew.locator('[data-mission="ARRIVE"]').click()
            expect(crew.locator('#notice')).to_contain_text('COMPLETED')
            expect(crew.locator('#mission-state')).to_have_text('No active TEST mission')
            assert missions.get(key)['state'] == 'COMPLETED'
            op.click('#crew-revoke')
            expect(op.locator('#notice')).to_contain_text('revoked')
            crew.evaluate('refresh()')
            expect(crew.locator('#role')).to_contain_text('PUBLIC')
            expect(crew.locator('#mission-panel')).to_be_hidden()
            assert crew.evaluate("token==='' && selectedMission===null")
            citizen=context.new_page();citizen.goto(base+'/citizen?fallback=1')
            expect(citizen.locator('#workspace-title')).to_have_text('Report a TEST accident')
            reveal_test_recovery(citizen);citizen.fill('#longitude',str(location[0]));citizen.fill('#latitude',str(location[1]))
            citizen.select_option('#incident-type','ROAD_HAZARD');citizen.check('#confirm')
            citizen.locator('#report-form button[type=submit]').click()
            expect(citizen.locator('#report-status')).to_contain_text('TEST report recorded')
            receipt=citizen.input_value('#citizen-id')
            response=op.request.post(base+'/api/live/mission-action',data=dict(id=receipt,action='VERIFY'),headers={'Authorization':'Bearer '+operator})
            assert response.status==200
            expect(citizen.locator('#citizen-state')).to_contain_text('VERIFIED',timeout=10000)
            expect(citizen.locator('#citizen-timeline [aria-current=step]')).to_contain_text('VERIFIED')
            reveal_facility_editor(hospital_page);expect(hospital_page.locator('#hospital-form')).to_be_visible()
            expect(hospital_page.locator('#report')).to_be_hidden()
            expect(hospital_page.locator('#facility')).to_contain_text(service.directory[0]['name'])
            expect(hospital_page.locator('#facility')).to_contain_text('expires')
            expect(hospital_page.locator('#beds')).to_have_value('2')
            expect(hospital_page.locator('#facility-oxygen')).to_be_checked()
            hospital_page.fill('#beds','3');hospital_page.evaluate('refresh()')
            expect(hospital_page.locator('#beds')).to_have_value('3')
            expect(hospital_page.locator('#transport-requests')).to_contain_text('Closed TEST transport')
            assert citizen.evaluate("""async()=>{
              const original=api,base=state;const pending=[];
              api=()=>new Promise(resolve=>pending.push(resolve));
              try{const old=refresh(),latest=refresh();pending[1]({...base,probe_revision:2});await latest;pending[0]({...base,probe_revision:1});await old;return state.probe_revision===2;}
              finally{api=original;await refresh();}
            }""")
            for page in (citizen,hospital_page):
                page.set_viewport_size(dict(width=390,height=900))
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                page.screenshot(path=str(args.output/('citizen.png' if page is citizen else 'hospital.png')),full_page=True)
            hospital_page.click('#logout')
            expect(hospital_page.locator('#transport-inbox')).to_be_hidden()
            expect(hospital_page.locator('#beds')).to_have_value('')
            assert not errors, errors
            assert not external, external
            result = dict(scoped_crew=True, separate_operator_approval=True,
                          fleet_participation=True, completed_both_legs=True,
                          browser_emulated_device_fix=True, explicit_gps_stop=True,
                          four_workspaces=True,citizen_automatic_status=True,facility_mission_acceptance=True,stale_state_response_rejected=True,
                          revoked_session_cleared=True, widths=[800, 390],
                          page_errors=errors, external_requests=0, provider_requests=0)
            (args.output/'result.json').write_text(json.dumps(result, indent=2)+'\n')
            print(json.dumps(result, indent=2))
            browser.close()
    finally:
        server.shutdown(); server.server_close(); thread.join(); service.store.close()


if __name__ == '__main__':
    main()
