// Offline support (service worker). Geosites often have poor mobile coverage, so the app keeps what it has loaded:
// - pages and site texts (index.html, data/*.json): from the network when possible, otherwise the saved copy;
// - app code, pictures, QR codes and 3D models: the saved copy first (these files do not change once published).
// "Save for offline use" on a site page stores that site's files in advance (see src/offline.js).
// Map tiles come from OpenStreetMap and are not stored (their usage policy does not allow it).

const CACHE = 'geosite-v1';   // change the number when published models or pictures are replaced

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(['./', './index.html', './manifest.webmanifest', './favicon.svg']))
    .then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

const fresh = req => /\/(index\.html)?$|\/data\/.*\.json$|\/sw\.js$|\/study\.html$/.test(new URL(req.url).pathname);

self.addEventListener('fetch', e => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== location.origin || req.headers.has('range')) return;   // e.g. map tiles, Google Form
  if (url.pathname.endsWith('/study.html')) return;   // the study always needs the network to send its answers
  if (req.mode === 'navigate' || fresh(req)) {
    // network first, saved copy when offline
    e.respondWith(fetch(req).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req.mode === 'navigate' ? './index.html' : req, copy)); }
      return res;
    }).catch(() => caches.match(req.mode === 'navigate' ? './index.html' : req, { ignoreSearch: req.mode === 'navigate' })));
    return;
  }
  // saved copy first, network otherwise (and keep it for next time)
  e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => {
    if (res.ok && res.status === 200) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
    return res;
  })));
});
