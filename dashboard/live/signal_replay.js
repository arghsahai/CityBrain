'use strict';
// Bounded recorded SUMO samples only. No simulator/provider/control endpoint.
let replayTimer=null,replaySignature='',replayData=null,replayIndex=0,replayArm='priority';
const replayPanel=element('section','recorded-playback');replayPanel.id='signal-playback';replayPanel.hidden=true;replayPanel.append(element('h2','','Recorded green corridor'),element('small','','ISOLATED SYNTHETIC NETWORK · SAVED SAMPLES · NOT LIVE'));
const replaySvg=svgElement('svg',{viewBox:'0 0 660 350',role:'img','aria-label':'Recorded synthetic junctions and TEST ambulance position'});replaySvg.id='signal-playback-map';replayPanel.append(replaySvg);
const replayControls=element('div','replay-controls'),armLabel=element('label','','Comparison arm'),armChoice=element('select');armChoice.id='signal-playback-arm';for(const arm of ['normal','priority'])armChoice.add(new Option(arm==='normal'?'Normal · no interventions':'Simulated priority',arm));armChoice.value=replayArm;armLabel.append(armChoice);const replayButton=element('button','','Play saved recording (4×)');replayButton.id='signal-playback-toggle';replayButton.type='button';replayControls.append(armLabel,replayButton);replayPanel.append(replayControls);
const sliderLabel=element('label','','Saved simulation time'),replaySlider=element('input');replaySlider.type='range';replaySlider.id='signal-playback-time';replaySlider.min='0';replaySlider.step='1';sliderLabel.append(replaySlider);replayPanel.append(sliderLabel);
const replayStatus=element('p');replayStatus.id='signal-playback-status';replayStatus.setAttribute('role','status');replayPanel.append(replayStatus);
const replayStates=element('div','replay-states');replayStates.id='signal-playback-states';replayPanel.append(replayStates,element('p','','Positions and signal read-backs are recorded simulation samples in metres. Missing samples do not prove passage or arrival. Final restoration/arrival claims come only from the reviewed recording metrics.'));
function signalReason(code){return {
 MAPPED_TEST_AMBULANCE_APPROACH:'Mapped TEST ambulance requested priority.',
 REQUEST_CANCELLED_BEFORE_INTERVENTION:'Request cancelled before any grant.',
 MINIMUM_GREEN_AND_CLEARANCE_REQUIRED:'Minimum green and clearance required before the grant.',
 SINGLE_MOVEMENT_BOUNDED_SIMULATION_GRANT:'One mapped movement received a bounded simulated grant.',
 ROUTE_CHANGED_OR_VEHICLE_UNOBSERVED:'Route changed or vehicle was unobserved; no passage inferred.',
 PASSAGE_OBSERVED_ON_EXPECTED_OUTGOING_LANE:'Passage recorded on the expected outgoing lane.',
 VEHICLE_UNOBSERVED:'Vehicle unobserved; passage is unknown.',
 MAXIMUM_PRIORITY_TIMEOUT:'Maximum simulated priority interval reached.',
 BOUNDED_PRIORITY_FINISHED:'Bounded simulated priority finished.',
 CONTROLLER_FAILURE_NO_VERIFIED_RESTORATION:'Controller failed safe. Owned simulation stopped; restoration is not verified.'
 }[code]||'No recorded transition reason.';}
function signalReadback(row,at){
 if(!row.readback)return 'Read-back unavailable; no restoration inferred.';
 const sampled=typeof row.readback_time==='number'?'saved t='+row.readback_time+' s'+(typeof at==='number'&&at>row.readback_time?' · '+(at-row.readback_time)+' s before this frame':''):'sample time unknown';
 return (row.state==='FAILED_SAFE'?'Earlier read-back; no current confirmation: ':'Recorded read-back: ')+row.readback.state+' · program '+row.readback.program+' · '+sampled;
}
function renderSignalExplanation(record){
 if(role!=='operator'||!record?.available)return;
 const p=record.metrics.priority,metric=(value,digits=0)=>typeof value==='number'?value.toFixed(digits):'unavailable';
 if(!record.valid_comparison)$('signal-demo-metrics').textContent='Comparison unavailable · incomplete or changed-route diagnostic. Do not infer a travel benefit. Recorded priority travel: '+metric(p.ambulance_travel_seconds)+' s; background mean time loss: '+metric(p.background_mean_time_loss_seconds,2)+' s ('+p.background_completed+' completed). Restoration '+(p.restoration_success?'verified in the saved run.':'NOT VERIFIED.');
 $('signal-demo-junctions').replaceChildren();$('signal-demo-events').replaceChildren();
 for(const junction of record.junctions){
  item($('signal-demo-junctions'),junction.junction+' · '+junction.state,[junction.interventions+' saved simulation intervention(s)',junction.state==='FAILED_SAFE'?'Restoration NOT VERIFIED; owned simulation stopped.':junction.interventions?'Restoration read-back verified: '+junction.restoration_verified:'No priority grant applied',signalReadback(junction),signalReason(junction.reason)]);
  for(const event of junction.events){const row=element('li','',junction.junction+' · saved t='+event.time+' s · '+event.state+' · '+signalReason(event.reason)+' '+signalReadback(event,event.time));$('signal-demo-events').append(row);}
 }
}
$('signal-demo-panel').insertBefore(replayPanel,$('signal-demo-junctions'));
function pauseReplay(){if(replayTimer)clearInterval(replayTimer);replayTimer=null;replayButton.textContent='Play saved recording (4×)';}
function clearReplay(){pauseReplay();replayData=null;replaySignature='';replaySvg.replaceChildren();replayStates.replaceChildren();replayStatus.textContent='';replayPanel.hidden=true;}
function drawReplay(){
 if(!replayData||role!=='operator')return clearReplay();
 const frames=replayData.arms[replayArm],frame=frames[replayIndex],geometry=replayData.geometry,bounds=geometry.bounds;
 const point=p=>[30+(p[0]-bounds[0])/(bounds[2]-bounds[0])*600,320-(p[1]-bounds[1])/(bounds[3]-bounds[1])*280];
 replaySlider.max=String(frames.length-1);replaySlider.value=String(replayIndex);replaySlider.setAttribute('aria-valuetext',frame.time+' saved simulation seconds');replaySvg.replaceChildren();
 for(const road of geometry.roads)replaySvg.append(svgElement('polyline',{points:road.map(p=>point(p).join(',')).join(' '),fill:'none',stroke:'var(--road)','stroke-width':8,'stroke-linecap':'round'}));
 const labels={NORMAL:'Normal',PRIORITY_REQUESTED:'Requested',CLEARANCE:'Clearance',SIMULATED_PRIORITY_ACTIVE:'Grant',RESTORING:'Restoring',RESTORED:'Restored',FAILED_SAFE:'Failed safe'};
 for(const junction of geometry.junctions){const [x,y]=point(junction.coordinates),observed=frame.junctions.find(row=>row.junction===junction.id),active=observed.state==='SIMULATED_PRIORITY_ACTIVE';replaySvg.append(svgElement('circle',{cx:x,cy:y,r:14,fill:active?'var(--blue)':'var(--surface)',stroke:'var(--ink)','stroke-width':2}));
  const name=svgElement('text',{x,y:y-30,'text-anchor':'middle',fill:'var(--ink)'});name.style.fontSize='22px';name.textContent=junction.id;replaySvg.append(name);
  const label=svgElement('text',{x,y:y+50,'text-anchor':'middle',fill:'var(--ink)'});label.style.fontSize='18px';label.textContent=labels[observed.state];replaySvg.append(label);
  if(observed.readback)for(const [i,value] of [...observed.readback.state].entries())replaySvg.append(svgElement('circle',{cx:x-28+(i%6)*11,cy:y+70+Math.floor(i/6)*12,r:4,fill:value==='r'?'#d6494c':value==='y'?'#c18a10':'#199666'}));
 }
 if(frame.ambulance){const [x,y]=point(frame.ambulance.coordinates);replaySvg.append(svgElement('circle',{cx:x,cy:y,r:10,fill:'var(--blue)',stroke:'var(--surface)','stroke-width':3}));const name=svgElement('text',{x:Math.min(570,Math.max(70,x)),y:y-65,'text-anchor':'middle',fill:'var(--ink)'});name.style.fontSize='18px';name.textContent='TEST ambulance';replaySvg.append(name);}
 replayStatus.textContent=replayArm.toUpperCase()+' · saved t='+frame.time+' s · '+(frame.ambulance?'recorded speed '+frame.ambulance.speed_mps.toFixed(1)+' m/s':'Vehicle not observed in this saved frame')+' · not live telemetry';
 replayStates.replaceChildren();for(const junction of frame.junctions){const card=element('div','stat-card');card.append(element('b','',junction.junction+' · '+junction.state),element('p','',signalReason(junction.reason)),element('small','',signalReadback(junction,frame.time)));replayStates.append(card);}
}
armChoice.onchange=()=>{pauseReplay();replayArm=armChoice.value;replayIndex=0;drawReplay();};replaySlider.oninput=()=>{pauseReplay();replayIndex=Number(replaySlider.value);drawReplay();};
replayButton.onclick=()=>{if(replayTimer)return pauseReplay();if(!replayData)return;if(replayIndex>=replayData.arms[replayArm].length-1)replayIndex=0;replayButton.textContent='Pause saved recording';replayTimer=setInterval(()=>{if(!replayData||role!=='operator')return clearReplay();if(++replayIndex>=replayData.arms[replayArm].length){replayIndex--;pauseReplay();}drawReplay();},250);};
const baseSignalDemo=renderSignalDemo;renderSignalDemo=function(record){baseSignalDemo(record);renderSignalExplanation(record);if(role!=='operator'||!record?.available||!record.replay)return clearReplay();const signature=JSON.stringify(record.replay);if(signature===replaySignature)return;pauseReplay();replaySignature=signature;replayData=record.replay;replayIndex=0;replayPanel.hidden=false;drawReplay();};
window.addEventListener('pagehide',clearReplay);document.addEventListener('visibilitychange',()=>{if(document.hidden)pauseReplay();});
