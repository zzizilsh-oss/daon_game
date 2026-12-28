// 화면 전환과 하루 놀이 시간
import { stage, el, fade, session, setPaused, setSpeed, dropTouch, hush, speaking, settings, setMusic, quiet, turnScreen } from './core.js';
import { app, lastCall } from './ui.js';
import * as pages from './home.js';
import * as adult from './adult.js';
import * as friends from './games/friends.js';
import * as maze from './games/maze.js';
import * as mirror from './games/mirror.js';
import * as cards from './games/cards.js';
import * as hidden from './games/hidden.js';
import * as draw from './games/draw.js';
import * as market from './games/market.js';
import * as blend from './games/blend.js';
import * as sounds from './games/sounds.js';
import * as trace from './games/trace.js';
import * as fishing from './games/fishing.js';
import * as dig from './games/dig.js';
import * as tangram from './games/tangram.js';
import * as numbers from './games/numbers.js';
import * as dex from './dex.js';
import { PARTS } from './source.js';

const SCENES = { home: pages.home, sleep: pages.sleep, end: pages.end, friends: friends.start, maze: maze.start, mirror: mirror.start, cards: cards.start, hidden: hidden.start, draw: draw.start, market: market.start, blend: blend.start, sounds: sounds.start, trace: trace.start, fishing: fishing.start, dig: dig.start, tangram: tangram.start, numbers: numbers.start, dex: dex.start };
const GRACE = 180; // 시간이 다 돼도 하던 판은 이만큼(초) 마저 할 수 있다
const isGame = (n) => !['home', 'sleep', 'end'].includes(n);
let now = null, root = null, warned = false;
let stale = false; // 새 버전을 다 받았다. 놀이를 끊지 않고 첫 화면에서만 바꾼다.

app.go = (name) => {
  if (name === 'dex' && !dex.dexPack()) name = 'home'; // 도감을 뺀 뒤에는 첫 화면으로
  if (name !== 'sleep' && name !== 'end') {
    if (session.ended) name = 'end';
    else if (session.over) name = 'sleep';
  }
  if (name === 'home' && stale) { session.save(); location.reload(); return; }
  const old = root;
  dropTouch(); hush(); dex.hideDex();
  now = name; warned = false;
  stage.dataset.scene = name;
  document.documentElement.style.background = document.body.style.background = name === 'end' ? '#41545c' : '#cfdcd6';
  root = el('g', { opacity: 0 }, stage);
  setMusic(name); // 끝 화면에는 음악이 없다
  SCENES[name](root);
  const fresh = root;
  fade(fresh, 0, 1, 400).then(() => old?.remove());
  if (old) old.setAttribute('pointer-events', 'none');
};
app.openAdult = adult.open;

setInterval(() => {
  if (document.hidden) return;
  if (session.roll() && now === 'end') { app.go('home'); return; }
  if (!isGame(now) || !document.getElementById('adult').hidden) return;
  session.used += 1;
  if (session.used % 5 === 0) session.save();
  // 시간이 다 되면 하던 말이 끝나기를 기다렸다가(길어도 8초) 이번 판이 마지막이라고 알려 준다. 이야기를 듣거나 고르는 중이면 판이 시작된 뒤에 알린다.
  if (session.over && !warned && !root.querySelector('[data-story],[data-mode]') && (!speaking() || session.used >= settings.minutes * 60 + 8)) { warned = true; lastCall(root); }
  if (session.used >= settings.minutes * 60 + GRACE) app.go('sleep');
}, 1000);
document.addEventListener('visibilitychange', () => {
  quiet(document.hidden);
  if (document.hidden) { dropTouch(); hush(); session.save(); }
});
addEventListener('pagehide', () => session.save());
/** 이름을 적을 때 화면 키보드가 창을 줄여도 돌린 것으로 보지 않는다. */
const turned = () => { if (document.activeElement?.tagName !== 'INPUT') turnScreen(); adult.fit(); dex.fit(); };
addEventListener('resize', turned);
addEventListener('orientationchange', () => { turned(); setTimeout(turned, 400); }); // 돌린 직후에는 창 크기가 늦게 바뀌는 기기가 있다
document.addEventListener('focusout', () => setTimeout(turned, 300));
for (const t of ['gesturestart', 'dblclick', 'contextmenu']) document.addEventListener(t, (e) => e.preventDefault());

turnScreen();
// 소스파일을 넣어 둔 기기에서만 첫 화면을 잠깐 기다린다. 오래 걸리면 먼저 열고, 다 읽은 뒤에 첫 화면을 다시 그린다
const packs = PARTS.filter((p) => p.has());
if (packs.length) {
  let ready = false;
  const loaded = Promise.all(packs.map((p) => p.load().catch(() => {}))).then(() => { ready = true; });
  await Promise.race([loaded, new Promise((go) => setTimeout(go, 1500))]);
  if (!ready) loaded.then(() => { if (now === 'home' && document.getElementById('adult').hidden) app.go('home'); });
}
app.go('home');
if ('serviceWorker' in navigator && location.protocol.startsWith('http')) {
  const updating = Boolean(navigator.serviceWorker.controller);
  navigator.serviceWorker.addEventListener('controllerchange', () => {
    if (!updating) return; // 처음 설치할 때는 이미 새 버전이다
    stale = true;
    if (now === 'home' && document.getElementById('adult').hidden) app.go('home');
  });
  // 받다가 끊겼으면 화면으로 돌아올 때나 인터넷이 다시 될 때 남은 것을 이어서 받는다
  const fetchNew = () => navigator.serviceWorker.register('./sw.js').then((r) => r.update()).catch(() => {});
  fetchNew();
  document.addEventListener('visibilitychange', () => { if (!document.hidden) fetchNew(); });
  addEventListener('online', fetchNew);
  navigator.storage?.persist?.().catch(() => {});
}
if (['localhost', '127.0.0.1'].includes(location.hostname)) window.testing = { app, session, settings, setSpeed }; // 자동 점검용
