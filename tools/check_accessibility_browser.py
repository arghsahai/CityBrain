"""Actual Chromium accessibility-tree names for four scoped workspaces; not certification."""
import argparse,sys,json,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from citybrain.live.test_launcher import DemoSession
from playwright.sync_api import sync_playwright,expect
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
findings=[];counts={};contrast={}
def luminance(color):
 color=color.lstrip("#");color="".join(c*2 for c in color) if len(color)==3 else color
 assert len(color)==6, "Unsupported computed theme color"
 values=[int(color[i:i+2],16)/255 for i in (0,2,4)]
 return sum(c*w for c,w in zip([v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in values],[.2126,.7152,.0722]))
with DemoSession(0) as d:
 a=json.loads(d.credentials_file.read_text());base=a['urls']['control'].rsplit('/',1)[0];t=threading.Thread(target=d.server.serve_forever,daemon=True);t.start()
 try:
  with sync_playwright() as p:
   b=p.chromium.launch(channel='chrome',headless=True);ctx=b.new_context();ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
   for workspace,role in [('citizen',None),('crew','crew'),('hospital','hospital'),('control','operator')]:
    page=ctx.new_page();page.goto(base+'/'+workspace+'?fallback=1');page.wait_for_function('()=>state!==null')
    if role:page.fill('#token',a[role]['token']);page.locator('#token').press('Enter');expect(page.locator('#role')).to_contain_text(role.upper())
    page.evaluate("()=>document.querySelectorAll('details').forEach(n=>{if(n.getBoundingClientRect().width)n.open=true;})")
    if workspace=='citizen':
     for theme in ('light','dark'):
      page.evaluate('(theme)=>document.documentElement.dataset.theme=theme',theme)
      palette=page.evaluate("()=>{const s=getComputedStyle(document.documentElement);return Object.fromEntries(['ink','muted','blue','surface','soft','blue-soft'].map(k=>[k,s.getPropertyValue('--'+k).trim()]));}")
      ratios={}
      for fg,bg in [('ink','surface'),('muted','surface'),('blue','surface'),('ink','soft'),('muted','soft'),('blue','blue-soft'),('muted','blue-soft')]:
       lo,hi=sorted([luminance(palette[fg]),luminance(palette[bg])]);ratios[fg+'/'+bg]=round((hi+.05)/(lo+.05),3)
      contrast[theme]=ratios
    cdp=ctx.new_cdp_session(page);nodes=cdp.send('Accessibility.getFullAXTree')['nodes'];controls=[n for n in nodes if not n.get('ignored') and n.get('role',{}).get('value') in ['button','textbox','combobox','checkbox','link','slider','spinbutton','DisclosureTriangle']];counts[workspace]=len(controls)
    for n in controls:
     if not n.get('name',{}).get('value','').strip():
      dom=cdp.send('DOM.describeNode',{'backendNodeId':n['backendDOMNodeId']})['node'];attrs=dict(zip(dom.get('attributes',[])[::2],dom.get('attributes',[])[1::2]));findings.append(dict(workspace=workspace,role=n['role']['value'],tag=dom['nodeName'],id=attrs.get('id'),type=attrs.get('type')))
    page.close()
   b.close()
 finally:d.server.shutdown();t.join()
r=dict(visible_control_counts=counts,missing_accessible_names=findings,computed_theme_text_contrast=contrast,bounded_audit_not_certification=True);(args.output/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))

assert not findings, "Visible controls lack accessible names; inspect sanitized result.json"

assert all(value>=4.5 for pairs in contrast.values() for value in pairs.values()), "Small-text theme contrast below4.5:1; inspect result.json"
