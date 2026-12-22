// Without this, caches.match() below keeps answering from an older version.
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(keys => Promise.all(
  keys.filter(k => k.startsWith('healthkey-') && k !== CACHE).map(k => caches.delete(k))))));
const CACHE = 'healthkey-v1';
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(['/']))));
self.addEventListener('fetch', e => e.respondWith(caches.match(e.request).then(r => r || fetch(e.request))));