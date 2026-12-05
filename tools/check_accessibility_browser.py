"""Actual Chromium accessibility-tree names for four scoped workspaces; not certification."""
import argparse,sys,json,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from citybrain.live.test_launcher import DemoSession
from playwright.sync_api import sync_playwright,expect
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
findings=[];counts={}
with DemoSession(0) as d:
 a=json.loads(d.credentials_file.read_text());base=a['urls']['control'].rsplit('/',1)[0];t=threading.Thread(target=d.server.serve_forever,daemon=True);t.start()
 try:
  with sync_playwright() as p:
   b=p.chromium.launch(channel='chrome',headless=True);ctx=b.new_context();ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
   for workspace,role in [('citizen',None),('crew','crew'),('hospital','hospital'),('control','operator')]:
    page=ctx.new_page();page.goto(base+'/'+workspace+'?fallback=1');page.wait_for_function('()=>state!==null')
    if role:page.fill('#token',a[role]['token']);page.locator('#token').press('Enter');expect(page.locator('#role')).to_contain_text(role.upper())
    page.evaluate("()=>document.querySelectorAll('details').forEach(n=>{if(n.getBoundingClientRect().width)n.open=true;})")
    cdp=ctx.new_cdp_session(page);nodes=cdp.send('Accessibility.getFullAXTree')['nodes'];controls=[n for n in nodes if not n.get('ignored') and n.get('role',{}).get('value') in ['button','textbox','combobox','checkbox','link','slider','spinbutton','DisclosureTriangle']];counts[workspace]=len(controls)
    for n in controls:
     if not n.get('name',{}).get('value','').strip():
      dom=cdp.send('DOM.describeNode',{'backendNodeId':n['backendDOMNodeId']})['node'];attrs=dict(zip(dom.get('attributes',[])[::2],dom.get('attributes',[])[1::2]));findings.append(dict(workspace=workspace,role=n['role']['value'],tag=dom['nodeName'],id=attrs.get('id'),type=attrs.get('type')))
    page.close()
   b.close()
 finally:d.server.shutdown();t.join()
r=dict(visible_control_counts=counts,missing_accessible_names=findings);(args.output/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))

assert not findings, "Visible controls lack accessible names; inspect sanitized result.json"
