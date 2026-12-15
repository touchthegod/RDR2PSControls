// Change the cache version with each release.
const PREFIX = 'rdr2-pwa:' + self.registration.scope + ':';
const CACHE = PREFIX + 'v31-rdr2-ps';
const ASSETS = [
  "./", "./index.html", "./light.html", "./dark.html", "./pwa.js",
  "./manifest-light.webmanifest", "./manifest-dark.webmanifest",
  "./rdr2-test/appearance.css", "./rdr2-test/layout.css", "./rdr2-test/app.js", "./rdr2-test/pwa.js",
  "./icon-light-180.png", "./icon-light-192.png", "./icon-light-512.png",
  "./icon-dark-180.png", "./icon-dark-192.png", "./icon-dark-512.png",
];
self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    await cache.addAll(ASSETS.map(path => new Request(new URL(path, self.registration.scope), {cache:'reload'})));
    await self.skipWaiting();
  })());
});
self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) if (key.startsWith(PREFIX) && key !== CACHE) await caches.delete(key);
    await self.clients.claim();
  })());
});
const urls = new Set(ASSETS.map(path => new URL(path,self.registration.scope).href));
self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET' || !urls.has(req.url)) return;
  // The installed release is internally consistent, including its manifests and icons.
  // Service worker update checks run separately and install a complete new release.
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    return (await cache.match(req)) || fetch(req);
  })());
});
