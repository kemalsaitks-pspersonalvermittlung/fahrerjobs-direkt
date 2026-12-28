/* Fahrerjobs direkt – Service Worker (App, Offline-Seite, schnelles Laden)
   Seiten: immer zuerst aus dem Netz (aktuelle Stellen), nur ohne Netz aus dem Speicher.
   Nie gespeichert: Formulare (POST), fremde Server, Videos (zu groß, Teilabrufe). Keine Bewerberdaten im Speicher. */
var C="fj-f99fc03e",CORE=["./","./index.html","./offline.html","./arbeitgeber.html","./style.css?v=f99fc03e","./app.js?v=f99fc03e","./fonts/dinish.woff2","./fonts/dinish-x.woff2","./icons/icon-192.png","./film/rad.webp","./film/nebel-m.webp","./bild/strasse-m.webp"];
self.addEventListener("install",function(e){e.waitUntil(caches.open(C).then(function(c){return c.addAll(CORE)}).then(function(){return self.skipWaiting()}))});
self.addEventListener("activate",function(e){e.waitUntil(caches.keys().then(function(k){return Promise.all(k.filter(function(x){return x!==C}).map(function(x){return caches.delete(x)}))}).then(function(){return self.clients.claim()}))});
self.addEventListener("fetch",function(e){var r=e.request;if(r.method!=="GET")return;var u=new URL(r.url);if(u.origin!==location.origin)return;
 if(/\.(mp4|webm)$/.test(u.pathname)||/jobs\.(json|xml)$|jooble\.xml$/.test(u.pathname))return;
 if(r.mode==="navigate"){var L=(u.pathname.match(/\/(en|pl|ro|sq|bs)\//)||[])[1],OFF=L?"./"+L+"/offline.html":"./offline.html"; /* Offline-Seite in der Sprache der Seite */
  e.respondWith(fetch(r).then(function(res){if(res.ok){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp);if(L)c.match(OFF).then(function(m){m||c.add(OFF).catch(function(){})})})}return res}).catch(function(){return caches.match(r,{ignoreSearch:true}).then(function(m){return m||caches.match(OFF)}).then(function(m){return m||caches.match("./offline.html")})}));return}
 e.respondWith(caches.match(r).then(function(m){return m||fetch(r).then(function(res){if(res.ok){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp)})}return res})}))});

