'use strict';
let missionRows=[], selectedMission=null;
async function missionRefresh(){
 if(!['operator','crew'].includes(role))return;
 const requestToken=token;const data=await api('missions');if(token!==requestToken||!['operator','crew'].includes(role))return;missionRows=data.missions;
 document.getElementById('crew-admin').hidden=role!=='operator';
 document.getElementById('crew-list').textContent=role==='operator'?JSON.stringify(data.crew,null,2):'';
 for(const e of document.querySelectorAll('[data-operator-only]'))e.hidden=role!=='operator';
 document.getElementById('fleet-id').readOnly=role==='crew';
 if(role==='crew')document.getElementById('fleet-id').value=data.crew.ambulance_id;
 const choice=document.getElementById('mission-choice'),previous=choice.value;choice.replaceChildren();
 for(const m of missionRows)choice.add(new Option(m.id+' · '+m.state,m.id));
 if(missionRows.some(m=>m.id===previous))choice.value=previous;
 selectedMission=missionRows.find(m=>m.id===choice.value);
 document.getElementById('mission-state').textContent=selectedMission?selectedMission.state:'No active TEST mission';
 document.getElementById('mission-detail').textContent=selectedMission?JSON.stringify(selectedMission,null,2):'';
 document.getElementById('mission-panel').hidden=false;
 renderDriverGuidance();
 if(state&&(role==='crew'||selectedMission?.recommendation)){state={...state,recommendation:selectedMission?.recommendation||null,ambulance:data.fleet.find(a=>a.id===(selectedMission?.ambulance_id||data.crew?.ambulance_id))||null};render();}
}
async function missionAction(action){
 if(!selectedMission)return say('Select a TEST mission');
 const body={id:selectedMission.id,action,incident_edge:document.getElementById('mission-incident-edge').value||undefined,
 ambulance_id:document.getElementById('fleet-id').value,hospital_id:document.getElementById('mission-hospital').value,
 qualified:document.getElementById('crew-qualified').checked,confirmed:document.getElementById('crew-confirmed').checked,
 recommendation_id:selectedMission.recommendation?.id};
 if(action==='ASSESS')body.assessment={patient_count:Number(document.getElementById('patient-count').value),icu:document.getElementById('crew-icu').checked,trauma:document.getElementById('crew-trauma').checked,qualified:body.qualified};
 const result=await api('mission-action',body);say('TEST mission '+result.state);await missionRefresh();
}
document.getElementById('mission-choice').onchange=()=>act(missionRefresh);
for(const b of document.querySelectorAll('[data-mission]'))b.onclick=()=>act(()=>missionAction(b.dataset.mission));
document.getElementById('mission-refresh').onclick=()=>act(missionRefresh);
async function fleetParticipation(available){
 await api('fleet',{id:document.getElementById('fleet-id').value,available,coordinates:pointInput(),edge:document.getElementById('mission-edge').value||undefined});say('Saved MANUAL_TEST ambulance participation');await missionRefresh();
}
document.getElementById('fleet-save').onclick=()=>act(()=>fleetParticipation(true));
document.getElementById('fleet-unavailable').onclick=()=>act(()=>fleetParticipation(false));
document.getElementById('crew-enroll').onclick=()=>act(async()=>{
 const requestToken=token;
 clearIssuedCredential();
 const result=await api('crew-enroll',{crew_id:document.getElementById('crew-id').value,ambulance_id:document.getElementById('crew-ambulance').value});
 if(token===requestToken&&role==='operator'){document.getElementById('crew-issued-token').value=result.token;say('TEST crew enrolled for 12 hours. Share the credential privately, then clear it.');}
});
document.getElementById('crew-revoke').onclick=()=>act(async()=>{await api('crew-revoke',{crew_id:document.getElementById('crew-id').value});clearIssuedCredential();say('TEST crew credential revoked.');});
function clearIssuedCredential(){document.getElementById('crew-issued-token').value='';document.getElementById('crew-issued-token').type='password';document.getElementById('crew-show-token').textContent='Show issued credential';}
document.getElementById('crew-show-token').onclick=()=>{const field=document.getElementById('crew-issued-token');field.type=field.type==='password'?'text':'password';document.getElementById('crew-show-token').textContent=field.type==='password'?'Show issued credential':'Hide issued credential';};
document.getElementById('crew-clear-token').onclick=clearIssuedCredential;
document.getElementById('mission-position').onclick=()=>act(async()=>{await api('mission-position',{id:selectedMission?.id,coordinates:pointInput(),edge:document.getElementById('mission-edge').value||undefined});await missionRefresh();});
document.getElementById('mission-route').onclick=()=>act(async()=>{await api('mission-route',{id:selectedMission?.id,incident_edge:document.getElementById('mission-incident-edge').value||undefined});await missionRefresh();});
document.getElementById('mission-rank').onclick=()=>act(async()=>{const rows=await api('mission-rank',{id:selectedMission?.id,incident_edge:document.getElementById('mission-incident-edge').value||undefined});document.getElementById('fleet-ranking').textContent=JSON.stringify(rows,null,2);});
document.getElementById('citizen-check').onclick=()=>act(async()=>{const id=document.getElementById('citizen-id').value;const r=await fetch('/api/live/mission-status?id='+encodeURIComponent(id));document.getElementById('citizen-state').textContent=JSON.stringify(await r.json());});


function clearMissionView(){if(window.speechSynthesis)window.speechSynthesis.cancel();document.getElementById("driver-steps").replaceChildren();document.getElementById("hospital-candidates").replaceChildren();missionRows=[];selectedMission=null;document.getElementById("mission-panel").hidden=true;document.getElementById("crew-admin").hidden=true;clearIssuedCredential();document.getElementById("crew-list").textContent="";document.getElementById("mission-detail").textContent="";document.getElementById("fleet-ranking").textContent="";}

document.getElementById('hospital-rank').onclick=()=>act(async()=>{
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
 const m=selectedMission,g=m?.guidance,r=m?.recommendation;
 const next={REPORTED:'Await operator verification',VERIFIED:'Await ambulance assignment',ASSIGNED:r?.status==='APPROVED'?'Start the approved incident leg':'Request a route and await operator approval',EN_ROUTE_TO_INCIDENT:'Follow the reviewed route; explicitly confirm arrival',AT_INCIDENT:'Enter a qualified structured TEST assessment',ASSESSED:'Find suitable hospitals and confirm the destination',HOSPITAL_CONFIRMED:r?.status==='APPROVED'?'Start the approved hospital leg':'Request a hospital route and await operator approval',EN_ROUTE_TO_HOSPITAL:'Continue to the confirmed hospital; explicitly confirm arrival',COMPLETED:'TEST mission completed',CANCELLED:'TEST mission cancelled'};
 document.getElementById('driver-next').textContent=m?(next[m.state]||m.state):'Await a TEST assignment';
 document.getElementById('driver-destination').textContent=g?'Destination: '+g.destination+' · '+g.leg+' leg':'';
 document.getElementById('driver-metrics').textContent=g?.usable?Math.round(g.distance_m)+' m remaining · '+Math.ceil(g.eta_seconds/60)+' min estimated · '+g.route_status:'No usable active route. Request review or updated availability.';
 document.getElementById('driver-position').textContent=g?.position?g.position_source+' · '+g.position.coordinates.join(', ')+' · updated '+g.position_updated_at:'No current TEST position';
 document.getElementById('driver-reason').textContent=[g?.decision,g?.reason,g?.off_route_event?.detected?'Off previous route: reassessed from manual position; review current route.':''].filter(Boolean).join(' · ');
 const steps=document.getElementById('driver-steps');steps.replaceChildren();
 for(const step of g?.steps||[]){const li=document.createElement('li');li.textContent=step.instruction;steps.append(li);}
 const allowed={VERIFY:['REPORTED'],ASSIGN:['VERIFIED'],ASSESS:['AT_INCIDENT'],CONFIRM_HOSPITAL:['ASSESSED'],START:['ASSIGNED','HOSPITAL_CONFIRMED'],ARRIVE:['EN_ROUTE_TO_INCIDENT','EN_ROUTE_TO_HOSPITAL']};
 for(const button of document.querySelectorAll('[data-mission]')){const action=button.dataset.mission;button.disabled=!m||(['COMPLETED','CANCELLED'].includes(m.state))||(allowed[action]&&!allowed[action].includes(m.state))||(action==='START'&&r?.status!=='APPROVED')||(action==='APPROVE'&&r?.status!=='PENDING_OPERATOR_REVIEW');}
 document.getElementById('hospital-rank').disabled=m?.state!=='ASSESSED';
 document.getElementById('mission-route').disabled=!['ASSIGNED','HOSPITAL_CONFIRMED'].includes(m?.state);
 document.getElementById('driver-reassess').disabled=!m?.request;
 document.getElementById('driver-speak').disabled=!g?.steps?.length||!window.speechSynthesis||typeof SpeechSynthesisUtterance==='undefined';
}
document.getElementById('driver-reassess').onclick=()=>act(async()=>{await api('mission-reassess',{id:selectedMission?.id});await missionRefresh();});
document.getElementById('driver-speak').onclick=()=>{const text=selectedMission?.guidance?.steps?.[0]?.instruction;if(text&&window.speechSynthesis){window.speechSynthesis.cancel();window.speechSynthesis.speak(new SpeechSynthesisUtterance('TEST guidance. '+text));}};
