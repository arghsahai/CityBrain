"""Real offline public-shell test: no private cache or automatic submission."""
import argparse,json,secrets,sys,threading,tempfile,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from citybrain.live.service import LiveService
from citybrain.live.server import Credentials,make_server


def main():
 from playwright.sync_api import sync_playwright,expect
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
 service=LiveService();credential=secrets.token_urlsafe(32);server=make_server(service,Credentials(credential),0);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();base=f'http://127.0.0.1:{server.server_port}';posts=[];external=[];errors=[]
 try:
  with sync_playwright() as p:
   browser=p.chromium.launch(channel='chrome',headless=True);context=browser.new_context(viewport={'width':390,'height':900})
   context.on('request',lambda r:posts.append(r.url) if r.method=='POST' else None)
   def restrict(route):
    if route.request.url.startswith(base+'/'):route.continue_()
    else:external.append(route.request.url.split('?')[0]);route.abort()
   context.route('**/*',restrict)
   page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+'/control?fallback=1');page.wait_for_function('()=>state!==null');page.evaluate('()=>navigator.serviceWorker.ready');page.reload();page.wait_for_function('()=>navigator.serviceWorker.controller!==null&&state!==null')
   page.fill('#token',credential);page.locator('#login-form button[type=submit]').click();expect(page.locator('#role')).to_contain_text('OPERATOR');page.evaluate('()=>refresh()')
   manifest=page.request.get(base+'/manifest.webmanifest').json();assert manifest['display']=='standalone' and manifest['start_url']=='/citizen';assert len(manifest['icons'])==2
   entries=page.evaluate("""async()=>{const names=await caches.keys(),result=[];for(const n of names){const c=await caches.open(n);for(const r of await c.keys())result.push(new URL(r.url).pathname);}return result.sort();}""")
   assert entries==sorted(['/offline.html','/styles.css','/manifest.webmanifest','/icons/citybrain-192.png','/icons/citybrain-512.png'])
   assert page.evaluate('()=>localStorage.length===0&&sessionStorage.length===0')
   context.set_offline(True);page.reload();expect(page.locator('h1')).to_have_text('You’re offline');expect(page.locator('body')).to_contain_text('No emergency report has been sent')
   assert page.locator('form').count()==0
   assert page.evaluate("async()=>{try{await fetch('/api/live/state');return false;}catch{return true;}}")
   page.screenshot(path=str(args.output/'offline-shell-390.png'))
   context.set_offline(False);page.goto(base+'/control?fallback=1');page.wait_for_function('()=>state!==null');expect(page.locator('#role')).to_contain_text('PUBLIC')
   # Ordinary Playwright contexts are incognito: their installability denial
   # does not diagnose the app. Check actual prerequisites in a disposable
   # regular profile using an installed Chromium/Chrome, then remove it.
   with tempfile.TemporaryDirectory(prefix='citybrain-pwa-check-') as profile:
    binary=shutil.which('chromium') or shutil.which('chromium-browser')
    options={'executable_path':binary} if binary else {'channel':'chrome'}
    regular=p.chromium.launch_persistent_context(profile,**options,headless=True,viewport={'width':390,'height':900})
    try:
     regular.route('**/*',restrict);regular.on('request',lambda r:posts.append(r.url) if r.method=='POST' else None)
     installed=regular.new_page();installed.on('pageerror',lambda e:errors.append(str(e)));installed.goto(base+'/citizen?fallback=1');installed.wait_for_function('()=>state!==null');installed.evaluate('()=>navigator.serviceWorker.ready');installed.reload();installed.wait_for_function('()=>navigator.serviceWorker.controller!==null&&state!==null')
     prerequisites=regular.new_cdp_session(installed).send('Page.getInstallabilityErrors')['installabilityErrors']
     assert prerequisites==[], 'Regular Chromium profile reports installability errors: '+json.dumps(prerequisites)
     dimensions=installed.evaluate("""async icons=>Promise.all(icons.map(icon=>new Promise((resolve,reject)=>{const image=new Image();image.onload=()=>resolve({src:icon.src,width:image.naturalWidth,height:image.naturalHeight});image.onerror=()=>reject(new Error('App icon unavailable'));image.src=icon.src;})))""",manifest['icons'])
     assert [(x['width'],x['height']) for x in dimensions]==[(192,192),(512,512)]
     assert installed.evaluate('()=>localStorage.length===0&&sessionStorage.length===0')
    finally:regular.close()
   assert not posts and not external and not errors,(posts,external,errors)
   result=dict(public_cache_paths=entries,private_api_not_cached=True,credentials_not_stored=True,offline_navigation_truthful=True,automatic_post_requests=0,reauthentication_required=True,external_requests=0,page_errors=errors,normal_chromium_installability_errors=prerequisites,decoded_icon_dimensions=dimensions,temporary_regular_profile_removed=True,native_os_install_not_tested=True)
   (args.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
 finally:server.shutdown();server.server_close();thread.join();service.store.close()


if __name__=='__main__':main()
