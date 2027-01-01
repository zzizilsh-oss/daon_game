// 캐릭터 도감: 어른이 골라 넣은 파일의 그림을 넘겨 보고 이름과 설명을 듣는다. 변신하는 친구, 숫자, 글자 그림도 넣었으면 함께 나온다.
// 파일에 놀이용 그림(cut)도 들어 있으면 다른 놀이에도 나온다(pals.js).
// 앱에는 그림도 이름도 들어 있지 않다. 넣은 파일은 이 기기 안에만 저장하고 어디로도 보내지 않는다.
import { adapt, backdrop, say, hush, sound, view, ownVoice } from './core.js';
import { chrome } from './ui.js';
import { numberPack } from './blocks.js';
import { letterPack } from './letters.js';
import { changerPack, changerSays } from './changers.js';
import { LETTER_NAMES } from './korean.js';
import { readNumber, blocksIn, stillN, glyphDone } from './lines.js';

const box = document.getElementById('dex');
const FLAG = 'calm-play-dex';
let pack = null;
/** 넣어 둔 도감. 없으면 null */
export const dexPack = () => pack;

// ---------- 파일 확인과 저장 ----------
const PICTURE = /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/, VOICE = /^data:audio\/mpeg;base64,[A-Za-z0-9+/=]+$/;
const size = (v) => Number.isFinite(v) && v > 0 && v < 5000;
const short = (s, max) => typeof s === 'string' && s.trim() !== '' && s.length <= max;
/** 도감 파일이 맞는지 본다. 틀리면 오류를 던진다. 글자는 모두 textContent로만 쓴다. */
export function readPack(str) {
  const p = JSON.parse(str);
  const groups = Array.isArray(p?.groups) ? p.groups : [], ids = groups.map((q) => q?.id);
  if (p?.kind !== 'calm-play-dex' || ![1, 2].includes(p.version) || !short(p.title, 20) || groups.length > 4 || !groups.every((q) => short(q?.id, 20) && short(q.label, 8))) throw new Error('도감 파일이 아니에요');
  if (!Array.isArray(p.items) || !p.items.length || p.items.length > 300) throw new Error('그림이 없어요');
  for (const a of p.items) {
    if (!short(a?.name, 20) || !PICTURE.test(a.picture) || !(a.about === undefined || short(a.about, 80)) || !(a.group === undefined || ids.includes(a.group))) throw new Error('그림이 잘못됐어요');
    if (a.looks !== undefined && !(Array.isArray(a.looks) && a.looks.length > 1 && a.looks.length <= 6 && a.looks.every((q) => PICTURE.test(q?.picture) && size(q.w) && size(q.h)))) throw new Error('그림이 잘못됐어요');
    if (a.cut !== undefined && !PICTURE.test(a.cut)) throw new Error('그림이 잘못됐어요');
    if (![a.line, a.edge, a.ratio].every((v) => v === undefined) && !(PICTURE.test(a.line) && a.ratio > 0.2 && a.ratio < 4 && Array.isArray(a.edge) && a.edge.length >= 60 && a.edge.length <= 1200 && a.edge.length % 2 === 0 && a.edge.every((v) => Number.isFinite(v) && v > -1 && v < 5))) throw new Error('선 그림이 잘못됐어요');
    if (a.parts !== undefined && !(Array.isArray(a.parts) && a.parts.length === a.name.length && a.parts.every((v) => VOICE.test(v)))) throw new Error('소리가 잘못됐어요');
    if ([a.voice, a.aboutVoice].some((v) => v !== undefined && !VOICE.test(v))) throw new Error('소리가 잘못됐어요');
  }
  return p;
}
const store = (mode, work) => new Promise((ok, no) => {
  const open = indexedDB.open(FLAG, 1);
  open.onupgradeneeded = () => open.result.createObjectStore('pack');
  open.onerror = () => no(open.error);
  open.onsuccess = () => {
    const db = open.result, tx = db.transaction('pack', mode), ask = work(tx.objectStore('pack'));
    tx.oncomplete = () => { db.close(); ok(ask.result); };
    tx.onerror = tx.onabort = () => { db.close(); no(tx.error); };
  };
});
const flag = (on) => { try { if (on) localStorage.setItem(FLAG, '1'); else localStorage.removeItem(FLAG); } catch { /* 저장이 막힌 기기 */ } };
export const hasPack = () => { try { return localStorage.getItem(FLAG) === '1'; } catch { return false; } };
const bytes = (uri) => Uint8Array.from(atob(uri.slice(uri.indexOf(',') + 1)), (c) => c.charCodeAt(0)).buffer;
function use(p) {
  pack = p; group = null; at = 0; scroll = 0;
  ownVoice(p ? (key) => { const [i, k, j] = key.split(':'), v = j === undefined ? p.items[i]?.[k] : p.items[i]?.[k]?.[j]; return v && bytes(v); } : null);
}
export async function loadPack() {
  const str = await store('readonly', (s) => s.get('now'));
  if (str) use(readPack(str)); else flag(false);
}
/** 파일을 확인해서 이 기기에 넣는다. 넣은 그림 수를 돌려준다. */
export async function keepPack(file) {
  if (file.size > 60e6) throw new Error('파일이 너무 커요');
  let str, p;
  try { str = await file.text(); p = readPack(str); } catch { throw new Error('도감 파일이 아니에요'); }
  try { await store('readwrite', (s) => s.put(str, 'now')); } catch { throw new Error('저장할 자리가 모자라요'); }
  flag(true); use(p);
  navigator.storage?.persist?.().catch(() => {});
  return p.items.length;
}
export async function dropPack() { await store('readwrite', (s) => s.delete('now')); flag(false); use(null); }

// ---------- 화면 ----------
let group = null, at = 0, scroll = 0; // 고른 묶음, 보고 있는 그림의 차례, 목록을 내린 만큼
const make = (tag, cls, parent, str) => { const n = document.createElement(tag); if (cls) n.className = cls; if (str) n.textContent = str; parent?.append(n); return n; };
const icon = (d) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const button = (cls, label, d, parent, act) => { const b = make('button', cls, parent); b.ariaLabel = label; b.innerHTML = icon(d); b.onclick = act; return b; };
export function fit() {
  const k = Math.min(innerWidth / view.W, innerHeight / view.H);
  box.classList.toggle('tall', view.tall);
  box.style.transform = `scale(${k}) translate(-50%, -50%)`;
}
/** 다른 화면으로 갈 때 치운다. */
export function hideDex() { box.hidden = true; box.replaceChildren(); }
export const TITLE = '캐릭터 도감';
const NUMBERS = 'numbers', LETTERS = 'letters', CHANGERS = 'changers', FILE = 'file';
/** 볼 것이 하나라도 있는지 */
export const hasDex = () => Boolean(pack || numberPack() || letterPack() || changerPack());
/** 숫자마다 한 칸. 모양이 여럿이면 looks에 모아 한 화면에서 함께 보여 준다 */
const numbers = () => {
  const by = new Map();
  for (const a of numberPack()?.items ?? []) by.set(a.n, [...(by.get(a.n) ?? []), a]);
  return [...by].sort(([a], [b]) => a - b).map(([n, looks]) => {
    const many = looks.length > 1 && n > 0, about = [blocksIn(n), ...(many ? [stillN(n)] : [])];
    return { name: String(n), picture: looks[0].picture, looks, about: about.join(' '), lines: about, group: NUMBERS, clear: true, says: [...readNumber(n), ...about] };
  });
};
/** 숫자들이 모인 무리마다 한 칸. 목록에서는 무리의 친구들을 작게 모아 보여 준다 */
const squads = () => (numberPack()?.squads ?? []).map((q) => {
  const looks = q.items.map((i, j) => ({ ...numberPack().items[i], size: q.sizes?.[j] }));
  return { name: q.name, looks, team: true, about: q.about, lines: [q.about], group: NUMBERS, clear: true, says: looks.flatMap((a) => readNumber(a.n)) };
});
/** 글자마다 한 칸. 글자 이름과 그 글자가 든 낱말을 들려준다 */
const letters = () => (letterPack()?.items ?? []).map(({ ch, picture }) => { const lines = [LETTER_NAMES[ch], glyphDone(ch)[1]]; return { name: ch, picture, about: lines.join(' '), lines, group: LETTERS, clear: true, says: lines }; });
/** 변신하는 친구마다 한 칸. 모습이 여럿이면 숫자처럼 한 화면에서 함께 보여 준다 */
const changers = () => (changerPack()?.items ?? []).map((a, i) => ({ name: a.name, picture: a.looks[0].picture, looks: a.looks, about: a.about, group: CHANGERS, clear: true, says: changerSays(a, i) }));
/** 도감 파일의 묶음을 단추로 나눌지. 파일에 tabs: true가 없으면 묶음이 여럿이어도 한 단추로 모은다 */
const apart = () => pack.tabs === true && pack.groups?.length > 0;
/** 도감 파일의 그림에 변신하는 친구, 숫자 그림, 글자 그림을 이어 붙인 목록. says는 들려줄 말이다 */
const everyone = () => [
  ...(pack?.items ?? []).map((a, i) => ({ ...a, group: apart() ? a.group ?? FILE : FILE, says: ['voice', 'aboutVoice'].filter((k) => a[k]).map((k) => `own:${i}:${k}`) })),
  ...changers(),
  ...numbers(),
  ...squads(),
  ...letters(),
].map((a, i) => ({ ...a, i }));
/** 위쪽 단추로 고를 묶음. 하나뿐이면 단추를 두지 않는다 */
const groups = () => {
  const kinds = pack ? [...(apart() ? pack.groups : [{ id: FILE, label: pack.title.replace(/\s*도감$/, '') || pack.title }])] : [];
  if (changerPack()) kinds.push({ id: CHANGERS, label: changerPack().title });
  if (numberPack()) kinds.push({ id: NUMBERS, label: numberPack().title });
  if (letterPack()) kinds.push({ id: LETTERS, label: letterPack().title });
  return kinds.length > 1 ? kinds : [];
};
let all = []; // 지금 펼친 도감의 그림 모두
const shown = () => all.filter((a) => !group || a.group === group);
const tell = (i) => say(...all[i].says);

function list() {
  hush();
  box.replaceChildren();
  const top = make('div', 'top', box);
  make('h1', '', top, TITLE);
  const kinds = groups();
  box.classList.toggle('busy', kinds.length > 5); // 묶음이 많으면 단추가 제목 자리까지 쓴다
  if (kinds.length) {
    const nav = make('div', 'tabs', top);
    for (const q of [{ id: null, label: '모두' }, ...kinds]) {
      const b = make('button', '', nav, q.label);
      b.ariaPressed = String(group === q.id);
      b.onclick = () => { if (group === q.id) return; group = q.id; scroll = 0; sound.soft(); list(); };
    }
  }
  const grid = make('div', 'grid', box);
  for (const a of shown()) {
    const b = make('button', a.team ? 'card team' : 'card', grid), crew = a.team ? make('div', 'crew', b) : b;
    for (const q of a.team ? a.looks : [a]) { const img = make('img', a.clear ? 'clear' : '', crew); img.alt = ''; img.decoding = 'async'; img.src = q.picture; }
    make('span', '', b, a.name);
    b.dataset.item = a.i;
    b.onclick = () => { scroll = grid.scrollTop; open(a.i); };
  }
  grid.scrollTop = scroll;
  grid.onscroll = () => { scroll = grid.scrollTop; };
}
/** 높이 h인 줄에서 그림 하나의 너비 */
const width = (q, h, W) => Math.min((h * (q.size ?? 1) * q.w) / q.h, W * 0.48);
/**
 * 여러 모양을 W x H 안에 가장 크게 놓는 줄 나누기. 높이는 size(없으면 1)에 비례하고, 옆으로 긴 모양은 화면 반을 넘지 않게 줄인다.
 * @returns {{ h: number, rows: object[][] }}
 */
export function arrange(looks, W, H, gap) {
  let best = null;
  for (let n = 1; n <= Math.min(3, looks.length); n += 1) {
    const fits = (h) => { // 높이 h로 n줄 안에 다 들어가면 그 줄들
      const rows = [[]]; let x = 0;
      for (const q of looks) {
        const w = width(q, h, W);
        if (w > W) return null;
        if (rows.at(-1).length && x + gap + w > W) { rows.push([]); x = 0; }
        x += (rows.at(-1).length ? gap : 0) + w; rows.at(-1).push(q);
      }
      return rows.length <= n ? rows : null;
    };
    let lo = 1, hi = (H - gap * (n - 1)) / n;
    if (!fits(hi)) for (let k = 0; k < 16; k += 1) { const mid = (lo + hi) / 2; if (fits(mid)) lo = mid; else hi = mid; } else lo = hi;
    if (!best || lo > best.h) best = { h: lo, rows: fits(lo) };
  }
  return best;
}
/** 여러 모양을 함께 보여 준다. 하나씩 차례로 나타나고, 누르면 다시 뛰어오른다 */
function parade(page, a) {
  const panel = make('div', 'looks', page), [W, H] = view.tall ? [600, 470] : [860, 360], gap = a.looks.length > 4 ? 16 : view.tall ? 14 : 34;
  const { h, rows } = arrange(a.looks, W, H, gap), step = Math.min(0.45, 2 / a.looks.length);
  let j = 0;
  panel.style.gap = `${gap}px`;
  for (const row of rows) {
    const line = make('div', 'line', panel);
    line.style.gap = `${gap}px`;
    for (const q of row) {
      const img = make('img', 'look', line), w = width(q, h, W);
      img.alt = a.team ? `${a.name}의 ${q.n}` : `${a.name}, ${j + 1}번째 모양`; img.src = q.picture; img.draggable = false;
      img.style.width = `${w}px`; img.style.height = `${(w * q.h) / q.w}px`; img.style.animationDelay = `${j * step}s`;
      img.onclick = () => { sound.soft(); img.style.animation = 'none'; img.getBoundingClientRect(); img.style.animation = ''; img.style.animationDelay = '0s'; };
      j += 1;
    }
  }
  return panel;
}
function open(i) {
  at = i;
  const a = all[i];
  box.replaceChildren();
  const many = a.looks?.length > 1, page = make('div', many ? `one many${a.team ? ' team' : ''}` : 'one', box), img = many ? parade(page, a) : make('img', a.clear ? 'clear' : '', page), side = make('div', 'side', page);
  if (!many) { img.alt = a.name; img.src = a.picture; img.draggable = false; }
  make('h2', '', side, a.name);
  if (a.about) { const p = make('p', '', side); (a.lines ?? a.about.split(/(?<=[.?!]) /)).forEach((line) => make('span', '', p, line)); }
  if (a.says.length) button('say', '다시 듣기', '<path fill="currentColor" d="M4 9.500h3.500L12 6v12l-4.500-3.500H4z"/><path d="M15.500 9.500a4 4 0 0 1 0 5M18 7a8 8 0 0 1 0 10"/>', side, () => tell(at));
  const step = (d) => { const all = shown().map((q) => q.i); sound.soft(); open(all[(all.indexOf(at) + d + all.length) % all.length]); };
  button('round prev', '앞 그림', '<path d="M15 5l-7 7 7 7"/>', box, () => step(-1));
  button('round next', '다음 그림', '<path d="M9 5l7 7-7 7"/>', box, () => step(1));
  button('round all', '모두 보기', '<path fill="currentColor" stroke="none" d="M3 3h8v8H3zM13 3h8v8h-8zM3 13h8v8H3zM13 13h8v8h-8z"/>', box, () => { sound.soft(); list(); const c = box.querySelector(`[data-item="${at}"]`); c?.scrollIntoView({ block: 'nearest' }); });
  // 그림을 옆으로 밀어도 넘어간다
  let from = null;
  img.onpointerdown = (e) => { from = e.clientX; if (!many) try { img.setPointerCapture(e.pointerId); } catch { /* 이미 뗀 손가락 */ } };
  img.onpointercancel = () => { from = null; };
  img.onpointerup = (e) => { const d = from === null ? 0 : e.clientX - from; from = null; if (Math.abs(d) > 40) step(d < 0 ? 1 : -1); };
  tell(i);
}
// 그림 뒤가 어수선하지 않게 친구들 없이 언덕만 둔다
const HILLS = '<rect width="1133" height="744" fill="#cfdcd6"/><path d="M0 470Q300 400 640 446T1133 420V744H0Z" fill="#b7cbb9"/><path d="M0 610Q340 560 700 596T1133 576V744H0Z" fill="#a5bc9f"/>';
export function start(root) {
  backdrop(root, HILLS, { ky: 1.53 });
  chrome(root);
  box.hidden = false;
  adapt(root, fit);
  all = everyone();
  if (!groups().some((q) => q.id === group)) { group = null; scroll = 0; }
  list();
}
