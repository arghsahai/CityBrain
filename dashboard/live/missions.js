'use strict';
let missionRows=[], selectedMission=null;
async function missionRefresh(){
 if(role!=='operator')return;
 const requestToken=token;const data=await api('missions');if(token!==requestToken||role!=='operator')return;missionRows=data.missions;
 const choice=document.getElementById('mission-choice'),previous=choice.value;choice.replaceChildren();
 for(const m of missionRows)choice.add(new Option(m.id+' · '+m.state,m.id));
 if(missionRows.some(m=>m.id===previous))choice.value=previous;
 selectedMission=missionRows.find(m=>m.id===choice.value);
 document.getElementById('mission-state').textContent=selectedMission?selectedMission.state:'No TEST missions';
 document.getElementById('mission-detail').textContent=JSON.stringify(selectedMission,null,2);
 document.getElementById('mission-panel').hidden=false;
 if(selectedMission?.recommendation&&state){state={...state,recommendation:selectedMission.recommendation,ambulance:data.fleet.find(a=>a.id===selectedMission.ambulance_id)};render();}
}
async function missionAction(action){
 if(!selectedMission)return say('Select a TEST mission');
 const body={id:selectedMission.id,action,incident_edge:document.getElementById('mission-incident-edge').value||undefined,
 ambulance_id:document.getElementById('fleet-id').value,hospital_id:document.getElementById('mission-hospital').value,
 qualified:document.getElementById('crew-qualified').checked,confirmed:document.getElementById('crew-confirmed').checked,
 recommendation_id:selectedMission.recommendation?.id};
 if(action==='ASSESS')body.assessment={patient_count:Number(document.getElementById('patient-count').value),icu:document.getElementById('crew-icu').checked,trauma:document.getElementById('crew-trauma').checked,qualified:body.qualified};
 await api('mission-action',body);await missionRefresh();
}
document.getElementById('mission-choice').onchange=()=>act(missionRefresh);
for(const b of document.querySelectorAll('[data-mission]'))b.onclick=()=>act(()=>missionAction(b.dataset.mission));
document.getElementById('mission-refresh').onclick=()=>act(missionRefresh);
document.getElementById('fleet-save').onclick=()=>act(async()=>{await api('fleet',{id:document.getElementById('fleet-id').value,available:true,coordinates:pointInput(),edge:document.getElementById('mission-edge').value||undefined});say('Saved MANUAL_TEST ambulance');await missionRefresh();});
document.getElementById('mission-position').onclick=()=>act(async()=>{await api('mission-position',{id:selectedMission?.id,coordinates:pointInput(),edge:document.getElementById('mission-edge').value||undefined});await missionRefresh();});
document.getElementById('mission-route').onclick=()=>act(async()=>{await api('mission-route',{id:selectedMission?.id,incident_edge:document.getElementById('mission-incident-edge').value||undefined});await missionRefresh();});
document.getElementById('mission-rank').onclick=()=>act(async()=>{const rows=await api('mission-rank',{id:selectedMission?.id,incident_edge:document.getElementById('mission-incident-edge').value||undefined});document.getElementById('fleet-ranking').textContent=JSON.stringify(rows,null,2);});
document.getElementById('citizen-check').onclick=()=>act(async()=>{const id=document.getElementById('citizen-id').value;const r=await fetch('/api/live/mission-status?id='+encodeURIComponent(id));document.getElementById('citizen-state').textContent=JSON.stringify(await r.json());});
setInterval(()=>{if(role==='operator')missionRefresh().catch(e=>say(e.message));else document.getElementById('mission-panel').hidden=true;},5000);

function clearMissionView(){missionRows=[];selectedMission=null;document.getElementById("mission-panel").hidden=true;document.getElementById("mission-detail").textContent="";document.getElementById("fleet-ranking").textContent="";}
