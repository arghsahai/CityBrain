'use strict';
// Cache only this explicit public shell. No application HTML, API, GPS, receipt,
// credential, private response, mutation or background retry enters this cache.
const CACHE='citybrain-v5-public-shell-1';
const PUBLIC=['/offline.html','/styles.css','/manifest.webmanifest','/icons/citybrain-192.png','/icons/citybrain-512.png'];
const WORKSPACES=['/','/citizen','/crew','/hospital','/control'];
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(PUBLIC)).then(()=>self.skipWaiting())));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(names=>Promise.all(names.filter(n=>n.startsWith('citybrain-v5-public-shell-')&&n!==CACHE).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',event=>{
 const request=event.request,url=new URL(request.url);
 if(request.method!=='GET'||url.origin!==self.location.origin||request.headers.has('Authorization'))return;
 if(request.mode==='navigate'&&WORKSPACES.includes(url.pathname)){
  event.respondWith(fetch(request).catch(()=>caches.open(CACHE).then(cache=>cache.match('/offline.html'))));return;
 }
 if(!PUBLIC.includes(url.pathname)||url.search)return;
 event.respondWith(fetch(request).catch(()=>caches.open(CACHE).then(cache=>cache.match(url.pathname))));
});
