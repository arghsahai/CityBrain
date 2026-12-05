'use strict';
// Mission-aware presentation; mutations still use the scoped, uncertain-write-gated API.
const routeReview=element('section','route-review');routeReview.id='mission-route-review';routeReview.hidden=true;routeReview.append(element('small','','CURRENT TEST JOURNEY'));
const routeState=element('h2');routeState.id='route-review-state';routeState.setAttribute('aria-live','polite');routeReview.append(routeState);
const routeDestination=element('p');routeDestination.id='route-review-destination';routeReview.append(routeDestination);
const routeStats=element('div','route-stats');for(const [id,label] of [['route-review-eta','min estimated'],['route-review-distance','remaining']]){const cell=element('div');cell.append(Object.assign(element('b'),{id}),element('small','',label));routeStats.append(cell);}routeReview.append(routeStats);
const routeReason=element('p');routeReason.id='route-review-reason';routeReview.append(routeReason);
const routeSource=element('p');routeSource.id='route-review-source';routeReview.append(routeSource,element('small','','Estimates and approximate geometry only. ETA never confirms arrival.'));
const routeEvidence=element('p');routeEvidence.id='route-review-evidence';disclosure(routeReview,[routeEvidence],'Estimate sources and decision');
const disruption=element('details','context-section');disruption.id='mission-disruption';disruption.append(element('summary','','Controlled offline disruption'),element('p','','SYNTHETIC shared road condition: affects all TEST missions using this road. Review changed routes before continuing. No provider or physical signal request.'));
const roadLabel=element('label','','Directed road on this route'),roadChoice=element('select');roadChoice.id='mission-disruption-edge';roadLabel.append(roadChoice);
const conditionLabel=element('label','','TEST condition'),conditionChoice=element('select');conditionChoice.id='mission-disruption-condition';conditionChoice.add(new Option('Close road · synthetic TEST','CLOSURE'));conditionChoice.add(new Option('Reopen a closed road · synthetic TEST','REOPEN'));conditionLabel.append(conditionChoice);
const applyDisruption=element('button','','Apply TEST condition & reassess');applyDisruption.id='mission-disruption-apply';applyDisruption.type='button';disruption.append(roadLabel,conditionLabel,applyDisruption);routeReview.append(disruption);
$('mission-panel').insertBefore(routeReview,$('mission-actions'));
if(workspace==='control'){routeReview.insertBefore(document.querySelector('[data-mission=APPROVE]'),disruption);const advanced=disclosure($('mission-panel'),[$('driver-guidance')],'Advanced journey evidence');$('position-return')?.addEventListener('click',()=>{advanced.open=true;});}
let reviewContext=null,roadSignature='',fleetMission;
const fleetTools=workspace==='crew'?disclosure($('mission-actions'),[$('fleet-id').closest('label'),$('fleet-save'),$('fleet-unavailable')],'TEST fleet participation',true):null;
if(fleetTools)fleetTools.id='crew-fleet-tools';
const reviewCurrent=scope=>scope.auth===authGeneration&&scope.mission===selectedMission?.id&&role==='operator';
function renderRouteReview(){
 const m=selectedMission,r=m?.recommendation,g=m?.guidance;
 if(fleetTools&&fleetMission!==m?.id){fleetTools.open=!m;fleetMission=m?.id;}
 const allowed=['ASSIGNED','EN_ROUTE_TO_INCIDENT','HOSPITAL_CONFIRMED','EN_ROUTE_TO_HOSPITAL'];
 routeReview.hidden=!['operator','crew'].includes(role)||!r||!allowed.includes(m?.state);
 if(routeReview.hidden){routeDestination.textContent='';routeReason.textContent='';routeSource.textContent='';routeEvidence.textContent='';routeState.textContent='';$('route-review-eta').textContent='';$('route-review-distance').textContent='';roadChoice.replaceChildren();reviewContext=null;roadSignature='';return;}
 if(!reviewContext||reviewContext.auth!==authGeneration||reviewContext.mission!==m.id)reviewContext={auth:authGeneration,mission:m.id,closed:null};
 const approved=['APPROVED','ACKNOWLEDGED'].includes(r.status),pending=r.status==='PENDING_OPERATOR_REVIEW';
 routeReview.dataset.tone=approved?'approved':'review';
 routeState.textContent=approved?'Approved path · explicit arrival required':pending?'Review required · arrival locked':'Route unavailable · ask the operator';
 routeDestination.textContent=(g?.leg==='HOSPITAL'?'To hospital: ':'To incident: ')+(g?.destination||'Destination unavailable');
 $('route-review-eta').textContent=g?.usable?String(Math.ceil(g.eta_seconds/60)):'—';
 $('route-review-distance').textContent=g?.usable?(g.distance_m>=1000?(g.distance_m/1000).toFixed(1)+' km':Math.round(g.distance_m)+' m'):'—';
 routeReason.textContent=pending?'A new recommendation needs exact operator review before continuing.':approved?'Forward progress follows this approved path. Changes require a fresh review.':'Refresh current state or ask the operator for a usable route.';
 const provenance=g?.eta_provenance||r.eta_provenance,fraction=provenance?.observed_fraction;
 routeSource.textContent=!g?.usable?'Estimate unavailable until a usable route is reviewed.':!provenance?'Observation provenance unavailable; estimates only.':typeof fraction==='number'&&fraction>0?Math.round(fraction*100)+'% of route distance uses labelled observations; remaining costs are estimated.':'Road-speed estimates; no observation-backed route distance.';
 routeEvidence.textContent=[r.decision,r.reason].filter(Boolean).map(value=>value.replaceAll('_',' ').toLowerCase()).join(' · ')+' · Route data: '+(provenance?.label||r.eta_label||'Unavailable')+(typeof fraction==='number'?' · '+Math.round(fraction*100)+'% observed route distance':'')+' · '+(r.traffic_source||'UNAVAILABLE')+'. No field validation.';
 disruption.hidden=role!=='operator'||!state?.traffic?.offline_test_enabled;
 const active=new Set((state?.traffic?.active_closures||[]).flatMap(row=>(row.matched_sumo_edges||[]).filter(edge=>row.edge_coverages?.[edge]>=.95&&geo?.roads?.[edge])));
 const edges=[...new Set([...(r.route||[]),...active,...(reviewContext.closed?[reviewContext.closed]:[])])],signature=JSON.stringify([m.id,edges,[...active]]);
 if(signature!==roadSignature){const previous=roadChoice.value;roadChoice.replaceChildren();for(const edge of edges)roadChoice.add(new Option((geo?.roads?.[edge]?.name||edge)+(active.has(edge)?' · active TEST closure':edge===reviewContext.closed?' · last selected TEST road':''),edge));if(edges.includes(previous))roadChoice.value=previous;roadSignature=signature;}
 applyDisruption.disabled=role!=='operator'||connectionUnavailable||uncertainWrite||missionBusy||!roadChoice.value;
}
applyDisruption.onclick=()=>missionWrite(async()=>{
 const scope=reviewContext&&{...reviewContext},edge=roadChoice.value,condition=conditionChoice.value;
 if(!scope||!reviewCurrent(scope)||!edge)return;
 await api('traffic-test',{edge,condition});if(!reviewCurrent(scope))return;
 reviewContext.closed=condition==='CLOSURE'?edge:null;roadSignature='';
 await api('mission-reassess',{id:scope.mission});if(!reviewCurrent(scope))return;
 await missionRefresh();if(reviewCurrent(scope))say('SYNTHETIC '+(condition==='CLOSURE'?'closure':'reopening')+' applied. Review the current route and approve its exact recommendation before continuing.');
});
const guidanceBeforeReview=renderDriverGuidance;renderDriverGuidance=function(){guidanceBeforeReview();renderRouteReview();};
const workspaceBeforeReview=renderWorkspace;renderWorkspace=function(){workspaceBeforeReview();renderRouteReview();};
renderRouteReview();
