// 오프라인 실행: 설치할 때 모든 파일을 저장하고, 그다음부터는 저장본을 먼저 쓴다.
const CACHE = 'calm-play-1592e77172a2';
const FILES = ["./", "./fonts/OFL.txt", "./fonts/jua-korean-400-normal.woff2", "./fonts/jua-latin-400-normal.woff2", "./icons/icon-180.png", "./icons/icon-192.png", "./icons/icon-512.png", "./index.html", "./js/adult.js", "./js/art.js", "./js/core.js", "./js/games/blend.js", "./js/games/cards.js", "./js/games/draw.js", "./js/games/friends.js", "./js/games/hidden.js", "./js/games/market.js", "./js/games/maze.js", "./js/games/mirror.js", "./js/games/sounds.js", "./js/games/trace.js", "./js/games/train.js", "./js/home.js", "./js/korean.js", "./js/lines.js", "./js/main.js", "./js/music.js", "./js/stories.js", "./js/trays.js", "./js/ui.js", "./js/voice.js", "./manifest.webmanifest", "./style.css", "./voice.mp3"];
self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES.map((u) => new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys.filter((k) => k.startsWith('calm-play-') && k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== self.location.origin) return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const hit = await cache.match(e.request, { ignoreSearch: true });
    if (hit) return hit;
    if (e.request.mode === 'navigate') { const page = await cache.match('./index.html'); if (page) return page; }
    return fetch(e.request);
  })());
});
