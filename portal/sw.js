/* GovRisk ExecCom — Service Worker (PWA, improvement 8)
   Strategy: network-first for GET requests, cache fallback.
   Cache shell: static pages and core assets are pre-cached on install. */

const CACHE_NAME = 'govisk-v3';
const PRECACHE_URLS = [
  '/',
  '/home',
  '/login',
  '/assets/style.css',
  '/assets/app.js',
];

// ── Install: pre-cache shell assets ──────────────────────────────────────────
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      // addAll ignores individual 404s — use a safe wrapper
      return Promise.allSettled(
        PRECACHE_URLS.map((url) =>
          cache.add(url).catch(() => {
            // Ignore failures for assets that may not exist yet (e.g. app.js)
          })
        )
      );
    }).then(() => self.skipWaiting())
  );
});

// ── Activate: clean up old caches ────────────────────────────────────────────
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys
          .filter((key) => key !== CACHE_NAME)
          .map((key) => caches.delete(key))
      )
    ).then(() => self.clients.claim())
  );
});

// ── Fetch: network-first, cache fallback for GET ─────────────────────────────
self.addEventListener('fetch', (event) => {
  // Only intercept same-origin GET requests
  if (event.request.method !== 'GET') return;

  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;

  // Never intercept API calls, SSE streams, or auth endpoints
  if (
    url.pathname.startsWith('/api/') ||
    url.pathname.startsWith('/api/auth/')
  ) {
    return;
  }

  event.respondWith(
    fetch(event.request)
      .then((networkResponse) => {
        // Cache successful responses for static-ish paths
        if (
          networkResponse.ok &&
          (url.pathname === '/' ||
           url.pathname === '/home' ||
           url.pathname === '/login' ||
           url.pathname.startsWith('/assets/'))
        ) {
          const clone = networkResponse.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(event.request, clone));
        }
        return networkResponse;
      })
      .catch(() =>
        // Network failed — serve from cache if available
        caches.match(event.request).then(
          (cached) => cached || new Response('Offline — please reconnect to view this page.', {
            status: 503,
            headers: { 'Content-Type': 'text/plain' },
          })
        )
      )
  );
});
