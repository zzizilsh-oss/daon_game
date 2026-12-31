// 변신하는 친구의 그림. 한 친구의 여러 모습(looks)을 한데 묶어 두고, 캐릭터 도감이 한 화면에 함께 보여 준다.
// 앱에는 그림도 이름도 들어 있지 않다. 어른이 넣은 파일은 이 기기 안에만 저장하고 어디로도 보내지 않는다.
import { ownVoice } from './core.js';

const KIND = 'calm-play-changers', PICTURE = /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/, SOUND = /^data:audio\/mpeg;base64,[A-Za-z0-9+/=]+$/;
let pack = null;
/** 넣어 둔 변신하는 친구. 없으면 null */
export const changerPack = () => pack;
/** 그 친구를 들려줄 말의 열쇠. 소리가 없으면 빈 목록 */
export const changerSays = (a, i) => ['voice', 'aboutVoice'].filter((k) => a[k]).map((k) => `change:${i}:${k}`);

/** 파일이 맞는지 본다. 틀리면 오류를 던진다. 글자는 모두 textContent로만 쓴다. */
export function readChangers(str) {
  const p = JSON.parse(str), size = (v) => Number.isFinite(v) && v > 0 && v < 5000, short = (s, max) => typeof s === 'string' && s.trim() !== '' && s.length <= max;
  if (p?.kind !== KIND || p.version !== 1 || !short(p.title, 20)) throw new Error('변신하는 친구 파일이 아니에요');
  if (!Array.isArray(p.items) || !p.items.length || p.items.length > 200) throw new Error('그림이 없어요');
  for (const a of p.items) {
    if (!short(a?.name, 20) || !(a.about === undefined || short(a.about, 80))) throw new Error('이름이 잘못됐어요');
    if (!Array.isArray(a.looks) || !a.looks.length || a.looks.length > 6 || !a.looks.every((q) => PICTURE.test(q?.picture) && size(q.w) && size(q.h))) throw new Error('그림이 잘못됐어요');
    if ([a.voice, a.aboutVoice].some((v) => v !== undefined && !SOUND.test(v))) throw new Error('소리가 잘못됐어요');
  }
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
export const hasChangers = () => { try { return localStorage.getItem(KIND) === '1'; } catch { return false; } };
const bytes = (uri) => Uint8Array.from(atob(uri.slice(uri.indexOf(',') + 1)), (c) => c.charCodeAt(0)).buffer;
function use(p) {
  pack = p;
  ownVoice(p ? (key) => { const [i, k] = key.split(':'), v = p.items[i]?.[k]; return v && bytes(v); } : null, 'change');
}
export async function loadChangers() {
  const str = await store('readonly', (s) => s.get('now'));
  if (str) use(readChangers(str)); else flag(false);
}
export async function keepChangers(str) {
  const p = readChangers(str);
  try { await store('readwrite', (s) => s.put(str, 'now')); } catch { throw new Error('저장할 자리가 모자라요'); }
  flag(true); use(p);
  navigator.storage?.persist?.().catch(() => {});
}
export async function dropChangers() { await store('readwrite', (s) => s.delete('now')); flag(false); use(null); }
