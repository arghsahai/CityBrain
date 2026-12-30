// Page-memory only. No observations/requirements in URLs, storage or public tracking.
let context=null;
export function resetAssessment(){context=null;}
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function observations(a){
 return (a?.patients||[{text:'',chips:[]}]).map(p=>({text:p.text,chips:[...p.chips]}));
}

function applied(d,a){
 const pending=d.submitted;
 if(!pending||a?.revision!==pending.revision+1)return false;
 // A busy redraw, failed POST or another tab's different proposal cannot
 // replace local observations. Only a matching review can consume them.
 return pending.action!=='PROPOSE'||(a.phase==='REVIEW'&&
  JSON.stringify(observations(a))===JSON.stringify(d.patients));
}

function load(m){
 const a=m.assessment,key=m.id+'|'+(a?.revision||0);
 if(context?.key===key)return context;
 if(context?.mission===m.id&&context.dirty&&!applied(context,a)){
  context.conflict=true;
  return context;
 }
 context={key,mission:m.id,dirty:false,submitted:null,conflict:false,patients:observations(a),
  requirements:a?.patients?.map(p=>[...p.proposed])||[],reviewed:false};
 return context;
}
export function assessmentHTML(m,state,canWrite){
 const d=load(m),a=m.assessment,options=state.assessment_options;
 const disabled=canWrite?'':'disabled';
 if(d.conflict)return '<section class="assessment"><h2>Assessment changed in another tab</h2><p class="warning">Your unsent observations are retained here. Review the latest assessment or explicitly submit these observations as a new proposal. Requirements must be reviewed again.</p>'+d.patients.map((p,i)=>`<p class="fine">TEST patient ${i+1}: ${esc(p.text)} ${p.chips.map(c=>esc(options.observations[c])).join(', ')}</p>`).join('')+`<div class="stack"><button id="retain-draft" class="primary wide" ${disabled}>Submit retained observations for review</button><button id="discard-draft" class="secondary wide" ${disabled}>Discard unsent draft & review latest</button></div></section>`;
 const intro='<p class="fine">Anonymous synthetic observations only. No names or real patient data. Limited English TEST rules propose resources; this is not diagnosis, treatment or verified clinical advice.</p>';
 if(!a||a.phase==='DRAFT')return '<section class="assessment"><h2>Record TEST observations</h2>'+intro+`<label>Number of TEST patients<select id="patient-count" ${disabled}>${[1,2,3,4].map(n=>`<option ${d.patients.length===n?'selected':''}>${n}</option>`).join('')}</select></label>`+d.patients.map((p,i)=>`<fieldset><legend>TEST patient ${i+1}</legend><label>Observations<textarea data-patient="${i}" rows="3" maxlength="400" placeholder="For example: no bleeding; possible fracture" ${disabled}>${esc(p.text)}</textarea></label><div class="chips">${Object.entries(options.observations).map(([code,label])=>`<label><input type="checkbox" data-chip="${code}" data-patient="${i}" ${p.chips.includes(code)?'checked':''} ${disabled}>${esc(label)}</label>`).join('')}</div></fieldset>`).join('')+`<button id="propose-assessment" class="primary wide" ${disabled}>Review proposed requirements</button></section>`;
 if(a.phase==='REVIEW')return '<section class="assessment"><h2>Review TEST requirements</h2>'+intro+a.patients.map((p,i)=>`<fieldset><legend>${esc(p.label)}</legend><p class="fine">${p.observations.length?p.observations.map(o=>esc(o.label)+': '+esc(o.status)).join(' · '):'No supported observation found.'}</p>${p.warnings.map(w=>`<p class="warning">${esc(w)}</p>`).join('')}<p class="fine">Proposed by illustrative rules. Edit below; one bed per patient is required. Equipment is never inferred from a generic injury.</p><div class="chips">${Object.entries(options.resources).map(([code,label])=>`<label><input type="checkbox" data-requirement="${code}" data-patient="${i}" ${d.requirements[i].includes(code)?'checked':''} ${!canWrite||code==='bed'?'disabled':''}>${esc(label)}</label>`).join('')}</div></fieldset>`).join('')+`<label class="review-check"><input id="crew-review" type="checkbox" ${d.reviewed?'checked':''} ${disabled}>I reviewed every TEST patient, warnings and resource requirements.</label><div class="stack"><button id="request-hospital" class="primary wide" ${canWrite&&d.reviewed?'':'disabled'}>Confirm & request hospital</button><button id="confirm-requirements" class="secondary wide"  ${canWrite&&d.reviewed?'':'disabled'}>Confirm requirements & match only</button><button id="edit-assessment" class="secondary wide" ${disabled}>Edit observations</button></div></section>`;
 const r=a.recommendations;
 return '<section class="assessment"><h2>Fictional facility options</h2>'+intro+`<p class="fine">${a.patients.length} anonymous TEST patient(s) · ranked at ${r.ranked_at.toFixed(1)} simulation seconds. Legal road estimates from the confirmed incident endpoint; free-flow assumptions where unobserved.</p>`+(a.selected?`<p class="pill">Advisory choice: ${esc(a.selected.name)}</p><p class="warning">No capacity reserved, hospital acceptance or transport started.</p>`:'<p class="muted">Review suitability before making an advisory choice.</p>')+(r.candidates.length?r.candidates.map(f=>`<article class="facility"><h3>${esc(f.name)}</h3><p><strong>${Math.max(1,Math.ceil(f.eta_seconds/60))} min</strong> estimated · ${Math.round(f.distance_m)} m</p><p class="fine">${esc(f.reason)} ${f.provenance.label==='ESTIMATED_FREE_FLOW'?'Free-flow road estimate':'Offline traffic-assisted estimate'}; not field validated.</p><p class="fine">Fictional report ${f.reported_at.toFixed(1)}s; expires ${f.expires_at.toFixed(1)}s.</p><details><summary>Reported resources & provenance</summary>${Object.entries(f.resources).map(([k,v])=>`<p class="fine">${esc(options.resources[k])}: ${v.available??'unknown'} available / ${v.reserved} reserved / ${v.occupied} occupied; ${v.functional===true?'reported functional':'function unknown'}</p>`).join('')}<p class="fine">${esc(f.source)} · ${esc(f.provenance.sources.join(', '))}</p></details><button class="secondary wide" data-facility="${f.id}" ${disabled}>Choose ${esc(f.name)} for review</button></article>`).join(''):'<p class="warning">No fresh reachable fictional facility meets all confirmed requirements. Review requirements or restart a fresh TEST session for new fictional reports. No destination was substituted.</p>')+`<details class="exclusions"><summary>Why ${r.excluded.length} other facility option(s) were excluded</summary>${r.excluded.map(f=>`<article><h3>${esc(f.name)}</h3>${f.reasons.map(t=>`<p class="fine">${esc(t)}</p>`).join('')}</article>`).join('')}</details><div class="stack"><button id="rank-again" class="secondary wide" ${disabled}>Refresh options & clear advisory choice</button><button id="edit-assessment" class="secondary wide" ${disabled}>Edit observations & requirements</button></div></section>`;
}
export function bindAssessment(m,{send,render,focus,canWrite}){
 // A successful transport confirmation leaves the editor without rendering
 // a review. Retire that submission so cancellation opens a fresh review.
 // Other crew tabs may still have unsent observations to reconcile.
 if(m?.state==='REQUESTED'&&context?.mission===m.id&&context.submitted?.action==='CONFIRM'
    &&applied(context,m.assessment))resetAssessment();
 if(!m||!['AT_INCIDENT','NO_CAPACITY'].includes(m.state))return;
 const d=load(m),a=m.assessment;
 const submit=async(action,body={})=>{if(!canWrite())return;d.submitted={action,revision:a?.revision||0};try{return await send('assessment',{mission:m.id,ambulance:m.ambulance,revision:a?.revision||0,action,...body});}finally{if(context===d)d.submitted=null;}};
 const discard=document.getElementById('discard-draft');if(discard)discard.onclick=()=>{context=null;render();};
 const retain=document.getElementById('retain-draft');if(retain)retain.onclick=()=>submit('PROPOSE',{patients:d.patients});
 const count=document.getElementById('patient-count');if(count)count.onchange=()=>{const n=Number(count.value);d.dirty=true;d.patients=Array.from({length:n},(_,i)=>d.patients[i]||{text:'',chips:[]});render();};
 document.querySelectorAll('textarea[data-patient]').forEach(e=>e.oninput=()=>{d.patients[Number(e.dataset.patient)].text=e.value;d.dirty=true;});
 document.querySelectorAll('input[data-chip]').forEach(e=>e.onchange=()=>{d.dirty=true;const p=d.patients[Number(e.dataset.patient)],code=e.dataset.chip;p.chips=e.checked?[...new Set([...p.chips,code])]:p.chips.filter(c=>c!==code);});
 document.querySelectorAll('input[data-requirement]').forEach(e=>e.onchange=()=>{d.dirty=true;const i=Number(e.dataset.patient),code=e.dataset.requirement;d.requirements[i]=e.checked?[...new Set([...d.requirements[i],code])]:d.requirements[i].filter(c=>c!==code);d.reviewed=false;render();});
 const review=document.getElementById('crew-review');if(review)review.onchange=()=>{d.dirty=true;d.reviewed=review.checked;render();};
 const propose=document.getElementById('propose-assessment');if(propose)propose.onclick=()=>submit('PROPOSE',{patients:d.patients});
 const request=document.getElementById('request-hospital');if(request)request.onclick=()=>submit('CONFIRM',{requirements:d.requirements,reviewed:d.reviewed,transport:true});
 const retry=document.getElementById('retry-hold');if(retry)retry.onclick=()=>submit('RANK',{transport:true});
 const confirm=document.getElementById('confirm-requirements');if(confirm)confirm.onclick=()=>submit('CONFIRM',{requirements:d.requirements,reviewed:d.reviewed});
 const edit=document.getElementById('edit-assessment');if(edit)edit.onclick=()=>submit('EDIT');
 const rank=document.getElementById('rank-again');if(rank)rank.onclick=()=>submit('RANK');
 document.querySelectorAll('[data-facility]').forEach(e=>e.onclick=async()=>{const r=await submit('SELECT',{facility:e.dataset.facility});const selected=r?.assessment?.selected;if(selected){const f=r.assessment.recommendations.candidates.find(f=>f.id===selected.id);if(f)focus(f.position.coordinates);}});
}
