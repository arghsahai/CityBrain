'use strict';
const workspace=({'/citizen':'citizen','/crew':'crew','/hospital':'hospital','/control':'control'})[location.pathname]||'overview';
const workspaceTitles={citizen:['Report a TEST accident','Confirm a map pin, submit a test report and keep your private receipt. No emergency service is contacted.'],crew:['Ambulance crew','Your current TEST assignment, reviewed route and explicit arrival decisions. Use controls only while parked or as a non-driving crew member.'],hospital:['Hospital coordination','Your facility’s reported capacity, freshness and incoming TEST transport requests.'],control:['CityBrain control center','Verify incidents, coordinate TEST resources, review route changes and inspect shared mission history.'],overview:['Connected TEST showcase','Choose a dedicated application above. The shared demonstration remains available here.']};
const workspaceRole={crew:'crew',hospital:'hospital',control:'operator'};
let receiptRequest=null,receiptGeneration=0,hospitalFormDirty=false,hospitalFormIdentity=null,hospitalFormSignature='',hospitalFormRevision=0,facilitySaveTicket=null;
$('hospital-form').addEventListener('input',()=>{hospitalFormDirty=true;hospitalFormRevision++;renderFacilitySaveControls();});
$('hospital-form').addEventListener('change',()=>{hospitalFormDirty=true;hospitalFormRevision++;renderFacilitySaveControls();});
function hospitalFormSaved(revision=hospitalFormRevision){if(revision===hospitalFormRevision)hospitalFormDirty=false;hospitalFormSignature='';}
function renderWorkspace(){
 document.body.dataset.workspace=workspace;
 const [title,summary]=workspaceTitles[workspace];$('workspace-title').textContent=title;$('workspace-summary').textContent=summary;
 if(workspace==='overview')return;
 const required=workspaceRole[workspace],authorized=!required||role===required;
 const panels={citizen:['report','receipt-panel','access-panel','citizen-access'],crew:['access-panel','mission-panel'],hospital:['access-panel','hospital-panel'],control:['access-panel','signal-demo-panel','coverage-panel','operator-panel','mission-panel','crew-admin','hospital-panel','traffic-test-panel']}[workspace];
 for(const panel of document.querySelectorAll('aside > .panel:not(#workspace-position)'))panel.classList.toggle('workspace-hidden',!panels.includes(panel.id)||(!authorized&&panel.id!=='access-panel'));
 if(workspace!=='hospital')for(const row of $('hospitals').children)row.classList.remove('workspace-hidden');
 $('workspace-summary').textContent=authorized?summary:summary+' Sign in with the '+required+' credential to access this workspace.';
 // Reuse one coordinate editor; do not duplicate IDs or diverge position state.
 let editor=$('workspace-position');
 if(!editor){editor=document.createElement('section');editor.id='workspace-position';editor.className='panel';const heading=document.createElement('h2');heading.textContent='TEST position';editor.append(heading);document.querySelector('aside').insertBefore(editor,$('mission-panel'));}
 const coordinates=$('longitude').closest('.pair');
 if(['crew','control'].includes(workspace)&&coordinates.parentElement!==editor)editor.append(coordinates);
 if(['crew','control'].includes(workspace)&&!$('position-return')){const back=document.createElement('a');back.id='position-return';back.href='#driver-guidance';back.textContent='Return to TEST journey guidance';editor.append(back);}
 editor.classList.toggle('workspace-hidden',!authorized||!['crew','control'].includes(workspace));
 if(workspace==='crew'&&authorized){const mission=$('mission-panel');mission.querySelector('h2').textContent='Current TEST mission';if(document.querySelector('aside').firstElementChild!==mission)document.querySelector('aside').prepend(mission);}
 if(workspace==='hospital'&&authorized){const current=state?.hospitals.find(h=>h.id===facility);syncHospitalForm(current);$('facility').textContent=current?current.name+' · '+current.id+' · '+current.freshness+(current.status?' · report expires '+new Date((current.status.updated_epoch+900)*1000).toLocaleString():' · no fresh capacity report'):facility;for(const row of $('hospitals').children)row.classList.toggle('workspace-hidden',row.dataset.facility!==facility);}
 for(const link of $('workspace-nav').querySelectorAll('a')){if(link.pathname===location.pathname)link.setAttribute('aria-current','page');else link.removeAttribute('aria-current');}
}
function renderCitizenTimeline(result){
 const list=$('citizen-timeline');list.replaceChildren();
 for(const event of result.events||[]){const item=document.createElement('li');item.textContent=event.state.replaceAll('_',' ')+' · '+new Date(event.at).toLocaleString();item.dataset.progress=event.state===result.state?'current':'passed';if(event.state===result.state)item.setAttribute('aria-current','step');list.append(item);}
 if(result.partial||!result.events?.length){const item=document.createElement('li');item.textContent='Earlier transition times are unavailable; current status is shown above.';list.append(item);}
}
function resetReceipt(clearKey=false){
 receiptGeneration++;receiptRequest?.controller.abort();receiptRequest=null;
 $('receipt-panel').setAttribute('aria-busy','false');$('citizen-state').textContent='';$('citizen-timeline').replaceChildren();
 if(clearKey){$('citizen-id').value='';if($('citizen-recovery'))$('citizen-recovery').open=false;}
}
function setCitizenReceipt(key){resetReceipt(true);$('citizen-id').value=key;if($('citizen-recovery'))$('citizen-recovery').open=true;void refreshReceipt(true);}
async function refreshReceipt(force=false){
 const key=$('citizen-id').value.trim();
 if(!key){resetReceipt();return;}
 if(receiptRequest?.key===key&&!force)return;
 resetReceipt();const request={key,generation:receiptGeneration,auth:authGeneration,controller:new AbortController()};receiptRequest=request;
 const current=()=>receiptRequest===request&&receiptGeneration===request.generation&&authGeneration===request.auth&&$('citizen-id').value.trim()===key;
 $('receipt-panel').setAttribute('aria-busy','true');$('citizen-state').textContent='Checking TEST receipt status…';
 try{
  const result=await api('mission-timeline?id='+encodeURIComponent(key),undefined,{token:'',signal:request.controller.signal});
  if(!current())return;
  if(result.id!==key)throw new Error('Receipt response mismatch');
  $('citizen-state').textContent='TEST '+result.state+' · updated '+result.updated_at;renderCitizenTimeline(result);
 }catch(error){
  if(!current())return;
  $('citizen-timeline').replaceChildren();$('citizen-state').textContent=error.unavailable?'Status unavailable. Retry Check status. No report was resubmitted.':'Receipt unavailable or expired. Check your private receipt and try again.';
 }finally{if(receiptRequest===request){receiptRequest=null;$('receipt-panel').setAttribute('aria-busy','false');}}
}
$('citizen-check').onclick=()=>{void refreshReceipt(true);};
$('citizen-clear').onclick=()=>{resetReceipt(true);($('citizen-recovery')?.querySelector('summary')||$('citizen-id')).focus();};
$('citizen-id').addEventListener('input',()=>resetReceipt());
$('citizen-id').addEventListener('keydown',event=>{if(event.key==='Enter'){event.preventDefault();void refreshReceipt(true);}});
window.addEventListener('pagehide',()=>resetReceipt(true));
window.addEventListener('pageshow',event=>{if(event.persisted)resetReceipt(true);});
setInterval(()=>{if(workspace==='citizen'&&!receiptRequest)void refreshReceipt();},5000);

renderWorkspace();

let transportInboxVersion=0,transportSignature='';
function clearTransportInbox(){clearFacilitySave();hospitalFormRevision++;hospitalFormDirty=false;hospitalFormIdentity=null;hospitalFormSignature='';$('hospital-form').reset();transportInboxVersion++;transportSignature='';$('transport-requests').replaceChildren();$('transport-inbox').hidden=true;$('hospital-qualified').checked=false;}
function transportCard(key){return [...$('transport-requests').children].find(card=>card.dataset.request===key);}
async function refreshTransportInbox(){
 if(role!=='hospital')return;const requestToken=token,version=++transportInboxVersion;
 const rows=await api('transport-requests');if(token!==requestToken||version!==transportInboxVersion||role!=='hospital')return;
 if(typeof renderTransportSummary==='function')renderTransportSummary(rows);
 $('transport-inbox').hidden=false;const signature=JSON.stringify(rows);if(signature===transportSignature)return;transportSignature=signature;
 const list=$('transport-requests'),focused=document.activeElement,focusedCard=focused?.closest('[data-request]');
 const focusKey=focusedCard&&list.contains(focusedCard)?focusedCard.dataset.request:null,focusDecision=focused?.dataset.decision,focusHistory=focused?.tagName==='SUMMARY';
 const openHistory=new Set([...list.children].filter(card=>card.querySelector('details')?.open).map(card=>card.dataset.request));
 list.replaceChildren();if(!rows.length)list.textContent='No incoming TEST transports.';
 for(const row of rows){const card=document.createElement('div');card.className='item';card.dataset.request=row.id;card.tabIndex=-1;card.setAttribute('role','group');card.setAttribute('aria-label','TEST transport '+row.state);
 card.dataset.transportGroup=row.closed||!['REQUESTED','ACCEPTED'].includes(row.state)?'history':row.state==='ACCEPTED'?'accepted':'incoming';
 const title=document.createElement('h3');title.textContent=row.state==='REQUESTED'?'Incoming TEST request':row.state==='ACCEPTED'&&!row.closed?'Accepted TEST transport':'TEST request history';
 const status=document.createElement('small');status.textContent=row.state;
 const text=document.createElement('p');text.textContent=row.assessment.patient_count+' TEST patient(s) · '+(row.assessment.urgency||'UNKNOWN').toLowerCase()+' urgency · '+((row.assessment.required_capabilities||[]).map(c=>c.toLowerCase()).join(', ')||'no extra capabilities reported');
 const estimate=document.createElement('p'),current=typeof row.current_eta_seconds==='number',eta=current?row.current_eta_seconds:row.eta_seconds,provenance=current?row.current_eta_provenance:row.eta_provenance;
 const source=provenance?.label==='ESTIMATED_FREE_FLOW'?'road-speed estimate':provenance?.label==='TRAFFIC_ASSISTED_ESTIMATE'?'traffic-assisted estimate':'provenance unavailable';
 estimate.textContent=row.closed?'Closed TEST transport; not clinical admission.':(current?'Remaining route estimate: ':'Request-time estimate: ')+(typeof eta==='number'?Math.ceil(eta/60)+' min':'unavailable')+' · '+source+(provenance?.label==='TRAFFIC_ASSISTED_ESTIMATE'?' · '+(provenance.sources||[]).map(s=>s.replaceAll('_',' ').toLowerCase()).join(', '):'')+' · not field validated. ETA never confirms arrival.';
 const expiry=document.createElement('p');expiry.textContent='Decision/acceptance expires '+new Date(row.expires_at*1000).toLocaleTimeString();card.append(title,status,text,estimate,expiry);
 if(row.state==='REQUESTED'&&!row.closed)for(const decision of ['ACCEPTED','DECLINED']){const button=document.createElement('button');button.dataset.decision=decision;button.textContent=decision==='ACCEPTED'?'Accept TEST transport':'Decline TEST transport';button.onclick=()=>act(async()=>{
  const requestToken=token,hadFocus=document.activeElement===button;button.disabled=true;
  try{await api('transport-decision',{id:row.id,decision,qualified:$('hospital-qualified').checked});await refreshTransportInbox();
   if(hadFocus&&token===requestToken&&role==='hospital'&&(document.activeElement===document.body||document.activeElement===button))transportCard(row.id)?.focus();
  }finally{button.disabled=false;if(hadFocus&&button.isConnected&&token===requestToken&&role==='hospital'&&document.activeElement===document.body)button.focus();}
 });card.append(button);}
 const history=document.createElement('details'),summary=document.createElement('summary'),events=document.createElement('p');summary.textContent='Acceptance history';events.textContent='TEST reference '+row.mission_id.slice(0,8)+' · mission '+(row.mission_state||'unavailable')+' · ETA sources '+JSON.stringify(provenance||{})+' · '+row.history.map(e=>e.state+' · '+e.at+' · '+e.reason).join(' / ');history.open=openHistory.has(row.id);history.append(summary,events);card.append(history);list.append(card);}
 if(focusKey){const card=transportCard(focusKey),target=focusDecision?[...card?.querySelectorAll('[data-decision]')||[]].find(button=>button.dataset.decision===focusDecision):focusHistory?card?.querySelector('summary'):null;(target||card||$('transport-inbox')).focus();}
}

function syncHospitalForm(current){
 const status=current?.status,signature=JSON.stringify(status);
 if(hospitalFormIdentity===facility&&(hospitalFormDirty||signature===hospitalFormSignature))return;
 hospitalFormIdentity=facility;hospitalFormSignature=signature;
 for(const name of ['accepting','icu','trauma'])$(name).value=status?.[name]===true?'true':status?.[name]===false?'false':'';
 $('beds').value=status?.beds??'';$('hospital-notes').value=status?.notes||'';
 for(const [id,capability] of [['facility-oxygen','OXYGEN'],['facility-isolation','ISOLATION']])$(id).checked=(status?.capabilities||[]).includes(capability);
}

const facilitySaveButton=$('hospital-form').querySelector('button[type=submit]'),facilitySaveStatus=document.createElement('p');
facilitySaveButton.id='facility-save';facilitySaveStatus.id='facility-save-status';facilitySaveStatus.setAttribute('role','status');facilitySaveStatus.setAttribute('aria-live','polite');facilitySaveStatus.tabIndex=-1;facilitySaveStatus.hidden=true;$('hospital-form').before(facilitySaveStatus);$('hospital-form').setAttribute('aria-describedby','facility-save-status');
function renderFacilitySaveControls(){
 const pending=!!facilitySaveTicket&&facilitySaveTicket.generation===authGeneration&&facilitySaveTicket.facility===facility;
 const editor=$('facility-editor');if(editor)editor.querySelector('summary').textContent='Update reported availability and capabilities'+(hospitalFormDirty?' · unsaved edits':'');
 $('hospital-form').setAttribute('aria-busy',String(pending));facilitySaveButton.disabled=pending||connectionUnavailable||uncertainWrite||routingMismatch;facilitySaveButton.textContent=pending?'Saving TEST availability…':'Save facility report';
}
function facilitySaveMessage(text,tone){facilitySaveStatus.textContent=text;facilitySaveStatus.hidden=!text;facilitySaveStatus.dataset.tone=tone;}
function clearFacilitySave(){facilitySaveTicket=null;facilitySaveMessage('','');renderFacilitySaveControls();}
function submitFacilityReport(){
 if(facilitySaveTicket?.generation===authGeneration)return;
 const ticket={generation:authGeneration,facility,revision:hospitalFormRevision,focus:document.activeElement===facilitySaveButton};
 const value=id=>$(id).value===''?null:$(id).value==='true';
 const body={hospital_id:facility,accepting:value('accepting'),trauma:value('trauma'),icu:value('icu'),beds:$('beds').value===''?null:Number($('beds').value),notes:$('hospital-notes').value,capabilities:[...($('facility-oxygen').checked?['OXYGEN']:[]),...($('facility-isolation').checked?['ISOLATION']:[])]};
 facilitySaveTicket=ticket;facilitySaveMessage('Saving the submitted TEST availability report. Newer edits stay as an unsaved draft until you explicitly save them.','pending');say('');renderFacilitySaveControls();
 const current=()=>facilitySaveTicket===ticket&&ticket.generation===authGeneration&&ticket.facility===facility&&role==='hospital';
 void act(async()=>{
  try{await api('hospital',body);if(!current())return;hospitalFormSaved(ticket.revision);facilitySaveMessage(hospitalFormDirty?'Earlier availability report saved. Newer edits are still unsaved.':'Availability report saved.','success');}
  catch(error){
   if(!current()||obsoleteResponse(error))return;
   if(error.unavailable||error.status===401||error.routingChanged){connectionFailed(error);return;}
   facilitySaveMessage('Availability update was rejected. Review your draft and explicitly retry.','error');
  }finally{if(facilitySaveTicket===ticket){facilitySaveTicket=null;renderFacilitySaveControls();if(ticket.generation===authGeneration&&ticket.focus&&[document.body,facilitySaveButton].includes(document.activeElement)&&!facilitySaveStatus.hidden)facilitySaveStatus.focus();}}
 });
}
