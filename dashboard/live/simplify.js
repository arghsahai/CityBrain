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
