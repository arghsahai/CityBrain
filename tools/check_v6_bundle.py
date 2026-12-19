"""Verify the delivered ZIP from an extracted folder, including real SUMO/UI and shutdown."""
import argparse
import asyncio
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import stat
import subprocess
import time
from urllib.request import urlopen
import zipfile


def state(base):
    with urlopen(base + '/api/v6/state', timeout=2) as response:
        return json.load(response)


async def verify(bundle, output):
    from playwright.async_api import async_playwright
    output.mkdir(parents=True, exist_ok=False)
    extraction = output / 'Extracted folder with spaces'
    with zipfile.ZipFile(bundle) as archive:
        for info in archive.infolist():
            target = (extraction / info.filename).resolve()
            assert target.is_relative_to(extraction.resolve()) and not stat.S_ISLNK(info.external_attr >> 16)
        archive.extractall(extraction)
    root = extraction / 'CityBrain-V6'
    manifest = json.loads((root / 'BUNDLE-MANIFEST.json').read_text())
    if manifest['uncommitted_changes']:
        raise ValueError('Release verification requires a clean source revision')
    for name, digest in manifest['files'].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    base = f'http://127.0.0.1:{port}'
    env = os.environ.copy()
    env.pop('PYTHONPATH', None)
    errors = []
    with (output / 'launcher.log').open('w') as log:
        process = subprocess.Popen(['bash', str(root / 'Start-CityBrain-V6.command'), '--no-open', '--port', str(port)], cwd=root, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            for _ in range(600):
                assert process.poll() is None, 'One-click setup/launcher exited; inspect launcher.log'
                try:
                    snapshot = state(base)
                    if snapshot['simulation'] == 'RUNNING':
                        break
                except OSError:
                    pass
                await asyncio.sleep(.2)
            else:
                raise AssertionError('Extracted launcher readiness timed out')
            assert snapshot['simulation_speed'] == 1 and len(snapshot['fleet']) == 2
            assert (root / '.venv-v6/pyvenv.cfg').is_file()
            async with async_playwright() as p:
                launch = dict(headless=True)
                if shutil.which('chromium'):
                    launch.update(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
                browser = await p.chromium.launch(**launch)
                context = await browser.new_context(viewport=dict(width=390,height=844))
                context.on('page', lambda pg: pg.on('pageerror', lambda e: errors.append(str(e))))
                citizen = await context.new_page()
                crew = await context.new_page()
                await crew.goto(base + '/crew')
                await citizen.goto(base + '/citizen')
                await citizen.get_by_role('button', name='Try the suggested TEST location').click()
                await citizen.get_by_role('button', name='Confirm this location').click()
                await citizen.get_by_role('button', name='Send TEST report').click()
                await crew.get_by_role('button', name='Accept & navigate').wait_for()
                await crew.get_by_role('button', name='Accept & navigate').click()
                await crew.get_by_text('Route read-back verified', exact=True).wait_for()
                await crew.bring_to_front()
                await crew.screenshot(path=str(output / 'extracted-crew-navigation.png'))
                snapshots = []
                for _ in range(3):
                    s = state(base)
                    m = next(iter(s['missions'].values()))
                    snapshots.append(tuple(s['fleet'][m['ambulance']]['position']['coordinates']))
                    assert s['fleet'][m['ambulance']]['source'] == 'ACTUAL_SUMO'
                    await asyncio.sleep(.7)
                assert len(set(snapshots)) > 1
                await citizen.bring_to_front()
                await citizen.get_by_role('heading', name='Help is on the TEST route').wait_for()
                await citizen.screenshot(path=str(output / 'extracted-citizen-tracking.png'))
                await crew.get_by_role('button', name='Confirm incident arrival').wait_for(timeout=180000)
                await crew.get_by_role('button', name='Confirm incident arrival').click()
                await crew.get_by_role('heading', name='At the TEST incident.').wait_for()
                await citizen.get_by_role('heading', name='Crew confirmed arrival').wait_for()
                s = state(base)
                m = next(iter(s['missions'].values()))
                assert m['arrival']['source'] == 'SUMO_ARRIVED_ID' and m['route_verified']
                # The exact extracted runtime also completes bounded M2.
                await crew.locator('textarea[data-patient="0"]').fill('bleeding')
                await crew.get_by_role('button',name='Review proposed requirements').click()
                await crew.get_by_role('heading',name='Review TEST requirements').wait_for()
                await crew.locator('#crew-review').check()
                await crew.get_by_role('button',name='Confirm requirements & match').click()
                await crew.get_by_role('heading',name='Fictional facility options').wait_for()
                assert await crew.locator('[data-facility]').count()==2
                await crew.get_by_role('button',name='Choose TEST Trauma B for review').click()
                await crew.get_by_text('Advisory choice: TEST Trauma B',exact=True).wait_for()
                s=state(base);m=next(iter(s['missions'].values()))
                assert m['state']=='AT_INCIDENT' and 'assessment' not in m
                assert all(r['reserved']==0 for f in s['facilities'].values() for r in f['resources'].values())
                await crew.screenshot(path=str(output/'extracted-m2-matching.png'))
                # Re-review explicitly, then perform the real second leg from the same site.
                hospital = await context.new_page()
                monitor = await context.new_page()
                await hospital.goto(base+'/hospital')
                await monitor.goto(base+'/control')
                await crew.locator('#edit-assessment').click()
                await crew.locator('#propose-assessment').click()
                await crew.locator('#crew-review').check()
                await crew.locator('#request-hospital').click()
                await hospital.locator('[id^=ACCEPT-]').click()
                await hospital.locator('[id^=PREPARE-]').click()
                await crew.get_by_text('Route read-back verified',exact=True).wait_for()
                await crew.screenshot(path=str(output/'extracted-hospital-leg.png'))
                await crew.locator('#hospital-arrive').click(timeout=180000)
                await hospital.locator('[id^=HANDOVER-]').click()
                await citizen.get_by_text('TEST journey complete').wait_for()
                await hospital.get_by_text('Handover complete',exact=True).wait_for()
                final=state(base)
                finished=final['missions'][m['id']]
                assert finished['state']=='COMPLETED' and finished['arrival']['source']=='SUMO_ARRIVED_ID'
                assert finished['incident_arrival']['time']<finished['arrival']['time']
                assert final['fleet'][m['ambulance']]['available']
                assert final['facilities']['F-2']['resources']['bed']['occupied']==1
                await hospital.screenshot(path=str(output/'extracted-handover.png'))
                assert not errors
                await browser.close()
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=20)
    try:
        state(base)
    except OSError:
        pass
    else:
        raise AssertionError('Owned server still listening after launcher shutdown')
    assert 'V6 TEST stopped; owned simulation and disposable state removed.' in (output / 'launcher.log').read_text()
    result = dict(status='PASS',source_commit=manifest['source_commit'],source_dirty=manifest['uncommitted_changes'],platform='Linux (not macOS)',fresh_extracted_install=True,folder_with_spaces=True,default_clock_speed=1,actual_sumo_route_motion_arrival=True,shared_citizen_crew=True,bounded_m2_review_matching_advisory_choice=True,advisory_preserved_capacity=True,actual_second_leg_and_handover=True,clean_shutdown=True,page_errors=errors)
    (output / 'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    asyncio.run(verify(args.bundle, args.output))
