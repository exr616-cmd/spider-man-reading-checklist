const VERSION = 'comic-orders-v48';

const CORE_ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './library.json',
  './data.json',
  './mode.js',
  './fonts/Bangers.woff',
  './fonts/ComicNeue-Regular.woff',
  './fonts/ComicNeue-Bold.woff'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(VERSION)
      .then(cache => cache.addAll(CORE_ASSETS))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys =>
        Promise.all(
          keys
            .filter(key => key !== VERSION)
            .map(key => caches.delete(key))
        )
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return;
  // Leave other sites (accounts, fonts, Amazon) to the browser
  if (new URL(event.request.url).origin !== location.origin) return;

  event.respondWith(
    fetch(event.request)
      .then(response => {
        if (
          response.ok &&
          new URL(event.request.url).origin === location.origin
        ) {
          const copy = response.clone();
          caches.open(VERSION).then(cache => {
            cache.put(event.request, copy);
          });
        }

        return response;
      })
      .catch(() => caches.match(event.request))
  );
});
