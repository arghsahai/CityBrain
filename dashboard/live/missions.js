'use strict';
const missionProgress=document.createElement('p');missionProgress.id='mission-progress';missionProgress.hidden=true;missionProgress.setAttribute('role','status');missionProgress.setAttribute('aria-live','polite');document.getElementById('mission-panel').querySelector('p').after(missionProgress);
let missionRows=[],missionFleet=[], selectedMission=null,missionBusy=false,missionRequest=0,missionOperation=0;
async function missionRefresh(){
 if(!['operator','crew'].includes(role))return;
 const requestToken=token,requestNumber=++missionRequest;const data=await api('missions');if(requestNumber!==missionRequest||token!==requestToken||!['operator','crew'].includes(role))return;missionRows=data.missions;missionFleet=data.fleet;
 document.getElementById('crew-admin').hidden=role!=='operator';
 document.getElementById('crew-list').textContent=role==='operator'?JSON.stringify(data.crew,null,2):'';
 for(const e of document.querySelectorAll('[data-operator-only]'))e.hidden=role!=='operator';
 document.getElementById('fleet-id').readOnly=role==='crew';
 if(role==='crew')document.getElementById('fleet-id').value=data.crew.ambulance_id;
 const choice=document.getElementById('mission-choice'),previous=choice.value;choice.replaceChildren();
 for(const m of missionRows)choice.add(new Option(m.id.slice(0,8)+' · '+m.state,m.id));
 if(missionRows.some(m=>m.id===previous))choice.value=previous;
 selectedMission=missionRows.find(m=>m.id===choice.value);
 document.getElementById('mission-state').textContent=selectedMission?selectedMission.state:'No active TEST mission';
 document.getElementById('mission-recovery').textContent=data.recovery?'Previous TEST assignment data unavailable. Sharing stopped; resource unavailable. Ask the operator to recover missing resources, then explicitly report fresh manual TEST position and availability.':selectedMission?.recovery&&!['COMPLETED','CANCELLED'].includes(selectedMission.state)?'Retained TEST data unavailable. Navigation blocked. Ask the operator to cancel this mission and explicitly recover the TEST resource.':'';
 document.getElementById('mission-detail').textContent=selectedMission?JSON.stringify(selectedMission,null,2):'';
 document.getElementById('mission-panel').hidden=false;
 renderDriverGuidance();if(typeof renderWorkspace==='function')renderWorkspace();
 if(state&&(role==='crew'||selectedMission?.recommendation)){state={...state,recommendation:selectedMission?.recommendation||null,ambulance:data.fleet.find(a=>a.id===(selectedMission?.ambulance_id||data.crew?.ambulance_id))||null};render();}
}
async function missionAction(action){
 if(!selectedMission)return say('Select a TEST mission');
 const body={id:selectedMission.id,action,incident_edge:document.getElementById('mission-incident-edge').value||undefined,
 ambulance_id:document.getElementById('fleet-id').value,hospital_id:document.getElementById('mission-hospital').value,
 qualified:document.getElementById('crew-qualified').checked,confirmed:document.getElementById('crew-confirmed').checked,
 recommendation_id:selectedMission.recommendation?.id};
 if(action==='ASSESS')body.assessment={patient_count:Number(document.getElementById('patient-count').value),icu:document.getElementById('crew-icu').checked,trauma:document.getElementById('crew-trauma').checked,qualified:body.qualified,urgency:document.getElementById('crew-urgency').value,transport_required:document.getElementById('crew-transport').checked,required_capabilities:[...(document.getElementById('crew-oxygen').checked?['OXYGEN']:[]),...(document.getElementById('crew-isolation').checked?['ISOLATION']:[])],logistics:document.getElementById('crew-logistics').value?[document.getElementById('crew-logistics').value]:[]};
 const result=await api('mission-action',body);say('TEST mission '+result.state);await missionRefresh();
}
// Selection is a read: keep it current while an earlier mutation remains locked.
document.getElementById('mission-choice').onchange=()=>{void act(missionRefresh);};
for(const b of document.querySelectorAll('[data-mission]'))b.onclick=()=>missionWrite(()=>missionAction(b.dataset.mission));
document.getElementById('mission-refresh').onclick=()=>missionWrite(missionRefresh);
async function fleetParticipation(available){
 await api('fleet',{id:document.getElementById('fleet-id').value,available,coordinates:pointInput(),edge:document.getElementById('mission-edge').value||undefined});say('Saved MANUAL_TEST ambulance participation');await missionRefresh();
}
document.getElementById('fleet-save').onclick=()=>missionWrite(()=>fleetParticipation(true));
document.getElementById('fleet-unavailable').onclick=()=>missionWrite(()=>fleetParticipation(false));
document.getElementById('crew-enroll').onclick=()=>missionWrite(async()=>{
 const requestToken=token;
 clearIssuedCredential();
 const result=await api('crew-enroll',{crew_id:document.getElementById('crew-id').value,ambulance_id:document.getElementById('crew-ambulance').value});
 if(token===requestToken&&role==='operator'){document.getElementById('crew-issued-token').value=result.token;say('TEST crew enrolled for 12 hours. Share the credential privately, then clear it.');}
});
document.getElementById('crew-revoke').onclick=()=>missionWrite(async()=>{await api('crew-revoke',{crew_id:document.getElementById('crew-id').value});clearIssuedCredential();say('TEST crew credential revoked.');});
function clearIssuedCredential(){document.getElementById('crew-issued-token').value='';document.getElementById('crew-issued-token').type='password';document.getElementById('crew-show-token').textContent='Show issued credential';}
document.getElementById('crew-show-token').onclick=()=>{const field=document.getElementById('crew-issued-token');field.type=field.type==='password'?'text':'password';document.getElementById('crew-show-token').textContent=field.type==='password'?'Show issued credential':'Hide issued credential';};
document.getElementById('crew-clear-token').onclick=clearIssuedCredential;
document.getElementById('mission-position').onclick=()=>missionWrite(async()=>{await api('mission-position',{id:selectedMission?.id,coordinates:pointInput(),edge:document.getElementById('mission-edge').value||undefined});await missionRefresh();});
document.getElementById('mission-route').onclick=()=>missionWrite(async()=>{await api('mission-route',{id:selectedMission?.id,incident_edge:document.getElementById('mission-incident-edge').value||undefined});await missionRefresh();});
document.getElementById('mission-rank').onclick=()=>missionWrite(async()=>{const rows=await api('mission-rank',{id:selectedMission?.id,incident_edge:document.getElementById('mission-incident-edge').value||undefined});document.getElementById('fleet-ranking').textContent=JSON.stringify(rows,null,2);});


function clearMissionView(){missionProgress.hidden=true;missionProgress.textContent='';missionRequest++;missionOperation++;missionBusy=false;void stopGPS();if(window.speechSynthesis)window.speechSynthesis.cancel();document.getElementById("driver-steps").replaceChildren();document.getElementById("hospital-candidates").replaceChildren();document.getElementById('transport-status').textContent='';document.getElementById('mission-recovery').textContent='';missionRows=[];missionFleet=[];selectedMission=null;document.getElementById("mission-panel").hidden=true;document.getElementById("crew-admin").hidden=true;clearIssuedCredential();document.getElementById("crew-list").textContent="";document.getElementById("mission-detail").textContent="";document.getElementById("fleet-ranking").textContent="";}

document.getElementById('hospital-rank').onclick=()=>missionWrite(async()=>{
 const requestToken=token,key=selectedMission?.id;
 const rows=await api('mission-hospitals',{id:key});
 if(token!==requestToken||selectedMission?.id!==key)return;
 const list=document.getElementById('hospital-candidates');list.replaceChildren();
 if(!rows.length)list.textContent='No fresh suitable reachable TEST hospitals. Ask authorized staff to update availability.';
 for(const row of rows){const box=document.createElement('div');box.className='item';
 const text=document.createElement('p');text.textContent=row.name+' · '+Math.ceil(row.eta_seconds/60)+' min estimated · '+Math.round(row.distance_m)+' m · fresh staff report '+row.status_updated_at;
 const button=document.createElement('button');button.textContent='Select '+row.name;button.onclick=()=>{document.getElementById('mission-hospital').value=row.id;say('Selected TEST facility. Qualified confirmation still required.');};box.append(text,button);list.append(box);}
});

function renderDriverGuidance(){
 document.getElementById('mission-refresh').disabled=missionBusy;
 const waiting=missionBusy&&['operator','crew'].includes(role),message=waiting?'Waiting for TEST server confirmation. Mission changes stay locked; '+(role==='crew'?'GPS stop and Sign out remain available.':'Sign out remains available.'):'';missionProgress.hidden=!waiting;if(missionProgress.textContent!==message)missionProgress.textContent=message;
 if(gpsSession&&(gpsSession.mission!==selectedMission?.id||selectedMission?.recovery||Date.now()/1000>gpsSession.expires))stopGPS();
 const m=selectedMission,g=m?.guidance,r=m?.recommendation;
 document.getElementById('driver-edit-position').hidden=!m?.ambulance_id||!!m.recovery||['COMPLETED','CANCELLED'].includes(m.state);
 document.getElementById('transport-status').textContent=(m?.transport_requests||[]).map(t=>t.hospital_id+' · '+t.state+(t.closed?' · closed':'')+' · '+t.updated_at).join(' | ');
 if(m?.state!=='ASSESSED')document.getElementById('hospital-candidates').replaceChildren();
 document.getElementById('gps-start').hidden=role!=='crew';document.getElementById('gps-stop').hidden=role!=='crew';
 const next={REPORTED:'Await operator verification',VERIFIED:'Await ambulance assignment',ASSIGNED:r?.status==='APPROVED'?'Start the approved incident leg':'Request a route and await operator approval',EN_ROUTE_TO_INCIDENT:'Follow the reviewed route; explicitly confirm arrival',AT_INCIDENT:'Enter a qualified structured TEST assessment',ASSESSED:'Find suitable hospitals and confirm the destination',HOSPITAL_CONFIRMED:r?.status==='APPROVED'?'Start the approved hospital leg':'Request a hospital route and await operator approval',EN_ROUTE_TO_HOSPITAL:'Continue to the confirmed hospital; explicitly confirm arrival',COMPLETED:'TEST mission completed',CANCELLED:'TEST mission cancelled'};
 document.getElementById('driver-next').textContent=m?.recovery&&!['COMPLETED','CANCELLED'].includes(m.state)?'Retained TEST data unavailable. Await operator cancellation/recovery; no arrival or fresh availability is inferred.':m?.state?.startsWith('EN_ROUTE')&&r?.status==='PENDING_OPERATOR_REVIEW'?'Route changed. Await operator review of this TEST route.':g?.position_stale?'Location signal stale. Obtain a fresh fix or explicitly update manual TEST position.':m?(next[m.state]||m.state):'Await a TEST assignment';
 document.getElementById('driver-destination').textContent=g?'Destination: '+g.destination+' · '+g.leg+' leg':'';
 document.getElementById('driver-metrics').textContent=g?.usable?Math.round(g.distance_m)+' m remaining · '+Math.ceil(g.eta_seconds/60)+' min estimated · '+g.route_status:'No usable active route. Request review or updated availability.';
 document.getElementById('driver-position').textContent=g?.position?g.position_source+' · '+g.position.coordinates.join(', ')+' · updated '+g.position_updated_at+(g.position_stale?' · LOST SIGNAL / STALE':''):'No current TEST position';
 document.getElementById('driver-reason').textContent=[g?.decision,g?.reason,g?.off_route_event?.detected?'Off previous route: reassessed from manual position; review current route.':''].filter(Boolean).join(' · ');
 const steps=document.getElementById('driver-steps');steps.replaceChildren();
 for(const step of g?.steps||[]){const li=document.createElement('li');li.textContent=step.instruction;steps.append(li);}
 const allowed={REQUEST_TRANSPORT:['ASSESSED'],CANCEL_TRANSPORT:['ASSESSED','HOSPITAL_CONFIRMED','EN_ROUTE_TO_HOSPITAL'],RESELECT_HOSPITAL:['HOSPITAL_CONFIRMED','EN_ROUTE_TO_HOSPITAL'],COMPLETE_NO_TRANSPORT:['ASSESSED'],VERIFY:['REPORTED'],ASSIGN:['VERIFIED'],ASSESS:['AT_INCIDENT'],CONFIRM_HOSPITAL:['ASSESSED'],START:['ASSIGNED','HOSPITAL_CONFIRMED'],ARRIVE:['EN_ROUTE_TO_INCIDENT','EN_ROUTE_TO_HOSPITAL']};
 for(const button of document.querySelectorAll('[data-mission]')){const action=button.dataset.mission;button.disabled=missionBusy||!m||(!!m.recovery&&action!=='CANCEL')||(['COMPLETED','CANCELLED'].includes(m.state))||(allowed[action]&&!allowed[action].includes(m.state))||(['START','ARRIVE'].includes(action)&&g?.position_stale)||(action==='COMPLETE_NO_TRANSPORT'&&m?.assessment?.transport_required!==false)||(action==='START'&&r?.status!=='APPROVED')||(action==='ARRIVE'&&!['APPROVED','ACKNOWLEDGED'].includes(r?.status))||(action==='APPROVE'&&r?.status!=='PENDING_OPERATOR_REVIEW');}
 document.getElementById('hospital-rank').disabled=!!m?.recovery||m?.state!=='ASSESSED';
 for(const id of ['mission-position','mission-rank'])document.getElementById(id).disabled=missionBusy||!m||!!m.recovery;
 document.getElementById('mission-route').disabled=missionBusy||!!m?.recovery||!['ASSIGNED','HOSPITAL_CONFIRMED'].includes(m?.state);
 document.getElementById('driver-reassess').disabled=!!m?.recovery||!m?.request;
 document.getElementById('driver-speak').disabled=g?.position_stale||r?.status==='PENDING_OPERATOR_REVIEW'||!g?.steps?.length||!window.speechSynthesis||typeof SpeechSynthesisUtterance==='undefined';
}
document.getElementById('driver-reassess').onclick=()=>missionWrite(async()=>{await api('mission-reassess',{id:selectedMission?.id});await missionRefresh();});
document.getElementById('driver-speak').onclick=()=>{const text=selectedMission?.guidance?.steps?.[0]?.instruction;if(text&&window.speechSynthesis){window.speechSynthesis.cancel();window.speechSynthesis.speak(new SpeechSynthesisUtterance('TEST guidance. '+text));}};

let gpsWatch=null,gpsSession=null,gpsGeneration=0;
function clearGPSWatch(){gpsGeneration++;if(gpsWatch!==null)navigator.geolocation.clearWatch(gpsWatch);gpsWatch=null;gpsSession=null;document.getElementById('gps-consent').checked=false;document.getElementById('gps-status').textContent='Device sharing stopped.';}
async function endGPSSession(session){
 try{await api('gps-stop',{id:session.mission,session:session.session},{token:session.token,keepalive:true});}
 catch(e){if(!gpsSession&&token===session.token&&gpsGeneration===session.generation+1)document.getElementById('gps-status').textContent='Sharing stopped in this browser. Server confirmation unavailable; last fix still expires after 30 seconds.';}
}
function stopGPS(){const active=gpsSession;clearGPSWatch();return active?endGPSSession(active):Promise.resolve();}
function currentGPS(session){return gpsSession===session&&token===session.token&&role==='crew'&&selectedMission?.id===session.mission;}
document.getElementById('gps-start').onclick=()=>missionWrite(async()=>{
 if(role!=='crew'||!selectedMission)return say('A scoped crew assignment is required.');
 if(!document.getElementById('gps-consent').checked)return say('Explicit TEST device sharing consent required.');
 if(!window.isSecureContext||!navigator.geolocation)return say('Device location requires a supported secure browser context.');
 const requestToken=token,key=selectedMission.id,stopped=stopGPS(),generation=gpsGeneration;
 await stopped;
 if(generation!==gpsGeneration||token!==requestToken||selectedMission?.id!==key)return;
 const result=await api('gps-start',{id:key,confirmed:true},{token:requestToken});
 const session={mission:key,session:result.session,expires:result.expires_at,token:requestToken,generation,sequence:0,busy:false,lastSent:0};
 if(generation!==gpsGeneration||token!==requestToken||role!=='crew'||selectedMission?.id!==key){void endGPSSession(session);return;}
 gpsSession=session;document.getElementById('gps-consent').checked=true;
 const watch=navigator.geolocation.watchPosition(async fix=>{
  if(!currentGPS(session)||session.busy||Date.now()-session.lastSent<5000)return;
  if(Date.now()/1000>session.expires){void stopGPS();return;}
  session.lastSent=Date.now();session.busy=true;
  try{await api('gps-position',{id:session.mission,session:session.session,sequence:++session.sequence,timestamp:new Date(fix.timestamp).toISOString(),accuracy_m:fix.coords.accuracy,coordinates:[fix.coords.longitude,fix.coords.latitude],edge:document.getElementById('mission-edge').value||undefined},{token:session.token});if(currentGPS(session)){document.getElementById('gps-status').textContent='DEVICE_GPS_TEST · accuracy ±'+Math.round(fix.coords.accuracy)+' m · '+new Date(fix.timestamp).toLocaleTimeString();await missionRefresh();}}
  catch(e){if(currentGPS(session))document.getElementById('gps-status').textContent='Fix rejected: '+e.message+'. Manual position remains available.';}
  finally{session.busy=false;}
 },error=>{
  if(!currentGPS(session))return;
  if(error.code===1){void stopGPS();document.getElementById('gps-status').textContent='Location permission denied. Sharing stopped; allow location in browser settings and explicitly start again, or use manual TEST position.';}
  else document.getElementById('gps-status').textContent='Location signal unavailable. Last fix expires after 30 seconds; use a manual TEST update.';
 },{enableHighAccuracy:true,maximumAge:0,timeout:10000});
 if(currentGPS(session))gpsWatch=watch;else navigator.geolocation.clearWatch(watch);
});
document.getElementById('gps-stop').onclick=()=>{void stopGPS();};
document.getElementById('gps-consent').onchange=()=>{if(!document.getElementById('gps-consent').checked)void stopGPS();};
// Start scoped best-effort cleanup before navigation tears down the document.
// pagehide remains a fallback; neither event guarantees delivery when offline.
window.addEventListener('beforeunload',()=>{void stopGPS();});
window.addEventListener('pagehide',()=>{void stopGPS();});

async function missionWrite(action){
 if(missionBusy)return;
 const operation=++missionOperation,generation=authGeneration;missionBusy=true;renderDriverGuidance();
 try{await act(action);}finally{if(generation===authGeneration&&operation===missionOperation){missionBusy=false;renderDriverGuidance();}}
}
