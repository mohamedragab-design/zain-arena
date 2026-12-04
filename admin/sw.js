/* Admin PWA service worker: network-first shell with offline fallback. Scope: /admin/ */
var CACHE='za-admin-v4';
var SHELL=['./','./index.html','./admin.css','./admin.js','./manifest.webmanifest','/assets/logo.png'];
self.addEventListener('install',function(e){self.skipWaiting();e.waitUntil(caches.open(CACHE).then(function(c){return c.addAll(SHELL)}))});
self.addEventListener('activate',function(e){e.waitUntil(self.clients.claim())});
self.addEventListener('fetch',function(e){
  if(e.request.method!=='GET')return;
  var u=new URL(e.request.url);
  if(u.origin!==location.origin)return;
  if(u.hostname==='api.github.com')return;
  e.respondWith(fetch(e.request).then(function(r){
    if(r.ok&&u.pathname.indexOf('/admin/')===0){var cp=r.clone();caches.open(CACHE).then(function(c){c.put(e.request,cp)});}
    return r;
  }).catch(function(){return caches.match(e.request)}));
});
