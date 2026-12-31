// 숫자 친구의 그림. 앱에는 우리가 그린 블록 친구만 있고, 어른이 파일을 넣은 기기에서는 그 파일의 그림을 대신 쓴다.
// 넣은 파일은 이 기기 안에만 저장하고 어디로도 보내지 않는다. 도감과 저장 자리가 달라 둘 다 함께 남는다.
import { ART } from './art.js';
import { put, el, move, line, shuffle } from './core.js';

const FLAG = 'calm-play-numbers', PICTURE = /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/;
const KIND = 'calm-play-numbers';
let pack = null, byNumber = new Map();
/** 넣어 둔 숫자 친구. 없으면 null */
export const numberPack = () => pack;

/** 파일이 맞는지 본다. 틀리면 오류를 던진다. */
export function readNumbers(str) {
  const p = JSON.parse(str), size = (v) => Number.isFinite(v) && v > 0 && v < 5000;
  if (p?.kind !== KIND || p.version !== 1 || typeof p.title !== 'string' || !p.title.trim() || p.title.length > 20) throw new Error('숫자 친구 파일이 아니에요');
  if (!Array.isArray(p.items) || !p.items.length || p.items.length > 100) throw new Error('그림이 없어요');
  for (const a of p.items) if (!Number.isInteger(a?.n) || a.n < 0 || a.n > 20 || !PICTURE.test(a.picture) || !size(a.w) || !size(a.h)) throw new Error('그림이 잘못됐어요');
  // 함께 다니는 무리: 이름과 설명, 그리고 items에서 몇 번째 그림들이 모이는지. sizes(0.2~1)는 서로의 키로, 블록 크기를 맞출 때 적는다
  const words = (v, max) => typeof v === 'string' && v.trim() !== '' && v.length <= max, squads = p.squads ?? [];
  if (!Array.isArray(squads) || squads.length > 12) throw new Error('무리가 잘못됐어요');
  for (const q of squads) if (!words(q?.name, 12) || !words(q.about, 60) || !Array.isArray(q.items) || q.items.length < 2 || q.items.length > 10 || !q.items.every((i) => p.items[i]) || (q.sizes !== undefined && !(Array.isArray(q.sizes) && q.sizes.length === q.items.length && q.sizes.every((k) => k >= 0.2 && k <= 1)))) throw new Error('무리가 잘못됐어요');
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
export const hasNumbers = () => { try { return localStorage.getItem(FLAG) === '1'; } catch { return false; } };
function use(p) {
  pack = p; byNumber = new Map();
  for (const a of p?.items ?? []) byNumber.set(a.n, [...(byNumber.get(a.n) ?? []), a]);
}
export async function loadNumbers() {
  const str = await store('readonly', (s) => s.get('now'));
  if (str) use(readNumbers(str)); else flag(false);
}
export async function keepNumbers(str) {
  const p = readNumbers(str);
  try { await store('readwrite', (s) => s.put(str, 'now')); } catch { throw new Error('저장할 자리가 모자라요'); }
  flag(true); use(p);
  navigator.storage?.persist?.().catch(() => {});
}
export async function dropNumbers() { await store('readwrite', (s) => s.delete('now')); flag(false); use(null); }

/** 발끝이 (0, 0)에 오는 그림. 크기는 높이 h를 넘지 않는다. */
const image = (a, h = 150) => { const k = h / a.h; return `<image href="${a.picture}" x="${(-a.w * k) / 2}" y="${-h}" width="${a.w * k}" height="${h}"/>`; };
/** 넣은 그림 가운데 그 숫자의 모든 모습. 넣지 않았거나 그 숫자가 없으면 빈 목록 */
export const looksOf = (n) => (byNumber.get(n) ?? []).map((a) => image(a));
const EMPTY = `<rect x="-44" y="-92" width="88" height="88" rx="20" fill="#fbf7ea" opacity=".6"/>${line('M-24 -92H24Q44 -92 44 -72V-24Q44 -4 24 -4H-24Q-44 -4 -44 -24V-72Q-44 -92 -24 -92Z', '#8a7462', 4, 'stroke-dasharray="1 10"')}`;
/** 숫자 0~9의 친구 하나. 그림을 넣지 않았으면 앱의 블록 친구가 나온다. */
export const lookOf = (n) => looksOf(n)[0] ?? ART.learn.numbers.friends[n] ?? EMPTY;
/** 그림을 (x, y)가 가운데인 w x h 칸에 꼭 맞게 놓는 자리 */
export function into(g, x, y, w, h) {
  const b = g.getBBox(), k = Math.min(w / b.width, h / b.height);
  return [x - (b.x + b.width / 2) * k, y - (b.y + b.height / 2) * k, k];
}
/**
 * 숫자를 적던 자리에 그 숫자의 친구를 놓는다. 어느 놀이에서나 쓴다. (0, 0)이 가운데이고 [w, h]를 넘지 않는다.
 * 그림을 넣지 않은 기기이거나 그림이 없는 숫자이면 plain(g)이 전처럼 숫자를 적는다.
 * 예: numeral(card, 7, [60, 70], (g) => text(g, 7, 0, 12, 34));
 */
export function numeral(parent, n, [w, h], plain) {
  const g = el('g', { 'pointer-events': 'none' }, parent), look = looksOf(n)[0];
  g.dataset.numeral = n;
  if (look) { const p = put(g, look); move(p, ...into(p, 0, 0, w, h)); } else plain?.(g);
  return g;
}
export const buddy = (parent, n) => { const g = put(parent, lookOf(n)); g.dataset.buddy = n; return g; };
/** 마트에 올 손님. 숫자 친구를 넣은 기기에서만 있다. 좁은 자리에 서므로 가늘고 긴 모습보다 넓적한 모습을 고른다. */
export function numberGuests(count) {
  const wide = (a) => a.w / a.h, best = [...byNumber.values()].map((all) => all.reduce((a, b) => (wide(b) > wide(a) ? b : a)));
  const stout = best.filter((a) => wide(a) >= 0.45);
  return shuffle(stout.length < count ? best : stout).slice(0, count).map((a) => [image(a)]);
}
