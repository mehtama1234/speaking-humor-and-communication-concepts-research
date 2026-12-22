const CACHE_NAME = "speaking-practice-studio-v18";
const PRECACHE_URLS = [
  "./index.html",
  "./domains.html",
  "./roleplay.html",
  "./companies.html",
  "./course-editorial.css",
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
  "./teleprompter-coach.js",
  "./workbook.html",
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
  if (!event.request.url.startsWith(self.location.origin)) return;
  event.respondWith(
    caches.match(event.request, { ignoreSearch: true }).then((cached) => {
      const networkFetch = fetch(event.request)
        .then((resp) => {
          if (resp && resp.ok) {
            const copy = resp.clone();
            caches
              .open(CACHE_NAME)
              .then((cache) => cache.put(event.request, copy))
              .catch(() => {});
          }
          return resp;
        })
        .catch(() => cached || Response.error());
      if (cached) {
        event.waitUntil(networkFetch);
        return cached;
      }
      return networkFetch;
    })
  );
});
