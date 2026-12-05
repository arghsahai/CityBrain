'use strict';
// Public first-use page: no API calls, credentials, browser storage or submissions.
document.getElementById('start-theme').onclick=()=>{
 const root=document.documentElement,dark=root.dataset.theme==='dark'||(!root.dataset.theme&&matchMedia('(prefers-color-scheme: dark)').matches);
 root.dataset.theme=dark?'light':'dark';
};
