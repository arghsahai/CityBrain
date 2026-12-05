"""Actually replace a loopback server: stale-map reads/writes pause, explicit reload recovers."""
import argparse,json,secrets,sys,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from citybrain.chennai.network import PILOT
from citybrain.live.service import LiveService
from citybrain.live.server import Credentials,make_server
from citybrain.live.routing_profiles import select_graph
from tools.browser_controls import choose_map_point


def main():
 from playwright.sync_api import sync_playwright,expect
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--routing-bundle',type=Path,required=True);a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False);errors=[];external=[];shots=[];modes=[]
 with sync_playwright() as p:
  browser=p.chromium.launch(channel='chrome',headless=True)
  for mode in ('read','write','missing-header'):
   old=LiveService();new=None;private=secrets.token_urlsafe(32);credentials=Credentials(private);server=make_server(old,credentials,0);port=server.server_port;base=f'http://127.0.0.1:{port}';thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();context=browser.new_context(viewport={'width':430,'height':1000});posts=[]
   context.add_init_script('window.testIntervals=[];const interval=setInterval;window.setInterval=(...args)=>{const id=interval(...args);testIntervals.push(id);return id;};')
   def restrict(route):
    if route.request.url.startswith(base+'/'):
     if route.request.method=='POST':posts.append(route.request.url.rsplit('/',1)[-1])
     route.continue_()
    else:external.append(route.request.url.split('?')[0]);route.abort()
   context.route('**/*',restrict);page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
   try:
    page.goto(base+('/control' if mode!='write' else '/citizen')+'?fallback=1');page.wait_for_function('()=>state!==null&&refreshing===0');page.evaluate('()=>testIntervals.forEach(clearInterval)')
    if mode!='write':
     try:page.fill('#token',private);page.locator('#token').press('Enter')
     except Exception:raise RuntimeError('Private TEST authentication failed') from None
     expect(page.locator('#role')).to_have_text('OPERATOR');page.wait_for_function('()=>refreshing===0')
    path=next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()));point=old.graph.point_at(path[10],.5)
    if mode=='write':choose_map_point(page,point);page.check('#confirm')
    server.shutdown();thread.join();server.server_close();new=LiveService(graph=select_graph('retained-expanded-test',a.routing_bundle));server=make_server(new,credentials,port);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    if mode=='missing-header':page.evaluate("""()=>{const original=fetch;fetch=async(...args)=>{const response=await original(...args);if(String(args[0]).endsWith('/state')&&response.ok){const headers=new Headers(response.headers);headers.delete('X-CityBrain-Routing-Fingerprint');return new Response(await response.text(),{status:response.status,headers});}return response;};}""")
    if mode!='write':page.evaluate('()=>{void refresh();}')
    else:page.locator('#report-form button[type=submit]').click()
    expect(page.locator('#routing-reload')).to_be_visible();expect(page.locator('#routing-reload')).to_be_focused();expect(page.locator('#connection-message')).to_contain_text('Routing area changed');expect(page.locator('#connection-retry')).to_be_hidden();assert page.evaluate("routingMismatch&&connectionUnavailable&&token===''&&role===null&&geo===null&&state===null");expect(page.locator('#fallback .road')).to_have_count(0);expect(page.locator('#pilot')).to_be_disabled();expect(page.locator('#map-fit')).to_be_disabled();assert new.store.rows('incidents')==[]
    count=len(posts);assert page.evaluate("async()=>{try{await api('incidents',{test:true,confirmed:true});return false;}catch(e){return true;}}") and len(posts)==count
    for width in (() if mode=='missing-header' else (390,430,800,1440)):
     for theme in ('light','dark'):
      page.set_viewport_size({'width':width,'height':1000});page.evaluate('(t)=>document.documentElement.dataset.theme=t',theme);page.locator('#connection-status').scroll_into_view_if_needed();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');name=f'network-changed-{mode}-{width}-{theme}.png';page.screenshot(path=str(a.output/name),animations='disabled');shots.append(name)
    if mode!='write':page.click('#logout');expect(page.locator('#routing-reload')).to_be_focused()
    page.click('#routing-reload')
    try:page.wait_for_function("()=>typeof state!=='undefined'&&state!==null&&refreshing===0")
    except Exception:
     print(json.dumps(dict(mode=mode,page_errors=errors,ui=page.evaluate("({title:document.title,notice:document.getElementById('notice')?.textContent,connection:document.getElementById('connection-message')?.textContent,geography:typeof geo==='undefined'?'undefined':geo?.routing_profile?.id,state_exists:typeof state!=='undefined'&&!!state,mismatch:typeof routingMismatch!=='undefined'&&routingMismatch})"))));raise RuntimeError('Matching map reload did not complete') from None
    assert page.evaluate("geo.routing_profile.id==='retained-expanded-test'&&!routingMismatch&&!connectionUnavailable&&token===''");assert new.store.rows('incidents')==[]
    if mode=='write':
     choose_map_point(page,point);page.check('#confirm');page.locator('#report-form button[type=submit]').click();expect(page.locator('#citizen-state')).to_contain_text('REPORTED');assert len(new.store.rows('incidents'))==1
    modes.append(mode);context.close()
   finally:server.shutdown();thread.join();server.server_close();old.store.close();new and new.store.close()
  assert not errors and not external,(errors,external)
  result=dict(actual_endpoint_replacement=modes,missing_success_fingerprint_pauses=True,stale_post_refused_before_mutation=True,changed_read_does_not_apply=True,old_map_and_private_state_cleared=True,writes_paused=True,logout_and_explicit_reload_accessible=True,no_submission_replay=True,explicit_new_submission_after_reload=True,screenshots=shots,widths=[390,430,800,1440],themes=['light','dark'],page_errors=errors,external_requests=0,provider_requests=0);(a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));browser.close()
if __name__=='__main__':main()
