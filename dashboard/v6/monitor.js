const phases={
 NORMAL:'Normal signals',REQUESTED:'Priority requested',CLEARING:'Clearing traffic',
 ALL_RED:'All red · checking exit',PRIORITY:'Single movement priority',
 RETURN_YELLOW:'Ending priority',RETURN_RED:'All red · restoring',
 RESTORED:'Normal program restored',PASSED:'Ambulance passed',CANCELLED:'Request cancelled',
 FAILED_SAFE:'Stopped · restoration unverified'
};
const stages={
 QUEUED:'Fleet busy · automatic retry',OFFERED:'Waiting for crew',STARTING:'Checking route',EN_ROUTE:'Navigating',
 ARRIVAL_DETECTED:'Confirm arrival in Crew',AT_INCIDENT:'At incident',REQUESTED:'Awaiting hospital',
 NO_CAPACITY:'No facility · update availability',AT_HOSPITAL:'Awaiting handover',
 COMPLETED:'Handover complete',UNAVAILABLE:'No supported dispatch',FAILED:'Simulator stopped'
};

export function guidance(m){
 const j=m.junction;
 return (m.route_notice?'<p class="pill">'+m.route_notice+'</p>':'')+
 (j?`<p class="pill">${j.blocked?'Exit blocked · wait':phases[j.phase]} · ${j.queue} queued</p>`:'');
}

export function monitor(state,selected,{esc,dist,mins,button}){
 const c=state.corridor,t=state.traffic;
 const missions=Object.values(state.missions).reverse();
 const open=missions.filter(m=>!['COMPLETED','UNAVAILABLE'].includes(m.state));
 const issues=missions.filter(m=>['UNAVAILABLE','FAILED','NO_CAPACITY'].includes(m.state));
 const free=Object.values(state.fleet).filter(a=>a.available&&!a.offer).length;
 let html=`<p class="eyebrow">CityBrain · TEST operations</p><h1>${issues.length?'Needs attention':open.length?open.length+' active response'+(open.length>1?'s':''):'Standing by'}</h1>
 <p class="muted">${state.simulation==='FAILED_SAFE'?'Dispatch stopped':`${free} of ${Object.keys(state.fleet).length} ambulances free`} · ${missions.filter(m=>m.state==='COMPLETED').length} completed</p>`;
 if(c){
  const lamps=c.signals?[...c.signals].map(light=>`<i class="lamp ${light}" title="${light==='G'?'Protected':light==='g'?'Yield':light==='y'?'Yellow':'Red'}"></i>`).join(''):'';
  html+=`<section class="junction"><span class="eyebrow">SUMO · ${esc(state.scenario)} traffic</span>
   <h2>${phases[c.mode]}</h2>${c.signals?`<div class="lamps" aria-label="Measured movement signals">${lamps}</div>`:'<p class="fine">Last verified observations</p>'}
   <p class="fine">${t.background} background vehicles · ${t.queue} stopped on monitored roads · ${Math.round(t.peak_occupancy*100)}% peak occupancy</p>
   <strong>${c.grants} grants · ${c.passages} passed · ${c.restorations} restored</strong>
   ${c.history.slice(-4).reverse().map(e=>`<div class="event"><time>${e.time}s</time>${phases[e.event]}</div>`).join('')}
   <p class="fine">${c.enabled?'One reviewed junction · simulated only':'Monitoring only · priority disabled'}</p></section>`;
 }
 for(const m of missions){
  const amb=state.fleet[m.ambulance||m.offer?.ambulance];
  html+=`<button class="mission wide" data-mission="${m.id}" aria-pressed="${selected===m.id}">
  ${esc(amb?.name||'TEST incident')} · ${m.leg?'Hospital':'Incident'}<small>${stages[m.state]||'Reported'}${m.state==='EN_ROUTE'?' · '+dist(m.remaining_distance)+' · ~'+mins(m.remaining_eta):''}</small>
  ${guidance(m)}</button>`;
  if(m.state==='UNAVAILABLE')html+=m.excluded.length===Object.keys(state.fleet).length?
   '<p class="fine">All offers declined or expired. No automatic replay.</p>':
   button('retry-'+m.id,'Recheck legal dispatch routes','secondary wide');
  if(m.state==='NO_CAPACITY')html+='<p class="warning">No fresh match. Update free resources in Hospital. Previously declined facilities require a fresh request in Crew.</p>';
  if(m.state==='FAILED')html+='<p class="warning">Simulation interrupted. Restart a disposable TEST session. Restoration is unverified.</p>';
 }
 return html+'<p class="fine">Select a response to focus its map. Crew and Hospital handle confirmations. No physical signal or real dispatch.</p>';
}
