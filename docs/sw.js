// 오프라인 실행: 설치할 때 모든 파일을 저장하고, 그다음부터는 저장본을 먼저 쓴다.
const CACHE = 'calm-play-e83a5d8d13c3';
const FILES = ["./", "./fonts/OFL.txt", "./fonts/jua-korean-400-normal.woff2", "./fonts/jua-latin-400-normal.woff2", "./icons/icon-180.png", "./icons/icon-192.png", "./icons/icon-512.png", "./index.html", "./js/adult.js", "./js/art.js", "./js/boards.js", "./js/core.js", "./js/games/blend.js", "./js/games/cards.js", "./js/games/draw.js", "./js/games/friends.js", "./js/games/hidden.js", "./js/games/market.js", "./js/games/maze.js", "./js/games/mirror.js", "./js/games/sounds.js", "./js/games/trace.js", "./js/games/train.js", "./js/home.js", "./js/korean.js", "./js/lines.js", "./js/main.js", "./js/music.js", "./js/stories.js", "./js/trays.js", "./js/ui.js", "./js/voice.js", "./manifest.webmanifest", "./scenes/green-small.webp", "./scenes/green.webp", "./scenes/harbor-small.webp", "./scenes/harbor.webp", "./scenes/shop-small.webp", "./scenes/shop.webp", "./scenes/toys-small.webp", "./scenes/toys.webp", "./style.css", "./things/acorn-card.webp", "./things/acorn.webp", "./things/bell-card.webp", "./things/bell.webp", "./things/bird-card.webp", "./things/bird.webp", "./things/boat-card.webp", "./things/boat.webp", "./things/can-card.webp", "./things/can.webp", "./things/candle-card.webp", "./things/candle.webp", "./things/comb-card.webp", "./things/comb.webp", "./things/duck-card.webp", "./things/duck.webp", "./things/feather-card.webp", "./things/feather.webp", "./things/glasses-card.webp", "./things/glasses.webp", "./things/harmonica-card.webp", "./things/harmonica.webp", "./things/key-card.webp", "./things/key.webp", "./things/ladybird-card.webp", "./things/ladybird.webp", "./things/lock-card.webp", "./things/lock.webp", "./things/mitten-card.webp", "./things/mitten.webp", "./things/mushroom-card.webp", "./things/mushroom.webp", "./things/pinecone-card.webp", "./things/pinecone.webp", "./things/scroll-card.webp", "./things/scroll.webp", "./things/shell-card.webp", "./things/shell.webp", "./things/snail-card.webp", "./things/snail.webp", "./things/spoon-card.webp", "./things/spoon.webp", "./things/top-card.webp", "./things/top.webp", "./things/watch-card.webp", "./things/watch.webp", "./things/yarn-card.webp", "./things/yarn.webp", "./voice.mp3"];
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
