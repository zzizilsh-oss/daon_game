// 무대, 움직임, 손가락 입력, 소리, 말소리, 저장. 모든 게임이 함께 쓴다.
import { playMusic, stopMusic, duck } from './music.js';
import { VOICE } from './voice.js';

// 가로 화면의 크기. 세로 화면은 두 값을 바꾼 744x1133이다.
export const W = 1133, H = 744, INK = '#40544c';
const NS = 'http://www.w3.org/2000/svg';
export const stage = document.getElementById('stage');

// ---------- 그리기 ----------
export function el(tag, attrs = {}, parent) {
  const n = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  if (parent) parent.append(n);
  return n;
}
/** SVG 조각을 g로 감싸 (x, y)에 놓는다. */
export function put(parent, markup = '', x = 0, y = 0, k = 1, rot = 0) {
  const n = el('g', {}, parent);
  n.innerHTML = markup;
  return move(n, x, y, k, rot);
}
export function move(n, x, y, k = n.pos?.k ?? 1, rot = n.base ?? n.pos?.rot ?? 0, kx = 1) {
  n.pos = { x, y, k, rot };
  n.setAttribute('transform', `translate(${x} ${y}) rotate(${rot}) scale(${k * kx} ${k})`);
  return n;
}
export function text(parent, str, x, y, size, fill = INK) {
  const t = el('text', { x, y, 'font-size': size, fill, 'text-anchor': 'middle' }, parent);
  t.textContent = str;
  return t;
}
export const line = (d, stroke, w, extra = '') => `<path d="${d}" fill="none" stroke="${stroke}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${extra}/>`;

// ---------- 가로 화면과 세로 화면 ----------
// 기기를 돌려도 그림을 새로 만들지 않고 자리만 옮긴다. 그래서 하던 놀이가 그대로 이어진다.
export const view = { tall: false, get W() { return this.tall ? H : W; }, get H() { return this.tall ? W : H; } };
let layouts = [];
/** 화면 방향에 맞추는 일을 맡긴다. 지금 한 번, 그리고 돌릴 때마다 lay(세로인지)를 부른다. */
export function adapt(n, lay) {
  if (layouts.length > 400) layouts = layouts.filter((a) => a.n.isConnected);
  layouts.push({ n, lay });
  lay(view.tall);
  return n;
}
/** 창의 모양을 보고 방향을 정한다. 바뀌었으면 하던 끌기를 멈추고 모두 새 자리로 옮긴다. */
export function turnScreen() {
  const tall = innerHeight > innerWidth;
  if (tall === view.tall) return;
  dropTouch();
  view.tall = tall;
  stage.setAttribute('viewBox', `0 0 ${view.W} ${view.H}`);
  layouts = layouts.filter((a) => a.n.isConnected);
  for (const a of [...layouts]) if (a.n.isConnected) a.lay(tall);
}
/** 움직이던 중이어도 멈추고 바로 그 자리에 놓는다. */
export function place(n, x, y, k = 1, rot = n.base ?? 0) { n.motion = (n.motion ?? 0) + 1; return move(n, x, y, k, rot); }
/** 제자리를 정해 준다. spot(세로인지)은 [x, y, 크기, 기울기]를 돌려준다. */
export function seat(n, spot) {
  const known = n.seatAt;
  n.seatAt = spot;
  if (known) return place(n, ...spot(view.tall));
  return adapt(n, (tall) => place(n, ...n.seatAt(tall)));
}
/** 새 제자리로 미끄러져 간다. 자리를 주지 않으면 지금 제자리로 돌아간다. */
export function settle(n, ms = 350, spot = n.seatAt) {
  if (!n.seatAt) { const from = { ...n.pos }; seat(n, spot); move(n, from.x, from.y, from.k, from.rot); }
  n.seatAt = spot;
  const [x, y, k, rot] = spot(view.tall);
  return glide(n, x, y, k, ms, rot);
}
/** 방향마다 다른 그림. 하나만 보인다. */
export function either(parent, wide, tall) {
  const g = el('g', {}, parent), a = el('g', {}, g), b = el('g', {}, g);
  a.innerHTML = wide; b.innerHTML = tall;
  return adapt(g, (t) => { a.setAttribute('display', t ? 'none' : 'inline'); b.setAttribute('display', t ? 'inline' : 'none'); });
}
/** 배경. 세로에서는 가로 그림을 옮기고 늘려 쓰고, 모자란 아래쪽은 땅 색으로 채운다. */
export function backdrop(parent, svg, { kx = 1, ky = 1, x = (H - W * kx) / 2, y = 0, ground = 'none' } = {}) {
  const g = el('g', { 'pointer-events': 'none' }, parent), art = el('g', {}, g), end = y + H * ky - 3;
  const under = el('rect', { y: end, width: H, height: Math.max(0, W - end), fill: ground }, g); // 그림의 아래 끝을 살짝 덮어 이음매가 보이지 않는다
  art.innerHTML = svg;
  return adapt(g, (t) => { under.setAttribute('display', t ? 'inline' : 'none'); art.setAttribute('transform', t ? `translate(${x} ${y}) scale(${kx} ${ky})` : 'scale(1)'); });
}
/** 무대의 점을 묶음 안의 점으로, 묶음 안의 그림이 놓인 자리를 바깥 묶음의 점으로 */
export const local = (g, p) => ({ x: (p.x - g.pos.x) / g.pos.k, y: (p.y - g.pos.y) / g.pos.k });
export function where(n, inside = stage) {
  const a = inside.getScreenCTM(), b = n.getScreenCTM();
  return { x: (b.e - a.e) / a.a, y: (b.f - a.f) / a.d };
}

// ---------- 움직임 ----------
// 화면에서 사라진 그림의 움직임은 그대로 멈춘다. 약속(Promise)도 끝나지 않으므로 지난 게임이 뒤늦게 이어지지 않는다.
export const ease = (t) => (t < 0.5 ? 2 * t * t : 1 - (2 - 2 * t) ** 2 / 2);
let speed = 1;
export const setSpeed = (v) => { speed = v; }; // 자동 점검에서만 바꾼다
let paused = false;
export const setPaused = (v) => { paused = v; };
export function tween(n, ms, step) {
  return new Promise((done) => {
    let t = 0, last = performance.now();
    const tick = (now) => {
      if (!n.isConnected) return;
      if (!paused) t += Math.max(0, Math.min(now - last, 60)) * speed; // 첫 프레임의 시각은 시작한 때보다 조금 이를 수 있다
      last = now;
      step(ease(Math.min(t / ms, 1)));
      if (t >= ms) done(); else requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  });
}
/** 화면에 있는 동안 계속 움직인다. step(지난 초) */
export function everyFrame(n, step) {
  let t = 0, last = performance.now();
  const tick = (now) => {
    if (!n.isConnected) return;
    if (!paused) { t += Math.min(now - last, 60) / 1000; step(t); }
    last = now;
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
export const wait = (n, ms) => tween(n, ms, () => {});
/** 한 그림에는 움직임이 하나만 산다. 새 움직임이나 손가락이 닿으면 앞의 움직임은 손을 뗀다. */
const claim = (n) => { const mine = n.motion = (n.motion ?? 0) + 1; return (step) => (t) => { if (n.motion === mine) step(t); }; };
export function glide(n, x, y, k = n.pos.k, ms = 350, rot = n.base ?? n.pos.rot) {
  const a = { ...n.pos };
  const mix = (p, q, t) => p + (q - p) * t;
  return tween(n, ms, claim(n)((t) => move(n, mix(a.x, x, t), mix(a.y, y, t), mix(a.k, k, t), mix(a.rot, rot, t))));
}
export const fade = (n, from, to, ms = 350) => tween(n, ms, (t) => n.setAttribute('opacity', from + (to - from) * t));
export async function wiggle(n, deg = 6) {
  const { x, y, k } = n.pos;
  const rot = n.base ??= n.pos.rot; // 흔들리는 중에 다시 눌러도 기울어진 채 남지 않는다
  await tween(n, 700, claim(n)((t) => move(n, x, y, k, rot + Math.sin(t * Math.PI * 4) * deg * (1 - t))));
}

// ---------- 무작위 ----------
export const rand = (n) => Math.floor(Math.random() * n);
export const pick = (a) => a[rand(a.length)];
export function shuffle(list) {
  const a = [...list];
  for (let i = a.length - 1; i > 0; i--) { const j = rand(i + 1); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}

// ---------- 손가락 입력 ----------
export function point(e) {
  const m = stage.getScreenCTM().inverse();
  return { x: e.clientX * m.a + m.e, y: e.clientY * m.d + m.f };
}
let active = null; // 한 번에 손가락 하나만 받는다. 손바닥이나 다른 손가락은 무시한다.
// 그리는 판(h.pad)에서는 손바닥이 먼저 닿을 수 있다. 나중에 닿은 손가락은 기다리다가, 먼저 닿은 쪽이 가만히 있으면 자리를 넘겨받는다.
const waiting = new Map();
const TAP = 12, REST = 300, SWAP = 40, REACT = 400; // 톡으로 보는 거리, 멈춘 것으로 보는 시간, 그리던 자리를 넘겨받는 거리, 톡으로 보는 시간
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
/** 끌기와 톡 누르기를 함께 다룬다. h = { down, start, move, end, tap, pad }. start는 지금 자리와 처음 닿은 자리를 받는다 */
export function touchable(n, h) {
  n.classList.add(h.move ? 'grab' : 'tap');
  n.addEventListener('pointerdown', (e) => {
    if ((active && !h.pad) || paused || h.enabled?.() === false) return;
    e.preventDefault();
    const from = point(e), touch = { id: e.pointerId, n, h, from, last: from, moved: false, born: performance.now(), stirred: 0 };
    // 끄는 동안 그림의 앞뒤 순서가 바뀌어도 입력이 끊기지 않게 무대가 대신 받는다
    try { stage.setPointerCapture(e.pointerId); } catch { /* 이미 뗀 손가락 */ }
    if (active) { waiting.set(e.pointerId, touch); return; }
    active = touch;
    n.motion = (n.motion ?? 0) + 1;
    h.down?.(from);
  });
}
export const onTap = (n, tap, enabled) => touchable(n, { tap, enabled });
function release(cancelled, p) {
  const a = active;
  active = null;
  // 그리는 동안 함께 닿아 있던 손바닥은 손가락을 떼어도 이어 그리지 않는다
  if (a?.moved) for (const w of waiting.values()) if (performance.now() - w.born > REACT) w.palm = true;
  if (!a || !a.n.isConnected) return;
  if (a.moved || cancelled) a.h.end?.(p, cancelled);
  else if (!a.palm && far(p, a.from) < 60) a.h.tap?.(p);
}
/** 기다리던 손가락이 움직였다. 먼저 닿은 손이 쉬고 있으면 그 손가락이 그린다. */
function takeOver(w, p) {
  w.last = p;
  if (w.palm || !w.n.isConnected || w.h.enabled?.() === false) return;
  const resting = !active || !active.moved || (active.n === w.n && performance.now() - active.stirred > REST);
  if (!resting) { w.from = p; return; }
  if (far(p, w.from) <= (active?.moved ? SWAP : TAP)) return;
  const old = active;
  if (old?.moved) { release(false, old.last); Object.assign(old, { moved: false, from: old.last }); } else if (old) old.palm = true;
  if (old) waiting.set(old.id, old);
  waiting.delete(w.id); w.palm = false;
  active = w;
}
window.addEventListener('pointermove', (e) => {
  const p = point(e), w = waiting.get(e.pointerId);
  if (w) takeOver(w, p);
  if (!active || e.pointerId !== active.id) return;
  if (!active.n.isConnected) { active = null; return; }
  if (far(p, active.last) > 1) active.stirred = performance.now();
  active.last = p;
  if (!active.moved && active.h.move && far(p, active.from) > TAP) { active.moved = true; active.h.start?.(p, active.from); }
  if (active.moved) active.h.move(p);
});
function lift(e, cancelled) {
  const w = waiting.get(e.pointerId);
  if (active?.id === e.pointerId) release(cancelled, cancelled ? active.last : point(e));
  else if (w) {
    waiting.delete(e.pointerId);
    // 손바닥을 댄 채 톡 찍은 점. 이때 쉬던 손은 손바닥이다
    if (cancelled || w.palm || active?.moved || performance.now() - w.born > REACT || !w.n.isConnected || w.h.enabled?.() === false || far(point(e), w.from) > 60) return;
    if (active) active.palm = true;
    w.h.tap?.(point(e));
  }
}
window.addEventListener('pointerup', (e) => { unlockSound(); lift(e, false); });
window.addEventListener('pointercancel', (e) => lift(e, true));
export const dropTouch = () => { waiting.clear(); if (active) release(true, active.last); };

// ---------- 저장 ----------
const KEY = 'calm-play';
const DEFAULTS = { puzzle: 2, maze: 2, mirror: 3, cards: 16, seek: 36, draw: 1, market: 10, numbers: 9, blend: 2, sounds: 3, trace: 20, fishing: 2, dig: 2, tangram: 2, minutes: 10, voice: true, music: true, callName: true, pals: true, name: '' };
const read = (k, d) => { try { return { ...d, ...JSON.parse(localStorage.getItem(k) || '{}') }; } catch { return { ...d }; } };
const write = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* 저장이 막혀도 놀이는 계속된다 */ } };
export const settings = read(KEY, DEFAULTS);
export const saveSettings = () => write(KEY, settings);

/** 직전에 나온 주제는 피해서 고른다. */
export function nextTheme(game, themes) {
  const seen = read(`${KEY}-theme`, {});
  const names = Object.keys(themes);
  const bag = (seen[game] ?? []).filter((n) => names.includes(n));
  if (!bag.length) { bag.push(...shuffle(names)); if (bag[0] === seen[`${game}-last`]) bag.push(bag.shift()); }
  const name = bag.shift();
  write(`${KEY}-theme`, { ...seen, [game]: bag, [`${game}-last`]: name });
  return name;
}

// ---------- 하루 놀이 시간 ----------
const today = () => { const d = new Date(); return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; };
export const session = {
  ...read(`${KEY}-day`, { day: today(), used: 0, ended: false }),
  get progress() { return Math.min(this.used / (settings.minutes * 60), 1); },
  get over() { return this.used >= settings.minutes * 60; },
  save() { write(`${KEY}-day`, { day: this.day, used: this.used, ended: this.ended }); },
  reset() { this.day = today(); this.used = 0; this.ended = false; this.save(); },
  /** 날짜가 바뀌었으면 새로 시작한다. */
  roll() { if (this.day !== today()) { this.reset(); sketch.clear(); return true; } return false; },
};
/** 그리던 그림 한 장. 이 기기에만 잠깐 두었다가 다 그리거나 날짜가 바뀌면 지운다. 어디에도 보내지 않는다. */
export const sketch = {
  get() { const s = read(`${KEY}-sketch`, {}); return s.day === today() && Array.isArray(s.strokes) && s.strokes.length ? s : null; },
  keep(data) { write(`${KEY}-sketch`, { ...data, day: today() }); },
  clear() { try { localStorage.removeItem(`${KEY}-sketch`); } catch { /* 저장이 막혀 있으면 지울 것도 없다 */ } },
};

/** 숨은그림이 몇째 판이고 무엇을 찾았는지. 며칠에 나눠 해도 이어지게 이 기기에 둔다. */
export const quest = {
  /** edition: 판의 판본. 물건 자리가 달라진 판이면 찾은 것은 잊고 그 판을 처음부터 한다. */
  get(total, edition) {
    const q = read(`${KEY}-quest`, {});
    return { no: Number.isInteger(q.no) && q.no >= 0 ? q.no % total : 0, done: Array.isArray(q.done) && (q.edition ?? 1) === (edition ?? q.edition ?? 1) ? q.done.filter(Number.isInteger) : [] };
  },
  keep(no, done, edition) { write(`${KEY}-quest`, { no, done, edition }); },
};

// ---------- 소리 ----------
let audio, tune = null;
// 아이패드의 무음 모드에서도 말소리가 나게 한다(iPadOS 17부터). 그러지 않으면 무음일 때 웹 소리가 모두 꺼진다.
try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch { /* 지원하지 않는 기기 */ }
/** 브라우저는 손가락이 닿은 뒤에만 소리를 허락한다. */
export function unlockSound() {
  try {
    audio ??= new (window.AudioContext || window.webkitAudioContext)();
    if (audio.state === 'running') setMusic(tune); else audio.resume().then(() => setMusic(tune), () => {});
  } catch { /* 소리 없이도 놀 수 있다 */ }
}
/** 화면에 맞는 배경음악으로 바꾼다. 아직 소리가 막혀 있으면 기억해 두었다가 튼다. */
export function setMusic(name) {
  tune = name;
  if (settings.music && name && audio?.state === 'running') playMusic(audio, name); else stopMusic();
}
export const quiet = (on) => { try { if (on) audio?.suspend(); else audio?.resume(); } catch { /* 없음 */ } };
/** 낮고 부드러운 음. 점점 신나게 만드는 소리는 쓰지 않는다. */
export function note(freq, at = 0, len = 0.5, vol = 0.07) {
  if (!audio || audio.state !== 'running') return;
  const t = audio.currentTime + at, o = audio.createOscillator(), g = audio.createGain();
  o.type = 'sine'; o.frequency.value = freq;
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + 0.03); g.gain.exponentialRampToValueAtTime(0.0001, t + len);
  o.connect(g).connect(audio.destination); o.start(t); o.stop(t + len);
}
export const sound = {
  soft: () => note(262, 0, 0.25, 0.05),
  good: () => { note(392); note(523, 0.14, 0.7); },
  done: () => { note(330, 0, 0.8); note(392, 0.22, 0.8); note(494, 0.44, 1.2); },
};
// ---------- 말소리 ----------
// 미리 만든 음성을 한 파일에 모아 두고 필요한 조각만 꺼내 튼다. 기기 목소리를 쓰지 않아 어디서나, 오프라인에서도 같은 목소리가 난다.
let pack = null, turn = 0, talking = [], endTalk = null;
const heard = new Map(); // 풀어 놓은 음성. 요즘 쓴 것만 남긴다
const loadPack = () => (pack ??= fetch('./voice.mp3').then((r) => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).catch((e) => { pack = null; throw e; }));
loadPack().catch(() => {});
// 어른이 넣은 파일에 든 음성. 도감은 'own:차례:종류', 그림책은 'book:차례:종류', 놀러 온 친구들은 'family:차례:종류'라고 부르면 그 소리를 돌려주는 함수를 맡겨 둔다
const own = {};
const whose = (line) => /^(own|book|family|change):/.exec(line)?.[1];
export function ownVoice(find, who = 'own') { own[who] = find; for (const k of [...heard.keys()]) if (whose(k) === who) heard.delete(k); }
const known = (line) => (whose(line) ? Boolean(own[whose(line)]) : Boolean(VOICE[line]));
async function cut(line) {
  const who = whose(line);
  if (who) return own[who](line.slice(who.length + 1));
  const [from, size] = VOICE[line];
  return (await loadPack()).slice(from, from + size);
}
async function clip(line) {
  if (!heard.has(line)) {
    const bytes = await cut(line);
    // 사파리의 옛 방식까지 함께 받는다
    heard.set(line, await new Promise((ok, no) => audio.decodeAudioData(bytes, ok, no)?.catch?.(no)));
    if (heard.size > 60) heard.delete(heard.keys().next().value);
  }
  return heard.get(line);
}
/** 말을 차례로 이어 들려준다. 다 말하거나 다른 말에 끊기면 약속이 풀린다. */
export async function say(...lines) {
  hush();
  const missing = lines.filter((s) => !known(s));
  if (missing.length) console.error('음성이 없는 말:', missing.join(' | '));
  const ready = lines.filter(known), mine = turn;
  if (!settings.voice || !ready.length) return;
  unlockSound();
  if (!audio) return;
  try {
    const parts = await Promise.all(ready.map(clip));
    if (audio.state !== 'running') await Promise.race([audio.resume(), new Promise((go) => setTimeout(go, 1500))]);
    if (mine !== turn || audio.state !== 'running') return;
    let at = audio.currentTime + 0.03;
    talking = parts.map((buffer, i) => {
      const s = audio.createBufferSource();
      s.buffer = buffer; s.connect(audio.destination); s.start(at);
      at += buffer.duration + 0.2; // 세는 말 사이를 둔다
      return s;
    });
    duck(true);
    await new Promise((done) => { endTalk = done; talking.at(-1).onended = done; });
    if (mine === turn) { talking = []; duck(false); }
  } catch { /* 소리를 못 풀어도 놀이는 계속된다 */ }
}
export const speaking = () => talking.length > 0;
export function hush() {
  turn += 1;
  talking.forEach((s) => { try { s.stop(); } catch { /* 이미 멈춤 */ } });
  if (talking.length) duck(false);
  talking = []; endTalk?.(); endTalk = null;
}
/** 받침에 맞춰 부른다: 하늘아, 나무야 */
export function calling() {
  const n = settings.callName && settings.name.trim();
  if (!n) return '';
  const code = n.charCodeAt(n.length - 1) - 0xac00;
  if (code < 0 || code > 11171) return n;
  return n + (code % 28 ? '아' : '야');
}
