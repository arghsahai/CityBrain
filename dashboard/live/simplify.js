'use strict';
// Presentation only: existing controls, scoped API and mutation/session gates remain authoritative.
if(workspace==='control'){
 const panel=$('mission-panel'),aside=$('workspace-actions');
 panel.querySelector('h2').textContent='Selected TEST mission';
 const intro=panel.querySelector('p');intro.textContent='Choose a mission, review the next decision, then explicitly confirm each TEST action.';
 const next=element('div','mission-summary');next.id='control-next';next.append($('mission-state'),$('driver-next'));panel.insertBefore(next,$('mission-refresh'));
 const empty=element('p','empty-state');empty.id='control-empty';panel.insertBefore(empty,missionSheet);
 const manual=disclosure(missionSheet,[],'Advanced TEST positions and road matching');manual.id='mission-advanced';
 for(const id of ['fleet-id','mission-incident-edge','mission-edge'])manual.append($(id).closest('label'));
 manual.append($('workspace-position'),$('fleet-save'),$('fleet-unavailable'),$('mission-position'));
 for(const node of [...missionSheet.children])if(node.tagName==='P'&&node.textContent.startsWith('Use the longitude'))node.remove();
 // Direction recovery belongs to the selected context, outside a closed diagnostic panel.
 panel.insertBefore($('direction-box'),next);
 const resources=element('section','context-card');resources.id='control-resources';resources.append(element('h2','','Available TEST ambulances'),$('mission-rank'),$('fleet-ranking'),document.querySelector('[data-mission=ASSIGN]'));missionSheet.prepend(resources);
 const transport=element('section','context-card');transport.id='control-transport';transport.append(element('h2','','Destination coordination'));
 for(const id of ['hospital-rank','hospital-candidates','transport-status'])transport.append($(id));
 const destinationDetails=disclosure(transport,[$('mission-hospital').closest('label')],'Advanced facility identifier');destinationDetails.id='destination-identifier';
 for(const action of ['REQUEST_TRANSPORT','CONFIRM_HOSPITAL','CANCEL_TRANSPORT','RESELECT_HOSPITAL','COMPLETE_NO_TRANSPORT'])transport.append(document.querySelector('[data-mission='+action+']'));
 missionSheet.append(transport);
 const qualification=$('crew-qualified').closest('label');
 const fleet=element('section','panel');fleet.id='fleet-workspace';fleet.append(element('h2','','Fleet and crew'),element('p','','TEST resource administration. Ranking and assignment belong to the selected mission.'));
 const fleetList=element('div');fleetList.id='fleet-resources';fleet.append(fleetList);let fleetSignature='';
 const fleetLink=element('a','','Edit manual TEST resource position and availability');fleetLink.href='#mission-advanced';fleetLink.onclick=()=>{manual.open=true;missionSheet.open=true;};fleet.append(fleetLink);
 const enrolment=disclosure(fleet,[$('crew-admin')],'Advanced scoped TEST crew credentials');enrolment.id='fleet-enrolment';aside.append(fleet);
 const nav=document.querySelector('.operations-nav');nav.replaceChildren();
 for(const [label,id] of [['Incidents','operator-panel'],['Active missions','mission-panel'],['Fleet','fleet-workspace'],['Hospitals','hospital-panel'],['Traffic','coverage-panel'],['Simulation','signal-demo-panel']]){const link=element('a','',label);link.href='#'+id;nav.append(link);}
 const cancelled=document.querySelector('[data-mission=CANCEL]');panel.append(cancelled);
 $('driver-edit-position').addEventListener('click',()=>{manual.open=true;missionSheet.open=true;});
 const stages={REPORTED:['VERIFY','CANCEL'],VERIFIED:['ASSIGN','CANCEL'],ASSIGNED:['APPROVE','START','CANCEL'],EN_ROUTE_TO_INCIDENT:['APPROVE','ARRIVE','CANCEL'],AT_INCIDENT:['ASSESS','CANCEL'],ASSESSED:['REQUEST_TRANSPORT','CONFIRM_HOSPITAL','CANCEL_TRANSPORT','COMPLETE_NO_TRANSPORT','CANCEL'],HOSPITAL_CONFIRMED:['APPROVE','START','CANCEL_TRANSPORT','RESELECT_HOSPITAL','CANCEL'],EN_ROUTE_TO_HOSPITAL:['APPROVE','ARRIVE','CANCEL_TRANSPORT','RESELECT_HOSPITAL','CANCEL']};
 let context='';
 function renderSimpleControl(){
  const authorized=role==='operator',m=selectedMission,stage=m?.state,active=!!m&&!['COMPLETED','CANCELLED'].includes(stage),atSite=stage==='AT_INCIDENT',assessed=stage==='ASSESSED';
  fleet.hidden=!authorized;fleet.classList.toggle('workspace-hidden',!authorized);
  $('crew-admin').classList.toggle('workspace-hidden',!authorized);
  if(!authorized){manual.open=false;destinationDetails.open=false;enrolment.open=false;fleetList.replaceChildren();fleetSignature='';context='';return;}
  const signature=JSON.stringify(missionFleet);
  if(signature!==fleetSignature){
   const focused=fleetList.contains(document.activeElement)?document.activeElement.dataset.fleetResource:null;
   fleetSignature=signature;fleetList.replaceChildren();
   for(const resource of missionFleet){const card=element('button','resource-card');card.type='button';card.dataset.fleetResource=resource.id;card.append(element('b','',resource.id),element('span','',resource.mission_id?'Assigned to a TEST mission':resource.available?'Reported available':'Reported unavailable'),element('small','',resource.source+' · reported TEST position'));
    card.onclick=()=>{if(resource.position?.coordinates){focusPoint(resource.position.coordinates);say(resource.id+' actual reported TEST position focused. No assignment was made.');}};
    card.disabled=!resource.position?.coordinates;fleetList.append(card);
   }
   if(!missionFleet.length)fleetList.textContent='No reported TEST resources. Open manual recovery to register a resource.';
   if(focused)[...fleetList.children].find(card=>card.dataset.fleetResource===focused)?.focus();
  }
  if(context!==m?.id){manual.open=false;destinationDetails.open=false;context=m?.id;}
  empty.hidden=!!m;empty.textContent='No TEST missions yet. New citizen reports appear in Incidents; refresh after submitting a report.';
  resources.hidden=stage!=='VERIFIED'||!!m?.recovery;
  $('mission-rank').disabled=missionBusy||stage!=='VERIFIED'||!!m?.recovery;
  assessmentCard.hidden=!atSite||!!m?.recovery;
  for(const button of panel.querySelectorAll('[data-mission]')){
   const action=button.dataset.mission;
   const show=(stages[stage]||[]).includes(action)&&(!m?.recovery||action==='CANCEL')&&(action!=='APPROVE'||m?.recommendation?.status==='PENDING_OPERATOR_REVIEW')&&(action!=='START'||m?.recommendation?.status==='APPROVED');
   button.classList.toggle('stage-hidden',!show);
  }
  $('mission-route').classList.toggle('stage-hidden',!['ASSIGNED','HOSPITAL_CONFIRMED'].includes(stage)||!!m?.recovery||!!m?.recommendation&&m.recommendation.status!=='UNAVAILABLE');
  $('crew-confirmed').closest('label').classList.toggle('stage-hidden',!stage?.startsWith('EN_ROUTE')||!!m?.recovery);
  qualification.classList.toggle('stage-hidden',!atSite&&!assessed&&!m?.hospital_id||!!m?.recovery);
  if(atSite&&qualification.parentElement!==assessmentCard)assessmentCard.insertBefore(qualification,assessmentCard.querySelector('button'));
  else if(!atSite&&qualification.parentElement!==transport)transport.prepend(qualification);
  transport.hidden=!(assessed||m?.hospital_id)||!!m?.recovery;
  $('hospital-rank').classList.toggle('stage-hidden',!assessed);destinationDetails.hidden=!assessed;
  manual.hidden=false;
  // Keep the next meaningful context before advanced fields. No form is duplicated.

 }
 const previousWorkspace=renderWorkspace;renderWorkspace=function(){previousWorkspace();renderSimpleControl();};
 const previousGuidance=renderDriverGuidance;renderDriverGuidance=function(){previousGuidance();renderSimpleControl();};
 renderSimpleControl();
}

if(workspace==='citizen'){
 const form=$('report-form'),locationCard=element('section','selected-location');locationCard.append(element('small','','1 · CHOOSE AND CONFIRM LOCATION'));
 const selected=element('p');selected.id='citizen-location-summary';selected.setAttribute('role','status');locationCard.append(selected);form.prepend(locationCard);
 const coordinates=disclosure(form,[$('longitude').closest('.pair')],'Advanced coordinate recovery');coordinates.id='citizen-coordinates';
 const optional=disclosure(form,[$('description').closest('label')],'Optional TEST incident detail');optional.id='citizen-detail';
 const receipt=disclosure($('receipt-panel'),[$('citizen-id'),$('citizen-check')],'Private receipt and recovery');receipt.id='citizen-recovery';
 const access=element('details','panel');access.id='citizen-access';access.append(element('summary','','Authorized TEST workspace sign-in'),$('access-panel'));$('workspace-actions').append(access);
 form.addEventListener('invalid',event=>{if(coordinates.contains(event.target))coordinates.open=true;},true);
 function selectedLocation(){const valid=[$('longitude'),$('latitude')].every(n=>n.value.trim()!==''&&Number.isFinite(Number(n.value)));selected.textContent=valid?'Location selected. Confirm the map point before reporting. Road matching is checked on submission; no address is inferred.':'Tap a road on the map or choose your current location. Nothing is reported until you confirm and submit.';}
 for(const id of ['longitude','latitude'])$(id).addEventListener('input',selectedLocation);
 const previousPin=setPin;setPin=function(point){previousPin(point);selectedLocation();renderProduct();};
 selectedLocation();
}

if(workspace==='crew'){
 const panel=$('mission-panel'),header=$('mission-summary'),recovery=disclosure(missionSheet,[],'Manual TEST position and resource recovery');recovery.id='crew-test-recovery';
 recovery.append(element('p','','While parked, select a map point or enter coordinates, confirm the directed road if needed, then explicitly update the TEST position. This never confirms arrival.'));
 recovery.append($('workspace-position'),$('mission-incident-edge').closest('label'),$('mission-edge').closest('label'),$('mission-position'));
 if(fleetTools)recovery.append(fleetTools);
 for(const node of [...missionSheet.children])if(node.tagName==='P'&&node.textContent.startsWith('Use the longitude'))node.remove();
 const journey=disclosure(panel,[$('driver-guidance')],'Journey details and TEST location sharing');journey.id='crew-journey-details';
 header.append($('driver-edit-position'),$('gps-stop'),$('gps-status'));
 const fix=element('p','location-summary');fix.id='crew-location-summary';header.append(fix);
 const share=element('button','','TEST location settings');share.id='crew-location-settings';share.type='button';share.onclick=()=>{journey.open=true;gpsSettings.open=true;$('gps-consent').focus();};header.append(share);
 $('driver-edit-position').textContent='Manual TEST position';$('driver-edit-position').addEventListener('click',()=>{recovery.open=true;missionSheet.open=true;});
 $('position-return').addEventListener('click',()=>{journey.open=true;});
 const previousPoint=selectPoint;selectPoint=function(point){previousPoint(point);if(role==='crew'){recovery.open=true;missionSheet.open=true;say('Map point selected for manual TEST recovery. Review direction, then explicitly update position. Arrival is a separate confirmation.');}};
 let identity='';
 function renderSimpleCrew(){
  if(role!=='crew'){recovery.open=false;journey.open=false;fix.textContent='';identity='';return;}
  if(identity!==selectedMission?.id){recovery.open=false;journey.open=false;identity=selectedMission?.id;}
  const g=selectedMission?.guidance;
  fix.textContent=g?.position_source==='DEVICE_GPS_TEST'?(g.position_stale?'Device fix stale':'Device TEST fix')+(typeof g.device?.accuracy_m==='number'?' · accuracy ±'+Math.round(g.device.accuracy_m)+' m':'')+' · '+(g.position_updated_at?new Date(g.position_updated_at).toLocaleTimeString():'time unknown'):'Manual TEST position · no device tracking';
  share.hidden=!selectedMission||!!selectedMission.recovery;
 }
 const previousWorkspace=renderWorkspace;renderWorkspace=function(){previousWorkspace();renderSimpleCrew();};
 const previousGuidance=renderDriverGuidance;renderDriverGuidance=function(){previousGuidance();renderSimpleCrew();};
 renderSimpleCrew();
}

if(workspace==='hospital'){
 const panel=$('hospital-panel'),editor=disclosure(panel,[$('facility-save-status'),$('hospital-form')],'Update reported availability and capabilities');editor.id='facility-editor';
 const sources=disclosure(panel,[$('hospitals')],'Facility source and access limitations');sources.id='facility-source';
 $('transport-inbox').querySelector('h2').textContent='TEST transport coordination';
 let grouped='';
 function renderHospitalGroups(){
  if(role!=='hospital'){editor.open=false;sources.open=false;grouped='';return;}
  const list=$('transport-requests'),cards=[...list.children].filter(n=>n.dataset.request),signature=JSON.stringify([authGeneration,cards.map(n=>[n.dataset.request,n.dataset.transportGroup])]);
  if(signature===grouped&&list.querySelector('[data-transport-heading]'))return;
  grouped=signature;$('hospital-qualified').closest('label').hidden=!cards.some(card=>card.dataset.transportGroup==='incoming');const focused=list.contains(document.activeElement)?document.activeElement:null;list.replaceChildren();
  for(const [key,title,empty] of [['incoming','Incoming requests','No pending TEST transport decisions.'],['accepted','Accepted transports','No active accepted TEST transports.'],['history','Request history','No closed, declined or expired TEST requests.']]){
   const selected=cards.filter(card=>card.dataset.transportGroup===key),heading=element('h3','',title+' · '+selected.length);heading.dataset.transportHeading=key;list.append(heading);
   if(!selected.length)list.append(element('p','empty-state',empty));
   else for(const card of selected)list.append(card);
  }
  // Reordering existing cards preserves logical reading/tab order and the same handlers.
  if(focused?.isConnected&&document.activeElement!==focused)focused.focus();
 }
 const previousWorkspace=renderWorkspace;renderWorkspace=function(){previousWorkspace();renderHospitalGroups();};
 const previousInbox=refreshTransportInbox;refreshTransportInbox=async function(){const generation=authGeneration;await previousInbox();if(generation===authGeneration)renderHospitalGroups();};
 renderHospitalGroups();
}
