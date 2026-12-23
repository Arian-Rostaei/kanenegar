/* سرویس‌ورکر کانه‌نگار: صفحه‌ها و داده‌ها اول از شبکه (تازه بمانند)، فونت و آیکون از حافظه. بدون اینترنت، آخرین نسخهٔ ذخیره‌شده. */
const V = "kn-v1";
const CORE = ["./", "./index.html", "./article.html", "./market.html", "./weekly.html", "./app.js", "./i18n.js", "./data/articles-index.js", "./data/market.js", "./data/pagination.js", "./manifest.webmanifest", "./icons/icon-192.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(V).then(c => c.addAll(CORE).catch(() => {}))); self.skipWaiting(); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k))))); self.clients.claim(); });
self.addEventListener("fetch", e => {
  const r = e.request; if (r.method !== "GET") return;
  const u = new URL(r.url); if (u.origin !== location.origin) return;
  const staticAsset = /\/(fonts|icons)\//.test(u.pathname);
  if (staticAsset) {
    e.respondWith(caches.match(r).then(c => c || fetch(r).then(res => { const cp = res.clone(); caches.open(V).then(ca => ca.put(r, cp)); return res; })));
    return;
  }
  e.respondWith(fetch(r).then(res => { if (res.ok) { const cp = res.clone(); caches.open(V).then(ca => ca.put(r, cp)); } return res; })
    .catch(() => caches.match(r, { ignoreSearch: u.pathname.endsWith(".html") }).then(c => c || caches.match("./index.html"))));
});
