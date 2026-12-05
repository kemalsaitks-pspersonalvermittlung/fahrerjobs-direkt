/* Fahrerjobs direkt – Service Worker (App, Offline-Seite, schnelles Laden)
   Seiten: immer zuerst aus dem Netz (aktuelle Stellen), nur ohne Netz aus dem Speicher.
   Nie gespeichert: Formulare (POST), fremde Server, Videos (zu groß, Teilabrufe). Keine Bewerberdaten im Speicher. */
var C="fj-c4aa1e55",CORE=["./","./index.html","./offline.html","./arbeitgeber.html","./style.css?v=c4aa1e55","./app.js?v=c4aa1e55","./fonts/anton.woff2","./fonts/dmsans.woff2","./icons/icon-192.png","./media/lkw.jpg"];
self.addEventListener("install",function(e){e.waitUntil(caches.open(C).then(function(c){return c.addAll(CORE)}).then(function(){return self.skipWaiting()}))});
self.addEventListener("activate",function(e){e.waitUntil(caches.keys().then(function(k){return Promise.all(k.filter(function(x){return x!==C}).map(function(x){return caches.delete(x)}))}).then(function(){return self.clients.claim()}))});
self.addEventListener("fetch",function(e){var r=e.request;if(r.method!=="GET")return;var u=new URL(r.url);if(u.origin!==location.origin)return;
 if(/\.(mp4|webm)$/.test(u.pathname)||/jobs\.(json|xml)$|jooble\.xml$/.test(u.pathname))return;
 if(r.mode==="navigate"){e.respondWith(fetch(r).then(function(res){if(res.ok){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp)})}return res}).catch(function(){return caches.match(r,{ignoreSearch:true}).then(function(m){return m||caches.match("./offline.html")})}));return}
 e.respondWith(caches.match(r).then(function(m){return m||fetch(r).then(function(res){if(res.ok){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp)})}return res})}))});
