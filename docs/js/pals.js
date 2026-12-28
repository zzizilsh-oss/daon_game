// 놀이에 데려오는 친구들: 어른이 넣은 도감 파일(dex.js)과 친구들 파일(family.js)의 그림을 다른 놀이에도 데려온다.
// 놀이에 쓸 그림(cut)이 든 파일이 있고 설정을 켰을 때만 나온다. 없으면 놀이는 원래 모습 그대로다.
import { settings, nextTheme, rand } from './core.js';
import { dexPack } from './dex.js';
import { familyPack } from './family.js';
import { initial, vowel, BASIC_CONSONANTS, BASIC_VOWELS } from './korean.js';

let from = [], all = [];
/** 놀이에 나올 수 있는 친구들. own은 어느 파일에서 왔는지이고 음성을 부를 때도 쓴다 */
export function pals() {
  const now = [dexPack(), familyPack()];
  if (now.some((p, i) => p !== from[i])) { from = now; all = now.flatMap((p, k) => (p?.items ?? []).map((a, i) => ({ ...a, i, own: ['own', 'family'][k], key: `${'pf'[k]}${i}` })).filter((a) => a.cut)); }
  return settings.pals ? all : [];
}
export const hasPals = () => [dexPack(), familyPack()].some((p) => p?.items.some((a) => a.cut));
/** 최근에 나온 친구를 피해 n명을 고른다. 두 파일을 다 넣었으면 번갈아 골라 한 판에 섞여 나온다. 친구가 모자라면 null */
export function invite(game, n, list = pals()) {
  if (list.length < Math.max(n, 2)) return null;
  const chosen = [], kinds = ['own', 'family'].map((own) => list.filter((a) => a.own === own));
  for (let turn = rand(2); chosen.length < n; turn++) {
    const some = kinds[turn % 2];
    if (some.every((a) => chosen.includes(a))) continue; // 이 파일의 친구는 다 나왔다
    const by = Object.fromEntries(some.map((a) => [a.key, a])), name = `pals-${game}${turn % 2 ? '-family' : ''}`;
    let a; do a = by[nextTheme(name, by)]; while (chosen.includes(a));
    chosen.push(a);
  }
  return chosen;
}
/** w x h 안에 맞춘 그림. foot이면 발이 y=0에, 아니면 가운데가 (0, 0)에 온다. 파일을 읽을 때 그림 글을 검사하므로 따옴표가 섞일 수 없다. */
export const portrait = (a, w, h, foot = false) => `<image href="${a.cut}" x="${-w / 2}" y="${foot ? -h : -h / 2}" width="${w}" height="${h}" preserveAspectRatio="xMidY${foot ? 'Max' : 'Mid'} meet"/>`;
/** 들려줄 이름 */
export const nameOf = (a) => (a.voice ? [`${a.own}:${a.i}:voice`] : []);

/** 짝꿍 카드 한 벌 */
export function palDeck(n) {
  const some = invite('cards', n);
  return some && { faces: some.map((a) => portrait(a, 134, 126)), style: ['#a9808f', '#c6a3af', '#dfc0c9', '#f0dce1'] };
}
/** 초성 찾기에 쓸 수 있는 이름: 쌍자음이 없는 두세 글자. 도감에서처럼 많은 이름이 같은 글자로 끝나면 그 글자는 미리 채워 준다. */
export function palWords(n) {
  const fit = pals().filter((a) => /^[가-힣]{2,3}$/.test(a.name) && [...a.name].every((ch) => BASIC_CONSONANTS.includes(initial(ch))));
  const same = (a) => fit.filter((b) => b.own === a.own && b.name.at(-1) === a.name.at(-1)).length;
  return invite('sounds', n, fit)?.map((a) => ({ word: a.name, art: portrait(a, 124, 112), pal: a, given: same(a) > 3 })) ?? null;
}
/** 글자 합치기에 쓸 수 있는 이름: 받침이 없고 쉬운 모음만 쓴 두 글자. 없으면 null */
export function palSpelling() {
  const fit = pals().filter((a) => /^[가-힣]{2}$/.test(a.name) && [...a.name].every((ch) => (ch.charCodeAt(0) - 0xac00) % 28 === 0 && BASIC_VOWELS.includes(vowel(ch))));
  return fit.length ? fit[rand(fit.length)] : null;
}
/** 옆에 서 있는 친구들 */
export const palsBeside = (game, n, w, h, not) => invite(game, n, pals().filter((a) => a !== not))?.map((a) => ({ pal: a, art: portrait(a, w, h, true) })) ?? [];
/** 적어 둔 이름표로 친구를 다시 찾는다. 하나라도 없으면 null */
export const palsBack = (keys) => { const some = keys.map((k) => pals().find((a) => a.key === k)); return some.length && some.every(Boolean) ? some : null; };

// ---------- 그리기와 점 잇기 ----------
// 선 그림(line)과 테두리(edge)가 있는 친구만 나온다. edge는 그림의 높이를 1로 본 점들이고 ratio는 너비 나누기 높이다.
const drawn = () => pals().filter((a) => a.line);
const outline = (a, h, fill) => { const p = []; for (let i = 0; i < a.edge.length; i += 2) p.push(`${((a.edge[i] - a.ratio / 2) * h).toFixed(1)} ${((a.edge[i + 1] - 1) * h).toFixed(1)}`); return `<path d="M${p.join('L')}Z" fill="${fill}"/>`; };
const sheet = (a, src, h) => `<image href="${src}" x="${(-a.ratio * h) / 2}" y="${-h}" width="${a.ratio * h}" height="${h}"/>`;
/** 한붓그리기에 나올 친구. 테두리를 무대 가운데에 맞춘다 */
export function palPicture() {
  const [a] = invite('trace', 1, drawn()) ?? [];
  if (!a) return null;
  const xs = a.edge.filter((_, i) => i % 2 === 0), ys = a.edge.filter((_, i) => i % 2), [x1, x2, y1, y2] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const h = Math.min(600 / (x2 - x1), 420 / (y2 - y1)), x = 566.5 - ((x1 + x2) / 2) * h, y = 372 - ((y1 + y2) / 2) * h;
  return { pal: a, name: a.name, path: a.edge.map((v, i) => v * h + (i % 2 ? y : x)), at: [x + (a.ratio * h) / 2, y + h, 1], art: sheet(a, a.cut, h) };
}
const GROUNDS = [['숲', 12], ['농장', 11], ['과자집', 8], ['눈밭', 9], ['마을', 12]], PLACES = ['forest', 'farm', 'winter'];
/** 그림 그리기에 더할 그림들. 보고 그리기는 한 명씩, 색칠하기는 두 명이 원래 있던 배경에서 논다. */
export function palDrawings(scenes) {
  const some = drawn();
  if (some.length < 2) return null;
  const key = (a) => `pal:${a.name}`, models = {}, pages = {};
  const part = (a, move, wide, tall) => { const art = outline(a, 100, '#f0c9d2') + sheet(a, a.line, 100); return { move, wide: [...wide, art], tall: [...tall, art], full: outline(a, 100, '#fff') + sheet(a, a.cut, 100) }; };
  /** 몸이 넓은 친구는 칸을 넘지 않게 줄인다 */
  const size = (a, k, room) => Math.min(k, room / (a.ratio * 100));
  some.forEach((a, i) => {
    const [ground, front] = GROUNDS[i % GROUNDS.length], b = some[(i + 7) % some.length === i ? (i + 1) % some.length : (i + 7) % some.length];
    models[key(a)] = { kind: 'pal', pal: a, place: PLACES[i % 3], move: 'walk', guide: a.line, inked: sheet(a, a.line, 130), art: outline(a, 130, '#fdfaf1') + sheet(a, a.cut, 130) };
    pages[key(a)] = Object.assign([...scenes[ground].slice(0, front), part(b, 'hop', [690, 474, size(b, 2.7, 300)], [540, 640, size(b, 2.6, 250)]), part(a, 'hero', [330, 484, size(a, 4.1, 440)], [230, 668, size(a, 3.9, 400)])], { pal: a });
  });
  return { models, scenes: pages, names: some.map(key), face: models[key(some[0])].art };
}
/** 쌍둥이 꽃밭에 꽃 대신 놓을 다섯 친구 */
export function palGarden() {
  const five = invite('mirror', 5);
  return five && { kinds: five.map((a) => `<g transform="translate(0 14)">${portrait(a, 98, 96, true)}</g>`), packets: five.map((a) => `<rect x="-52" y="-56" width="104" height="118" rx="20" fill="#a9808f"/><rect x="-52" y="-62" width="104" height="118" rx="20" fill="#fbf7ea"/><g transform="translate(0 -3)">${portrait(a, 92, 100)}</g>`) };
}
/** 바다 낚시: 물방울을 타고 온 친구들. 바다 친구 목록과 같은 꼴로 돌려준다. */
export function palSwimmers(n) {
  const some = invite('fishing', n);
  return some && Object.fromEntries(some.map((a) => [a.key, { told: nameOf(a), move: 'bob', size: 1, mouth: [0, -56], art: `<circle r="58" fill="#e8f5f7" opacity=".55"/><circle r="58" fill="none" stroke="#fff" stroke-width="3.5" opacity=".85"/>${portrait(a, 84, 84)}<path d="M-42 -22Q-34 -40 -18 -46" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".9"/>` }]));
}
