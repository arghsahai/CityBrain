'use strict';
// Presentation only: all decisions still pass through the existing scoped API.
function element(tag,className,text){const node=document.createElement(tag);if(className)node.className=className;if(text!==undefined)node.textContent=text;return node;}
function disclosure(parent,nodes,title,open=false){const details=element('details','context-section'),summary=element('summary','',title);details.open=open;details.append(summary);for(const node of nodes)if(node)details.append(node);parent.append(details);return details;}
const themeButton=element('button','theme-button','◐ Theme');themeButton.id='theme-toggle';themeButton.type='button';themeButton.setAttribute('aria-label','Toggle light and dark theme');document.querySelector('header').append(themeButton);
themeButton.onclick=()=>{const dark=document.documentElement.dataset.theme==='dark'||(!document.documentElement.dataset.theme&&matchMedia('(prefers-color-scheme: dark)').matches);document.documentElement.dataset.theme=dark?'light':'dark';};
const profileNote=element('p','routing-profile-note');profileNote.id='routing-profile-note';profileNote.hidden=true;document.querySelector('main').before(profileNote);
const mapArea=document.querySelector('.map-area'),hud=element('section','journey-hud');hud.id='journey-hud';hud.setAttribute('aria-label','Current TEST navigation');hud.hidden=true;
const turn=element('div','turn-icon','↑'),hudText=element('div','maneuver-copy');hudText.append(element('small','','APPROXIMATE · TEST GUIDANCE'));const maneuver=element('h2');maneuver.id='nav-maneuver';hudText.append(maneuver);const dest=element('p');dest.id='nav-destination';hudText.append(dest);const maneuverCard=element('div','maneuver-card');maneuverCard.append(turn,hudText);hud.append(maneuverCard);
const metrics=element('div','journey-metrics');for(const [id,label] of [['nav-eta','min estimated'],['nav-distance','remaining'],['nav-status','route status']]){const cell=element('div');cell.append(Object.assign(element('b'),{id}),element('small','',label));metrics.append(cell);}hud.append(metrics);mapArea.append(hud);
const tools=element('div','camera-tools');tools.setAttribute('aria-label','Map camera controls');
function camera(bounds){if(!geo)return;viewBounds=bounds;draw();if(viewer)viewer.camera.flyTo({destination:Cesium.Rectangle.fromDegrees(...bounds),duration:.65});}
function focusPoint(point){if(!point||!geo)return;const span=.006;camera([point[0]-span,point[1]-span,point[0]+span,point[1]+span]);}
function zoomMap(factor){if(!geo)return;const b=viewBounds||geo.bounds,c=[(b[0]+b[2])/2,(b[1]+b[3])/2],w=Math.min(.4,Math.max(.0005,(b[2]-b[0])*factor)),h=Math.min(.4,Math.max(.0005,(b[3]-b[1])*factor));camera([c[0]-w/2,c[1]-h/2,c[0]+w/2,c[1]+h/2]);}
for(const [id,text,label,action] of [
 ['map-north','N ↑','Reset map north up',()=>{if(viewer)viewer.camera.flyTo({destination:viewer.camera.position,orientation:{heading:0,pitch:-Math.PI/2,roll:0},duration:.5});say('North up. No device heading is inferred.');}],
 ['map-zoom-in','＋','Zoom in',()=>zoomMap(.7)],['map-zoom-out','−','Zoom out',()=>zoomMap(1/.7)],
 ['map-recenter','◎','Recenter actual TEST position',()=>{const p=state?.ambulance?.position?.coordinates||pin;if(p)focusPoint(p);else camera(geo.bounds);}],
 ['map-fit','⤢','Fit current route',()=>{const points=((typeof selectedMission!=='undefined'&&selectedMission?.recommendation?.geometry)||state?.recommendation?.geometry||[]).flatMap(e=>e.coordinates);if(!points.length)return camera(geo.bounds);const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]),pad=.001;camera([Math.min(...xs)-pad,Math.min(...ys)-pad,Math.max(...xs)+pad,Math.max(...ys)+pad]);}]
]){const button=element('button','',text);button.id=id;button.type='button';button.title=label;button.setAttribute('aria-label',label);button.onclick=()=>{if(geo)action();};tools.append(button);}mapArea.append(tools);
const mapOptions=disclosure(mapArea,[document.querySelector('.map-controls'),document.querySelector('.map-footer')],'Map layers & coverage');mapOptions.classList.add('map-options');
document.querySelector('.map-title h1').textContent='Every journey, coordinated.';document.querySelector('.map-title p').textContent='Chennai pilot · offline road geometry';
const primaryLabel=document.querySelector('#report small');primaryLabel.textContent='01  SELECT & CONFIRM LOCATION';document.querySelector('#report h2').textContent='Where is help needed?';
const reportingSteps=element('div','reporting-steps','1 Location  →  2 TEST details  →  3 Private status');$('report').insertBefore(reportingSteps,$('report-form'));
const facilitySummary=element('div','facility-summary');facilitySummary.id='facility-summary';$('hospital-panel').insertBefore(facilitySummary,$('hospitals'));
// Keep one set of controls/IDs. Native disclosures retain keyboard semantics.
const missionSheet=disclosure($('mission-panel'),[], 'Mission actions',true);missionSheet.id='mission-actions';
let collect=false;for(const node of [...$('mission-panel').children]){if(node===missionSheet)continue;if(node.matches('label')&&node.contains($('fleet-id')))collect=true;if(collect)missionSheet.append(node);}
const guidance=$('driver-guidance');
const routeSteps=disclosure(guidance,[$('driver-steps')],'Approximate road-shape steps');routeSteps.id='route-steps';
const gpsNodes=[$('gps-consent').closest('label'),$('gps-start'),$('gps-stop'),$('gps-status')];const gpsSettings=disclosure(guidance,gpsNodes,'Device location · explicit TEST consent',true);gpsSettings.id='gps-settings';
// Keep manual position reachable from the visible guidance link even on phones.
$('driver-edit-position').addEventListener('click',()=>{missionSheet.open=true;const position=$('workspace-position');if(position)position.hidden=false;});
let previousRoute=null,previousStage=null,resourceFocus=null;
const assessmentCard=element('section','assessment-card');assessmentCard.id='assessment-card';assessmentCard.append(element('h2','','Accident-site TEST assessment'));for(const id of ['patient-count','crew-icu','crew-trauma','crew-urgency','crew-transport','crew-oxygen','crew-isolation','crew-logistics'])assessmentCard.append($(id).closest('label'));assessmentCard.append(document.querySelector('[data-mission=ASSESS]'));missionSheet.prepend(assessmentCard);
function renderProduct(){
 if(role!=='operator'||resourceFocus?.mission!==selectedMission?.id)resourceFocus=null;
 const expanded=geo?.routing_profile?.id==='retained-expanded-test';profileNote.hidden=!expanded;if(expanded){profileNote.textContent='Expanded retained TEST area · '+geo.routing_profile.directed_edges.toLocaleString()+' directed roads · passenger-access proxy, not field validated.';$('pilot').textContent='TEST routing area';if(!(workspace==='citizen'&&pin))document.querySelector('.map-title p').textContent='Expanded retained TEST roads · bounded coverage';}
 const m=typeof selectedMission!=='undefined'?selectedMission:null,g=m?.guidance,r=m?.recommendation;
 document.body.classList.toggle('authenticated',!!role);document.body.classList.toggle('navigating',workspace==='crew'&&!!m?.state.startsWith('EN_ROUTE'));
 hud.hidden=workspace!=='crew'||role!=='crew';
 if(!hud.hidden){
  turn.textContent=g?.steps?.[0]?.instruction?.startsWith('Turn left')?'←':g?.steps?.[0]?.instruction?.startsWith('Turn right')?'→':'↑';
  $('nav-maneuver').textContent=g?.usable?(g.steps?.[0]?.instruction||'Follow the reviewed route'):'Awaiting route guidance';
  $('nav-destination').textContent=g?.destination||'Your next TEST assignment';
  $('nav-eta').textContent=g?.usable?String(Math.ceil(g.eta_seconds/60)):'—';
  $('nav-distance').textContent=g?.usable?(g.distance_m>=1000?(g.distance_m/1000).toFixed(1)+' km':Math.round(g.distance_m)+' m'):'—';
  $('nav-status').textContent=g?.position_stale?'Stale fix':r?.status==='PENDING_OPERATOR_REVIEW'?'Review needed':r?.status==='ACKNOWLEDGED'?'Approved':r?.status==='APPROVED'?'Approved':'Not ready';
  if(previousRoute&&r?.id&&previousRoute!==r.id)say('Route changed. Review the current recommendation and operator approval before continuing.');if(!previousRoute&&r?.geometry?.length)$('map-fit').click();previousRoute=r?.id||null;
 }
 if(workspace==='crew'&&role==='crew'){
  for(const option of $('mission-choice').options)option.textContent='Current TEST assignment · '+(m?.state||'awaiting');
  for(const action of ['START','ARRIVE'])document.querySelector('[data-mission='+action+']').classList.toggle('stage-hidden',document.querySelector('[data-mission='+action+']').disabled);
  const panel=$('mission-panel');if(document.querySelector('aside').firstElementChild!==panel)document.querySelector('aside').prepend(panel);
  // Show the coherent current stage, keeping approvals/arrival checks unchanged.
  for(const button of document.querySelectorAll('[data-mission]'))if(!button.hasAttribute('data-operator-only'))button.classList.toggle('stage-hidden',button.disabled);
  const atSite=m?.state==='AT_INCIDENT',assessed=m?.state==='ASSESSED';
  assessmentCard.hidden=!atSite;
  if(atSite){if($('crew-qualified').closest('label').parentElement!==assessmentCard)assessmentCard.insertBefore($('crew-qualified').closest('label'),assessmentCard.querySelector('button'));const anchor=$('crew-journey-details')||guidance;if(missionSheet.nextElementSibling!==anchor)panel.insertBefore(missionSheet,anchor);missionSheet.open=true;}else{if($('crew-qualified').closest('label').parentElement!==missionSheet)missionSheet.append($('crew-qualified').closest('label'));if(panel.lastElementChild!==missionSheet)panel.append(missionSheet);}
  if(previousStage!==m?.state&&atSite)gpsSettings.open=false;previousStage=m?.state;
  for(const id of ['patient-count','crew-icu','crew-trauma','crew-urgency','crew-transport','crew-oxygen','crew-isolation','crew-logistics'])$(id).closest('label').classList.toggle('stage-hidden',!atSite);
  $('hospital-rank').classList.toggle('stage-hidden',!assessed);$('mission-hospital').closest('label').classList.toggle('stage-hidden',!assessed);
  $('mission-route').classList.toggle('stage-hidden',!['ASSIGNED','HOSPITAL_CONFIRMED'].includes(m?.state));
  $('crew-confirmed').closest('label').classList.toggle('stage-hidden',!m?.state.startsWith('EN_ROUTE'));
  $('crew-qualified').closest('label').classList.toggle('stage-hidden',!atSite&&!assessed&&!m?.hospital_id);
 }
 if(workspace==='citizen'&&!$('citizen-access')&&document.querySelector('aside').lastElementChild!==$('access-panel'))document.querySelector('aside').append($('access-panel'));
 if(workspace==='citizen'&&pin)document.querySelector('.map-title p').textContent='Selected TEST map point · review before reporting';
 if(workspace==='hospital'&&role==='hospital'){
  const anchor=$('facility-editor')||$('hospital-form');if($('transport-inbox').nextElementSibling!==anchor)$('hospital-panel').insertBefore($('transport-inbox'),anchor);
  const h=state?.hospitals.find(h=>h.id===facility),s=h?.status;facilitySummary.replaceChildren();
  for(const [label,value] of [['Facility',h?.name||facility],['Availability',h?.freshness==='FRESH'&&s?.accepting?'Staff reported accepting':'Unknown / unavailable'],['Reported beds',s?.beds??'Unknown'],['Capabilities',(s?.capabilities||[]).join(' · ')||'Not reported'],['Freshness',h?.freshness||'UNKNOWN']]){const card=element('div','stat-card');card.append(element('small','',label),element('b','',String(value)));facilitySummary.append(card);}
 }
}
const baseWorkspace=renderWorkspace;renderWorkspace=function(){baseWorkspace();renderProduct();};
const baseGuidance=renderDriverGuidance;renderDriverGuidance=function(){baseGuidance();renderProduct();};
// Replace raw rankings with selectable, sourced resources. Selection never assigns.
function renderResourceCards(rows){
 const list=$('fleet-ranking');list.replaceChildren();if(!rows.length){list.textContent='No reachable available TEST resources. Refresh availability and rank again.';return;}
 rows.forEach((row,index)=>{const card=element('button','resource-card');card.type='button';card.dataset.resource=row.id;card.setAttribute('aria-pressed','false');
  card.append(element('small','',index===0?'QUICKEST REACHABLE ESTIMATE':'AVAILABLE ALTERNATIVE'),element('b','',row.id),element('span','resource-eta',Math.ceil(row.eta_seconds/60)+' min estimated'),element('span','','Available · reachable on directed TEST roads'),element('small','',(row.distance_m!==undefined?Math.round(row.distance_m)+' m · ':'')+(row.eta_provenance?.label||row.eta_label)+' · '+row.source),element('span','','Why: available, unassigned and legally reachable; ranked by estimated travel time. Clinical/fleet suitability is not verified.'));
  card.onclick=()=>{$('fleet-id').value=row.id;for(const other of list.children)other.setAttribute('aria-pressed',String(other===card));if(row.coordinates){resourceFocus={...row,mission:selectedMission?.id};focusPoint(row.coordinates);}say(row.id+' selected. Review availability, then explicitly assign this TEST resource.');};list.append(card);
 });
}
$('mission-rank').onclick=()=>missionWrite(async()=>{const id=selectedMission?.id,rows=await api('mission-rank',{id,incident_edge:$('mission-incident-edge').value||undefined});if(selectedMission?.id===id)renderResourceCards(rows);});
renderProduct();
// State-aware sheet header and one explicit next decision; advanced inputs stay below.
if(workspace==='crew'){
 const panel=$('mission-panel'),header=element('div','mission-summary');header.id='mission-summary';
 header.append($('mission-state'),$('driver-next'));panel.insertBefore(header,panel.firstChild.nextSibling);
 const actions=element('div','next-actions');actions.append($('crew-confirmed').closest('label'),document.querySelector('[data-mission=START]'),document.querySelector('[data-mission=ARRIVE]'));header.append(actions);
}
if(workspace==='control'){
 const aside=document.querySelector('aside'),tabs=element('nav','operations-nav');tabs.setAttribute('aria-label','Operations sections');
 for(const [label,id] of [['Missions','mission-panel'],['Reports','operator-panel'],['Traffic','coverage-panel'],['Facilities','hospital-panel'],['SUMO replay','signal-demo-panel']]){const link=element('a','',label);link.href='#'+id;tabs.append(link);}aside.prepend(tabs);
 // Legacy one-resource assessment and technical setup stay available in context.
 const panel=$('operator-panel'),nodes=[...panel.children],queue=$('queue');panel.replaceChildren();panel.append(element('h2','','Incident queue'),queue);disclosure(panel,nodes.filter(node=>node!==queue),'Advanced single-resource route review');
 aside.insertBefore($('mission-panel'),$('operator-panel'));
}

setInterval(()=>{if(viewer&&!useFallback){const degrees=Math.round(Cesium.Math.toDegrees(viewer.camera.heading));$('map-north').textContent='N '+degrees+'°';$('map-north').setAttribute('aria-label','Camera heading '+degrees+' degrees; reset north up');}else $('map-north').textContent='N ↑';},1000);
function renderTransportSummary(rows){
 const old=$('facility-reservations');if(old)old.remove();
 if(role!=='hospital'||workspace!=='hospital')return;
 const accepted=rows.filter(r=>r.state==='ACCEPTED'&&!r.closed),pending=rows.filter(r=>r.state==='REQUESTED'&&!r.closed),card=element('div','stat-card');card.id='facility-reservations';card.append(element('small','','TEST transport reservations'),element('b','',accepted.reduce((n,r)=>n+r.assessment.patient_count,0)+' beds reserved · '+pending.length+' incoming'),element('p','','Reported capacity only. Requests and clinical admission are distinct.'));$('facility-summary').append(card);
}

window.addEventListener('resize',()=>{if(geo)draw();});

// Offline cache contains only the explicitly public disconnected shell.
if('serviceWorker' in navigator&&window.isSecureContext)navigator.serviceWorker.register('/sw.js').catch(()=>say('Offline shell unavailable. Keep this TEST tab online; no reports will be queued.'));
