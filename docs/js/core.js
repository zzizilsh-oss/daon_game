// 무대, 움직임, 손가락 입력, 소리, 말소리, 저장. 모든 게임이 함께 쓴다.
import { playMusic, stopMusic, duck } from './music.js';
import { VOICE } from './voice.js';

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
      if (!paused) t += Math.min(now - last, 60) * speed;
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
/** 끌기와 톡 누르기를 함께 다룬다. h = { start, move, end, tap } */
export function touchable(n, h) {
  n.classList.add(h.move ? 'grab' : 'tap');
  n.addEventListener('pointerdown', (e) => {
    if (active || paused || h.enabled?.() === false) return;
    e.preventDefault();
    active = { id: e.pointerId, n, h, from: point(e), moved: false };
    n.motion = (n.motion ?? 0) + 1;
    // 끄는 동안 그림의 앞뒤 순서가 바뀌어도 입력이 끊기지 않게 무대가 대신 받는다
    try { stage.setPointerCapture(e.pointerId); } catch { /* 이미 뗀 손가락 */ }
  });
}
export const onTap = (n, tap, enabled) => touchable(n, { tap, enabled });
function release(cancelled, p) {
  const a = active;
  active = null;
  if (!a || !a.n.isConnected) return;
  if (a.moved || cancelled) a.h.end?.(p, cancelled);
  else if (!cancelled && Math.hypot(p.x - a.from.x, p.y - a.from.y) < 60) a.h.tap?.(p);
}
window.addEventListener('pointermove', (e) => {
  if (!active || e.pointerId !== active.id) return;
  if (!active.n.isConnected) { active = null; return; }
  const p = point(e);
  active.last = p;
  if (!active.moved && active.h.move && Math.hypot(p.x - active.from.x, p.y - active.from.y) > 12) { active.moved = true; active.h.start?.(p); }
  if (active.moved) active.h.move(p);
});
window.addEventListener('pointerup', (e) => { unlockSound(); if (active?.id === e.pointerId) release(false, point(e)); });
window.addEventListener('pointercancel', (e) => { if (active?.id === e.pointerId) release(true, active.last ?? active.from); });
export const dropTouch = () => { if (active) release(true, active.last ?? active.from); };

// ---------- 저장 ----------
const KEY = 'calm-play';
const DEFAULTS = { friends: 6, stones: 6, mirror: 3, cards: 16, hidden: 12, numbers: 10, market: 10, blend: 2, sounds: 3, trace: 20, minutes: 10, voice: true, music: true, callName: true, name: '' };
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
  roll() { if (this.day !== today()) { this.reset(); return true; } return false; },
};

// ---------- 소리 ----------
let audio, tune = null;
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
async function clip(line) {
  if (!heard.has(line)) {
    const [from, size] = VOICE[line], bytes = (await loadPack()).slice(from, from + size);
    // 사파리의 옛 방식까지 함께 받는다
    heard.set(line, await new Promise((ok, no) => audio.decodeAudioData(bytes, ok, no)?.catch?.(no)));
    if (heard.size > 60) heard.delete(heard.keys().next().value);
  }
  return heard.get(line);
}
/** 말을 차례로 이어 들려준다. 다 말하거나 다른 말에 끊기면 약속이 풀린다. */
export async function say(...lines) {
  hush();
  const missing = lines.filter((s) => !VOICE[s]);
  if (missing.length) console.error('음성이 없는 말:', missing.join(' | '));
  const known = lines.filter((s) => VOICE[s]), mine = turn;
  if (!settings.voice || !known.length) return;
  unlockSound();
  if (!audio) return;
  try {
    const parts = await Promise.all(known.map(clip));
    if (audio.state !== 'running') await Promise.race([audio.resume(), new Promise((go) => setTimeout(go, 1500))]);
    if (mine !== turn || audio.state !== 'running') return;
    let at = audio.currentTime + 0.03;
    talking = parts.map((buffer, i) => {
      const s = audio.createBufferSource();
      s.buffer = buffer; s.connect(audio.destination); s.start(at);
      at += buffer.duration + (/(더하기|은|는)$/.test(known[i]) ? 0.03 : 0.2); // 덧셈 조각은 붙여 읽고, 세는 말은 사이를 둔다
      return s;
    });
    duck(true);
    await new Promise((done) => { endTalk = done; talking.at(-1).onended = done; });
    if (mine === turn) { talking = []; duck(false); }
  } catch { /* 소리를 못 풀어도 놀이는 계속된다 */ }
}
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
