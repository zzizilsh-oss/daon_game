// 내 그림책: 어른이 골라 넣은 파일의 그림을 '색칠하기'에서 칠한다.
// 앱에는 그림도 이름도 들어 있지 않다. 넣은 파일은 이 기기 안에만 저장하고 어디로도 보내지 않는다.
import { ART } from './art.js';
import { el, put, text, line, seat, fade, onTap, adapt, backdrop, say, sound, view, ownVoice } from './core.js';
import { chrome } from './ui.js';
import { SAY } from './lines.js';

export const BOOK_KIND = 'calm-play-book';
let pack = null;
/** 넣어 둔 그림책. 없으면 null */
export const bookPack = () => pack;

// ---------- 파일 확인과 저장 ----------
// 선(line)과 오린 모양(edge)은 화면에 그대로 넣으므로 길을 적는 글자만 받는다
const PICTURE = /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/, VOICE = /^data:audio\/mpeg;base64,[A-Za-z0-9+/=]+$/, PATH = /^M[MLCZ\d. -]+$/;
const TELLS = ['start', 'done'], PLACES = ['snow', 'sea'];
const short = (s, max) => typeof s === 'string' && s.trim() !== '' && s.length <= max;
const size = (n) => Number.isFinite(n) && n >= 50 && n <= 4000;
/** 그림책 파일이 맞는지 본다. 틀리면 오류를 던진다. */
export function readBook(str) {
  const p = JSON.parse(str);
  if (p?.kind !== BOOK_KIND || p.version !== 1 || !short(p.title, 10)) throw new Error('그림책 파일이 아니에요');
  if (!Array.isArray(p.items) || !p.items.length || p.items.length > 200) throw new Error('그림이 없어요');
  for (const b of p.items) {
    if (!short(b?.name, 20) || !size(b.w) || !size(b.h) || !PATH.test(b.line) || !PATH.test(b.edge) || !PICTURE.test(b.paint) || !PLACES.includes(b.place)) throw new Error('그림이 잘못됐어요');
    if (TELLS.some((k) => b.voice?.[k] !== undefined && !VOICE.test(b.voice[k]))) throw new Error('소리가 잘못됐어요');
  }
  if (new Set(p.items.map((b) => b.name)).size !== p.items.length) throw new Error('이름이 겹쳐요');
  return p;
}
const store = (mode, work) => new Promise((ok, no) => {
  const open = indexedDB.open(BOOK_KIND, 1);
  open.onupgradeneeded = () => open.result.createObjectStore('pack');
  open.onerror = () => no(open.error);
  open.onsuccess = () => {
    const db = open.result, tx = db.transaction('pack', mode), ask = work(tx.objectStore('pack'));
    tx.oncomplete = () => { db.close(); ok(ask.result); };
    tx.onerror = tx.onabort = () => { db.close(); no(tx.error); };
  };
});
const flag = (on) => { try { if (on) localStorage.setItem(BOOK_KIND, '1'); else localStorage.removeItem(BOOK_KIND); } catch { /* 저장이 막힌 기기 */ } };
export const hasBook = () => { try { return localStorage.getItem(BOOK_KIND) === '1'; } catch { return false; } };
const bytes = (uri) => Uint8Array.from(atob(uri.slice(uri.indexOf(',') + 1)), (c) => c.charCodeAt(0)).buffer;
function use(p) {
  pack = p; at = 0;
  ownVoice(p ? (key) => { const [i, k] = key.split(':'), v = p.items[i]?.voice?.[k]; return v && bytes(v); } : null, 'book');
}
export async function loadBook() {
  const str = await store('readonly', (s) => s.get('now'));
  if (str) use(readBook(str)); else flag(false);
}
/** 확인한 그림책을 이 기기에 넣는다. */
export async function keepBook(str) {
  const p = readBook(str);
  try { await store('readwrite', (s) => s.put(str, 'now')); } catch { throw new Error('저장할 자리가 모자라요'); }
  flag(true); use(p);
  navigator.storage?.persist?.().catch(() => {});
}
export async function dropBook() { await store('readwrite', (s) => s.delete('now')); flag(false); use(null); }

// ---------- 그림 ----------
export const bookPage = (name) => pack?.items.find((b) => b.name === name);
export const bookLines = (b) => `<path d="${b.line}" fill="#101010" fill-rule="evenodd"/>`;
/** 완성 그림: 색 위에 선을 얹는다 */
export const bookWhole = (b) => `<image href="${b.paint}" width="${b.w}" height="${b.h}"/>${bookLines(b)}`;
/** 그림에 맞는 말. 파일에 음성이 없으면 말하지 않는다 */
export function tellBook(b, k) { if (b.voice?.[k]) say(`book:${pack.items.indexOf(b)}:${k}`); }
/** w×h 그림을 네모 안 한가운데에 맞춘다 */
export const fitBook = (b, [x, y, w, h]) => { const k = Math.min(w / b.w, h / b.h); return [x + (w - b.w * k) / 2, y + (h - b.h * k) / 2, k]; };

// ---------- 차례 ----------
let at = 0; // 보고 있던 자리. 다음에 열 때도 그 쪽을 편다
/** 그림책의 차례에서 칠할 그림을 고른다. 고른 그림을 돌려준다. */
export function pickPage(root) {
  const layer = el('g', { opacity: 0 }, root), all = pack.items;
  backdrop(layer, ART.bg.meadow, { ky: 1.53 }); chrome(layer);
  let body = null, picked = false;
  return new Promise((go) => {
    const lay = () => {
      body?.remove(); body = el('g', { 'data-role': 'shelf' }, layer);
      const t = view.tall, mid = t ? 372 : 566.5, cols = t ? 3 : 5, rows = t ? 3 : 2, w = t ? 206 : 172, h = t ? 262 : 248;
      const per = cols * rows, pages = Math.ceil(all.length / per), page = Math.min(pages - 1, Math.floor(at / per));
      text(body, SAY.page, mid, t ? 142 : 128, 38);
      all.slice(page * per, page * per + per).forEach((b, i) => {
        const [x, y, k] = fitBook(b, [10 - w / 2, 10 - h / 2, w - 20, h - 52]);
        const card = put(body, `<rect x="${-w / 2}" y="${6 - h / 2}" width="${w}" height="${h}" rx="22" fill="#93ab90"/><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="22" fill="#fff"/><g transform="translate(${x} ${y}) scale(${k})">${bookWhole(b)}</g>`,
          mid + ((i % cols) - (cols - 1) / 2) * (w + 14), (t ? 304 : 274) + Math.floor(i / cols) * (h + 16));
        text(card, b.name, 0, h / 2 - 15, Math.min(23, (w - 16) / b.name.length));
        card.dataset.page = b.name;
        onTap(card, async () => { picked = true; at = page * per + i; sound.soft(); await fade(layer, 1, 0, 300); layer.remove(); go(b); }, () => !picked);
      });
      if (pages < 2) return;
      for (const [d, arrow] of [[-1, 'M9 -18L-11 0L9 18'], [1, 'M-9 -18L11 0L-9 18']]) {
        const b = put(body, `<circle r="50" fill="transparent"/><circle cy="5" r="38" fill="#4a6656"/><circle r="38" fill="#5f7f6c"/>${line(arrow, '#fbf8ee', 8)}`, mid + d * (t ? 150 : 510), t ? 1062 : 406);
        b.dataset.role = d < 0 ? 'prev' : 'next';
        onTap(b, () => { at = ((page + d + pages) % pages) * per; sound.soft(); lay(); }, () => !picked);
      }
      const gap = Math.min(24, 200 / pages);
      for (let i = 0; i < pages; i++) el('circle', { cx: mid + (i - (pages - 1) / 2) * gap, cy: t ? 1062 : 690, r: i === page ? gap / 3 : gap / 5, fill: i === page ? '#4a6656' : '#93ab90' }, body);
    };
    adapt(layer, lay); fade(layer, 0, 1); say(SAY.page);
  });
}
