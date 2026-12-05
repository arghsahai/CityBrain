'use strict';
// One existing credential form; presentation never grants permissions or stores a token.
const accountPanel=$('access-panel'),accountTitle=accountPanel.querySelector('h2');
const accountState=element('p');accountState.id='account-state';accountState.setAttribute('role','status');
const accountScope=element('p');accountScope.id='account-scope';
const accountActions=element('div','account-actions');accountActions.append($('logout'));
const accountSwitch=disclosure(accountPanel,[$('login-form')],'Sign in to TEST workspace',true);accountSwitch.id='account-switch';
const accountWarning=element('p','','Submitting another credential ends this tab’s current session. Use only private temporary TEST credentials.');accountSwitch.insertBefore(accountWarning,$('login-form'));
const accountClose=element('button','','Close account switch');accountClose.id='account-switch-close';accountClose.type='button';accountSwitch.append(accountClose,accountPanel.querySelector('small:last-of-type'));
accountPanel.insertBefore($('role'),accountPanel.children[2]);accountPanel.insertBefore(accountScope,accountSwitch);accountPanel.insertBefore(accountState,accountSwitch);accountPanel.insertBefore(accountActions,accountSwitch);
let accountIdentity='';
function revealAccountAccess(){
 const outer=$('citizen-access');if(outer&&!outer.hidden)outer.open=true;
 accountSwitch.open=true;
}
accountClose.onclick=()=>{accountSwitch.open=false;$('token').value='';accountSwitch.querySelector('summary').focus();};
accountSwitch.addEventListener('toggle',()=>{if(!accountSwitch.open)$('token').value='';});
function renderAccount(){
 const authenticated=!!role,identity=JSON.stringify([authGeneration,role]);
 const pending=authPendingGeneration===authGeneration;
 if(role==='hospital')$('role').textContent='HOSPITAL';
 accountPanel.classList.toggle('compact-account',authenticated);accountTitle.textContent=authenticated?'Your TEST account':'TEST workspace access';
 accountState.textContent=pending?'Signing in… You can sign out to cancel this session attempt.':connectionUnavailable?'Connection unavailable. Permissions are cleared until reauthentication.':authenticated?'':'Citizen reporting needs no account. Authorized workspaces require a scoped TEST credential.';
 $('login-form').inert=routingMismatch;accountPanel.setAttribute('aria-busy',String(pending));accountState.hidden=!accountState.textContent;
 accountScope.textContent=role==='crew'?'Ambulance: '+(crewSession?.ambulance_id||'scope unavailable'):role==='hospital'?'Facility: '+(state?.hospitals.find(h=>h.id===facility)?.name||'scoped TEST facility'):role==='operator'?'Control-center coordination · explicit TEST decisions only.':'';
 accountSwitch.querySelector('summary').textContent=authenticated?'Switch TEST account':'Sign in to TEST workspace';accountWarning.hidden=!authenticated;accountClose.hidden=!authenticated;
 const outer=$('citizen-access');
 if(outer){
  // Logged-in cleanup must stay reachable even when the public sign-in disclosure closes.
  if(authenticated){if(accountPanel.parentElement===outer)outer.after(accountPanel);outer.hidden=true;}
  else{if(accountPanel.parentElement!==outer)outer.append(accountPanel);outer.hidden=false;}
 }
 if(identity!==accountIdentity){const previous=accountIdentity;accountIdentity=identity;accountSwitch.open=!authenticated;$('token').value='';if(previous&&!authenticated&&outer&&token==='')outer.open=true;}
}
const accountBaseWorkspace=renderWorkspace;renderWorkspace=function(){accountBaseWorkspace();renderAccount();};
renderAccount();
