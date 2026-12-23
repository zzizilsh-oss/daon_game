// 화면 전환과 하루 놀이 시간
import { stage, el, fade, session, setPaused, setSpeed, dropTouch, hush, settings, setMusic, quiet, turnScreen } from './core.js';
import { app } from './ui.js';
import * as pages from './home.js';
import * as adult from './adult.js';
import * as friends from './games/friends.js';
import * as stones from './games/stones.js';
import * as mirror from './games/mirror.js';
import * as cards from './games/cards.js';
import * as hidden from './games/hidden.js';
import * as numbers from './games/numbers.js';
import * as market from './games/market.js';
import * as blend from './games/blend.js';
import * as sounds from './games/sounds.js';
import * as trace from './games/trace.js';

const SCENES = { home: pages.home, sleep: pages.sleep, end: pages.end, friends: friends.start, stones: stones.start, mirror: mirror.start, cards: cards.start, hidden: hidden.start, numbers: numbers.start, market: market.start, blend: blend.start, sounds: sounds.start, trace: trace.start };
const GRACE = 180; // 시간이 다 돼도 하던 판은 이만큼(초) 마저 할 수 있다
const isGame = (n) => !['home', 'sleep', 'end'].includes(n);
let now = null, root = null;
let stale = false; // 새 버전을 다 받았다. 놀이를 끊지 않고 첫 화면에서만 바꾼다.

app.go = (name) => {
  if (name !== 'sleep' && name !== 'end') {
    if (session.ended) name = 'end';
    else if (session.over) name = 'sleep';
  }
  if (name === 'home' && stale) { session.save(); location.reload(); return; }
  const old = root;
  dropTouch(); hush();
  now = name;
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
  if (session.used >= settings.minutes * 60 + GRACE) app.go('sleep');
}, 1000);
document.addEventListener('visibilitychange', () => {
  quiet(document.hidden);
  if (document.hidden) { dropTouch(); hush(); session.save(); }
});
addEventListener('pagehide', () => session.save());
/** 이름을 적을 때 화면 키보드가 창을 줄여도 돌린 것으로 보지 않는다. */
const turned = () => { if (document.activeElement?.tagName !== 'INPUT') turnScreen(); adult.fit(); };
addEventListener('resize', turned);
addEventListener('orientationchange', () => { turned(); setTimeout(turned, 400); }); // 돌린 직후에는 창 크기가 늦게 바뀌는 기기가 있다
document.addEventListener('focusout', () => setTimeout(turned, 300));
for (const t of ['gesturestart', 'dblclick', 'contextmenu']) document.addEventListener(t, (e) => e.preventDefault());

turnScreen();
app.go('home');
if ('serviceWorker' in navigator && location.protocol.startsWith('http')) {
  const updating = Boolean(navigator.serviceWorker.controller);
  navigator.serviceWorker.addEventListener('controllerchange', () => {
    if (!updating) return; // 처음 설치할 때는 이미 새 버전이다
    stale = true;
    if (now === 'home' && document.getElementById('adult').hidden) app.go('home');
  });
  const ready = navigator.serviceWorker.register('./sw.js').catch(() => null);
  document.addEventListener('visibilitychange', async () => { if (!document.hidden) (await ready)?.update().catch(() => {}); });
  navigator.storage?.persist?.().catch(() => {});
}
if (['localhost', '127.0.0.1'].includes(location.hostname)) window.testing = { app, session, settings, setSpeed }; // 자동 점검용
