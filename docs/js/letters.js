// 글자 친구의 그림. 앱에는 우리가 그린 동그란 글자 친구만 있고, 어른이 파일을 넣은 기기에서는 그 파일의 그림을 대신 쓴다.
// 넣은 파일은 이 기기 안에만 저장하고 어디로도 보내지 않는다. 그림이 없는 글자는 앱의 글자 친구가 그대로 나온다.
import { put, move } from './core.js';
import { into } from './blocks.js';
import { BASIC_CONSONANTS, BASIC_VOWELS } from './korean.js';

const KIND = 'calm-play-letters', PICTURE = /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/, KNOWN = [...BASIC_CONSONANTS, ...BASIC_VOWELS];
let pack = null, byLetter = new Map();
/** 넣어 둔 글자 친구. 없으면 null */
export const letterPack = () => pack;
/** 그 글자의 그림이 들어 있는지 */
export const hasLook = (ch) => byLetter.has(ch);

/** 파일이 맞는지 본다. 틀리면 오류를 던진다. */
export function readLetters(str) {
  const p = JSON.parse(str), size = (v) => Number.isFinite(v) && v > 0 && v < 5000;
  if (p?.kind !== KIND || p.version !== 1 || typeof p.title !== 'string' || !p.title.trim() || p.title.length > 20) throw new Error('글자 친구 파일이 아니에요');
  if (!Array.isArray(p.items) || !p.items.length || p.items.length > KNOWN.length || new Set(p.items.map((a) => a?.ch)).size !== p.items.length) throw new Error('그림이 없어요');
  for (const a of p.items) if (!KNOWN.includes(a?.ch) || !PICTURE.test(a.picture) || !size(a.w) || !size(a.h)) throw new Error('그림이 잘못됐어요');
  return p;
}
const store = (mode, work) => new Promise((ok, no) => {
  const open = indexedDB.open(KIND, 1);
  open.onupgradeneeded = () => open.result.createObjectStore('pack');
  open.onerror = () => no(open.error);
  open.onsuccess = () => {
    const db = open.result, tx = db.transaction('pack', mode), ask = work(tx.objectStore('pack'));
    tx.oncomplete = () => { db.close(); ok(ask.result); };
    tx.onerror = tx.onabort = () => { db.close(); no(tx.error); };
  };
});
const flag = (on) => { try { if (on) localStorage.setItem(KIND, '1'); else localStorage.removeItem(KIND); } catch { /* 저장이 막힌 기기 */ } };
export const hasLetters = () => { try { return localStorage.getItem(KIND) === '1'; } catch { return false; } };
function use(p) { pack = p; byLetter = new Map((p?.items ?? []).map((a) => [a.ch, a])); }
export async function loadLetters() {
  const str = await store('readonly', (s) => s.get('now'));
  if (str) use(readLetters(str)); else flag(false);
}
export async function keepLetters(str) {
  const p = readLetters(str);
  try { await store('readwrite', (s) => s.put(str, 'now')); } catch { throw new Error('저장할 자리가 모자라요'); }
  flag(true); use(p);
  navigator.storage?.persist?.().catch(() => {});
}
export async function dropLetters() { await store('readwrite', (s) => s.delete('now')); flag(false); use(null); }

/** 그 글자의 그림을 (x, y)가 가운데인 w x h 칸에 맞게 놓는다. 넣은 그림이 없으면 null */
export function letterLook(parent, ch, x, y, w, h) {
  const a = byLetter.get(ch);
  if (!a) return null;
  const g = put(parent, `<image href="${a.picture}" width="${a.w}" height="${a.h}"/>`);
  g.dataset.look = ch;
  move(g, ...into(g, x, y, w, h));
  return g;
}
