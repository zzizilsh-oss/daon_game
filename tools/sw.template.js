// 오프라인 실행: 설치할 때 모든 파일을 저장하고, 그다음부터는 저장본을 먼저 쓴다.
// 그림이 많아 양이 크므로 하나씩 저장한다. 받다가 끊기면 다음에 남은 것만 받고, 앞 버전과 똑같은 파일은 다시 받지 않는다.
const CACHE = 'calm-play-__VERSION__';
const FILES = __FILES__; // 파일마다 내용의 지문(SHA-256 앞 16자리)
const mark = async (res) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', await res.arrayBuffer()))].slice(0, 8).map((b) => b.toString(16).padStart(2, '0')).join('');
const same = async (res, want) => Boolean(res) && (await mark(res.clone())) === want;

async function fill() {
  const cache = await caches.open(CACHE), olds = (await caches.keys()).filter((k) => k.startsWith('calm-play-') && k !== CACHE), todo = Object.entries(FILES);
  const save = async (url, want) => {
    if (await cache.match(url)) return; // 지난번에 받다 만 것
    for (const k of olds) {
      const hit = await (await caches.open(k)).match(url);
      if (await same(hit, want)) { await cache.put(url, hit); return; }
    }
    const res = await fetch(new Request(url, { cache: 'reload' }));
    if (!res.ok || !(await same(res, want))) throw new Error(url); // 새 파일이 아직 다 퍼지지 않았으면 다음에 다시 받는다
    await cache.put(url, res);
  };
  let failed = null;
  await Promise.all(Array.from({ length: 4 }, async () => {
    while (todo.length && !failed) { const [url, want] = todo.shift(); try { await save(url, want); } catch (e) { failed = e; } }
  }));
  if (failed) throw failed;
}
self.addEventListener('install', (e) => e.waitUntil(fill().then(() => self.skipWaiting())));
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
