'use strict';
const workspace=({'/citizen':'citizen','/crew':'crew','/hospital':'hospital','/control':'control'})[location.pathname]||'overview';
const workspaceTitles={citizen:['Report a TEST accident','Confirm a map pin, submit a test report and keep your private receipt. No emergency service is contacted.'],crew:['Ambulance crew','Your current TEST assignment, reviewed route and explicit arrival decisions. Use controls only while parked or as a non-driving crew member.'],hospital:['Hospital coordination','Your facility’s reported capacity, freshness and incoming TEST transport requests.'],control:['CityBrain control center','Verify incidents, coordinate TEST resources, review route changes and inspect shared mission history.'],overview:['Connected TEST showcase','Choose a dedicated application above. The shared demonstration remains available here.']};
const workspaceRole={crew:'crew',hospital:'hospital',control:'operator'};
let receiptBusy=false,hospitalFormDirty=false,hospitalFormIdentity=null,hospitalFormSignature='';
$('hospital-form').addEventListener('input',()=>{hospitalFormDirty=true;});
$('hospital-form').addEventListener('change',()=>{hospitalFormDirty=true;});
function hospitalFormSaved(){hospitalFormDirty=false;hospitalFormSignature='';}
function renderWorkspace(){
 document.body.dataset.workspace=workspace;
 const [title,summary]=workspaceTitles[workspace];$('workspace-title').textContent=title;$('workspace-summary').textContent=summary;
 if(workspace==='overview')return;
 const required=workspaceRole[workspace],authorized=!required||role===required;
 const panels={citizen:['report','receipt-panel','access-panel'],crew:['access-panel','mission-panel'],hospital:['access-panel','hospital-panel'],control:['access-panel','signal-demo-panel','coverage-panel','operator-panel','mission-panel','crew-admin','hospital-panel','traffic-test-panel']}[workspace];
 for(const panel of document.querySelectorAll('aside > .panel:not(#workspace-position)'))panel.classList.toggle('workspace-hidden',!panels.includes(panel.id)||(!authorized&&panel.id!=='access-panel'));
 if(workspace!=='hospital')for(const row of $('hospitals').children)row.classList.remove('workspace-hidden');
 $('workspace-summary').textContent=authorized?summary:summary+' Sign in with the '+required+' credential to access this workspace.';
 // Reuse one coordinate editor; do not duplicate IDs or diverge position state.
 let editor=$('workspace-position');
 if(!editor){editor=document.createElement('section');editor.id='workspace-position';editor.className='panel';const heading=document.createElement('h2');heading.textContent='TEST position';editor.append(heading);document.querySelector('aside').insertBefore(editor,$('mission-panel'));}
 const coordinates=$('longitude').closest('.pair');
 if(['crew','control'].includes(workspace)&&coordinates.parentElement!==editor)editor.append(coordinates);
 editor.classList.toggle('workspace-hidden',!authorized||!['crew','control'].includes(workspace));
 if(workspace==='crew'&&authorized){const mission=$('mission-panel');mission.querySelector('h2').textContent='Current TEST mission';if(mission.nextElementSibling!==editor)document.querySelector('aside').insertBefore(mission,editor);}
 if(workspace==='hospital'&&authorized){const current=state?.hospitals.find(h=>h.id===facility);syncHospitalForm(current);$('facility').textContent=current?current.name+' · '+current.id+' · '+current.freshness+(current.status?' · report expires '+new Date((current.status.updated_epoch+900)*1000).toLocaleString():' · no fresh capacity report'):facility;for(const row of $('hospitals').children)row.classList.toggle('workspace-hidden',row.dataset.facility!==facility);}
 for(const link of $('workspace-nav').querySelectorAll('a')){if(link.pathname===location.pathname)link.setAttribute('aria-current','page');else link.removeAttribute('aria-current');}
}
function renderCitizenTimeline(result){
 const list=$('citizen-timeline');list.replaceChildren();
 for(const event of result.events||[]){const item=document.createElement('li');item.textContent=event.state.replaceAll('_',' ')+' · '+new Date(event.at).toLocaleString();item.dataset.progress=event.state===result.state?'current':'passed';if(event.state===result.state)item.setAttribute('aria-current','step');list.append(item);}
 if(result.partial||!result.events?.length){const item=document.createElement('li');item.textContent='Earlier transition times are unavailable; current status is shown above.';list.append(item);}
}
async function refreshReceipt(){
 const key=$('citizen-id').value;if(!key||receiptBusy)return;
 receiptBusy=true;
 try{const response=await fetch('/api/live/mission-timeline?id='+encodeURIComponent(key));const result=await response.json();if($('citizen-id').value!==key)return;if(!response.ok)throw new Error(result.error);$('citizen-state').textContent='TEST '+result.state+' · updated '+result.updated_at;renderCitizenTimeline(result);}catch(e){$('citizen-state').textContent=e.message;}finally{receiptBusy=false;}
}
setInterval(()=>{if(workspace==='citizen')refreshReceipt();},5000);
renderWorkspace();

let transportInboxVersion=0,transportSignature='';
function clearTransportInbox(){hospitalFormDirty=false;hospitalFormIdentity=null;hospitalFormSignature='';$('hospital-form').reset();transportInboxVersion++;transportSignature='';$('transport-requests').replaceChildren();$('transport-inbox').hidden=true;$('hospital-qualified').checked=false;}
async function refreshTransportInbox(){
 if(role!=='hospital')return;const requestToken=token,version=++transportInboxVersion;
 const rows=await api('transport-requests');if(token!==requestToken||version!==transportInboxVersion||role!=='hospital')return;
 $('transport-inbox').hidden=false;const signature=JSON.stringify(rows);if(signature===transportSignature)return;transportSignature=signature;
 const list=$('transport-requests');list.replaceChildren();if(!rows.length)list.textContent='No incoming TEST transports.';
 for(const row of rows){const card=document.createElement('div');card.className='item';card.dataset.request=row.id;
 const text=document.createElement('p');text.textContent='TEST '+row.mission_id+' · '+row.state+' · '+row.assessment.patient_count+' patient(s) · '+(row.assessment.urgency||'UNKNOWN')+' · capabilities '+(row.assessment.required_capabilities||[]).join(', ')+' · '+(row.mission_state||'mission unavailable')+(row.closed?' · transport closed (not clinical admission)':' · '+Math.ceil((row.current_eta_seconds??row.eta_seconds)/60)+' min estimated (not field validated)')+' · expires '+new Date(row.expires_at*1000).toLocaleTimeString();card.append(text);
 if(row.state==='REQUESTED')for(const decision of ['ACCEPTED','DECLINED']){const button=document.createElement('button');button.dataset.decision=decision;button.textContent=decision==='ACCEPTED'?'Accept TEST transport':'Decline TEST transport';button.onclick=()=>act(async()=>{button.disabled=true;try{await api('transport-decision',{id:row.id,decision,qualified:$('hospital-qualified').checked});await refreshTransportInbox();}finally{button.disabled=false;}});card.append(button);}
 const history=document.createElement('details'),summary=document.createElement('summary'),events=document.createElement('p');summary.textContent='Acceptance history';events.textContent=row.history.map(e=>e.state+' · '+e.at+' · '+e.reason).join(' / ');history.append(summary,events);card.append(history);list.append(card);}
}

function syncHospitalForm(current){
 const status=current?.status,signature=JSON.stringify(status);
 if(hospitalFormIdentity===facility&&(hospitalFormDirty||signature===hospitalFormSignature))return;
 hospitalFormIdentity=facility;hospitalFormSignature=signature;
 for(const name of ['accepting','icu','trauma'])$(name).value=status?.[name]===true?'true':status?.[name]===false?'false':'';
 $('beds').value=status?.beds??'';$('hospital-notes').value=status?.notes||'';
 for(const [id,capability] of [['facility-oxygen','OXYGEN'],['facility-isolation','ISOLATION']])$(id).checked=(status?.capabilities||[]).includes(capability);
}
