'use strict';
// Known rejected requests only: never replay a write or choose a direction automatically.
let missionRoadChoice=null,roadChoiceEntity=null;
const roadBox=element('section','context-card');roadBox.id='mission-road-choice';roadBox.hidden=true;roadBox.setAttribute('aria-labelledby','road-choice-title');
const roadHeading=element('h2','','Choose the intended TEST road');roadHeading.id='road-choice-title';
const roadHelp=element('p','','Several directed roads match this point. Inspect the highlighted geometry. Choosing only prepares recovery; explicitly retry your original action afterwards. Geometry matching is not field validation.');
const missionRoadLabel=element('label','','Candidate directed road'),roadSelect=element('select');roadSelect.id='mission-road-candidate';missionRoadLabel.append(roadSelect);
const roadCandidateSummary=element('p');roadCandidateSummary.id='mission-road-summary';roadCandidateSummary.setAttribute('aria-live','polite');
const roadExact=element('code');disclosure(roadBox,[roadExact],'Advanced directed-road identifier');
const roadConfirm=element('button','','Use this road for explicit retry');roadConfirm.id='mission-road-confirm';roadConfirm.type='button';
const roadCancel=element('button','','Dismiss road choice');roadCancel.type='button';roadCancel.id='mission-road-dismiss';roadBox.prepend(roadHeading,roadHelp,missionRoadLabel,roadCandidateSummary);roadBox.append(roadConfirm,roadCancel);$('mission-panel').prepend(roadBox);
function roadMissionSignature(){const m=selectedMission;return JSON.stringify([$('mission-choice').value,m?.id,m?.incident_id,m?.state,m?.ambulance_id,m?.recommendation?.id]);}
function captureMissionRoadRequest(path,body){
 if(!body||!['operator','crew'].includes(role))return null;
 const incident=['mission-rank','mission-route'].includes(path)||(path==='mission-action'&&body.action==='ASSIGN');
 const position=['mission-position','fleet'].includes(path);
 if(!incident&&!position)return null;
 if(incident&&body.id!==selectedMission?.id||path==='mission-position'&&body.id!==selectedMission?.id)return null;
 const retry=path==='mission-action'?'[data-mission=ASSIGN]':path==='fleet'?(body.available?'#fleet-save':'#fleet-unavailable'):'#'+path;
 return {retry,target:incident?'mission-incident-edge':'mission-edge',mission:roadMissionSignature(),point:position?JSON.stringify(body.coordinates):null,resource:path==='fleet'?body.id:null};
}
function currentRoadChoice(choice=missionRoadChoice){return !!choice&&choice.generation===authGeneration&&choice.credential===token&&['operator','crew'].includes(role)&&!connectionUnavailable&&!uncertainWrite&&choice.request.mission===roadMissionSignature()&&(!choice.request.point||choice.request.point===JSON.stringify(pointInput()))&&(!choice.request.resource||choice.request.resource===$('fleet-id').value);}
function clearMissionRoadChoice(){missionRoadChoice=null;roadBox.hidden=true;roadSelect.replaceChildren();roadExact.textContent='';roadCandidateSummary.textContent='';draw();}
function offerMissionRoadChoice(error){
 if(error.status!==400||error.message!=='AMBIGUOUS_DIRECTION_SELECT_EDGE'||!error.roadRequest||obsoleteResponse(error)||connectionUnavailable||uncertainWrite)return false;
 const candidates=Array.isArray(error.detail)?error.detail.filter(c=>geo?.roads[c.edge]&&Array.isArray(c.coordinates)&&c.coordinates.length===2&&c.coordinates.every(Number.isFinite)&&Number.isFinite(c.distance_m)):[];
 const choice={request:error.roadRequest,generation:authGeneration,credential:token,candidates};
 if(!currentRoadChoice(choice))return true; // Discard a response for an obsolete mission/position.
 if(!candidates.length)return false;
 missionRoadChoice=choice;roadHelp.textContent='Several directed roads match this point. Inspect the highlighted geometry. Choosing only prepares recovery; explicitly retry “'+(document.querySelector(choice.request.retry)?.textContent||'the original action')+'” afterwards. Geometry matching is not field validation.';roadSelect.replaceChildren(new Option('Select a road to inspect…',''));
 candidates.forEach((c,index)=>roadSelect.add(new Option((geo.roads[c.edge].name===c.edge?'Mapped TEST road':geo.roads[c.edge].name||'Mapped TEST road')+' · match '+(index+1),c.edge)));
 roadConfirm.disabled=true;roadBox.hidden=false;roadExact.textContent='No road selected';roadCandidateSummary.textContent='Select a candidate to see its distance and geometry.';say('Road direction needs your review. Choose an actual candidate; no action has been retried.');roadBox.scrollIntoView({block:'nearest'});roadSelect.focus();return true;
}
roadSelect.onchange=()=>{
 if(!currentRoadChoice())return clearMissionRoadChoice();
 const candidate=missionRoadChoice.candidates.find(c=>c.edge===roadSelect.value);roadConfirm.disabled=!candidate;roadExact.textContent=candidate?candidate.edge+' · '+candidate.direction:'No road selected';
 roadCandidateSummary.textContent=candidate?(geo.roads[candidate.edge].name===candidate.edge?'Mapped TEST road':geo.roads[candidate.edge].name||'Mapped TEST road')+' · '+candidate.distance_m.toFixed(1)+' m from submitted point · arrow follows directed geometry, not device heading. No action submitted.':'Select a candidate to inspect.';
 if(candidate){const points=geo.roads[candidate.edge].coordinates,x=points.map(p=>p[0]),y=points.map(p=>p[1]);camera([Math.min(...x)-.00025,Math.min(...y)-.00025,Math.max(...x)+.00025,Math.max(...y)+.00025]);}else draw();
};
roadConfirm.onclick=()=>{
 if(!currentRoadChoice())return clearMissionRoadChoice();
 const candidate=missionRoadChoice.candidates.find(c=>c.edge===roadSelect.value);if(!candidate)return;
 const field=$(missionRoadChoice.request.target);field.value=candidate.edge;let parent=field.parentElement;while(parent){if(parent.tagName==='DETAILS')parent.open=true;parent=parent.parentElement;}
 clearMissionRoadChoice();say('Directed road prepared. Review the advanced recovery field, then explicitly retry your original action. No assignment, route or position was submitted.');field.focus();
};
roadCancel.onclick=()=>{const origin=currentRoadChoice()?document.querySelector(missionRoadChoice.request.retry):null;clearMissionRoadChoice();origin?.focus();};
for(const id of ['mission-choice','longitude','latitude','fleet-id'])$(id).addEventListener('input',()=>{if(missionRoadChoice)clearMissionRoadChoice();});
const roadBaseDraw=draw;draw=function(){
 if(missionRoadChoice&&!currentRoadChoice()){missionRoadChoice=null;roadBox.hidden=true;roadSelect.replaceChildren();roadExact.textContent='';roadCandidateSummary.textContent='';}
 roadBaseDraw();$('fallback').querySelectorAll('.road-choice-preview,.road-choice-pin').forEach(n=>n.remove());if(roadChoiceEntity&&viewer)viewer.entities.remove(roadChoiceEntity);roadChoiceEntity=null;
 const candidate=currentRoadChoice()?missionRoadChoice.candidates.find(c=>c.edge===roadSelect.value):null;if(!candidate)return;
 const coordinates=geo.roads[candidate.edge].coordinates;
 if(useFallback){const defs=svgElement('defs',{class:'road-choice-pin'}),arrow=svgElement('marker',{id:'road-choice-arrow',viewBox:'0 0 10 10',refX:9,refY:5,markerWidth:4,markerHeight:4,orient:'auto'});arrow.append(svgElement('path',{d:'M 0 0 L 10 5 L 0 10 z',fill:'#bb5b00'}));defs.append(arrow);$('fallback').append(defs);svgLine($('fallback'),coordinates,{class:'road-choice-preview',fill:'none',stroke:'#bb5b00','stroke-width':6,'stroke-dasharray':'8 4','marker-end':'url(#road-choice-arrow)'});const [x,y]=xy(candidate.coordinates);$('fallback').append(svgElement('circle',{class:'road-choice-pin',cx:x,cy:y,r:8*1000/Math.max(250,$('fallback').clientWidth),fill:'none',stroke:'#bb5b00','stroke-width':3}));}
 else if(viewer){roadChoiceEntity=viewer.entities.add({polyline:{positions:mapLine(coordinates,10),width:8,material:new Cesium.PolylineArrowMaterialProperty(Cesium.Color.fromCssColorString('#bb5b00'))}});viewer.scene.requestRender();}
};
const roadBaseWorkspace=renderWorkspace;renderWorkspace=function(){roadBaseWorkspace();if(missionRoadChoice&&!currentRoadChoice())clearMissionRoadChoice();};
