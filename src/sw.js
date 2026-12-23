// Garde l'appli utilisable sans connexion. VERSION et FICHIERS sont remplis par construire.mjs.
const VERSION = '__VERSION__', FICHIERS = __FICHIERS__;
self.addEventListener('install', e => e.waitUntil(caches.open(VERSION).then(c => c.addAll(FICHIERS)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(l => Promise.all(l.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || u.pathname.startsWith('/api/')) return;
  if (e.request.mode === 'navigate') return e.respondWith(fetch(e.request).catch(() => caches.match('/')));
  e.respondWith(caches.match(e.request).then(r => r || fetch(e.request)));
});
