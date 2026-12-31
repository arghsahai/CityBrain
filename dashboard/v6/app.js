import {guidance,monitor} from '/monitor.js';
let selected=null;
const monitored=()=>state?.missions[selected]||Object.values(state?.missions||{}).reverse().find(m=>m.state!=='COMPLETED');
import {hospitalHTML,bindHospital,decide} from '/hospital.js';
let facility='F-2',scopePending=false;
import {assessmentHTML,bindAssessment,resetAssessment} from '/assessment.js';
const role=['citizen','crew','control','hospital'].includes(location.pathname.slice(1))?location.pathname.slice(1):'citizen';
const $=s=>document.querySelector(s),panel=$('#panel');
let opening=false,startFailed=false;
let assessmentStage='',draftBinding=null,lastHTML='',lastNotice='',locationRequest=0,lastScene='';
// Preserve the button under a deliberate press until its click. Native pickers
// can consume pointerup and touch scrolling can cancel the gesture altogether.
const panelPresses=new Set();
panel.addEventListener('pointerdown',e=>{
 if(!e.target.closest('select'))panelPresses.add(e.pointerId);
});
addEventListener('pointerup',e=>{
 if(panelPresses.delete(e.pointerId))setTimeout(render,60);
});
addEventListener('pointercancel',e=>{if(panelPresses.delete(e.pointerId))render();});
addEventListener('blur',()=>{if(panelPresses.size){panelPresses.clear();render();}});
let state=null,geo=null,pin=null,confirmed=false,missionId=null,command=null,ambulance='TEST-1',online=false,busy=false,uncertain=false,refreshed=false,error='',generation=0,stream=null,sessionChanged=false,follow=true,fitMission=null,view=null;
const theme=matchMedia('(prefers-color-scheme: dark)');let dark=theme.matches;theme.addEventListener('change',e=>{dark=e.matches;draw();});
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const mins=s=>s<60?`${Math.max(1,Math.ceil(s))} sec`:`${Math.ceil(s/60)} min`;
const dist=n=>n>=1000?`${(n/1000).toFixed(1)} km`:`${Math.round(n)} m`;
const active=()=>Object.values(state?.missions||{}).find(m=>m.id===missionId);
const crewMission=()=>Object.values(state?.missions||{}).find(m=>m.state!=='COMPLETED'&&(m.ambulance===ambulance||m.offer?.ambulance===ambulance));
const incoming=()=>Object.values(state?.missions||{}).find(m=>m.transport?.facility===facility&&m.state!=='COMPLETED');
const writable=()=>online&&state?.simulation==='RUNNING'&&!busy&&!uncertain&&!sessionChanged;
const button=(id,text,cls='primary wide')=>`<button id="${id}" class="${cls}" ${writable()?'':'disabled'}>${text}</button>`;
const handle='<div class="handle"></div>';
const locality='<div class="location"><span class="pin-glyph">◉</span><div><strong>Selected TEST incident</strong><small>Road match checked on submission</small></div></div>';
const safety='<p class="fine">Synthetic TEST only. For a real emergency in India, call <strong class="emergency">112</strong>. No real dispatch or clinical service.</p>';
const hint='<p class="fine">Approximate road-shape guidance. ETA uses TEST road costs, with free-flow estimates where observations are absent. Not field-validated navigation.</p>';
const texts={
 ROUTE_LOST:'The route is no longer available. The hold was released. No transport was accepted.',
 HOLD_EXPIRED:'The hold expired before acceptance. Check the latest requests.',
 REQUEST_CHANGED:'Request or inventory changed. Review the updated card before continuing.',RESOURCE_IN_USE:'Reserved or occupied resources must stay functional in this TEST model.',ASSESSMENT_CHANGED:'This assessment changed in another tab. Review the refreshed version before submitting again.',FACILITY_CHANGED_REVIEW_AGAIN:'That facility no longer meets the current requirements. Refresh the options and review again.',OFFER_CHANGED:'This offer changed. The latest mission is shown.',RESOURCE_CHANGED:'This ambulance is no longer available.',OUTSIDE_ROUTING_PILOT:'Choose a road inside the outlined TEST area.',OFF_ROAD:'Choose a point closer to a mapped TEST road.',SIMULATION_NOT_READY:'Simulator unavailable. Stop and restart a fresh TEST session.',ACTUAL_ARRIVAL_REQUIRED:'Arrival has not been detected by SUMO yet.',UNREACHABLE:'No legal supported route reaches that location.'};
function showNotice(){
 const box=$('#notice');
 box.hidden=!error&&!uncertain;
 const ready=refreshed&&!busy&&online;
 const review=role==='citizen'&&!missionId
  ? 'This TEST report is unconfirmed. Nothing was resent. Review the pin before trying again.'
  : 'Review the refreshed mission below before continuing.';
 const content=uncertain?`Connection interrupted during an action. ${ready?review:'Waiting for authoritative state…'}<button id="ack" ${ready?'':'disabled'}>I reviewed the refreshed state</button>`:esc(error);
 if(content===lastNotice)return;
 lastNotice=content;
 box.innerHTML=content;
 $('#ack')?.addEventListener('click',()=>{if(!refreshed||busy||!online)return;uncertain=false;error='';render();});
}
async function write(path,body){if(!writable())return;busy=true;error='';const g=generation;render();let authoritative=false;try{const response=await fetch('/api/v6/'+path,{method:'POST',headers:{'Content-Type':'application/json','X-CityBrain-Test':'local-only','X-CityBrain-Session':state.session_id},body:JSON.stringify(body),signal:AbortSignal.timeout(8000)});const result=await response.json();if(g!==generation)return;const object=result&&typeof result==='object'&&!Array.isArray(result);if(object&&result.error==='TEST_SESSION_CHANGED'){replacementSession();return;}if(!response.ok){authoritative=response.status>=400&&response.status<500&&object&&typeof result.error==='string';throw new Error(texts[result?.error]||'That action could not be completed. Check the latest TEST state.');}if(path==='hospital'){if(!object||result.applied!==true||result.action!==body.action||!Number.isInteger(result.version))throw new Error('Unconfirmed hospital action');}else if(!object||typeof result.id!=='string'||!/^[a-f0-9]{24}$/.test(result.id)||typeof result.command!=='string'||!Array.isArray(result.coordinates)||result.coordinates.length!==2||!result.coordinates.every(Number.isFinite)||!['REPORTED','QUEUED','OFFERED','UNAVAILABLE','STARTING','EN_ROUTE','ARRIVAL_DETECTED','AT_INCIDENT','REQUESTED','NO_CAPACITY','AT_HOSPITAL','COMPLETED','FAILED'].includes(result.state)||(path==='report'&&result.report_command!==body.command)||(['action','assessment'].includes(path)&&result.id!==body.mission))throw new Error('Unconfirmed mutation response');authoritative=true;if(path==='report')missionId=result.id;await refresh();if(g===generation)return result;}catch(e){if(g!==generation)return;if(authoritative)error=e.message;else{uncertain=true;refreshed=false;await refresh();}}finally{if(g===generation){busy=false;render();}}}
function replacementSession(){sessionChanged=true;generation++;locationRequest++;closeStream();online=false;busy=false;uncertain=false;refreshed=false;error='';state=null;pin=null;confirmed=false;missionId=null;command=null;resetAssessment();view=null;fitMission=null;pointers.clear();drag=null;pinch=null;lastHTML='';lastNotice='';lastScene='';$('#fallback').replaceChildren();render();}
// Validate both transports before trusting identity or advancing the version.
// An incomplete event is not evidence that a disposable session was replaced.
function checkedSnapshot(s){
 const record=v=>v!==null&&typeof v==='object'&&!Array.isArray(v);
 if(typeof s?.session_id!=='string'||!/^[a-f0-9]{24}$/.test(s.session_id)||
    !Number.isSafeInteger(s.version)||s.version<0||!Number.isFinite(s.time)||s.time<0||
    !['STARTING','RUNNING','FAILED_SAFE'].includes(s.simulation)||
    !record(s.fleet)||!record(s.missions)||!record(s.facilities)||
    !Array.isArray(s.example)||s.example.length!==2||!s.example.every(Number.isFinite)||
    (role==='crew'&&!s.fleet[ambulance])||(role==='hospital'&&!s.facilities[facility]))
  throw new Error('Incomplete TEST state');
 return s;
}
function apply(s,lookup=null,live=false){
 if(sessionChanged||!navigator.onLine)return;
 if(state&&s.session_id!==state.session_id){replacementSession();return;}
 // A command binding is permanent in this session. A slow lookup may recover
 // a coalesced report without replacing newer live positions or the clock.
 const stale=state&&s.version<state.version;
 if(!stale){
  if(live)waitingForStream=false;
  state=s;online=!waitingForStream;scopePending=false;
  if(uncertain)refreshed=true;
 }
 if(!missionId&&command){
  const receipt=lookup===command&&s.report_mission_id;
  const match=Object.values(state.missions).find(m=>m.command===command||m.id===receipt);
  if(match)missionId=match.id;
 }
 render();draw();
}
async function readJSON(path,headers={}){
 const response=await fetch(path,{headers,cache:'no-store',signal:AbortSignal.timeout(8000)});
 if(!response.ok)throw new Error('Read unavailable');
 return response.json();
}
async function refresh(){
 const g=generation,previous=state;
 try{
  const lookup=role==='citizen'&&!missionId?command:null;
  const snapshot=await readJSON('/api/v6/state'+workspaceQuery(),lookup?{'X-CityBrain-Report-Command':lookup}:{});
  if(g===generation)apply(checkedSnapshot(snapshot),lookup);
 }catch{
  // A slow follow-up GET must release the write lock. A newer live snapshot
  // remains authoritative, otherwise wait for the stream before allowing writes.
  if(g===generation&&state===previous){online=false;render();}
 }
}
function workspaceQuery(){return '?workspace='+role+'&ambulance='+encodeURIComponent(ambulance)+'&facility='+encodeURIComponent(facility);}
addEventListener('offline',()=>{closeStream();online=false;render();draw();});
async function reconnect(){
 if(sessionChanged)return;
 if(!state)return openWorkspace();
 const g=generation;
 await refresh();
 if(g===generation)connect();
}
addEventListener('online',reconnect);
let streamTimer=null,retryDelay=1000,waitingForStream=false;
function closeStream(){
 clearTimeout(streamTimer);
 stream?.close();
 stream=null;
 retryDelay=1000;
}
function connect(){
 clearTimeout(streamTimer);
 stream?.close();
 if(sessionChanged||!navigator.onLine||!state)return;
 const g=generation,source=new EventSource('/api/v6/events'+workspaceQuery());
 stream=source;
 const current=()=>g===generation&&stream===source;
 const pause=()=>{
  waitingForStream=true;
  online=false;
  render();draw();
 };
 const retry=()=>{
  if(!current())return;
  clearTimeout(streamTimer);
  source.close();
  pause();
  streamTimer=setTimeout(()=>{if(current())connect();},retryDelay);
  retryDelay=Math.min(15000,retryDelay*2);
 };
 // The server sends a full snapshot every second even on a paused clock.
 // A silent socket can otherwise leave an expired offer actionable indefinitely.
 const watch=()=>{
  clearTimeout(streamTimer);
  streamTimer=setTimeout(retry,8000);
 };
 watch();
 source.onmessage=e=>{
  if(!current())return;
  try{
   const snapshot=checkedSnapshot(JSON.parse(e.data));
   if(snapshot.session_id===state.session_id&&snapshot.version<state.version)return;
   apply(snapshot,null,true);
   if(current()){
    retryDelay=1000;
    watch();
   }
  }catch{pause();}
 };
 source.onerror=()=>{
  if(!current())return;
  // Let Chromium retry transient failures. A refusal closes the source
  // permanently. The watchdog also bounds a stalled native reconnect.
  if(source.readyState===EventSource.CLOSED)retry();
  else pause();
 };
}
function timeline(m){const levels={OFFERED:1,UNAVAILABLE:1,STARTING:2,EN_ROUTE:3,ARRIVAL_DETECTED:4,AT_INCIDENT:5,FAILED:1};return `<ol class="timeline">${['TEST report received','Ambulance accepted','Ambulance on the way','SUMO arrival detected','Crew confirmed arrival'].map((s,i)=>`<li class="${i<(m.incident_arrival||['REQUESTED','NO_CAPACITY'].includes(m.state)?5:levels[m.state]||1)?'done':''}">${s}</li>`).join('')}</ol>`;}
function action(m,kind){write('action',{mission:m.id,action:kind,offer:m.offer?.id,ambulance});}
function mapReady(){return !!(state&&geo&&view&&!sessionChanged);}
function mapControls(){for(const id of ['recenter','zoom-in','zoom-out'])$('#'+id).disabled=!mapReady();svg?.setAttribute('aria-disabled',String(!mapReady()));}
function render(){
 mapControls();
 document.title=`CityBrain · ${role==='crew'?'Ambulance':role} TEST`;
 document.querySelectorAll('nav a').forEach(a=>a.toggleAttribute('aria-current',a.pathname===location.pathname));
 $('#connection').textContent=sessionChanged?'TEST session changed · reload needed':opening&&!state?'Connecting…':!online?'Disconnected · actions paused':state?.simulation==='FAILED_SAFE'?'Simulator stopped':`SUMO connected · ×${state?.simulation_speed||1}`;
 $('.map-tag').classList.toggle('connected',online&&state?.simulation==='RUNNING');
 $('#clock').textContent=state?`· ${state.time.toFixed(1)}s`:'';
 if(state?.simulation==='FAILED_SAFE')error=state.failure;
 let html=handle;panel.className='sheet';
 if(sessionChanged){if(lastHTML!=='SESSION_REPLACED'){panel.innerHTML=handle+'<p class="eyebrow">New disposable TEST server</p><h1>TEST session restarted.</h1><p class="muted">The previous mission was not restored. Open the fresh session to continue. No previous report or action will be replayed.</p><button id="new-session" class="primary wide">Open fresh TEST session</button>'+safety;lastHTML='SESSION_REPLACED';$('#new-session').onclick=()=>location.reload();}showNotice();return;}
 if(!state){
  panel.innerHTML=html+'<p class="eyebrow">CityBrain · TEST</p>'+(startFailed?
   '<h1>Map unavailable</h1><p class="muted">Check that the local TEST app is running. Retry to load the map and current status.</p><button id="retry-start" class="primary wide">Retry connection</button>':
   '<h1>Opening your TEST map…</h1><p class="muted">Connecting to the local simulator.</p>')+(role==='citizen'?safety:'');
  $('#retry-start')?.addEventListener('click',openWorkspace);
  return;
 }
 if(role==='hospital'&&scopePending){
  panel.innerHTML=handle+`<p class="eyebrow">Hospital · TEST</p><h1>${esc(state.facilities[facility].name)}</h1>
   <p role="status">Waiting for facility data…</p><p class="muted">Requests and availability will appear when connected.</p>`;
  showNotice();
  return;
 }
 if(role==='citizen'){
  const m=active();
  if(m){
   const heading=m.state==='COMPLETED'?'TEST journey complete':
     state.simulation==='FAILED_SAFE'?'TEST journey paused':
     m.incident_arrival?'Crew continuing care simulation':{QUEUED:'Waiting for an ambulance',NO_CAPACITY:'Crew confirmed arrival',REQUESTED:'Crew confirmed arrival',OFFERED:'Finding your ambulance',STARTING:'An ambulance accepted',EN_ROUTE:'Help is on the TEST route',ARRIVAL_DETECTED:'Ambulance reached the site',AT_INCIDENT:'Crew confirmed arrival',UNAVAILABLE:'No supported ambulance route',FAILED:'TEST journey paused'}[m.state]||'Report received';
   html+=`<p class="eyebrow">Your TEST response</p><h1>${heading}</h1>`;
   if(m.state==='EN_ROUTE'&&!m.incident_arrival)html+=`<div class="stats"><div><strong>${mins(m.remaining_eta||0)}</strong><small>Estimated arrival · simulation time</small></div><div><strong>${dist(m.remaining_distance||0)}</strong><small>Remaining</small></div></div>`;
   html+=(m.state==='QUEUED'?'<p class="muted">The TEST fleet is busy. Dispatch will check again automatically when an ambulance is released.</p>':'')+(m.state==='OFFERED'?'<p class="muted">Waiting for '+esc(state.fleet[m.offer.ambulance].name)+' to respond.</p>':'')+timeline(m)+(m.state==='UNAVAILABLE'?'<p class="warning">No eligible crew or supported route remains. Monitor can recheck changed road conditions.</p>':'')+'<p class="fine">Only this disposable local TEST session can track this report. No private receipt or real identity is stored.</p>'+safety;
  }else if(!pin){html+='<p class="eyebrow">Every second has a direction</p><h1>Where is help needed?</h1><p class="muted">Tap a road on the map to place your TEST incident pin.</p><div class="stack"><button id="locate" class="primary wide">Use my location</button><button id="example" class="secondary wide">Try the suggested TEST location</button></div>'+safety;}
  else if(!confirmed){html+='<p class="eyebrow">1 · Choose your location</p><h1>Is this the right place?</h1>'+locality+'<p class="muted">Move the pin by tapping the map. Location is not sent until you report.</p>'+button('confirm','Confirm this location')+safety;}
  else{html+='<p class="eyebrow">2 · Confirm your report</p><h1>Report a TEST accident</h1>'+locality+'<p class="muted">A synthetic road accident. We’ll offer a legal route to an available TEST ambulance.</p><div class="stack">'+button('report',busy?'Sending…':'Send TEST report')+button('change','Change location','secondary wide')+'</div>'+safety;}
 }else if(role==='crew'){
  const m=crewMission();html+=`<div class="selection"><span class="eyebrow">Crew · synthetic resource</span><select id="ambulance" aria-label="Select TEST ambulance" ${busy||uncertain||m&&['STARTING','EN_ROUTE','ARRIVAL_DETECTED'].includes(m.state)?'disabled':''}>${Object.values(state.fleet).map(a=>`<option value="${a.id}" ${a.id===ambulance?'selected':''}>${esc(a.name)}</option>`).join('')}</select></div>`;
  if(m&&['STARTING','EN_ROUTE','ARRIVAL_DETECTED'].includes(m.state))html=handle+`<p class="eyebrow">${esc(state.fleet[ambulance].name)} · TEST crew</p>`;
  if(scopePending){
   html+='<h1>Waiting for crew data…</h1><p role="status">The selected ambulance’s current assignment will appear when connected.</p>';
  }else if(!online&&state.simulation==='RUNNING'&&(!m||m.state==='OFFERED')){
   html+='<h1>Waiting for live dispatch</h1><p role="status">Checking the latest assignment. Offers may have changed.</p>';
  }else if(!m){
   const unit=state.fleet[ambulance];
   const arrived=unit?.source==='SUMO_ARRIVED_ENDPOINT';
   const stopped=state.simulation==='FAILED_SAFE';
   if(unit?.offer_route_lost)html+='<p class="warning" role="status">The offered route closed. No assignment was made. Watch for a new offer.</p>';
   const status=stopped?'Dispatch paused':arrived?'Handover complete · Ready for dispatch':'● Available';
   html+=`<span class="pill">${status}</span>
    <h1 style="margin-top:16px">${stopped?'Simulator stopped':'Ready when needed.'}</h1>
    <p class="muted">${stopped?'Restart a fresh TEST session to receive offers.':'New offers appear here automatically.'}</p>
    <p class="fine">${arrived?'Last confirmed SUMO arrival · Hospital':'Staged TEST position'} · ${esc(unit?.name)}</p>`;
  }
  else if(m.state==='OFFERED'){
   const r=m.offer.route;html+=`<p class="eyebrow">New incident offer</p><h1>A TEST accident nearby</h1><div class="stats"><div><strong>${mins(r.eta_seconds)}</strong><small>Estimated journey</small></div><div><strong>${dist(r.components.reduce((n,c)=>n+c.distance_m,0))}</strong><small>Legal road route</small></div></div><p class="muted">${esc(m.reason)}</p><div class="row">${button('decline','Decline','secondary')}${button('accept','Accept & navigate','primary')}</div><p class="fine">Offer expires in <span id="offer-seconds"></span> simulation seconds. Declines and timeouts try another available resource.</p>`;
  }else if(['STARTING','EN_ROUTE'].includes(m.state)){
   panel.classList.add('navigation');html=handle+`<p class="eyebrow">${esc(state.fleet[ambulance].name)} · Approximate maneuver</p><div class="maneuver">${esc(m.instruction||'Verifying the route in SUMO…')}</div><div class="stats"><div><strong>${mins(m.remaining_eta??m.route.eta_seconds)}</strong><small>Estimated · simulation time</small></div><div><strong>${dist(m.remaining_distance??m.route.components.reduce((n,c)=>n+c.distance_m,0))}</strong><small>Remaining</small></div></div><div class="destination">◉ ${esc(m.transport?.name||'Reported TEST incident')}</div>${guidance(m)}<div class="nav-meta"><span>${state.fleet[ambulance].source==='ACTUAL_SUMO'?'Actual SUMO · '+state.fleet[ambulance].measured_at.toFixed(1)+'s':'Awaiting actual position'}</span><span>${m.route_verified?'Route read-back verified':'Starting SUMO vehicle'}</span></div><p class="fine">TEST guidance, not field-validated. Free-flow estimates where unobserved; ${state.corridor?.enabled?'Simulated priority only.':'Normal signals.'}</p>`;
  }else if(m.state==='REQUESTED'){
   html+='<span class="pill">Capacity held · awaiting response</span><h1>'+esc(m.transport.name)+'</h1><p class="muted">Best eligible match by estimated travel and intake time. The hospital has been notified. Navigation starts on acceptance.</p>'+(m.last_outcome?'<p class="warning">Previous hold ended. Another eligible facility was contacted.</p>':'')+'<p class="fine">Travel '+mins(m.transport.eta)+' · Estimated intake '+mins(m.transport.handover_estimate)+' · Hold until '+Math.floor(m.transport.expires)+'s</p>'+button('cancel-hold','Cancel hold & review','secondary wide');
  }else if(m.state==='NO_CAPACITY'){
   html+='<h1>No suitable facility yet</h1><p class="muted">No active hold. Check for updated availability or review confirmed needs.</p>'+button('retry-hold','Check again')+button('edit-assessment','Review observations','secondary wide');
  }else if(m.state==='AT_HOSPITAL'){
   html+='<span class="pill">Arrival confirmed</span><h1>Waiting for handover</h1><p class="muted">'+esc(m.transport.name)+' must confirm preparation and handover to release this ambulance.</p>';
  }else if(m.state==='ARRIVAL_DETECTED'&&m.leg==='hospital'){
   html+='<p class="eyebrow">Actual SUMO arrival</p><h1>'+esc(m.transport.name)+'</h1>'+button('hospital-arrive','Confirm hospital arrival')+hint;
  }else if(m.state==='ARRIVAL_DETECTED'){html+='<p class="eyebrow">Actual SUMO arrival</p><h1>You’ve reached the TEST site.</h1><p class="muted">The simulator emitted an arrival event after verified route execution. Confirm that the crew is at the incident.</p>'+button('arrive','Confirm incident arrival')+hint;}
  else if(m.state==='AT_INCIDENT'){if(['REVIEW','MATCHED'].includes(m.assessment?.phase))html=handle+`<p class="eyebrow">${esc(state.fleet[ambulance].name)} · Confirmed TEST incident</p>`;else html+='<span class="pill">✓ Arrival confirmed</span><h1 style="margin-top:17px">At the TEST incident.</h1><p class="muted">The ambulance remains reserved here. Record anonymous TEST observations below.</p>';html+=assessmentHTML(m,state,writable());}
  else{html+='<h1>Navigation paused</h1><p class="muted">Stop and restart a fresh TEST session. No further movement or arrival is inferred.</p>';}
 }else if(role==='control'){
  html+=monitor(state,monitored()?.id,{esc,dist,mins,button});
 }else html+=hospitalHTML(state,facility,{esc,mins,button,online,canWrite:writable()});
 // Keep the active offer controls mounted across countdown ticks. The offer ID
 // still participates in the render key so a replacement rebinds the actions.
 function updateCountdown(){
  const clock=$('#offer-seconds'),offer=crewMission()?.offer;
  if(clock&&offer)clock.textContent=String(Math.max(0,Math.ceil(offer.expires-state.time)));
 }
 const previous=$('#ambulance');
 const assigned=crewMission();
 const assessmentRevision=role==='crew'?assigned?.assessment?.revision:null;
 // Keep the caret on clock ticks only. A peer revision, disconnect or
 // transport transition must replace even a focused observation editor.
 const editor=role==='crew'&&assigned?.state==='AT_INCIDENT'&&writable()
  ?assigned.id+'|'+(assessmentRevision||0):null;
 const typing=editor&&editor===draftBinding&&panel.contains(document.activeElement)
  &&document.activeElement.tagName==='TEXTAREA';
 if(state.simulation!=='FAILED_SAFE'&&(panelPresses.size||typing))return;
 // Arrival confirmation and preparation can change the other tab's action
 // revision without changing its labels. Rebind only the displayed requests.
 const requests=role==='hospital'?Object.values(state.missions).filter(m=>m.transport?.facility===facility&&m.state!=='COMPLETED'):
  role==='crew'&&assigned?.transport?[assigned]:[];
 const bindings=requests.map(m=>[m.id,m.transport.ticket,m.transport.revision]);
 // Even an identical report in the same clock tick invalidates the old editor.
 const ledger=role==='hospital'?state.facilities[facility].revision:null;
 const key=JSON.stringify([active()?.id||assigned?.id,assigned?.offer?.id,bindings,ledger,assessmentRevision])+'|'+html;
 if(lastHTML===key){updateCountdown();showNotice();return;}
 const focused=document.activeElement,focusSelector=focused===previous?'#ambulance':focused?.id=="crew-review"?'#crew-review':focused?.dataset.requirement?`[data-requirement="${focused.dataset.requirement}"][data-patient="${focused.dataset.patient}"]`:null;
 const inventory=$('#inventory');
 // FormData omits disabled fields. Read the open editor directly so a
 // disconnect cannot erase free counts or turn every checkbox off.
 const draft=inventory?.open&&!busy&&state.simulation==='RUNNING'
  ?new Map([...inventory.querySelectorAll('input')].map(el=>[el.name,el.type==='checkbox'?el.checked:el.value]))
  :null;
 const revision=$('#resources')?.dataset.revision;
 draftBinding=editor;lastHTML=key;panel.innerHTML=html;updateCountdown();const stage=role==='crew'&&crewMission()?.state==='AT_INCIDENT'?crewMission().id+'|'+(crewMission().assessment?.phase||'DRAFT')+'|'+(crewMission().assessment?.selected?.id||''):'';if(stage!==assessmentStage){assessmentStage=stage;panel.scrollTop=0;}showNotice();
 $('#example')?.addEventListener('click',()=>{locationRequest++;pin=[...state.example];confirmed=false;error='';render();draw();focus(pin);});
 $('#confirm')?.addEventListener('click',()=>{locationRequest++;confirmed=true;render();});$('#change')?.addEventListener('click',()=>{if(!writable())return;locationRequest++;pin=null;confirmed=false;command=null;error='';render();focus(state.example);});
 $('#report')?.addEventListener('click',()=>{command??=crypto.randomUUID();write('report',{command,coordinates:pin,confirmed:true});});
 $('#locate')?.addEventListener('click',locate);
 $('#ambulance')?.addEventListener('change',e=>{
  if(ambulance===e.target.value)return;
  ambulance=e.target.value;generation++;closeStream();resetAssessment();
  // Another crew's snapshot omits this ambulance's assessment and transport.
  // Keep the roster and session fence, but wait for a scoped read before rendering a mission.
  state={...state,missions:{}};
  scopePending=true;follow=true;fitMission=null;online=false;error='';lastHTML='';
  render();draw();reconnect();
 });
 if(role==='control')for(const item of Object.values(state.missions)){
  const retry=document.getElementById('retry-'+item.id);
  if(retry)retry.onclick=()=>write('action',{action:'RECHECK',mission:item.id,revision:item.retry_revision});
 }
 panel.querySelectorAll('[data-mission]').forEach(el=>el.onclick=()=>{selected=el.dataset.mission;fitMission=null;render();draw();});
 const m=crewMission();$('#accept')?.addEventListener('click',()=>action(m,'ACCEPT'));$('#decline')?.addEventListener('click',()=>action(m,'DECLINE'));$('#arrive')?.addEventListener('click',()=>action(m,'CONFIRM_ARRIVAL'));
 if(role==='hospital'){
  bindHospital(state,facility,write,id=>{
   if(!writable()||facility===id)return;
   facility=id;generation++;closeStream();
   // Retain the session fence and map directory, never the previous facility's
   // vehicle or request data while the new read is pending or disconnected.
   state={...state,missions:{},fleet:{}};
   scopePending=true;online=false;error='';fitMission=null;lastHTML='';
   render();focus(state.facilities[id].position.coordinates);reconnect();
  });
  const form=$('#resources');
  form.dataset.revision=state.facilities[facility].revision;
  if(draft&&revision===form.dataset.revision){
   $('#inventory').open=true;
   for(const el of form.querySelectorAll('input')){
    if(!draft.has(el.name))continue;
    if(el.type==='checkbox')el.checked=draft.get(el.name);
    else el.value=draft.get(el.name);
   }
   if(focused?.name)form.elements.namedItem(focused.name)?.focus({preventScroll:true});
  }else if(draft&&revision!==form.dataset.revision){error='Inventory changed. Review the latest free units before reporting again.';showNotice();}
 }
 $('#cancel-hold')?.addEventListener('click',()=>decide(write,m,'CANCEL'));
 $('#hospital-arrive')?.addEventListener('click',()=>decide(write,m,'CONFIRM_HOSPITAL'));
 if(role==='crew')bindAssessment(m,{send:write,render,focus,canWrite:writable});if(focusSelector)$(focusSelector)?.focus({preventScroll:true});
}
function locate(){
 if(!mapReady())return;
 if(!navigator.geolocation){error='Location is unavailable. Tap the map instead.';return render();}
 if(!confirm('Use your device location once for this local TEST pin? Nothing is sent until you report.'))return;
 const g=generation,request=++locationRequest;
 const current=()=>g===generation&&request===locationRequest&&!active()&&!confirmed;
 navigator.geolocation.getCurrentPosition(({coords})=>{
  if(!current())return;
  const {longitude:x,latitude:y}=coords;
  const [west,south,east,north]=geo.bounds;
  // Never center a blank map on an unsupported device fix or substitute a pin.
  // The server still checks road proximity and directed reachability on submission.
  if(!(x>=west&&x<=east&&y>=south&&y<=north)){
   error='Your location is outside the TEST area. Tap a mapped road or try the suggested location. No report was sent.';
   render();focus(state.example);return;
  }
  selectPin([x,y]);if(pin)focus(pin);
 },()=>{
  if(!current())return;
  error='Location could not be read. Tap a supported TEST road instead.';render();
 },{enableHighAccuracy:true,timeout:10000,maximumAge:0});
}
function selectPin(p){if(!mapReady())return;if(role!=='citizen'||active()||busy||uncertain)return;locationRequest++;pin=p;confirmed=false;command=null;error='';render();draw();}
function padding(){
 // Fit the visible part of the map, including compact landscape and device insets.
 const sheet=panel.getBoundingClientRect(),tools=$('.map-tools').getBoundingClientRect();
 const right=innerWidth-tools.left+23;
 if(innerWidth>650||matchMedia('(min-width:530px) and (max-height:560px)').matches){
  return {left:sheet.right+30,right,top:$('.top').getBoundingClientRect().bottom+35,
          bottom:innerHeight-$('.map-footer').getBoundingClientRect().top+32};
 }
 return {left:32,right,top:$('.map-tag').getBoundingClientRect().bottom+24,
         bottom:innerHeight-sheet.top+26};
}
// Fit the unobstructed map rectangle; roads, routes and actual markers use
// this single Mercator projection. Camera changes never invent vehicle poses.
function camera(points,maxZoom=16){const pad=padding(),w=innerWidth,h=innerHeight;const xy=points.map(p=>[(p[0]+180)/360,(1-Math.log(Math.tan(p[1]*Math.PI/180)+1/Math.cos(p[1]*Math.PI/180))/Math.PI)/2]);const xs=xy.map(p=>p[0]),ys=xy.map(p=>p[1]);const lo=[Math.min(...xs),Math.min(...ys)],hi=[Math.max(...xs),Math.max(...ys)];const scale=Math.min(512*2**maxZoom,Math.max(1,w-pad.left-pad.right)/Math.max(hi[0]-lo[0],1e-12),Math.max(1,h-pad.top-pad.bottom)/Math.max(hi[1]-lo[1],1e-12));const x=(lo[0]+hi[0])/2+(pad.right-pad.left)/2/scale,y=(lo[1]+hi[1])/2+(pad.bottom-pad.top)/2/scale;return {center:[x*360-180,Math.atan(Math.sinh(Math.PI*(1-2*y)))*180/Math.PI],zoom:Math.log2(scale/512),padding:0};}
function focus(p){if(!state||!geo||sessionChanged)return;view=camera([p],15.7);draw();}
function fit(points){if(points.length)view=camera(points,15.7);}
function features(){
 let m=role==='crew'?crewMission():role==='citizen'?active():role==='control'?monitored():incoming();
 if(role==='crew'&&!online&&m?.state==='OFFERED')m=null;
 const route=state.simulation==='FAILED_SAFE'||(role==='citizen'&&m?.incident_arrival)||m?.state==='REQUESTED'?null:m?.route||m?.offer?.route;const points=[];if(role==='citizen'){if(m)points.push({id:'incident',p:m.coordinates,type:'incident',label:'Reported TEST incident'});else if(pin)points.push({id:'pin',p:pin,type:'incident',label:'Selected TEST incident'});if(m?.ambulance&&!m.incident_arrival){const a=state.fleet[m.ambulance];points.push({id:a.id,p:a.position.coordinates,type:'ambulance',label:a.name});}}
 else{for(const a of Object.values(state?.fleet||{}))if(role!=='crew'||a.id===ambulance)points.push({id:a.id,p:a.position.coordinates,type:'ambulance',label:a.name});if(m)points.unshift({id:'incident',p:m.coordinates,type:'incident',label:'Reported TEST incident'});}
 if(role==='crew'&&m?.state==='AT_INCIDENT')for(const f of m.assessment?.recommendations?.candidates||[])points.push({id:f.id,p:f.position.coordinates,type:'hospital',label:f.name});
 const dest=role==='hospital'?state.facilities[facility]:m?.transport?state.facilities[m.transport.facility]:role==='control'&&m?.leg==='hospital'?Object.values(state.facilities).find(f=>f.position.edge===m.end.edge&&f.position.fraction===m.end.fraction):null;
 if(dest)points.push({id:dest.id,p:dest.position.coordinates,type:'hospital',label:dest.name});
 if(state.corridor&&(role==='control'||role==='crew'&&m?.junction))points.unshift({id:'signal',p:state.corridor.coordinates,type:'signal',label:'Reviewed SUMO junction'});
 return {m,route,points};}
function world(p){return [(p[0]+180)/360,(1-Math.log(Math.tan(p[1]*Math.PI/180)+1/Math.cos(p[1]*Math.PI/180))/Math.PI)/2];}
function inverse(p){return [p[0]*360-180,Math.atan(Math.sinh(Math.PI*(1-2*p[1])))*180/Math.PI];}
function project(p){const c=world(view.center),a=world(p),scale=512*2**view.zoom;return [innerWidth/2+(a[0]-c[0])*scale,innerHeight/2+(a[1]-c[1])*scale];}
function unproject(x,y){const c=world(view.center),scale=512*2**view.zoom;return inverse([c[0]+(x-innerWidth/2)/scale,c[1]+(y-innerHeight/2)/scale]);}
function draw(){if(!state||!geo||!view)return;const {m,route,points}=features();
 const fitKey=[m?.id,m?.leg,m?.transport?.ticket,m?.changed_at,facility,panel.classList.contains('navigation')].join('|');
 // Fit the selected idle crew once, including on return from a mission.
 // Clock updates must leave a manually panned or zoomed map alone.
 if(role==='crew'&&!m&&state.fleet[ambulance]){
  const idleKey='idle|'+ambulance;
  if(fitMission!==idleKey){view=camera([state.fleet[ambulance].position.coordinates],15.7);fitMission=idleKey;}
 }else if(fitMission!==fitKey&&(route||['hospital','control'].includes(role)||m?.transport)){
  fit([...(route?.geometry.flatMap(g=>g.coordinates)||[]),...points.map(x=>x.p)]);fitMission=fitKey;
 }
 if(role==='crew'&&m?.state==='EN_ROUTE'&&follow){const p=state.fleet[ambulance].position.coordinates,[x,y]=project(p),pad=padding();if(x<pad.left-8||x>innerWidth-pad.right+8||y<pad.top-8||y>innerHeight-pad.bottom+8){
   const end=m.end.coordinates;
   view=camera([p,end],view.zoom);
  }}
 const scene=JSON.stringify([view,route?.geometry,points,dark,innerWidth,innerHeight]);if(scene===lastScene)return;lastScene=scene;
 const svg=$('#fallback'),w=innerWidth,h=innerHeight,b=geo.bounds;svg.setAttribute('viewBox',`0 0 ${w} ${h}`);
 const path=ps=>ps.map((p,i)=>(i?'L':'M')+project(p).map(v=>v.toFixed(2)).join(',')).join(' ');const roads=Object.values(geo.roads).map(r=>`<path d="${path(r.coordinates)}"/>`).join('');const lines=route?.geometry.map(g=>`<path d="${path(g.coordinates)}"/>`).join('')||'';
 svg.innerHTML=`<g fill="none" stroke="${dark?'#405b68':'#d4e0da'}" stroke-width="7" stroke-linejoin="round">${roads}</g><g fill="none" stroke="${dark?'#7f9aa8':'#fff'}" stroke-width="3" stroke-linejoin="round">${roads}</g><path d="${path([[b[0],b[1]],[b[2],b[1]],[b[2],b[3]],[b[0],b[3]],[b[0],b[1]]])}" fill="none" stroke="#609a9f" stroke-width="2" stroke-dasharray="5 5"/><g fill="none" stroke="${dark?'#153e61':'#c7defe'}" stroke-width="10" stroke-linejoin="round" stroke-linecap="round">${lines}</g><g fill="none" stroke="#0876f8" stroke-width="5" stroke-linejoin="round" stroke-linecap="round">${lines}</g>${points.map(i=>{const [x,y]=project(i.p);return `<g role="img" aria-label="${esc(i.label)}" transform="translate(${x.toFixed(2)},${y.toFixed(2)})"><circle r="${i.type==='incident'&&m?.state==='REQUESTED'?22:16}" fill="${i.type==='ambulance'?'#0869e1':i.type==='hospital'?'#0c6473':i.type==='signal'?'#273948':'#be3449'}" stroke="white" stroke-width="3"/>${i.type==='signal'?'<text text-anchor="middle" y="5" fill="white" font-size="14" font-weight="800">S</text>':i.type==='hospital'?'<text text-anchor="middle" y="5" fill="white" font-size="14" font-weight="800">H</text>':i.type==='ambulance'?'<path d="M-6,0H6M0,-6V6" stroke="white" stroke-width="3"/>':'<circle r="4" fill="white"/>'}</g>`;}).join('')}`;
}
function initMap(){if(!state||sessionChanged)return;view=camera([state.example],15.7);$('#map').hidden=true;$('#fallback').removeAttribute('hidden');$('#renderer').textContent='· offline 2D map';mapControls();draw();}
const svg=$('#fallback'),pointers=new Map();let drag=null,pinch=null;
function zoomAt(level,x,y,anchor=null){if(!mapReady())return;anchor??=unproject(x,y);const p=world(anchor);view.zoom=Math.max(12,Math.min(19,level));const scale=512*2**view.zoom;view.center=inverse([p[0]-(x-innerWidth/2)/scale,p[1]-(y-innerHeight/2)/scale]);draw();}
function mapCenter(){const p=padding();return [(innerWidth+p.left-p.right)/2,(innerHeight+p.top-p.bottom)/2];}
function startDrag(id,point,moved=false){if(!mapReady())return;drag={id,x:point.x,y:point.y,center:world(view.center),moved};}
svg.addEventListener('pointerdown',e=>{if(!mapReady())return;if(e.button!==0)return;pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});svg.setPointerCapture(e.pointerId);if(pointers.size===1)startDrag(e.pointerId,pointers.get(e.pointerId));else if(pointers.size===2){const [a,b]=[...pointers.values()],x=(a.x+b.x)/2,y=(a.y+b.y)/2;pinch={distance:Math.max(1,Math.hypot(a.x-b.x,a.y-b.y)),zoom:view.zoom,anchor:unproject(x,y)};drag=null;}});
svg.addEventListener('pointermove',e=>{if(!mapReady())return;if(!pointers.has(e.pointerId))return;pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});if(pinch&&pointers.size>=2){const [a,b]=[...pointers.values()];follow=false;zoomAt(pinch.zoom+Math.log2(Math.max(1,Math.hypot(a.x-b.x,a.y-b.y))/pinch.distance),(a.x+b.x)/2,(a.y+b.y)/2,pinch.anchor);}else if(drag&&drag.id===e.pointerId){const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(Math.hypot(dx,dy)>6)drag.moved=true;if(drag.moved){follow=false;const scale=512*2**view.zoom;view.center=inverse([drag.center[0]-dx/scale,drag.center[1]-dy/scale]);draw();}}});
function releasePointer(e,cancel=false){if(!mapReady())return;if(!pointers.has(e.pointerId))return;pointers.delete(e.pointerId);if(pinch){pinch=null;drag=null;const remaining=[...pointers.entries()][0];if(remaining)startDrag(remaining[0],remaining[1],true);return;}if(drag?.id!==e.pointerId)return;const clicked=!drag.moved&&!cancel;drag=null;if(clicked)selectPin(unproject(e.clientX,e.clientY));}
svg.addEventListener('pointerup',e=>releasePointer(e));svg.addEventListener('pointercancel',e=>releasePointer(e,true));
svg.addEventListener('wheel',e=>{if(!mapReady())return;e.preventDefault();follow=false;const delta=e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?innerHeight:1);zoomAt(view.zoom-Math.max(-400,Math.min(400,delta))*.0025,e.clientX,e.clientY);},{passive:false});
svg.addEventListener('keydown',e=>{if(!mapReady())return;const step=50,delta={ArrowLeft:[step,0],ArrowRight:[-step,0],ArrowUp:[0,step],ArrowDown:[0,-step]}[e.key];if(delta){e.preventDefault();follow=false;const c=world(view.center),scale=512*2**view.zoom;view.center=inverse([c[0]-delta[0]/scale,c[1]-delta[1]/scale]);draw();}else if(['+','=','-'].includes(e.key)){e.preventDefault();follow=false;zoomAt(view.zoom+(e.key==='-'?-1:1),...mapCenter());}});
$('#recenter').onclick=()=>{if(!mapReady())return;follow=true;const {points,route}=features();if(role==='crew'&&state.fleet[ambulance])focus(state.fleet[ambulance].position.coordinates);else if(role==='hospital'||route){fit([...(route?.geometry.flatMap(g=>g.coordinates)||[]),...points.map(x=>x.p)]);draw();}else focus(pin||state.example);};$('#zoom-in').onclick=()=>{if(mapReady())zoomAt(view.zoom+1,...mapCenter());};$('#zoom-out').onclick=()=>{if(mapReady())zoomAt(view.zoom-1,...mapCenter());};
addEventListener('resize',()=>{if(state&&geo){const {route,points}=features();if(follow)fit([...(route?.geometry.flatMap(g=>g.coordinates)||[]),...points.map(i=>i.p)]);draw();}});document.addEventListener('visibilitychange',()=>{if(!document.hidden)draw();});
async function openWorkspace(){
 if(opening||sessionChanged||state)return;
 const g=generation;
 opening=true;startFailed=false;render();
 try{
  const roads=await readJSON('/api/v6/geography');
  if(g!==generation)return;
  if(!Array.isArray(roads?.bounds)||roads.bounds.length!==4||!roads.bounds.every(Number.isFinite)||
     !roads.roads||!Object.keys(roads.roads).length)throw new Error('Incomplete TEST map');
  geo=roads;
  await refresh();
  if(g!==generation)return;
  if(!state)throw new Error('Initial state unavailable');
  initMap();
  connect();
 }catch{
  if(g!==generation)return;
  state=null;geo=null;view=null;online=false;startFailed=true;
  lastHTML='';lastScene='';svg.replaceChildren();
 }finally{
  if(g===generation){opening=false;render();}
 }
}
addEventListener('pagehide',()=>{
 panelPresses.clear();generation++;locationRequest++;closeStream();opening=false;online=false;
 pointers.clear();drag=null;pinch=null;view=null;fitMission=null;missionId=null;command=null;
 resetAssessment();pin=null;confirmed=false;state=null;geo=null;panel.replaceChildren();
 lastHTML='';lastScene='';svg.replaceChildren();
 if(busy)uncertain=true;
 busy=false;refreshed=false;error='';lastNotice='';
 $('#notice').hidden=true;$('#notice').replaceChildren();
});
addEventListener('pageshow',e=>{if(e.persisted){if(sessionChanged)render();else openWorkspace();}});
await openWorkspace();
