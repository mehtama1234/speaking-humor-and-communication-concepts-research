const CACHE_NAME = "speaking-practice-studio-v13";
const PRECACHE_URLS = [
  "./index.html",
  "./studio.html",
  "./studio.css",
  "./studio.js",
  "./studio-data.js",
  "./acoustic-mirror.js",
  "./speech-diagnostic.js",
  "./war-room-brief.js",
  "./studio-exports.js",
  "./red-team-coach.js",
  "./mastery-tracker.js",
  "./listener-check.html",
  "./pilot-kit.html",
  "./manifest.webmanifest",
  "./icons/studio-icon.svg",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE_URLS)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return;
  event.respondWith(
    caches.match(event.request).then((cached) => {
      const networkFetch = fetch(event.request)
        .then((resp) => {
          if (resp && resp.ok && event.request.url.startsWith(self.location.origin)) {
            const copy = resp.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
          }
          return resp;
        })
        .catch(() => cached);
      return cached || networkFetch;
    })
  );
});
