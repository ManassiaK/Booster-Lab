/* Booster Lab's service worker (website only; a file:// page never loads it). It makes the site installable and lets
   it start with no connection:
   - the page and its few files: the network first, so every push shows up at once; the saved copy when offline;
   - the two web fonts: the saved copy first.
   Card data and card images are not handled here: the page saves those itself (localStorage and IndexedDB). */
const CACHE = 'booster-lab-v2';
const SHELL = ['./', 'booster-pack-simulator.html', 'manifest.webmanifest', 'CHANGELOG.md', 'web/icon-192.png', 'web/icon-512.png'];
const FONTS = ['fonts.googleapis.com', 'fonts.gstatic.com'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).catch(() => {}).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  if (FONTS.includes(u.host)) {
    e.respondWith(caches.open(CACHE).then(async c => {
      const hit = await c.match(r);
      if (hit) return hit;
      const res = await fetch(r);
      if (res.ok) c.put(r, res.clone());
      return res;
    }));
    return;
  }
  if (u.origin !== self.location.origin) return;
  e.respondWith(caches.open(CACHE).then(async c => {
    try {
      const res = await fetch(r, {cache: 'no-cache'});
      if (res.ok) c.put(r, res.clone());
      return res;
    } catch (err) {
      /* offline: the saved copy; a share link (?g=...) falls back to the plain page */
      return (await c.match(r)) || (await c.match(r, {ignoreSearch: true})) || (await c.match('booster-pack-simulator.html')) || Response.error();
    }
  }));
});
