// The request token and ledger revision belong to the state rendered on screen.
export function decide(send,m,action){
 const t=m.transport;
 return send('hospital',{action,mission:m.id,ambulance:m.ambulance,facility:t.facility,revision:t.revision,ticket:t.ticket});
}

// Report only local intake conditions. Eligibility for a specific mission
// still depends on the coordinator's route and resource checks.
function intake(state,f,online){
 if(state.simulation==='FAILED_SAFE')return ['Intake stopped','Restart the disposable TEST session to continue.'];
 if(!online)return ['Waiting for connection','Showing the last reported counts. Updates are paused.'];
 if(!(f.reported_at<=state.time&&state.time<f.expires_at))
  return ['Availability expired','Review and publish current resources to renew the report.'];
 if(!f.accepting)return ['Intake paused','Enable new requests in the resource report to resume intake.'];
 if(!f.resources.bed.functional)return ['Beds unavailable','Check bed functionality before reporting availability.'];
 if(f.resources.bed.available<1)return ['No free beds','Update the report when a TEST bed becomes available.'];
 return ['Ready for requests','New requests appear here automatically.'];
}

export function hospitalHTML(state,facility,{esc,mins,button,canWrite,online}){
 const f=state.facilities[facility],labels=state.assessment_options.resources;
 const disabled=canWrite?'':'disabled';
 const reports=Object.values(state.missions).filter(m=>m.transport?.facility===facility);
 const active=reports.filter(m=>m.state!=='COMPLETED');
 const bed=f.resources.bed;
 const [heading,detail]=intake(state,f,online);
 const status=heading==='Ready for requests'?'Open to requests':heading;
 let html=`<div class="selection"><span class="eyebrow">Hospital · TEST</span><select id="facility" aria-label="TEST facility" ${disabled}>${Object.values(state.facilities).map(r=>`<option value="${r.id}" ${r.id===f.id?'selected':''}>${esc(r.name)}</option>`).join('')}</select></div>`;
 if(!active.length)html+=`<h1>${reports.length?'Handover complete':heading}</h1><p class="muted">${reports.length?'Occupied units remain in use. ':''}${detail}</p>`;
 for(const m of active){
  const t=m.transport,pending=m.state==='REQUESTED';
  const action=(kind,label,cls='primary wide')=>button(kind+'-'+m.id,label,cls);
  const arrived=['ARRIVAL_DETECTED','AT_HOSPITAL'].includes(m.state);
  html+=`<article class="intake"><span class="pill">${esc(state.fleet[m.ambulance].name)}${m.summary?` · ${m.summary.length} TEST patient${m.summary.length===1?'':'s'}`:''}</span>
   <h2>${pending?'Incoming request':m.state==='FAILED'?'Transport paused':arrived?'At the facility':'Ambulance en route'}</h2>
   ${m.state==='FAILED'?'<p>Reservation frozen. Restart a fresh TEST session.</p>':`
   <p>${m.summary.map((rows,i)=>`<strong>Patient ${i+1}</strong> · ${rows.map(o=>esc(o.label)+' ('+esc(o.status)+')').join(', ')||'No coded observations'}`).join('<br>')}</p>
   <p class="fine">Reserved · ${Object.entries(t.demand).map(([k,n])=>n+' × '+esc(labels[k])).join(' · ')}</p>
   ${arrived?'':`<p><strong>${mins(pending?t.eta:m.remaining_eta)}</strong> estimated travel · TEST roads</p>`}
   ${pending?`<div class="row">${action('DECLINE','Decline','secondary')}${action('ACCEPT','Accept','primary')}</div><p class="fine">Hold until ${Math.floor(t.expires)}s on the simulation clock.</p>`:
   (t.automatic?'<p class="pill">Simulated auto-acceptance</p>':'')+
   (!t.prepared?action('PREPARE','Confirm preparation'):m.state==='AT_HOSPITAL'?action('HANDOVER','Confirm TEST handover'):'<p class="pill">Prepared · awaiting crew confirmation</p>')}`}
   </article>`;
 }
 html+=`<div class="ledger"><strong>${bed.available} ${bed.functional?'beds free':'beds listed · unavailable'}</strong> · ${bed.reserved} reserved · ${bed.occupied} occupied
  <p class="fine">${status} · Reported ${Math.floor(f.reported_at)}s · Expires ${Math.floor(f.expires_at)}s${f.automatic?' · Simulated auto-accept on':''}</p>
  <details id="inventory"><summary>Update resources & intake</summary>
  <form id="resources"><fieldset ${disabled}><label><input type="checkbox" name="accepting" ${f.accepting?'checked':''}> Accept new requests</label>
  <label><input type="checkbox" name="automatic" ${f.automatic?'checked':''}> Simulate acceptance after 10s</label>
  <p class="fine">Report free units only. Reserved and occupied units stay separate. Pausing intake redirects pending requests.</p>
  ${Object.entries(f.resources).map(([k,r])=>`<div class="stock"><label>${esc(labels[k])}<small>${r.reserved} reserved · ${r.occupied} occupied</small><input type="number" min="0" max="999" required name="${k}" value="${r.available}"></label><label><input name="ok-${k}" type="checkbox" ${r.functional?'checked':''}> Functional</label></div>`).join('')}
  ${button('save-report','Publish TEST availability')}</fieldset></form></details></div>
  <p class="fine">Fictional facility · No clinical admission. Clock and travel estimates use simulation time.</p>`;
 return html;
}

export function bindHospital(state,facility,send,select){
 const f=state.facilities[facility];
 const picker=document.querySelector('#facility');
 picker.onchange=()=>select(picker.value);
 for(const m of Object.values(state.missions)){
  for(const kind of ['DECLINE','ACCEPT','PREPARE','HANDOVER']){
   const el=document.getElementById(kind+'-'+m.id);
   if(el)el.onclick=()=>decide(send,m,kind);
  }
 }
 const form=document.querySelector('#resources');
 form.onsubmit=e=>{
  e.preventDefault();
  const data=new FormData(form),resources={};
  for(const k of Object.keys(f.resources))resources[k]={available:Number(data.get(k)),functional:data.has('ok-'+k)};
  document.querySelector('#inventory').open=false;
  send('hospital',{action:'REPORT',facility,revision:f.revision,resources,accepting:data.has('accepting'),automatic:data.has('automatic')});
 };
}
