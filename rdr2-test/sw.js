const PREFIX='rdr2-test:'+self.registration.scope+':';
const CACHE=PREFIX+'v30-test-6';
const ASSETS=["./", "./index.html", "./appearance.css", "./layout.css", "./app.js", "./pwa.js", "./manifest.webmanifest", "../icon-light-180.png", "../icon-light-192.png", "../icon-light-512.png"];
const urls=new Set(ASSETS.map(p=>new URL(p,self.registration.scope).href));
self.addEventListener('install',event=>event.waitUntil((async()=>{const cache=await caches.open(CACHE);await cache.addAll(ASSETS.map(p=>new Request(new URL(p,self.registration.scope),{cache:'reload'})));await self.skipWaiting()})()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{for(const key of await caches.keys())if(key.startsWith(PREFIX)&&key!==CACHE)await caches.delete(key);await self.clients.claim()})()));
self.addEventListener('fetch',event=>{const r=event.request;if(r.method!=='GET'||!urls.has(r.url))return;event.respondWith((async()=>{const cache=await caches.open(CACHE);return(await cache.match(r))||fetch(r)})())});
