// 놀러 온 친구들: 어른이 넣은 파일의 친구들을 놀이에 데려온다. 도감에는 나오지 않고 놀이에만 나온다(pals.js).
// 앱에는 그림도 이름도 들어 있지 않다. 넣은 파일은 이 기기 안에만 저장하고 어디로도 보내지 않는다.
import { ownVoice } from './core.js';

const KIND = 'calm-play-family', PICTURE = /^data:image\/(png|webp);base64,[A-Za-z0-9+/=]+$/, VOICE = /^data:audio\/mpeg;base64,[A-Za-z0-9+/=]+$/;
let pack = null;
/** 넣어 둔 친구들. 없으면 null */
export const familyPack = () => pack;

/** 파일이 맞는지 본다. 틀리면 오류를 던진다. */
export function readFamily(str) {
  const p = JSON.parse(str), short = (s, max) => typeof s === 'string' && s.trim() !== '' && s.length <= max;
  if (p?.kind !== KIND || p.version !== 1 || !short(p.title, 20)) throw new Error('친구들 파일이 아니에요');
  if (!Array.isArray(p.items) || !p.items.length || p.items.length > 100) throw new Error('그림이 없어요');
  for (const a of p.items) {
    if (!short(a?.name, 20) || !PICTURE.test(a.cut)) throw new Error('그림이 잘못됐어요');
    if (a.voice !== undefined && !VOICE.test(a.voice)) throw new Error('소리가 잘못됐어요');
    if (a.parts !== undefined && !(Array.isArray(a.parts) && a.parts.length === a.name.length && a.parts.every((v) => VOICE.test(v)))) throw new Error('소리가 잘못됐어요');
  }
  if (new Set(p.items.map((a) => a.name)).size !== p.items.length) throw new Error('이름이 겹쳐요');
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
export const hasFamily = () => { try { return localStorage.getItem(KIND) === '1'; } catch { return false; } };
const bytes = (uri) => Uint8Array.from(atob(uri.slice(uri.indexOf(',') + 1)), (c) => c.charCodeAt(0)).buffer;
function use(p) {
  pack = p;
  ownVoice(p ? (key) => { const [i, k, j] = key.split(':'), v = j === undefined ? p.items[i]?.[k] : p.items[i]?.[k]?.[j]; return v && bytes(v); } : null, 'family');
}
export async function loadFamily() {
  const str = await store('readonly', (s) => s.get('now'));
  if (str) use(readFamily(str)); else flag(false);
}
export async function keepFamily(str) {
  const p = readFamily(str);
  try { await store('readwrite', (s) => s.put(str, 'now')); } catch { throw new Error('저장할 자리가 모자라요'); }
  flag(true); use(p);
  navigator.storage?.persist?.().catch(() => {});
}
export async function dropFamily() { await store('readwrite', (s) => s.delete('now')); flag(false); use(null); }
