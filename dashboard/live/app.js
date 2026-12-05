'use strict';
const $=id=>document.getElementById(id);
let token='',role=null,facility=null,crewSession=null,geo=null,state=null,viewer=null,useFallback=false,pin=null,pinMode='report',pendingDirection=null,dynamic=[],viewBounds=null,tilesEnabled=false;
const incidentEdges=new Map(),renderedLists={};
let authPendingGeneration=null,routingMismatch=false,reportPending=null,reportDraftVersion=0;
let authGeneration=0,stateRequest=0,refreshing=0,connectionUnavailable=false,reconnectPending=false,uncertainWrite=false,uncertainRefreshed=false;
function listChanged(key,value){const signature=JSON.stringify(value);if(renderedLists[key]===signature)return false;renderedLists[key]=signature;return true;}
const say=text=>{$('notice').textContent=text;};
async function api(path,body,options={}){
  const credential=options.token===undefined?token:options.token,generation=authGeneration;
  const current=()=>generation===authGeneration&&(options.token!==undefined||credential===token);
  const obsolete=()=>Object.assign(new Error('Obsolete session response discarded'),{obsolete:true,requestGeneration:generation,requestToken:credential});
  if(body&&path!=='gps-stop'&&uncertainWrite)throw new Error('Review the refreshed state and explicitly acknowledge the uncertain action before making changes.');
  if(connectionUnavailable&&body&&path!=='gps-stop')throw new Error('Connection unavailable. Retry connection and review current state before making changes.');
  const routingFingerprint=geo?.routing_context?.fingerprint;
  const roadRequest=typeof captureMissionRoadRequest==='function'?captureMissionRoadRequest(path,body):null;
  const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),8000),cancel=()=>controller.abort();
  if(options.signal){options.signal.addEventListener('abort',cancel,{once:true});if(options.signal.aborted)cancel();}
  try{
    const response=await fetch('/api/live/'+path,{method:body?'POST':'GET',headers:{...(routingFingerprint?{'X-CityBrain-Routing-Fingerprint':routingFingerprint}:{}),...(body?{'Content-Type':'application/json'}:{}),...(credential?{Authorization:'Bearer '+credential}:{})},body:body?JSON.stringify(body):undefined,keepalive:options.keepalive===true,signal:controller.signal});
    const data=await response.json();
    if(!current())throw obsolete();
    const serverFingerprint=response.headers.get('X-CityBrain-Routing-Fingerprint');
    if(path!=='gps-stop'&&routingFingerprint&&((serverFingerprint&&serverFingerprint!==routingFingerprint)||(response.ok&&!serverFingerprint)))throw Object.assign(new Error('ROUTING_CONTEXT_CHANGED'),{status:409});
    if(!response.ok){const error=new Error(data.error||'Request failed');error.status=response.status;error.detail=data.detail;throw error;}
    return data;
  }catch(cause){
    if(cause.obsolete||!current())throw obsolete();
    const error=new Error(cause.message);error.status=cause.status;error.detail=cause.detail;
    error.requestToken=credential;error.requestGeneration=generation;error.roadRequest=roadRequest;error.routingChanged=cause.message==='ROUTING_CONTEXT_CHANGED';
    error.unavailable=!error.status||error.status>=500;
    error.uncertainWrite=error.unavailable&&!!body&&path!=='gps-stop';
    if(error.unavailable)error.message=(controller.signal.aborted?'Connection timed out. ':'Connection unavailable. ')+(error.uncertainWrite?'The action may have reached the server. Refresh current state before trying again.':'Retry to reload current state.');
    throw error;
  }finally{clearTimeout(timer);options.signal?.removeEventListener('abort',cancel);}
}
function showConnection(message,retry=true){
  if(routingMismatch){message='Routing area changed or could not be verified. The old map and private session were cleared. Reload the matching TEST map and sign in again; no action has been replayed.';retry=false;}
  $('routing-reload').hidden=!routingMismatch;
  $('connection-status').hidden=!message;$('connection-message').textContent=message||'';$('connection-retry').hidden=!retry;$('connection-reviewed').hidden=!uncertainWrite||connectionUnavailable||!uncertainRefreshed;
  for(const id of ['report-form','operator-panel','hospital-panel','mission-panel','crew-admin','traffic-test-panel'])$(id).inert=connectionUnavailable;
  renderReportControls();
}
function obsoleteResponse(error){return error.obsolete||(error.requestGeneration!==undefined&&error.requestGeneration!==authGeneration)||(error.requestToken!==undefined&&error.requestToken!==token);}
function connectionFailed(error){
  if(obsoleteResponse(error))return;
  if(error.routingChanged){pauseChangedRouting();return;}
  if(error.status===401){token='';reconnectPending=false;clearPrivateState();showConnection('Session expired or revoked. Credential removed; sign in again or retry the public connection.',connectionUnavailable);say('Session expired or revoked. Sign in again.');return;}
  if(!error.unavailable)return;
  uncertainWrite=uncertainWrite||error.uncertainWrite;uncertainRefreshed=false;
  reconnectPending=!!token;
  if(!connectionUnavailable){connectionUnavailable=true;if(state)state={...state,traffic:{...state.traffic,source:'UNAVAILABLE',live_verified:false,observations:[],active_closures:[],offline_test_enabled:false}};clearPrivateState();}
  showConnection((uncertainWrite?'Action outcome unknown. ':'')+'Connection unavailable. Privileged views cleared; location sharing stopped. '+(token?'Credential remains only in this tab for reauthentication. ':'')+'Retry connection to reload current state before making changes.');
}
function pauseChangedRouting(){
 routingMismatch=true;connectionUnavailable=true;token='';reconnectPending=false;clearPrivateState();
 geo=null;state=null;viewBounds=null;resourceFocus=null;
 if(viewer){viewer.destroy();viewer=null;}$('fallback').replaceChildren();$('map').replaceChildren();$('map').hidden=true;$('fallback').hidden=false;
 document.body.classList.add('routing-mismatch');document.querySelector('.map-title h1').textContent='Map paused';document.querySelector('.map-title p').textContent='Routing area changed · reload before continuing';$('fallback').setAttribute('aria-label','Paused map. Reload the matching TEST routing area.');
 for(const id of ['pilot','city','tiles','flat','report-pin','ambulance-pin','location','map-north','map-zoom-in','map-zoom-out','map-recenter','map-fit'])$(id).disabled=true;
 showConnection('Routing area changed',false);say('Reload the matching TEST map before continuing.');$('routing-reload').focus();
}
$('routing-reload').onclick=()=>location.reload();
$('connection-retry').onclick=()=>{void refresh();};
$('connection-reviewed').onclick=()=>{if(!uncertainWrite||connectionUnavailable||!uncertainRefreshed)return;uncertainWrite=false;uncertainRefreshed=false;showConnection('',false);};
// Capture actionable controls as well as guarding the API; cleanup and reads stay usable.
const mutationControls='[data-mission],[data-state],#position-from-pin,#direction-confirm,#recommend,#traffic-test,#fleet-save,#fleet-unavailable,#crew-enroll,#crew-revoke,#mission-route,#mission-position,#gps-start,[data-decision]';
document.addEventListener('click',event=>{if(uncertainWrite&&event.target.closest(mutationControls)){event.preventDefault();event.stopImmediatePropagation();say('Review the refreshed state and acknowledge the uncertain action before making changes.');}},true);
document.addEventListener('submit',event=>{if(uncertainWrite&&['report-form','hospital-form'].includes(event.target.id)){event.preventDefault();event.stopImmediatePropagation();say('Review the refreshed state and acknowledge the uncertain action before making changes.');}},true);

function pointInput(){return [Number($('longitude').value),Number($('latitude').value)];}
function setPin(point){reportDraftVersion++;cancelLocationSelection();pin=point;$('longitude').value=point[0].toFixed(7);$('latitude').value=point[1].toFixed(7);$('confirm').checked=false;draw();}
async function directed(action){
  const generation=authGeneration;
  try{await action();if(generation!==authGeneration)return;pendingDirection=null;$('direction-box').hidden=true;await refresh();}
  catch(e){if(obsoleteResponse(e))return;if(e.message==='AMBIGUOUS_DIRECTION_SELECT_EDGE'){
    pendingDirection=action;const select=$('direction-choice');select.replaceChildren();
    for(const c of e.detail){const o=new Option(`${c.edge} · ${c.distance_m.toFixed(1)} m · along directed road`,c.edge);select.add(o);}
    $('direction-box').hidden=false;say('Direction is ambiguous. Confirm the intended directed road below.');
  }else{connectionFailed(e);say(e.message+(typeof e.detail==='string'?' — '+e.detail:''));}}
}
async function place(point,edge){
  if(role!=='operator')return say('Sign in as an operator to place a test ambulance.');
  const row=await api('position',{source:'USER_SELECTED',coordinates:point,edge});say('USER_SELECTED test ambulance snapped '+row.position.distance_m.toFixed(1)+' m from pin.');
}
function selectPoint(point){setPin(point);if(pinMode==='ambulance')directed(edge=>place(point,edge));else say('Test incident pin selected. Confirm the coordinates before submitting.');}
function svgElement(tag,attrs){const e=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,String(v));return e;}
function mercator(p){return [(p[0]+180)/360,(1-Math.asinh(Math.tan(p[1]*Math.PI/180))/Math.PI)/2];}
function projectionBounds(){const b=viewBounds||geo.bounds;return [mercator([b[0],b[3]]),mercator([b[2],b[1]])];}
function svgHeight(){const [a,b]=projectionBounds();return 1000*(b[1]-a[1])/(b[0]-a[0]);}
function xy(p){const [a,b]=projectionBounds(),m=mercator(p);return [(m[0]-a[0])/(b[0]-a[0])*1000,(m[1]-a[1])/(b[0]-a[0])*1000];}
function svgTiles(svg){
  if(!tilesEnabled)return;
  const [a,b]=projectionBounds(),z=(viewBounds||geo.bounds)[2]-(viewBounds||geo.bounds)[0]>.1?12:14,n=2**z;
  let count=0;
  for(let x=Math.floor(a[0]*n);x<=Math.floor(b[0]*n);x++)for(let y=Math.floor(a[1]*n);y<=Math.floor(b[1]*n);y++){
    if(++count>64)return;
    const width=1000/n/(b[0]-a[0]);
    const tile=svgElement('image',{x:(x/n-a[0])/(b[0]-a[0])*1000,y:(y/n-a[1])/(b[0]-a[0])*1000,width,height:width,href:`https://tile.openstreetmap.org/${z}/${x}/${y}.png`,preserveAspectRatio:'none'});
    tile.addEventListener('error',()=>say('Optional OSM imagery unavailable. Local pilot roads remain available.'));
    svg.append(tile);
  }
}
function svgLine(parent,points,attrs={}){parent.append(svgElement('polyline',{points:points.map(p=>xy(p).join(',')).join(' '),...attrs}));}
let markerLabels=[];
function marker(parent,p,label,kind,description=label){const [x,y]=xy(p),scale=1000/Math.max(250,$('fallback').clientWidth),radius=6*scale;
 const shape=kind==='hospital'?svgElement('rect',{x:x-radius,y:y-radius,width:radius*2,height:radius*2,rx:2*scale,class:kind}):svgElement('circle',{cx:x,cy:y,r:radius,class:kind});const shapeTitle=svgElement('title',{});shapeTitle.textContent=description;shape.append(shapeTitle);parent.append(shape);
 if(x<0||x>1000||y<0||y>svgHeight())return;
 const limit=Math.max(12,Math.min(28,Math.floor(($('fallback').clientWidth-100)/7))),display=label.length>limit?label.slice(0,limit-1)+'…':label;
 const text=svgElement('text',{x:0,y:0,'text-anchor':'start'});text.style.fontSize=12*scale+'px';text.textContent=display;const title=svgElement('title',{});title.textContent=description;text.append(title);parent.append(text);
 const measured=text.getBBox(),width=measured.width,left=Math.max(8*scale,Math.min(x+9*scale,1000-80*scale-width));
 const baseY=Math.max(18*scale,Math.min(y-10*scale,svgHeight()-16*scale));let labelY=baseY,placed=false;
 for(let attempt=0;attempt<12;attempt++){labelY=baseY+(attempt%2?1:-1)*Math.ceil(attempt/2)*18*scale;const box=[left-2*scale,labelY+measured.y-2*scale,left+width+2*scale,labelY+measured.y+measured.height+2*scale];if(box[1]<0||box[3]>svgHeight())continue;if(!markerLabels.some(b=>box[0]<b[2]&&box[2]>b[0]&&box[1]<b[3]&&box[3]>b[1])){markerLabels.push(box);placed=true;break;}}
 if(!placed){text.remove();return;}text.setAttribute('x',left);text.setAttribute('y',labelY);}

function trafficLabel(row){return (row.source_type==='SYNTHETIC_TEST'?'TEST':row.source_type==='REPLAY'?'REPLAY':'Reported')+' '+(row.incident_type==='ROAD_CLOSURE'?'closure':'traffic')+' · '+String(row.freshness_status||'unknown').toLowerCase();}

function fallback(){
  useFallback=true;$('map').hidden=true;$('fallback').removeAttribute('hidden');$('flat').textContent='2D fallback active';
  if(viewer){viewer.destroy();viewer=null;}draw();
}
// Small display offsets keep ellipsoid chords above the globe; not measured elevations.
function mapLine(points,height=2){return Cesium.Cartesian3.fromDegreesArrayHeights(points.flatMap(p=>[p[0],p[1],height]));}
function initializeMap(){
  if(new URLSearchParams(location.search).has('fallback')||!window.Cesium){say('Local 2D fallback selected or Cesium unavailable.');return fallback();}
  const probe=document.createElement('canvas');
  let context=null;try{context=probe.getContext('webgl2')||probe.getContext('webgl');}catch(e){}
  if(!context){say('3D unavailable: WebGL context initialization failed. Local 2D roads remain usable.');return fallback();}
  context.getExtension('WEBGL_lose_context')?.loseContext();
  try{
    Cesium.Ion.defaultAccessToken='';
    viewer=new Cesium.Viewer('map',{baseLayer:false,terrainProvider:new Cesium.EllipsoidTerrainProvider(),animation:false,timeline:false,baseLayerPicker:false,geocoder:false,homeButton:false,sceneModePicker:false,navigationHelpButton:false,fullscreenButton:false,selectionIndicator:false,infoBox:false,requestRenderMode:true});
    viewer.scene.globe.baseColor=Cesium.Color.fromCssColorString('#112333');
    for(const [id,road] of Object.entries(geo.roads))viewer.entities.add({id:'road-'+id,polyline:{positions:mapLine(road.coordinates),width:2,material:Cesium.Color.fromCssColorString('#365464')}});
    viewer.screenSpaceEventHandler.setInputAction(click=>{const ray=viewer.camera.getPickRay(click.position);const picked=ray&&viewer.scene.globe.pick(ray,viewer.scene);if(!picked)return;const p=Cesium.Cartographic.fromCartesian(picked);selectPoint([Cesium.Math.toDegrees(p.longitude),Cesium.Math.toDegrees(p.latitude)]);},Cesium.ScreenSpaceEventType.LEFT_CLICK);
    viewer.camera.setView({destination:Cesium.Rectangle.fromDegrees(...geo.bounds)});
    viewer.scene.renderError.addEventListener(()=>{say('3D unavailable; using local 2D road geometry.');fallback();});
  }catch(e){say('3D initialization unavailable: '+e.message+' · using local 2D roads.');fallback();}
}
function entityMarker(p,label,color){dynamic.push(viewer.entities.add({position:Cesium.Cartesian3.fromDegrees(...p),point:{pixelSize:10,color:Cesium.Color.fromCssColorString(color),outlineColor:Cesium.Color.BLACK,outlineWidth:2},label:{text:label,font:'11px sans-serif',pixelOffset:new Cesium.Cartesian2(0,-18),showBackground:true,distanceDisplayCondition:new Cesium.DistanceDisplayCondition(0,100000)}}));}
function draw(){
  if(!geo)return;
  const incidents=(state?.incidents||[]).filter(r=>!['REJECTED','RESOLVED'].includes(r.status)),hospitals=state?.hospitals||[],r=state?.recommendation,amb=state?.ambulance;
  const traffic=(state?.traffic?.observations||[]).filter(row=>row.incident_type!=='ROAD_REOPENED'&&(row.incident_type!=='ROAD_CLOSURE'||row.eligible_for_routing));
  if(useFallback){
    if(!listChanged('svgMap',{viewBounds,tilesEnabled,pin,viewport:innerWidth,resourceFocus:typeof resourceFocus!=='undefined'?resourceFocus:null,incidents,hospitals:hospitals.map(h=>[h.id,h.coordinates]),route:r&&!['UNAVAILABLE','CANCELLED'].includes(r.status)?r.geometry:null,amb,traffic:traffic.map(row=>[row.road_geometry,row.incident_type,row.eligible_for_routing,row.freshness_status])}))return;
    const svg=$('fallback');svg.setAttribute('viewBox','0 0 1000 '+svgHeight());svg.setAttribute('preserveAspectRatio','xMidYMid meet');svg.replaceChildren();markerLabels=[];svgTiles(svg);
    const pilot=[geo.bounds.slice(0,2),[geo.bounds[2],geo.bounds[1]],geo.bounds.slice(2),[geo.bounds[0],geo.bounds[3]],geo.bounds.slice(0,2)];
    svgLine(svg,pilot,{fill:'none',stroke:'#e7b668','stroke-width':2,'stroke-dasharray':'8 5'});
    for(const road of Object.values(geo.roads))svgLine(svg,road.coordinates,{class:'road'});
    for(const row of traffic){if(row.road_geometry?.length>1){svgLine(svg,row.road_geometry,{fill:'none',stroke:row.incident_type==='ROAD_CLOSURE'&&row.eligible_for_routing?'#ffcf70':'#b28bf0','stroke-width':4,'stroke-dasharray':row.freshness_status==='FRESH'?'':'6 4'});if(row.incident_type)marker(svg,row.road_geometry[0],trafficLabel(row),'incident',`${row.source_type} · ${row.provider} ${row.incident_type} · ${row.freshness_status}`);}}
    if(r&&!['UNAVAILABLE','CANCELLED'].includes(r.status))for(const edge of r.geometry)svgLine(svg,edge.coordinates,{class:'route'});
    hospitals.forEach(h=>marker(svg,h.coordinates,(h.routing_eligible===false?'No road match · ':'')+h.name,'hospital'));incidents.forEach(i=>marker(svg,i.coordinates,'TEST incident','incident'));
    if(typeof resourceFocus!=='undefined'&&resourceFocus)marker(svg,resourceFocus.coordinates,resourceFocus.id+' · '+resourceFocus.source,'ambulance');
    if(amb)marker(svg,amb.position.coordinates,amb.source||'USER_SELECTED','ambulance');if(pin)marker(svg,pin,'Selected pin','incident');
  }else if(viewer){
    dynamic.forEach(e=>viewer.entities.remove(e));dynamic=[];
    if(r&&!['UNAVAILABLE','CANCELLED'].includes(r.status))for(const edge of r.geometry)dynamic.push(viewer.entities.add({polyline:{positions:mapLine(edge.coordinates,4),width:6,material:Cesium.Color.fromCssColorString('#39e4cd')}}));
    for(const row of traffic)if(row.road_geometry?.length>1)dynamic.push(viewer.entities.add({polyline:{positions:mapLine(row.road_geometry,8),width:5,material:Cesium.Color.fromCssColorString(row.incident_type==='ROAD_CLOSURE'&&row.eligible_for_routing?'#ffcf70':'#b28bf0')}}));
    for(const row of traffic)if(row.incident_type&&row.road_geometry?.length)entityMarker(row.road_geometry[0],trafficLabel(row),'#ffcf70');
    if(typeof resourceFocus!=='undefined'&&resourceFocus)entityMarker(resourceFocus.coordinates,resourceFocus.id+' · '+resourceFocus.source,'#145edb');
    hospitals.forEach(h=>entityMarker(h.coordinates,(h.routing_eligible===false?'No road match · ':'')+h.name,'#79dfad'));incidents.forEach(i=>entityMarker(i.coordinates,'TEST INCIDENT','#ff8a7b'));
    if(amb)entityMarker(amb.position.coordinates,amb.source||'USER_SELECTED','#ffd570');if(pin)entityMarker(pin,'Selected pin','#ff8a7b');viewer.scene.requestRender();
  }
}
function item(parent,title,lines){const div=document.createElement('div');div.className='item';const b=document.createElement('b');b.textContent=title;div.append(b);for(const line of lines){const p=document.createElement('p');p.textContent=line;div.append(p);}parent.append(div);return div;}
function render(){
  const s=state;renderSignalDemo(s.signal_demo); $('role').textContent=role?role.toUpperCase()+(facility?' · '+facility:'')+(crewSession?' · '+crewSession.ambulance_id:''):'PUBLIC · no operator permissions';
  $('operator-panel').hidden=role!=='operator';$('hospital-form').hidden=role!=='hospital';$('traffic-test-panel').hidden=role!=='operator'||!s.traffic.offline_test_enabled;
  $('facility').textContent=facility||'';
  $('traffic-source').textContent=s.traffic.source;
  $('traffic-status').textContent=(s.traffic.live_verified?'Validated genuine HERE observations; estimates remain unvalidated. ':'No verified live-provider connection. ')+s.provider_access+' · active closures: '+(s.traffic.active_closures?.length||0)+(s.traffic.provider?' · '+s.traffic.provider+': '+s.traffic.providers?.HERE:'')+(s.traffic.last_update?' · last successful update '+s.traffic.last_update:'')+(s.traffic.accounting?' · transaction budget '+JSON.stringify(s.traffic.accounting):'');
  $('coverage').textContent='Routing bounds: '+geo.bounds.join(', ')+' · display does not imply routing coverage.';
  if(listChanged('traffic',s.traffic)){
  $('traffic-rows').replaceChildren();
  for(const row of s.traffic.observations||[])item($('traffic-rows'),`${row.provider_segment_id} · ${row.source_type}`,[`${row.freshness_status} · ${row.matching_status} · ${row.incident_type||'FLOW'} · ${row.validation_status||'UNKNOWN'}`,`Speed: ${row.current_speed??'UNKNOWN'} m/s · free-flow: ${row.free_flow_speed??'UNKNOWN'} m/s · congestion: ${row.congestion??'UNKNOWN'}`,`Direction: ${row.direction} · match coverage: ${row.matching_coverage??'UNKNOWN'} · road coverage: ${JSON.stringify(row.edge_coverages||{})}`,`Source time: ${row.observation_timestamp||'UNKNOWN'} · retrieved: ${row.retrieved_at}`]);
  if(s.traffic.quarantine_count)item($('traffic-rows'),'UNKNOWN · FUTURE CLOCK QUARANTINED',[String(s.traffic.quarantine_count)+' invalid record(s); last valid current observation preserved.']);
  }
  if(listChanged('hospitals',s.hospitals)){
  $('hospitals').replaceChildren();for(const h of s.hospitals){const div=item($('hospitals'),h.name,[`${h.availability} · ${h.freshness}`,h.status?`Accepting: ${h.status.accepting??'UNKNOWN'} · ICU: ${h.status.icu??'UNKNOWN'} · beds: ${h.status.beds??'UNKNOWN'}`:'Capacity and services UNKNOWN',h.road_access]);div.dataset.facility=h.id;const a=document.createElement('a');a.href=h.source;a.target='_blank';a.rel='noreferrer';a.textContent='OSM source · not field verified';div.append(a);}
  }
  if(listChanged('incidents',s.incidents)){
  $('queue').replaceChildren();const prior=$('incident-choice').value;$('incident-choice').replaceChildren();
  for(const i of s.incidents){const div=item($('queue'),i.type+' · '+i.status,[i.description,`PUBLIC_TEST_REPORT · ${i.created_at}`]);if(i.status==='PENDING_VERIFICATION')for(const [label,status] of [['Verify for testing','VERIFIED_FOR_TESTING'],['Reject','REJECTED']]){const b=document.createElement('button');b.textContent=label;b.onclick=()=>act(()=>api('verify',{id:i.id,status}));div.append(b);}if(i.status==='VERIFIED_FOR_TESTING')$('incident-choice').add(new Option(i.id+' · '+i.type,i.id));const del=document.createElement('button');del.textContent='Delete report';del.onclick=()=>act(()=>api('delete',{id:i.id}));div.append(del);}
  if([...$('incident-choice').options].some(o=>o.value===prior))$('incident-choice').value=prior;
  }
  $('position').textContent=s.ambulance?`USER_SELECTED · ${s.ambulance.position.edge} · snap ${s.ambulance.position.distance_m.toFixed(1)} m · ${s.ambulance.position.confidence}`:'USER_SELECTED position required.';
  $('recommendation').replaceChildren();const r=s.recommendation;
  if(r){item($('recommendation'),r.status,[r.reason,`${(r.eta_seconds/60).toFixed(1)} min · ${r.eta_label}`,`${r.estimated_edges} estimated edges / ${r.observed_edges} offline-observed edges`,r.assumptions||'',r.execution||'',`Decision: ${r.decision||'UNKNOWN'}`,`Coverage / ETA provenance: ${JSON.stringify(r.eta_provenance||{})}`,`Cost comparison: ${JSON.stringify(r.comparison||{})}`]);}
  $('history').textContent=JSON.stringify({history:s.history,agents:r?.agents},null,2);
  for(const b of document.querySelectorAll('[data-state]'))b.disabled=!r||!({PENDING_OPERATOR_REVIEW:['APPROVED','CANCELLED'],APPROVED:['ACKNOWLEDGED','CANCELLED'],ACKNOWLEDGED:['ARRIVAL_REPORTED','CANCELLED']}[r.status]||[]).includes(b.dataset.state);
  if(listChanged('testEdges',r?.route||[])){
  const previous=$('test-edge').value;$('test-edge').replaceChildren();for(const eid of r?.route||[])$('test-edge').add(new Option(eid,eid));if([...$('test-edge').options].some(o=>o.value===previous))$('test-edge').value=previous;
  }
  draw();if(typeof renderWorkspace==='function')renderWorkspace();
}
async function refresh(){
 if(routingMismatch)return;
 const requestToken=token,requestNumber=++stateRequest,generation=authGeneration;refreshing++;
 try{
  const geography=!geo?await api('geography'):null;
  if(requestNumber!==stateRequest||requestToken!==token)return;
  if(geography){geo=geography;initializeMap();for(const id of ['pilot','city','tiles','flat','report-pin','ambulance-pin','location'])$(id).disabled=false;}
  const session=reconnectPending&&requestToken?await api('session'):null;
  const next=await api('state');if(requestNumber!==stateRequest||requestToken!==token)return;
  const recovered=connectionUnavailable;
  if(session){role=session.role;facility=session.facility;crewSession=session.crew;}
  state=next;connectionUnavailable=false;reconnectPending=false;render();
  if(role==='operator'||role==='crew')await missionRefresh();
  if(role==='hospital')await refreshTransportInbox();
  if(requestNumber!==stateRequest||requestToken!==token)return;
  if(uncertainWrite)uncertainRefreshed=true;
  showConnection(uncertainWrite?'Connection restored. Current state refreshed. Review the uncertain action before repeating it.':recovered?'Connection restored. Current state refreshed; location sharing remains off until explicitly started.':'',false);
 }catch(error){if(requestNumber===stateRequest&&requestToken===token){connectionFailed(error);if(!error.routingChanged)say(error.message);}}
 finally{if(generation===authGeneration)refreshing--;}
}

function clearPrivateState(){clearReportPending();authPendingGeneration=null;authGeneration++;if(typeof clearMissionRoadChoice==='function')clearMissionRoadChoice();stateRequest++;refreshing=0;cancelLocationSelection();if(typeof resetReceipt==='function')resetReceipt();if(typeof clearTransportInbox==='function')clearTransportInbox();if(typeof clearMissionView==='function')clearMissionView();role=null;facility=null;crewSession=null;pendingDirection=null;incidentEdges.clear();$('direction-box').hidden=true;if(state){state={...state,signal_demo:null,hospitals:state.hospitals.map(h=>({...h,status:null,availability:'UNKNOWN',freshness:'UNKNOWN'})),incidents:[],ambulance:null,recommendation:null,history:[]};render();}}
const conflictErrors=new Set(['INCIDENT_RETAINED_DATA_UNAVAILABLE','AMBULANCE_RETAINED_DATA_UNAVAILABLE','ASSIGNMENT_RETAINED_DATA_MISMATCH','AMBULANCE_UNAVAILABLE_OR_UNREACHABLE','INVALID_MISSION_TRANSITION','INVALID_RECOMMENDATION_TRANSITION','RECOMMENDATION_CHANGED_REVIEW_AGAIN','MISSION_TERMINAL','TRANSPORT_REQUEST_NOT_PENDING','ACCEPTED_FACILITY_NO_LONGER_SUITABLE','FRESH_CAPACITY_AND_CAPABILITIES_REQUIRED','MISSION_HOSPITAL_ACCEPTANCE_REQUIRED']);
async function act(action){
 const generation=authGeneration;
 try{await action();if(generation===authGeneration)await refresh();}
 catch(error){
  if(obsoleteResponse(error))return;
  if(typeof offerMissionRoadChoice==='function'&&offerMissionRoadChoice(error))return;
  connectionFailed(error);if(error.routingChanged)return;
  if(conflictErrors.has(error.message)&&token&&!connectionUnavailable){
   const requestToken=token;await refresh();
   if(requestToken!==token||connectionUnavailable)return;
   if(error.message==='AMBULANCE_UNAVAILABLE_OR_UNREACHABLE')$('fleet-ranking').textContent='Previous ranking cleared. Rank ambulances again and explicitly choose an available TEST resource.';
   say('Action not applied. Current state refreshed; review it before choosing another action. '+error.message);
  }else say(error.message);
 }
}
const reportForm=$('report-form'),reportSubmit=reportForm.querySelector('button[type=submit]'),reportStatus=document.createElement('p');
reportSubmit.id='report-submit';reportStatus.id='report-status';reportStatus.setAttribute('role','status');reportStatus.setAttribute('aria-live','polite');reportStatus.tabIndex=-1;reportStatus.hidden=true;reportForm.before(reportStatus);reportForm.setAttribute('aria-describedby','report-status');
function renderReportControls(){
 const pending=!!reportPending&&reportPending.generation===authGeneration;
 reportForm.setAttribute('aria-busy',String(pending));reportSubmit.disabled=pending||connectionUnavailable||uncertainWrite||routingMismatch;
 reportSubmit.textContent=pending?'Sending TEST report…':'Report TEST Accident';
}
function reportMessage(message,tone){reportStatus.textContent=message;reportStatus.hidden=!message;reportStatus.dataset.tone=tone;}
function clearReportPending(){reportPending=null;reportMessage('','');renderReportControls();}
for(const event of ['input','change'])reportForm.addEventListener(event,()=>reportDraftVersion++);
window.addEventListener('pagehide',clearReportPending);
$('report-form').onsubmit=event=>{
 event.preventDefault();if(reportPending?.generation===authGeneration)return;
 const ticket={generation:authGeneration,draft:reportDraftVersion,focus:document.activeElement===reportSubmit};
 const body={test:true,confirmed:$('confirm').checked,coordinates:pointInput(),type:$('incident-type').value,description:$('description').value};
 reportPending=ticket;cancelLocationSelection();say('');reportMessage('Sending TEST report. No confirmation has been received. You may edit a new draft; another report cannot be sent yet.','pending');renderReportControls();
 const current=()=>reportPending===ticket&&ticket.generation===authGeneration;
 void act(async()=>{
  try{
   const result=await api('incidents',body);if(!current())return;
   if(result.mission_id)setCitizenReceipt(result.mission_id);
   const edited=reportDraftVersion!==ticket.draft;
   if(!edited){$('confirm').checked=false;$('description').value='';}
   const message='TEST report recorded. '+(edited?'Newer edits are still an unsent draft. ':'')+'Keep your private receipt. No emergency service contacted.';
   reportMessage(message,'success');
  }catch(error){
   if(!current()||obsoleteResponse(error))return;
   if(error.unavailable||error.status===401||error.routingChanged){connectionFailed(error);if(!error.routingChanged)reportMessage('Report outcome is unknown. Reconnect and review current state before another submission. No report will be replayed automatically.','error');return;}
   const message=error.message==='POSSIBLE_DUPLICATE'?'A nearby TEST report may already exist. Check your private receipt before sending another.':error.message==='OUTSIDE_ROUTING_PILOT'||error.message==='OUTSIDE_ROUTING_COVERAGE'?'Choose a road inside the TEST routing boundary, confirm the location and explicitly retry.':'TEST report was not recorded. Review the location and details, then explicitly retry.';
   reportMessage(message,'error');
  }finally{
   if(reportPending===ticket){reportPending=null;renderReportControls();if(ticket.generation===authGeneration&&ticket.focus&&[document.body,reportSubmit].includes(document.activeElement)&&!reportStatus.hidden)reportStatus.focus();}
  }
 });
};
function focusAccessInput(){if(routingMismatch){$('routing-reload').focus();return;}if(typeof revealAccountAccess==='function')revealAccountAccess();$('token').focus();}
$('login-form').onsubmit=async event=>{
 event.preventDefault();const credential=$('token').value;$('token').value='';
 token='';reconnectPending=false;uncertainRefreshed=false;clearPrivateState();if(typeof resetReceipt==='function')resetReceipt(true);
 const generation=authGeneration;token=credential;authPendingGeneration=generation;if(typeof renderAccount==='function')renderAccount();
 try{
  const session=await api('session',undefined,{token:credential});
  if(generation!==authGeneration||token!==credential)return;
  role=session.role;facility=session.facility;crewSession=session.crew;
  say('Authenticated '+role+'.');await refresh();
  if(generation===authGeneration&&token===credential&&role)$('role').focus();
 }catch(error){
  if(generation!==authGeneration||token!==credential)return;
  connectionFailed(error);if(error.routingChanged)return;
  if(!error.unavailable&&error.status!==401){token='';reconnectPending=false;clearPrivateState();}
  say(error.status===401?'Sign-in failed. Credential invalid, expired or revoked.':error.message);
  if(!error.unavailable)focusAccessInput();
 }finally{if(authPendingGeneration===generation){authPendingGeneration=null;if(typeof renderAccount==='function')renderAccount();}}
};
$('logout').onclick=()=>{
 if(typeof stopGPS==='function')void stopGPS();token='';reconnectPending=false;uncertainRefreshed=false;clearPrivateState();if(typeof resetReceipt==='function')resetReceipt(true);
 showConnection(connectionUnavailable?'Signed out. Connection unavailable; no credential retained. Retry the public connection.':'',connectionUnavailable);
 void refresh();say('Signed out. Token cleared from tab memory.');focusAccessInput();
};

$('report-pin').onclick=()=>{cancelLocationSelection();pinMode='report';say('Click the map to select a test incident location.');$('report').scrollIntoView({block:'nearest'});};
$('ambulance-pin').onclick=()=>{cancelLocationSelection();pinMode='ambulance';say('Click a pilot road for the USER_SELECTED test ambulance. Operator sign-in required.');};
$('position-from-pin').onclick=()=>directed(edge=>place(pointInput(),edge));
$('direction-confirm').onclick=()=>{if(pendingDirection){const action=pendingDirection,edge=$('direction-choice').value;directed(()=>action(edge));}};
$('recommend').onclick=()=>{const id=$('incident-choice').value;directed(async edge=>{if(edge)incidentEdges.set(id,edge);const r=await api('recommend',{leg:$('leg').value,incident_id:id,incident_edge:incidentEdges.get(id),incident_arrival_confirmed:$('at-incident').checked,require_icu:$('require-icu').checked,require_trauma:$('require-trauma').checked});say(r.status+' · '+r.eta_label);});};
for(const b of document.querySelectorAll('[data-state]'))b.onclick=()=>act(()=>api('transition',{status:b.dataset.state,recommendation_id:state?.recommendation?.id}));
let locationSelection=null,locationSelectionGeneration=0;
function cancelLocationSelection(message=''){
 locationSelectionGeneration++;if(locationSelection)clearTimeout(locationSelection.timer);locationSelection=null;
 $('location').disabled=!geo;$('location-cancel').hidden=true;$('location-status').textContent=message;
}
function currentLocationSelection(request){
 return locationSelection===request&&locationSelectionGeneration===request.generation&&authGeneration===request.auth&&pinMode===request.mode&&request.coordinates===JSON.stringify([$('longitude').value,$('latitude').value]);
}
$('location').onclick=()=>{
 cancelLocationSelection();
 if(!geo||!window.isSecureContext||!navigator.geolocation){cancelLocationSelection('Location selection unavailable. Enter manual TEST coordinates.');return;}
 pinMode='report';$('confirm').checked=false;
 const request={generation:locationSelectionGeneration,auth:authGeneration,mode:pinMode,coordinates:JSON.stringify([$('longitude').value,$('latitude').value])};locationSelection=request;
 $('location').disabled=true;$('location-cancel').hidden=false;$('location-status').textContent='Waiting for permission and one device location. Nothing is submitted.';
 request.timer=setTimeout(()=>{if(locationSelection===request)cancelLocationSelection(currentLocationSelection(request)?'Location selection timed out. Enter manual TEST coordinates or explicitly try again.':'');},12000);
 const stale=()=>{if(currentLocationSelection(request))return false;if(locationSelection===request)cancelLocationSelection();return true;};
 try{navigator.geolocation.getCurrentPosition(position=>{
  if(stale())return;
  const c=position?.coords,point=[c?.longitude,c?.latitude],age=Date.now()-position?.timestamp;
  if(!point.every(Number.isFinite)||!Number.isFinite(c?.accuracy)||c.accuracy<0||!Number.isFinite(age)||age< -5000||age>30000){cancelLocationSelection('Device location invalid or stale. Enter manual TEST coordinates.');return;}
  if(point[0]<geo.bounds[0]||point[0]>geo.bounds[2]||point[1]<geo.bounds[1]||point[1]>geo.bounds[3]){cancelLocationSelection('Device location outside the routing pilot. Select a manual TEST point inside the dashed boundary.');return;}
  cancelLocationSelection();setPin(point);
  const message='Device location selected once, reported accuracy ±'+Math.round(c.accuracy)+' m. Review and confirm before submitting.';
  $('location-status').textContent=message;say(message);
 },error=>{if(stale())return;cancelLocationSelection(error?.code===1?'Location permission denied. Enter manual TEST coordinates or change browser permission and explicitly try again.':'Location unavailable. Enter manual TEST coordinates.');},{enableHighAccuracy:true,timeout:10000,maximumAge:0});}
 catch(error){if(!stale())cancelLocationSelection('Location unavailable. Enter manual TEST coordinates.');}
};
$('location-cancel').onclick=()=>{cancelLocationSelection('Location selection cancelled. Late results will be ignored.');$('location').focus();};
for(const id of ['longitude','latitude'])$(id).addEventListener('input',()=>{cancelLocationSelection();$('confirm').checked=false;});
window.addEventListener('pagehide',()=>cancelLocationSelection());

$('hospital-form').onsubmit=e=>{e.preventDefault();act(async()=>{const value=id=>$(id).value===''?null:$(id).value==='true';await api('hospital',{hospital_id:facility,accepting:value('accepting'),trauma:value('trauma'),icu:value('icu'),beds:$('beds').value===''?null:Number($('beds').value),notes:$('hospital-notes').value,capabilities:[...($('facility-oxygen').checked?['OXYGEN']:[]),...($('facility-isolation').checked?['ISOLATION']:[])]});if(typeof hospitalFormSaved==='function')hospitalFormSaved();say('Saved STAFF_REPORTED availability; expires after 15 minutes.');});};
$('traffic-test').onclick=()=>act(async()=>{await api('traffic-test',{edge:$('test-edge').value,condition:$('test-condition').value});say('Applied SYNTHETIC_TEST condition. No provider request.');});
$('fallback').onclick=e=>{
  const svg=e.currentTarget,p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;
  const local=p.matrixTransform(svg.getScreenCTM().inverse()),[a,b]=projectionBounds();
  if(local.x<0||local.x>1000||local.y<0||local.y>svgHeight())return;
  const x=a[0]+local.x/1000*(b[0]-a[0]),y=a[1]+local.y/1000*(b[0]-a[0]);
  selectPoint([x*360-180,Math.atan(Math.sinh(Math.PI*(1-2*y)))*180/Math.PI]);
};
$('flat').onclick=fallback;
$('pilot').onclick=()=>{if(viewer)viewer.camera.flyTo({destination:Cesium.Rectangle.fromDegrees(...geo.bounds),duration:1});else{viewBounds=[...geo.bounds];draw();say((geo.routing_profile?.id==='retained-expanded-test'?'Expanded retained TEST routing area. ':'Bounded routing pilot view. ')+'Outside the dashed boundary is display only.');}};
$('city').onclick=()=>{if(viewer)viewer.camera.flyTo({destination:Cesium.Rectangle.fromDegrees(80.02,12.75,80.35,13.25),duration:1});else{viewBounds=[80.02,12.75,80.35,13.25];draw();say('Chennai-wide DISPLAY ONLY. Enable optional OSM basemap for city roads. Only the dashed pilot is routable.');}};
$('tiles').onclick=()=>{
  tilesEnabled=!tilesEnabled;
  if(viewer){if(!tilesEnabled)viewer.imageryLayers.removeAll();else viewer.imageryLayers.addImageryProvider(new Cesium.UrlTemplateImageryProvider({url:'https://tile.openstreetmap.org/{z}/{x}/{y}.png',maximumLevel:19,credit:'© OpenStreetMap contributors'}));}
  draw();say(tilesEnabled?'Optional OSM tiles enabled. Basemap roads outside the pilot are not routable.':'Online basemap disabled; local pilot geometry remains.');
};
setInterval(()=>{if(!refreshing)void refresh();},5000);
void refresh();

function renderSignalDemo(record){
 $('signal-demo-panel').hidden=role!=='operator'||!record;
 $('signal-demo-source').textContent='';$('signal-demo-metrics').textContent='';$('signal-demo-junctions').replaceChildren();$('signal-demo-events').replaceChildren();
 if(!record)return;
 $('signal-demo-source').textContent=record.available?record.source+' · seed '+record.matched_seed+' · '+record.warning:'Local simulation recording unavailable or invalid. No controller is connected.';
 $('signal-demo-junctions').replaceChildren();$('signal-demo-events').replaceChildren();$('signal-demo-metrics').textContent='';
 if(!record.available)return;
 const normal=record.metrics.normal,priority=record.metrics.priority;
 $('signal-demo-metrics').textContent='Comparison '+(record.valid_comparison?'complete':'INCOMPLETE')+' · ambulance travel '+normal.ambulance_travel_seconds+' → '+priority.ambulance_travel_seconds+' s; near-junction stopped '+normal.ambulance_stopped_seconds+' → '+priority.ambulance_stopped_seconds+' s; background mean time loss '+normal.background_mean_time_loss_seconds?.toFixed(2)+' → '+priority.background_mean_time_loss_seconds?.toFixed(2)+' s. One synthetic pair; no universal benefit or zero-stop guarantee.';
 for(const junction of record.junctions){
  item($('signal-demo-junctions'),junction.junction+' · '+junction.state,['SIMULATED / saved recording · '+junction.interventions+' intervention(s)',junction.interventions?'Restoration read-back verified: '+junction.restoration_verified:'No priority grant applied',junction.readback?'Last observed program '+junction.readback.program+' · phase '+junction.readback.phase+' · '+junction.readback.state:'No read-back available']);
  for(const event of junction.events){const row=document.createElement('li');row.textContent=junction.junction+' · '+event.time+' simulation s · '+event.state+(event.readback?' · '+event.readback.state:'');$('signal-demo-events').append(row);}
 }
}
