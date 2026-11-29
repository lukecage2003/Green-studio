// Hors ligne : l'app (même origine) en réseau d'abord, pour que les mises à jour arrivent ; repli sur le cache sans réseau.
// MediaPipe et les modèles (gros fichiers versionnés) en cache d'abord.
// Cache de l'app propre à chaque version (?v= à l'enregistrement) : les fichiers des versions précédentes sont supprimés
// à l'activation au lieu de s'accumuler. MediaPipe et modèles (immuables, lourds) : cache à part, gardé d'une version à l'autre.
const C = "gs-app-" + (new URL(location.href).searchParams.get("v") || "dev"), A = "gs-assets", EXT = ["cdn.jsdelivr.net", "storage.googleapis.com", "huggingface.co", "cdn-lfs.huggingface.co"];
self.addEventListener("install", (e) => { self.skipWaiting(); e.waitUntil(caches.open(C).then((c) => c.addAll(["/", "/manifest.webmanifest", "/seg.worker.js", "/icons/icon-192.png"]))); });
self.addEventListener("activate", (e) => e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== C && k !== A).map((k) => caches.delete(k)))).then(() => clients.claim())));
// Seulement les réponses complètes : une réponse partielle (206, lecture vidéo par plages) est refusée par le cache.
const put = (name) => (req, r) => { if (r.status === 200) { const cp = r.clone(); caches.open(name).then((c) => c.put(req, cp)).catch(() => {}); } return r; };
const putApp = put(C), putAsset = put(A);
self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET") return;
  const versioned = u.origin === location.origin && u.pathname.startsWith("/mediapipe/"); // chemin versionné : immuable
  if (u.origin === location.origin && !versioned) e.respondWith(fetch(e.request).then((r) => putApp(e.request, r)).catch(() => caches.match(e.request).then((h) => h || (e.request.mode === "navigate" ? caches.match("/") : Response.error()))));
  else if (versioned || EXT.includes(u.hostname)) e.respondWith(caches.match(e.request).then((hit) => hit || fetch(e.request).then((r) => putAsset(e.request, r))));
});
