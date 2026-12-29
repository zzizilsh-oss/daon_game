// 그림 퍼즐: 맞물리는 조각을 끌어다 그림을 완성한다. 어른이 소스파일을 넣은 기기에서는 그 친구들이, 아니면 앱의 동물들이 그림에 나온다.
import { ART } from '../art.js';
import { put, el, move, wiggle, wait, fade, tween, everyFrame, pick, rand, shuffle, settings, sound, say, line, nextTheme, touchable, onTap, seat, settle, adapt, view } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { SAY } from '../lines.js';
import { stories } from '../stories.js';
import { cutUp } from '../cut.js';
import { pals, invite, nameOf } from '../pals.js';
import { numberPack } from '../blocks.js';
import { bookPack } from '../book.js';

/** 조각 수: 가로로 긴 그림의 [가로, 세로]. 세로로 긴 그림은 바꿔 쓴다 */
export const GRIDS = { 1: [4, 3], 2: [5, 4], 3: [6, 5] };
const STUCK = 20, SHOWN = 12; // 이만큼(초) 막히면 알려 주기, 한 번에 꺼내 놓는 조각 수. 나머지는 자리가 나면 이어서 나온다
const W = 640, H = 480;

// ---------- 그림 고르기 ----------
/** 셋이나 넷이 서는 자리 [발의 x, 발의 y, 키]. 뒤에 선 친구부터 */
const STANDS = { 3: [[140, 446, 200], [505, 446, 200], [325, 462, 240]], 4: [[120, 430, 235], [525, 430, 235], [258, 460, 185], [398, 460, 185]] };
const place = () => ART.puzzle.places[nextTheme('puzzle-place', ART.puzzle.places)].art;
/** 종류마다 { w, h, back 배경, friends 서 있는 친구들 }을 만든다. 넣어 둔 자료가 없는 종류는 빠진다. */
function kinds() {
  const all = {}, on = settings.pals;
  for (const own of ['own', 'family']) {
    const n = own === 'own' ? 3 : 4, some = pals().filter((a) => a.own === own);
    if (some.length >= n) all[own] = () => { const chosen = invite('puzzle', n, some); return { back: place(), friends: chosen.map((a, i) => ({ href: a.cut, at: STANDS[n][i] })), names: chosen.flatMap(nameOf) }; };
  }
  const looks = new Map(); if (on) for (const a of numberPack()?.items ?? []) looks.set(a.n, [...(looks.get(a.n) ?? []), a]);
  const from = [1, 2, 3, 4, 5, 6].filter((n) => [0, 1, 2, 3, 4].every((i) => looks.has(n + i)));
  // 이어진 다섯 숫자가 키 순서로 선다
  if (from.length) all.numbers = () => { const a = pick(from); return { back: place(), friends: [0, 1, 2, 3, 4].map((i) => { const q = pick(looks.get(a + i)); return { href: q.picture, at: [70 + i * 125, 450, Math.min(130 + (a + i - 1) * 26, 290, (124 * q.h) / q.w)] }; }) }; };
  const book = on && bookPack();
  if (book) all.book = () => { const pages = Object.fromEntries(book.items.map((b) => [b.name, b])), b = pages[nextTheme('puzzle-book', pages)]; return { w: b.w, h: b.h, tints: b.place === 'sea' ? ['#d3e9f1', '#f0f6e4'] : ['#d9e9f4', '#fdf1d8'], page: b, friends: [] }; };
  if (Object.keys(all).length) return all;
  return { animals: () => {
    const name = nextTheme('puzzle-place', ART.puzzle.places), { art, cast } = ART.puzzle.places[name], who = shuffle(Object.keys(ART.homes[cast].cast)).slice(0, 4);
    return { back: art, friends: who.map((n, i) => ({ svg: ART.homes[cast].cast[n][0], at: [[110, 436, 1.35], [530, 436, 1.35], [250, 460, 1.35], [392, 460, 1.35]][i] })) };
  } };
}
const load = (src) => { const i = new Image(); i.src = src; return i.decode().then(() => i); };
const shade = ([x, y, h]) => `<ellipse cx="${x}" cy="${y - 2}" rx="${h * 0.3}" ry="${h * 0.045}" fill="#4c6350" opacity=".28"/>`;
const animal = (f) => `<g transform="translate(${f.at[0]} ${f.at[1]}) scale(${f.at[2]})">${f.svg}</g>`;
/** 고른 그림을 한 장으로 그리고 조각마다 오려 둔다. 조각마다 그림 전체를 다시 그리지 않아 끌 때 느려지지 않는다. */
async function prepare() {
  const all = kinds(), kind = nextTheme('puzzle-kind', all), art = { w: W, h: H, kind, ...all[kind]() }, { w, h } = art;
  const [a, b] = GRIDS[settings.puzzle], [cols, rows] = w > h ? [a, b] : [b, a], pieces = cutUp(cols, rows, w, h), Q = 1400 / Math.max(w, h);
  const canvas = (cw, ch) => { const n = document.createElement('canvas'); n.width = Math.ceil(cw * Q); n.height = Math.ceil(ch * Q); const c = n.getContext('2d'); c.scale(Q, Q); return [n, c]; };
  const [full, c] = canvas(w, h);
  if (art.page) {
    // 하얀 바탕만 있는 조각은 어디 것인지 알 수 없다. 옅은 색과 동그라미를 깔고 그 위에 그림을 겹쳐 물들인다
    const wash = c.createLinearGradient(0, 0, w * 0.3, h); art.tints.forEach((q, i) => wash.addColorStop(i, q)); c.fillStyle = wash; c.fillRect(0, 0, w, h);
    const S = w / 5; for (let i = 0; i < 6; i++) for (let j = 0; j < 9; j++) { c.fillStyle = ['#f6d9d3', '#d5e8cf', '#e2daf0', '#fbe7b5'][(i + j * 2) % 4]; c.beginPath(); c.arc((i + (j % 2) / 2) * S, j * S * 0.9, S * (0.1 + ((i * 3 + j) % 4) * 0.035), 0, 7); c.fill(); }
    c.globalCompositeOperation = 'multiply'; c.drawImage(await load(art.page.paint), 0, 0, w, h); c.globalCompositeOperation = 'source-over';
    c.fillStyle = '#101010'; c.fill(new Path2D(art.page.line), 'evenodd');
  } else {
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w * Q}" height="${h * Q}" viewBox="0 0 ${w} ${h}">${art.back}${art.friends.map((f) => (f.svg ? animal(f) : shade(f.at))).join('')}</svg>`;
    c.drawImage(await load(`data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`), 0, 0, w, h);
    for (const f of art.friends) if (f.href) { const i = await load(f.href), [x, y, tall] = f.at, wide = (tall * i.naturalWidth) / i.naturalHeight; f.wide = wide; c.drawImage(i, x - wide / 2, y - tall, wide, tall); }
  }
  for (const p of pieces) {
    const x = p.x - p.w / 2 - p.pad, y = p.y - p.h / 2 - p.pad, pw = p.w + 2 * p.pad, ph = p.h + 2 * p.pad, [n, t] = canvas(pw, ph), path = new Path2D(p.d);
    t.translate(-x, -y); t.save(); t.clip(path); t.drawImage(full, 0, 0, full.width / Q, full.height / Q); t.restore();
    t.strokeStyle = 'rgba(255,255,255,.8)'; t.lineWidth = 2.4; t.lineJoin = 'round'; t.stroke(path);
    p.art = `<image href="${n.toDataURL()}" x="${x - p.x}" y="${y - p.y}" width="${pw}" height="${ph}" pointer-events="none"/>`;
  }
  return { ...art, pieces, whole: full.toDataURL('image/jpeg', 0.92) };
}

// ---------- 자리 ----------
const boxOf = (art, t) => (!t ? [40, 122, 672, 600] : art.w > art.h ? [36, 118, 672, 506] : [36, 112, 672, 596]);
/** 판이 놓이는 [x, y, 크기] */
const boardAt = (art, t) => { const [x, y, w, h] = boxOf(art, t), k = Math.min(w / art.w, h / art.h); return [x + (w - art.w * k) / 2, y + (h - art.h * k) / 2, k]; };
/** 꺼내 놓은 조각의 i번째 자리와 한 칸의 크기, 완성 그림의 자리 */
function trayAt(art, t) {
  if (!t) return { spot: (i) => [798 + (i % 3) * 129, 306 + Math.floor(i / 3) * 124], cell: 122, sample: [917, 172, 180, 136] };
  const top = (art.w > art.h ? 640 : 726) + 10, gap = (1113 - top) / 3;
  return { spot: (i) => [92 + (i % 5) * 140, top + gap * (Math.floor(i / 5) + 0.5)], cell: Math.min(134, gap - 4), sample: [596, top + gap * 2.5, 200, gap - 12] };
}

export function start(root) {
  let next = prepare();
  playRounds(root, 2, async (layer, round) => {
    const wall = el('g', { 'pointer-events': 'none' }, layer);
    adapt(wall, () => { wall.innerHTML = `<rect width="${view.W}" height="${view.H}" fill="#a9bfb3"/>${line(Array.from({ length: 9 }, (_, i) => `M0 ${110 + i * 118}H${view.W}`).join(''), '#9fb6aa', 4)}`; });
    chrome(layer, { panel: '#eef2ea', plain: true });
    const art = await next;
    if (!round) next = prepare();
    await play(layer, art);
  }, stories.puzzle('picture'));
}
const play = (layer, art) => new Promise((finish) => {
  const { w, h, pieces, whole } = art, level = settings.puzzle;
  let over = false, clock = 0, since = 0;
  layer.dataset.kind = art.kind;
  // ---- 판과 완성 그림 ----
  const board = seat(put(layer, `<rect x="-14" y="-8" width="${w + 28}" height="${h + 28}" rx="20" fill="#8a7358"/><rect x="-14" y="-14" width="${w + 28}" height="${h + 28}" rx="20" fill="#c3a67e"/><rect width="${w}" height="${h}" fill="#ece4d0"/>`
    + (level === 3 ? '' : `<image href="${whole}" width="${w}" height="${h}" opacity="${level === 1 ? 0.24 : 0.16}"/>`) + pieces.map((p) => `<path d="${p.d}" fill="none" stroke="#b5a27f" stroke-width="2.2"/>`).join('')), (t) => boardAt(art, t));
  const done = el('g', {}, board), glow = el('g', { 'pointer-events': 'none' }, board);
  const small = (t) => { const [x, y, mw, mh] = trayAt(art, t).sample, k = Math.min(mw / w, mh / h); return [x, y, k]; };
  const sample = seat(put(layer, `<rect x="${-w / 2 - 26}" y="${-h / 2 - 26}" width="${w + 52}" height="${h + 52}" rx="34" fill="#fbf7ea"/><image href="${whole}" x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}"/>`), small);
  sample.dataset.role = 'sample';
  const set = el('g', {}, layer);
  // 완성 그림을 누르면 잠깐 크게 보여 준다
  let big = false;
  onTap(sample, async () => {
    big = true; sound.soft(); layer.append(sample);
    await settle(sample, 350, (t) => [view.W / 2, t ? 480 : 420, Math.min(((t ? 640 : 760) / w), 540 / h)]);
    await wait(layer, 2200);
    if (!over) { await settle(sample, 350, small); layer.insertBefore(sample, set); }
    big = false;
  }, () => !big && !over);

  // ---- 조각 ----
  const pile = shuffle(pieces), slots = Array(Math.min(SHOWN, pile.length)).fill(null);
  const home = (p) => (t) => { const { spot, cell } = trayAt(art, t), k = Math.min(cell / (p.w + p.pad * 1.5), cell / (p.h + p.pad * 1.5), boardAt(art, t)[2]); return [...spot(p.slot), k, p.lean]; };
  const target = (p) => { const [x, y, k] = boardAt(art, view.tall); return [x + p.x * k, y + p.y * k, k, 0]; };
  const flash = (p) => { glow.innerHTML = `<path d="${p.d}" fill="#f6e3a6" fill-opacity=".55" stroke="#d9785f" stroke-width="5" stroke-dasharray="14 11"/>`; const n = glow.firstChild; tween(n, 3000, (t) => n.setAttribute('opacity', Math.sin(Math.PI * t) ** 0.5)).then(() => n.remove()); };
  const bring = (slot) => {
    const p = pile.shift();
    slots[slot] = p ?? null;
    if (!p) return;
    p.slot = slot; p.lean = rand(17) - 8; p.miss = 0;
    const shape = `transform="translate(${-p.x} ${-p.y})"`;
    const g = p.g = put(set, `<path d="${p.d}" ${shape} fill="transparent" stroke="transparent" stroke-width="16"/><path d="${p.d}" transform="translate(${-p.x} ${6 - p.y})" fill="#3a3020" opacity=".26" pointer-events="none"/>${p.art}`);
    g.dataset.piece = `${p.c},${p.r}`;
    seat(g, home(p)); fade(g, 0, 1, 350);
    let hold = { x: 0, y: 0 }, k = 1;
    touchable(g, {
      enabled: () => !over && !p.done,
      tap: () => { sound.soft(); wiggle(g, 5); },
      start: (q, from) => { g.setAttribute('opacity', 1); set.append(g); sound.soft(); [, , k] = boardAt(art, view.tall); const r = k / g.pos.k; hold = { x: (g.pos.x - from.x) * r, y: (g.pos.y - from.y) * r }; move(g, q.x + hold.x, q.y + hold.y, k, 0); },
      move: (q) => move(g, Math.max(20, Math.min(view.W - 20, q.x + hold.x)), Math.max(110, Math.min(view.H - 20, q.y + hold.y)), k, 0),
      end: (q, cancelled) => {
        const [x, y] = target(p), [bx, by] = boardAt(art, view.tall), far = Math.hypot(g.pos.x - x, g.pos.y - y);
        if (!cancelled && far < Math.max(38, Math.min(66, p.w * k * 0.42))) { fit(p); return; }
        // 틀려도 꾸중 없이 제자리로 돌아온다. 판 위에서 두 번 헤매면 자리를 알려 준다
        if (!cancelled && g.pos.x > bx && g.pos.x < bx + w * k && g.pos.y > by && g.pos.y < by + h * k && ++p.miss % 2 === 0) { flash(p); since = clock; }
        settle(g, 420, home(p));
      },
    });
  };
  const fit = async (p) => {
    p.done = true; since = clock; sound.good(); glow.replaceChildren();
    const last = pieces.every((q) => q.done), slot = p.slot;
    if (last) over = true;
    await settle(p.g, 150, () => target(p));
    p.g.remove(); put(done, p.art, p.x, p.y);
    if (last) alive(); else bring(slot);
  };
  slots.forEach((_, i) => bring(i));

  // ---- 막혔을 때 ----
  const help = () => { const p = pick(slots.filter((q) => q && !q.done && q.g.isConnected)); if (p) { wiggle(p.g, 10); flash(p); } };
  everyFrame(set, (t) => { clock = t; if (!over && t - since > STUCK) { since = t; help(); } });

  // ---- 다 맞추면 이음매가 사라지고 친구들이 움직인다 ----
  const alive = async () => {
    fade(sample, 1, 0, 300).then(() => sample.remove());
    const show = el('g', { opacity: 0 }, board), id = 'jigsaw';
    show.dataset.role = 'show';
    show.innerHTML = `<image href="${whole}" width="${w}" height="${h}"/>`;
    settle(board, 800, (t) => { const k = Math.min((view.W - 90) / w, (t ? 900 : 588) / h); return [(view.W - w * k) / 2, t ? 560 - (h * k) / 2 : 128, k]; });
    await fade(show, 0, 1, 800);
    if (art.page) {
      show.innerHTML = `<clipPath id="${id}"><rect width="${w}" height="${h}"/></clipPath><g clip-path="url(#${id})"><image href="${whole}" width="${w}" height="${h}"/></g>`;
      everyFrame(show, (t) => { const u = Math.min(1, t), k = 1 + 0.06 * u; show.lastChild.firstChild.setAttribute('transform', `translate(${w / 2} ${h / 2}) rotate(${(Math.sin(t * 2.4) * 1.8 * u).toFixed(2)}) scale(${k.toFixed(3)}) translate(${-w / 2} ${-h / 2})`); });
    } else {
      show.innerHTML = `<clipPath id="${id}"><rect width="${w}" height="${h}"/></clipPath><g clip-path="url(#${id})">${art.back}${art.friends.map((f) => (f.svg ? '' : shade(f.at)) + `<g data-friend="">${f.svg ? animal(f) : `<image href="${f.href}" x="${f.at[0] - f.wide / 2}" y="${f.at[1] - f.at[2]}" width="${f.wide}" height="${f.at[2]}"/>`}</g>`).join('')}</g>`;
      const friends = [...show.querySelectorAll('[data-friend]')];
      everyFrame(show, (t) => friends.forEach((n, i) => { const [x, y] = art.friends[i].at; n.setAttribute('transform', `translate(0 ${(-Math.abs(Math.sin(t * 3.2 + i * 0.9)) * 20 * Math.min(1, t * 2)).toFixed(1)}) rotate(${(Math.sin(t * 3.2 + i) * 2.5 * Math.min(1, t * 2)).toFixed(2)} ${x} ${y})`); }));
    }
    await Promise.all([say(SAY.pictureDone, ...(art.names ?? [])), wait(layer, 3800)]);
    finish();
  };
  // 자동 점검에서 읽는 것
  layer.peek = () => slots.filter((p) => p && !p.done).map((p) => ({ id: `${p.c},${p.r}`, x: p.g.pos.x, y: p.g.pos.y, to: target(p) }));
  layer.stuck = () => { since = clock - STUCK - 1; };
  say(SAY.picture);
});
