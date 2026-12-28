// 그림 그리기: 마음대로 그리거나, 완성 그림을 보고 그리거나, 배경까지 색칠한다. 다 그리면 그림이 살아 움직인다.
// 그림은 선(점의 목록)으로만 들고 있고 어디에도 보내지 않는다. 그리던 그림 한 장만 이 기기에 잠깐 두었다가, 다 그리거나 날짜가 바뀌면 지운다.
import { ART } from '../art.js';
import { put, el, fade, wiggle, wait, touchable, onTap, everyFrame, settings, session, sketch, sound, say, line, text, nextTheme, backdrop, seat, settle, adapt, either, local, view, stage, shuffle } from '../core.js';
import { chrome, playRounds, caption, chooser } from '../ui.js';
import { SAY, copyStart, copyDone, paintStart, paintDone } from '../lines.js';
import { palDrawings, palsBeside, palsBack, portrait, nameOf } from '../pals.js';
import { stories, weather } from '../stories.js';
import { bookPack, bookPage, bookLines, bookWhole, tellBook, fitBook, pickPage } from '../book.js';

const PAPER = '#fdfaf1', INKED = '#4b443d', DARK = '#33413f', CUT = '#fffdf5';
const SIZES = { free: [13, 24, 40], copy: [10, 18, 30], paint: [20, 38, 64], book: [11, 20, 38] }, WIPE = [16, 26, 40]; // 크레용 굵기와 지우개 반지름
const WAKE_AT = 150; // 놀이 시간이 끝나고 이만큼(초) 지나면 그리던 그림을 깨워 마무리한다. 곧 자러 갈 시간(GRACE)이 되기 때문이다.
let clips = 0;

// ---------- 선 ----------
const n1 = (v) => Math.round(v * 10) / 10;
/** 점들을 부드럽게 잇는 길 */
export function smooth(pts) {
  const [a] = pts;
  if (pts.length === 1) return `M${n1(a[0])} ${n1(a[1])}h.01`;
  let d = `M${n1(a[0])} ${n1(a[1])}`;
  for (let i = 1; i < pts.length - 1; i++) d += `Q${n1(pts[i][0])} ${n1(pts[i][1])} ${n1((pts[i][0] + pts[i + 1][0]) / 2)} ${n1((pts[i][1] + pts[i + 1][1]) / 2)}`;
  return `${d}L${n1(pts.at(-1)[0])} ${n1(pts.at(-1)[1])}`;
}
/** 크레용으로 그은 길. 결을 살짝 얹는다. */
const waxed = (d, color, w) => line(d, color, w) + line(d, '#fff', w * 0.5, `opacity="${w > 30 ? 0.08 : 0.13}" stroke-dasharray="${n1(w * 0.2)} ${n1(w * 0.5)}"`);
function crayon({ pts, color, w }) {
  const g = el('g');
  g.innerHTML = waxed(smooth(pts), color, w);
  return g;
}
/** 이어서 같은 색과 굵기로 그은 선을 한 길로 합친다. 선이 수백 개여도 가볍게 움직인다. */
function bake(strokes) {
  const runs = [];
  for (const s of strokes) { const last = runs.at(-1), d = smooth(s.pts); if (last && last.color === s.color && last.w === s.w) last.d += d; else runs.push({ color: s.color, w: s.w, d }); }
  return runs.map((r) => waxed(r.d, r.color, r.w)).join('');
}
const redraw = (s) => { const d = smooth(s.pts); for (const p of s.node.childNodes) p.setAttribute('d', d); };
/** 점 사이가 step보다 멀지 않게 그려진 길을 따라 다시 찍는다. */
function dense(s, step) {
  if (s.pts.length < 2) return s.pts;
  const path = s.node.firstChild, all = path.getTotalLength(), n = Math.max(1, Math.ceil(all / step));
  return Array.from({ length: n + 1 }, (_, i) => { const q = path.getPointAtLength((all * i) / n); return [q.x, q.y]; });
}
function toSegment([x, y], [ax, ay], [bx, by]) {
  const dx = bx - ax, dy = by - ay, t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1)));
  return Math.hypot(x - ax - t * dx, y - ay - t * dy);
}
/** 지우개가 지나간 자리만 잘라 낸다. 닿지 않았으면 null, 닿았으면 남은 조각들 */
export function wipe(s, q, r) {
  const reach = r + s.w * 0.3;
  if (!s.pts.some((p, i) => toSegment(q, s.pts[Math.max(0, i - 1)], p) < reach)) return null;
  const left = [[]];
  for (const p of dense(s, Math.min(6, r / 2))) if (Math.hypot(p[0] - q[0], p[1] - q[1]) < reach) left.push([]); else left.at(-1).push(p);
  return left.filter((pts) => pts.length > 1).map((pts) => { const piece = { ...s, pts }; piece.node = crayon(piece); return piece; });
}
/** 가까이 있는 선끼리 묶는다. 묶음마다 따로 움직인다. */
export function gather(strokes, gap = 30) {
  const spots = strokes.map((s) => dense(s, 12)), root = strokes.map((_, i) => i), top = (i) => (root[i] === i ? i : (root[i] = top(root[i])));
  const edges = spots.map((q) => [0, 1].flatMap((a) => [Math.min(...q.map((p) => p[a])), Math.max(...q.map((p) => p[a]))]));
  const apart = ([a, b, c, d], [e, f, g, h], m) => a - f > m || e - b > m || c - h > m || g - d > m;
  const near = (i, j) => { const d = gap + (strokes[i].w + strokes[j].w) / 2; return !apart(edges[i], edges[j], d) && spots[i].some(([x, y]) => spots[j].some(([u, v]) => Math.abs(x - u) < d && Math.hypot(x - u, y - v) < d)); };
  for (let i = 0; i < strokes.length; i++) for (let j = 0; j < i; j++) if (top(i) !== top(j) && near(i, j)) root[top(i)] = top(j);
  const sets = new Map();
  strokes.forEach((s, i) => { const k = top(i); if (!sets.has(k)) sets.set(k, { strokes: [], x1: 1e9, y1: 1e9, x2: -1e9, y2: -1e9 }); const b = sets.get(k); b.strokes.push(s); for (const [x, y] of spots[i]) { b.x1 = Math.min(b.x1, x); b.x2 = Math.max(b.x2, x); b.y1 = Math.min(b.y1, y); b.y2 = Math.max(b.y2, y); } });
  return [...sets.values()];
}

// ---------- 밑그림 ----------
const leaves = (g) => [...g.querySelectorAll('path,rect,ellipse,circle')];
const alone = (n) => { const q = n.cloneNode(); for (const a of ['stroke-dasharray', 'opacity']) q.removeAttribute(a); return q; };
/** 그림 하나를 색칠할 칸으로 바꾼다. 칸은 칠할 때 가두려는 것이 아니라, 다 칠한 뒤 부분마다 제 칠을 가지고 움직이게 하려는 것이다. */
function lineArt(g, k) {
  const cells = [];
  for (const n of leaves(g)) {
    const fill = n.getAttribute('fill');
    if (fill === 'none') { if (n.getAttribute('stroke-width') * k < 9) n.setAttribute('stroke', INKED); continue; }
    if (fill === DARK) continue;
    const b = n.getBBox();
    if (Math.min(b.width, b.height) * k < 24) continue; // 손가락으로 칠하기에 너무 작은 것은 처음부터 칠해 둔다
    const id = `cell${++clips}`, clip = el('clipPath', { id });
    clip.append(alone(n)); n.before(clip);
    n.setAttribute('fill', PAPER);
    const paint = el('g', { 'clip-path': `url(#${id})` }), edge = alone(n);
    for (const [a, v] of Object.entries({ fill: 'none', stroke: INKED, 'stroke-width': n1(4.6 / k), 'stroke-linejoin': 'round' })) edge.setAttribute(a, v);
    n.after(paint, edge);
    cells.push({ g: paint, shape: n });
  }
  return cells;
}
/** 그림책처럼 색칠된 완성 그림: 모든 조각에 굵은 테두리를 두른다 */
function inkUp(g, w = 4.6) {
  for (const n of leaves(g)) if (n.getAttribute('fill') !== 'none' && n.getAttribute('fill') !== DARK && !n.hasAttribute('stroke')) for (const [a, v] of Object.entries({ stroke: INKED, 'stroke-width': w, 'stroke-linejoin': 'round' })) n.setAttribute(a, v);
  return g;
}
/** 배경까지 있는 한 장면. 부분마다 따로 움직일 수 있게 묶는다. */
export function scenery(g, parts, tall) {
  return parts.map(({ move: how, ...at }, i) => {
    const [x, y, k, art] = at[tall ? 'tall' : 'wide'], inner = put(put(g, '', x, y, k), art);
    return { inner, how, k, i, cells: lineArt(inner, k) };
  });
}
/** a 안의 자리를 b 안의 자리로 옮기는 셈 */
const across = (a, b) => b.getScreenCTM().inverse().multiply(a.getScreenCTM());
/** 그림의 조각을 낱낱이 떼어 낸다. 묶음에 걸린 자리와 크기는 조각마다 옮겨 적고, 가운데(mid)와 반지름(r)도 잰다 */
function flat(parent, art) {
  const g = put(parent, art), all = leaves(g).map((n) => { const m = across(n, g), b = n.getBBox(), x = b.x + b.width / 2, y = b.y + b.height / 2, size = Math.hypot(m.a, m.b); return { n, m, size, mid: [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f], r: Math.max(b.width, b.height) / 2 * size }; });
  for (const { n, m } of all) { n.remove(); n.setAttribute('transform', matrix(m)); }
  g.remove(); return all;
}
const matrix = (m) => `matrix(${[m.a, m.b, m.c, m.d, m.e, m.f].map((v) => Math.round(v * 1e4) / 1e4).join(' ')})`;
/** 눈이나 작은 꽃처럼 처음부터 칠해 둔 것을 칠 위에 한 번 더 얹는다. 앞의 그림에 가려진 부분은 도려낸다. */
function onTop(g, board, parts) {
  const cells = parts.flatMap((p) => p.cells), later = Node.DOCUMENT_POSITION_FOLLOWING;
  for (const n of parts.flatMap((p) => leaves(p.inner))) {
    if (n.closest('clipPath') || n.getAttribute('stroke') === INKED || cells.some((c) => c.shape === n)) continue;
    const all = n.getTotalLength(), over = cells.filter((c) => n.compareDocumentPosition(c.shape) & later).map((c) => [c.shape, across(n, c.shape), 0]);
    let seen = 0;
    for (let i = 0; i < 24; i++) { const q = n.getPointAtLength((all * i) / 24); let hit = 0; for (const o of over) if (o[0].isPointInFill(q.matrixTransform(o[1]))) hit = o[2] = 1; if (!hit) seen += 1; }
    if (!seen) continue;
    const q = n.cloneNode(), front = over.filter((o) => o[2]).map((o) => o[0]), piece = el('g', {}, g);
    q.setAttribute('transform', matrix(across(n, board))); piece.append(q);
    if (!front.length) continue;
    const b = piece.getBBox(), m = 16, spot = { x: b.x - m, y: b.y - m, width: b.width + 2 * m, height: b.height + 2 * m }, id = `front${++clips}`;
    const mask = el('mask', { id, maskUnits: 'userSpaceOnUse', ...spot }, g); el('rect', { ...spot, fill: '#fff' }, mask);
    for (const s of front) { const c = alone(s), to = across(s, board); for (const [a, v] of Object.entries({ transform: matrix(to), fill: '#000', stroke: '#000', 'stroke-width': n1(4.6 / to.a) })) c.setAttribute(a, v); mask.append(c); }
    piece.setAttribute('mask', `url(#${id})`);
  }
}
/** 다 칠한 선을 칸마다 나눠 준다. 선을 벗어난 칠은 벗어난 자리의 칸이 가져가므로, 움직여도 칠한 모습 그대로다. */
function deal(strokes, cells, board) {
  const STEP = 8, seen = new Map(), into = cells.map((c) => across(board, c.shape)), q = stage.createSVGPoint();
  const top = (x, y) => { // 그 자리에서 가장 위에 보이는 칸
    const i = Math.round(x / STEP), j = Math.round(y / STEP), key = i * 1000 + j;
    if (!seen.has(key)) { q.x = i * STEP; q.y = j * STEP; seen.set(key, cells.findLastIndex((c, n) => c.shape.isPointInFill(q.matrixTransform(into[n])))); }
    return seen.get(key);
  };
  const mine = cells.map(() => []), ring = Array.from({ length: 8 }, (_, i) => [Math.cos((i * Math.PI) / 4), Math.sin((i * Math.PI) / 4)]);
  for (const s of strokes) {
    const pts = dense(s, Math.max(4, s.w / 6)), far = s.w / 2 + 4;
    const touched = pts.map(([x, y]) => new Set([top(x, y), ...ring.flatMap(([a, b]) => [top(x + a * far, y + b * far), top(x + a * far * 0.5, y + b * far * 0.5)])]));
    for (const c of new Set(touched.flatMap((t) => [...t]))) {
      if (c < 0) continue;
      let from = -1;
      for (let i = 0; i <= pts.length; i++) {
        if (i < pts.length && touched[i].has(c)) { if (from < 0) from = i; } else if (from >= 0) { mine[c].push({ ...s, pts: pts.slice(Math.max(0, from - 1), i + 1) }); from = -1; }
      }
    }
  }
  cells.forEach((c, i) => { c.g.innerHTML = `<g transform="${matrix(across(board, c.g))}">${bake(mine[i])}</g>`; });
}
/** 보고 그릴 친구의 흐린 밑선. help는 2 진하게, 1 흐리게 */
function dotted(g, k, help) {
  for (const n of leaves(g)) {
    const b = n.getBBox(); if (Math.max(b.width, b.height) * k < 16) { n.setAttribute('visibility', 'hidden'); continue; } // 눈의 반짝임처럼 작은 것까지 점선으로 두르면 어지럽다
    const thin = n.getAttribute('fill') === 'none';
    n.setAttribute('fill', thin ? 'none' : PAPER);
    for (const [a, v] of Object.entries({ stroke: help === 2 ? '#8f8674' : '#b9b09d', 'stroke-width': n1((help === 2 ? 5 : 4) / k), 'stroke-dasharray': `.1 ${n1((help === 2 ? 11 : 13) / k)}`, 'stroke-linecap': 'round' })) n.setAttribute(a, v);
  }
}
/** 종이 크기. 보고 그릴 때와 그림책을 펼쳤을 때는 보기 그림이 옆에 놓여 조금 작다. */
const SHEET = (copy, tall, book) => (book && !tall ? [473, 496] : copy ? (tall ? [680, 450] : [563, 496]) : tall ? [680, 690] : [897, 496]);
const unpack = (flat) => Array.from({ length: flat.length / 2 }, (_, i) => [flat[i * 2], flat[i * 2 + 1]]);
const fitIn = (w, h, [x, y, aw, ah], max = 9) => { const k = Math.min(aw / w, ah / h, max); return [x + (aw - w * k) / 2, y + (ah - h * k) / 2, k]; };

// ---------- 살아 움직이기 ----------
const MOVES = { // t는 지난 초, a는 0에서 1로 커지는 세기, i는 차례, u는 그 그림 안에서의 1픽셀
  '': () => '',
  spin: (t, a) => `rotate(${t * 14 * a})`,
  drift: (t, a, i, u) => `translate(${Math.sin(t * 0.4 + i) * 30 * a * u} ${Math.sin(t * 0.9 + i) * 5 * a * u})`,
  driftback: (t, a, i, u) => `translate(${-Math.sin(t * 0.4 + i) * 30 * a * u} 0)`,
  sail: (t, a, i, u) => `translate(${Math.sin(t * 0.5) * 24 * a * u} ${Math.sin(t * 2) * 7 * a * u}) rotate(${Math.sin(t * 2 + 1) * 5 * a})`,
  // 물결은 살짝 넓혀 움직인다. 좌우 끝에 칠하지 않은 틈이 드러나지 않는다
  wave: (t, a, i, u, w) => `translate(${Math.sin(t * 1.3) * 19 * a - 0.03 * w * a} ${Math.sin(t * 2) * 5 * a}) scale(${1 + 0.06 * a} 1)`,
  waveback: (t, a, i, u, w) => `translate(${-Math.sin(t * 1.2) * 19 * a - 0.03 * w * a} ${Math.sin(t * 1.7) * 5 * a}) scale(${1 + 0.06 * a} 1)`,
  sway: (t, a, i) => `rotate(${Math.sin(t * 2 + i) * 6 * a})`,
  hop: (t, a, i, u) => `translate(0 ${-Math.abs(Math.sin(t * 2.2 + i)) * 16 * a * u})`,
  swim: (t, a, i, u) => `translate(${-Math.sin(t * 0.6 + i) * 34 * a * u} ${Math.sin(t * 2.6 + i) * 9 * a * u}) rotate(${Math.sin(t * 5 + i) * 4 * a})`,
  hero: (t, a, i, u) => `translate(${Math.sin(t * 0.9) * 13 * a * u} ${-Math.abs(Math.sin(t * 2)) * 12 * a * u}) rotate(${Math.sin(t * 2 + 1) * 4 * a})`,
};
/** 살아난 그림. 톡 누르면 폴짝 뛴다. shape(t)는 움직임, u는 그 그림 안에서의 1픽셀 */
function live(n, u, shape) {
  let now = 0, hop = -9;
  n.dataset.alive = '';
  onTap(n, () => { if (now - hop > 0.7) { hop = now; sound.soft(); } });
  everyFrame(n, (t) => {
    now = t;
    const h = now - hop, up = h < 0.7 ? Math.sin((h / 0.7) * Math.PI) * 34 * u : 0;
    n.setAttribute('transform', `translate(0 ${n1(-up)}) ${shape(t)}`);
  });
}
const underlay = (strokes, more) => [...new Set(strokes.map((s) => s.w))].map((w) => line(strokes.filter((s) => s.w === w).map((s) => smooth(s.pts)).join(''), CUT, w + more)).join('');

export async function start(root) {
  const { crayons, doodle, places } = ART.draw, guests = palDrawings(ART.draw.scenes);
  const models = { ...ART.draw.models, ...guests?.models }, scenes = { ...ART.draw.scenes, ...guests?.scenes }, kinds = { ...ART.draw.kinds, ...(guests && { pal: { copy: guests.names, paint: guests.names } }) };
  /** 화면에 적는 이름과 들려주는 말. 도감 친구는 이름을 따로 들려주고 말에서는 '친구'라고 한다 */
  const label = (name) => name.replace(/^pal:/, ''), tellOf = (make, name, ...more) => { const pal = models[name]?.pal; return pal ? [...nameOf(pal), make('친구', ...more)] : [make(name, ...more)]; };
  const sheet = (inner) => `<rect x="-126" y="-115" width="252" height="230" rx="28" fill="${PAPER}"/>${inner}`;
  const fox = models['여우'].art, faint = fox.replace(/fill="#[0-9a-f]{6}"/g, `fill="${PAPER}" stroke="#a99f8d" stroke-width="2.4" stroke-dasharray=".1 5" stroke-linecap="round"`);
  const beach = (() => { const id = 'mini'; return `<clipPath id="${id}"><rect width="897" height="496" rx="60"/></clipPath><g transform="translate(-112 -62) scale(.25)" clip-path="url(#${id})">${scenes['바다'].map(({ move: how, wide: [x, y, k, art] }, i) => `<g transform="translate(${x} ${y}) scale(${k})">${(!i || how === 'hero' || how === 'spin' || how === 'sail' ? art : art.replace(/fill="#(?!33413f)[0-9a-f]{6}"/g, `fill="${PAPER}" stroke="${INKED}" stroke-width="${n1(5 / k)}"`))}</g>`).join('')}</g>`; })();
  // 그리던 그림: 원래 종이의 선을 그대로 줄여 보여 준다
  const saved = sketch.get(), known = { free: { '': 1 }, copy: models, paint: scenes }, there = saved && (saved.book ? bookPage(saved.name) : saved.beside ? palsBack(saved.beside) : saved.name in (known[saved.mode] ?? {})), kept = there ? saved : null; // 새 버전이나 그림책에서 없어진 그림이면 이어 그리지 않는다
  if (kept) kept.strokes = kept.strokes.map(({ pts, color, w, at: [x, y, k] = [0, 0, 1] }) => ({ pts: unpack(pts).map(([a, b]) => [x + a * k, y + b * k]), color, w: w * k })); // 전 버전은 칸마다 자리를 따로 적었다
  const mini = kept && (() => { const [w, h] = SHEET(kept.mode === 'copy', kept.tall, kept.book), [x, y, k] = fitIn(w, h, [-308, -46, 142, 84]); return `<g transform="translate(${x} ${y}) scale(${k})">${kept.strokes.map((s) => line(smooth(s.pts), s.color, Math.max(s.w, 6 / k))).join('')}</g>`; })();
  const chosen = await chooser(root, SAY.how, [
    ['free', '마음대로 그리기', sheet(`<g transform="translate(-112 -72) scale(.252)">${doodle.map(([d, q, w]) => line(d, q, w)).join('')}</g>`)],
    ['copy', '보고 그리기', sheet(`<rect x="-114" y="-62" width="100" height="124" rx="14" fill="#e4ebe2"/><g transform="translate(-68 48) scale(.8)">${fox}</g><g transform="translate(42 56) scale(.95)">${faint}</g>`)],
    ['paint', '색칠하기', sheet(beach)]], 36, kept && ['again', '아까 그리던 그림', '이어서 그리기', mini]);
  const again = chosen === 'again' ? kept : null, mode = again ? again.mode : chosen;
  // 공룡, 숫자, 글자, 동물 가운데 좋아하는 것을 고른다
  const face = (art, x, y, k) => { const g = inkUp(put(root, art), 3.4), s = g.innerHTML; g.remove(); return sheet(`<g transform="translate(${x} ${y}) scale(${k})">${s}</g>`); };
  const cover = mode === 'paint' && bookPack()?.items[0], [cx, cy, ck] = cover ? fitBook(cover, [-105, -100, 210, 200]) : [], bookTile = cover ? [['book', bookPack().title, sheet(`<g transform="translate(${cx} ${cy}) scale(${ck})">${bookWhole(cover)}</g>`)]] : [];
  // 마음대로 그릴 때 놀러 온 친구가 있으면 빈 종이나 친구들이 서 있는 종이를 고른다
  const visitors = mode === 'free' && !again ? palsBeside('draw', 2, 100, 150) : [];
  const beside = again ? Boolean(again.beside) : visitors.length > 0 && await chooser(root, SAY.paper, [
    ['blank', '빈 종이', sheet('')], ['beside', '친구 옆에 그리기', sheet(visitors.map((v, i) => `<g transform="translate(${i ? 54 : -54} 82)">${v.art}</g>`).join(''))]], 36) === 'beside';
  const kind = mode === 'free' ? '' : again ? again.book ? 'book' : Object.keys(kinds).find((q) => kinds[q][mode].includes(again.name)) : await chooser(root, SAY.which, [
    ['dino', '공룡', face(models['아기 공룡'].art, 6, 98, 0.92)], ['number', '숫자', face(models['숫자 이'].art, 0, 104, 0.84)],
    ['letter', '글자', face(models['기역'].art, -6, 104, 0.9)], ['animal', mode === 'copy' ? '동물' : '동물과 마을', face(models['곰'].art, 0, 92, 1.45)], ...(guests ? [['pal', '도감 친구', face(guests.face, 0, 98, 1.45)]] : []), ...bookTile], 36);
  const some = (all) => Object.fromEntries(kinds[kind][mode].map((n) => [n, all[n]]));
  playRounds(root, 2, (layer, round) => new Promise(async (finish) => { const old = round ? null : again; page(layer, mode, finish, old, kind === 'book' ? (old ? bookPage(old.name) : await pickPage(layer)) : null, beside ? (old ? palsBack(old.beside) : (round ? palsBeside('draw', 2, 1, 1) : visitors).map((v) => v.pal)) : null); }), again ? null : stories.draw(mode));

  function page(layer, mode, finish, old, book, friends) {
    const born = old ? old.tall : view.tall, copy = mode === 'copy', spread = book && !born, looks = ART.learn.numbers.looks, look = looks[nextTheme('draw-look', looks)];
    // 종이의 모양은 펼친 때의 방향으로 정하고, 돌리면 종이째 크기를 맞춘다
    const [w, h] = SHEET(copy, born, book);
    const area = (t) => (spread ? (t ? [32, 352, 680, 450] : [542, 104, 473, 496]) : copy ? (t ? [32, 352, 680, 450] : [452, 104, 563, 496]) : (t ? [32, 112, 680, 690] : [118, 104, 897, 496]));
    const ground = backdrop(layer, look.bg, { ky: 1.53 });
    const desk = el('g', {}, layer); // 도구와 보기 그림. 다 그리면 치운다
    const board = seat(el('g', {}, layer), (t) => fitIn(w, h, area(t)));
    board.dataset.role = 'sheet';
    const cut = `sheet${++clips}`;
    board.innerHTML = `<clipPath id="${cut}"><rect width="${w}" height="${h}" rx="26"/></clipPath><rect y="8" width="${w}" height="${h}" rx="26" fill="#93ab90"/><rect width="${w}" height="${h}" rx="26" fill="${book ? '#fff' : PAPER}"/>`;
    const under = el('g', { 'clip-path': `url(#${cut})` }, board), ink = el('g', { 'clip-path': `url(#${cut})` }, board);
    const above = el('g', { 'clip-path': `url(#${cut})` }, board);
    const pad = el('rect', { width: w, height: h, rx: 26, fill: 'transparent' }, board);
    let parts = [], model = null, name = book?.name ?? '';
    const spot = book && fitBook(book, [16, 14, w - 32, h - 28]); // 종이 위에 그림책 그림이 놓이는 자리

    // 종이에 놀러 온 친구들. 그림은 그 위에 그려지고, 다 그린 뒤에도 그 자리에 서 있다
    const standing = friends?.map((a, i) => `<g transform="translate(${born ? [210, 470][i] : [330, 580][i]} ${born ? 590 : 440})">${portrait(a, born ? 230 : 250, born ? 300 : 280, true)}</g>`).join('') ?? '';
    if (standing) put(under, standing).dataset.role = 'beside';
    if (book) {
      put(above, bookLines(book), ...spot);
      if (spread) { // 책처럼 펼친다: 왼쪽은 완성 그림, 오른쪽은 색칠할 그림
        either(desk, '<rect x="118" y="112" width="410" height="496" rx="26" fill="#93ab90"/><rect x="118" y="104" width="410" height="496" rx="26" fill="#fff"/>', '<rect x="32" y="120" width="680" height="222" rx="26" fill="#93ab90"/><rect x="32" y="112" width="680" height="222" rx="26" fill="#fff"/>');
        seat(put(desk, bookWhole(book)), (t) => fitBook(book, t ? [180, 122, 384, 202] : [132, 118, 382, 468])).dataset.role = 'whole';
      }
    } else if (copy) {
      name = old?.name ?? nextTheme(`draw-model-${kind}`, some(models)); model = { ...models[name] };
      either(desk, '<rect x="118" y="112" width="316" height="496" rx="26" fill="#93ab90"/><rect x="118" y="104" width="316" height="496" rx="26" fill="#e4ebe2"/>', '<rect x="32" y="120" width="680" height="222" rx="26" fill="#93ab90"/><rect x="32" y="112" width="680" height="222" rx="26" fill="#e4ebe2"/>');
      const tag = put(desk, '<rect x="-50" y="-24" width="100" height="46" rx="20" fill="#5f7f6c"/>');
      text(tag, '보기', 0, 8, 25, '#fbf8ee'); seat(tag, (t) => (t ? [100, 156] : [186, 148]));
      const sample = inkUp(put(desk, model.art), 3.4), b = sample.getBBox();
      const into = (x, y, aw, ah) => { const [px, py, k] = fitIn(b.width, b.height, [x, y, aw, ah]); return [px - b.x * k, py - b.y * k, k]; };
      seat(sample, (t) => (t ? into(180, 122, 384, 202) : into(138, 186, 276, 390)));
      [model.x, model.y, model.k] = into(46, 30, w - 92, h - 60); model.box = b;
      model.guide = put(under, model.art, model.x, model.y, model.k);
      if (settings.draw) dotted(model.guide, model.k, settings.draw); else model.guide.replaceChildren();
      for (const n of model.guide.querySelectorAll('image')) { n.setAttribute('href', models[name].guide); n.setAttribute('opacity', settings.draw === 2 ? 0.5 : 0.28); }
    } else if (mode === 'paint') {
      name = old?.name ?? nextTheme(`draw-scene-${kind}`, some(scenes));
      parts = scenery(under, scenes[name], born);
      ink.style.mixBlendMode = 'darken'; // 칠은 어디로든 가고, 밑그림의 선은 칠보다 어두워 늘 위로 보인다
      onTop(above, board, parts);
    }
    const cells = parts.flatMap((p) => p.cells);

    // 색칠할 때 보고 고를 완성 그림. 작은 카드를 누르면 크게 펼치고, 아무 데나 누르면 접는다
    if (mode === 'paint' && !spread) {
      const paint = book ? (to) => { const q = put(to, `<rect width="${w}" height="${h}" rx="26" fill="#fff"/>`); put(q, bookWhole(book), ...spot); return q; } : (to) => { const id = `peek${++clips}`, q = put(to, `<clipPath id="${id}"><rect width="${w}" height="${h}" rx="26"/></clipPath>`), body = el('g', { 'clip-path': `url(#${id})` }, q); for (const { full, [born ? 'tall' : 'wide']: [x, y, k, art] } of scenes[name]) inkUp(put(body, full ?? art, x, y, k), n1(4.6 / k)); return q; };
      const card = seat(el('g', {}, desk), (t) => (t ? [516, 866] : [1074, 398]));
      card.dataset.role = 'peek';
      const [cw, ch] = born ? [82, 83] : [104, 57.5];
      card.innerHTML = `<rect x="${-cw / 2 - 5}" y="${-ch / 2}" width="${cw + 10}" height="${ch + 10}" rx="12" fill="#93ab90"/><rect x="${-cw / 2 - 5}" y="${-ch / 2 - 5}" width="${cw + 10}" height="${ch + 10}" rx="12" fill="#fbf7ea"/>`;
      paint(card).setAttribute('transform', `translate(${-cw / 2} ${-ch / 2}) scale(${cw / w})`);
      onTap(card, () => {
        sound.soft();
        const veil = el('g', { 'data-role': 'big' }, layer); el('rect', { x: -400, y: -400, width: 2000, height: 2000, fill: '#33413f', opacity: 0.35 }, veil);
        const big = seat(el('g', {}, veil), (t) => fitIn(w, h, t ? [32, 200, 680, 740] : [90, 110, 953, 540]));
        el('rect', { x: -14, y: -14, width: w + 28, height: h + 28, rx: 38, fill: '#fbf7ea' }, big); paint(big);
        fade(veil, 0, 1, 250); onTap(veil, () => { sound.soft(); veil.remove(); });
      }, () => !over);
    }

    // ---------- 도구 ----------
    let color = copy ? 1 : mode === 'paint' ? 5 : 3, size = mode === 'paint' && !book ? 2 : 1, erasing = false, over = false;
    either(desk, '<rect x="118" y="647" width="897" height="90" rx="26" fill="#8a7462"/><rect x="118" y="641" width="897" height="90" rx="26" fill="#dcc9a9"/>', '<rect x="24" y="935" width="696" height="184" rx="26" fill="#8a7462"/><rect x="24" y="928" width="696" height="184" rx="26" fill="#dcc9a9"/>');
    const round = (role, inner, spot, act, r = 36, enabled = () => !over) => {
      const b = seat(put(desk, `<circle r="${r + 8}" fill="transparent"/><circle cy="5" r="${r}" fill="#93ab90"/><circle r="${r}" fill="#f1eadb"/>${inner}`), spot);
      b.dataset.role = role; onTap(b, () => { act(b); show(); }, enabled);
      return b;
    };
    const dots = [7, 13, 21].map((r, i) => round(`size${i}`, `<circle r="${r}"/>`, (t) => (t ? (mode === 'paint' ? [68 + i * 82, 866] : [84 + i * 88, 866]) : [60, 190 + i * 96]), () => { size = i; sound.soft(); }));
    const rubber = round('eraser', '<g transform="rotate(-28)"><rect x="-21" y="-12" width="42" height="24" rx="6" fill="#dba0a4"/><rect x="-21" y="-12" width="16" height="24" rx="6" fill="#f7f1e2"/></g>', (t) => (t ? [mode === 'paint' ? 322 : 384, 866] : [1073, 190]), () => { erasing = !erasing; sound.soft(); });
    const back = round('undo', line('M-8 -16L-19 -5L-8 6M-18 -5H6a10 10 0 0 1 0 20H-7', '#40544c', 5), (t) => (t ? [mode === 'paint' ? 410 : 486, 866] : [1073, 290]), () => { const was = history.pop(); if (was) { strokes = was; lay(); keep(); sound.soft(); } });
    round('done', `<circle cy="5" r="46" fill="#4a6656"/><circle r="46" fill="#5f7f6c"/>${line('M-20 2L-6 16L21 -14', '#fbf8ee', 9)}`, (t) => (t ? [644, 866] : [1073, 520]), () => {
      if (strokes.length) wake(); else { say(SAY.first); wiggle(pens[color], 8); }
    }, 46);
    const pens = crayons.map(([label, q], i) => {
      const n = put(desk, `<rect x="-36" y="-45" width="72" height="88" fill="transparent"/><g><path d="M-17 34V-12L-7 -34H7L17 -12V34Z" fill="${q}" stroke="${i === 10 ? '#cfc3a6' : 'none'}" stroke-width="2"/><rect x="-17" y="-4" width="34" height="26" fill="#fff" opacity=".28"/><circle cy="-44" r="5" fill="#5f7f6c"/></g>`);
      seat(n, (t) => (t ? [372 + ((i % 6) - 2.5) * 112, 976 + Math.floor(i / 6) * 88, 1.05] : [566.5 + (i - 5.5) * 73, 690]));
      n.dataset.crayon = i;
      onTap(n, () => { color = i; erasing = false; sound.soft(); say(label); show(); }, () => !over);
      return n;
    });
    function show() {
      pens.forEach((n, i) => { const on = i === color && !erasing, body = n.lastChild; body.setAttribute('transform', `translate(0 ${on ? -13 : 0})`); body.lastChild.setAttribute('opacity', on ? 1 : 0); });
      dots.forEach((b, i) => { const [, edge, face, dot] = b.childNodes; face.setAttribute('fill', i === size ? '#fbf7ea' : '#e2dcc9'); edge.setAttribute('fill', i === size ? '#5f7f6c' : '#93ab90'); dot.setAttribute('fill', erasing ? '#dba0a4' : crayons[color][1]); });
      rubber.childNodes[1].setAttribute('fill', erasing ? '#5f7f6c' : '#93ab90'); rubber.childNodes[2].setAttribute('fill', erasing ? '#fbf7ea' : '#e2dcc9');
      back.setAttribute('opacity', history.length ? 1 : 0.45);
    }

    // ---------- 그리기 ----------
    let strokes = [], now = null, last = null, begun = null;
    const history = [];
    const lay = () => ink.replaceChildren(...strokes.map((s) => s.node));
    const inside = (p) => p.x >= 0 && p.y >= 0 && p.x <= w && p.y <= h;
    /** 종이 안의 a에서 밖의 b로 갈 때 종이 끝에 닿는 자리 */
    const edge = (a, b) => {
      const t = Math.min(1, ...[[a.x, b.x, w], [a.y, b.y, h]].map(([p, q, max]) => (q < 0 ? p / (p - q) : q > max ? (max - p) / (q - p) : 1)));
      return { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t };
    };
    const pen = (p) => { now = { pts: [[p.x, p.y]], color: crayons[color][1], w: SIZES[book ? 'book' : mode][size] }; now.node = crayon(now); ink.append(now.node); strokes = [...strokes, now]; };
    const extend = (p) => { now.pts.push([p.x, p.y]); redraw(now); };
    const rub = (a, b) => {
      const n = Math.max(1, Math.ceil(Math.hypot(b.x - a.x, b.y - a.y) / 12)); let hit = false;
      for (let i = 1; i <= n; i++) {
        const q = [a.x + ((b.x - a.x) * i) / n, a.y + ((b.y - a.y) * i) / n];
        const cuts = strokes.map((s) => wipe(s, q, WIPE[size]));
        if (cuts.some(Boolean)) { hit = true; strokes = strokes.flatMap((s, j) => cuts[j] ?? [s]); } // 닿은 것이 없으면 되돌릴 일도 없다
      }
      if (hit) lay();
    };
    const down = (at) => {
      const p = local(board, at);
      begun = strokes; now = null; last = p;
      if (erasing) rub(p, p); else pen(p);
    };
    const go = (at) => {
      const p = local(board, at);
      if (erasing) rub(last, p);
      else if (!inside(p)) { if (now) extend(edge(last, p)); now = null; } // 종이 끝까지만 긋고, 돌아오면 끝에서부터 다시 잇는다
      else if (!now) { pen(edge(p, last)); extend(p); }
      else if (Math.hypot(p.x - last.x, p.y - last.y) < 3) return;
      else { extend(p); if (now.pts.length > 260) pen(p); }
      last = p;
    };
    const up = () => { if (begun && begun !== strokes) { history.push(begun); if (history.length > 60) history.shift(); keep(); } begun = now = null; show(); };
    /** 집으로 가거나 앱이 닫혀도 이어 그릴 수 있게 그리던 그림을 적어 둔다. */
    const keep = () => (strokes.length ? sketch.keep({ mode, name, ...(book ? { book: true } : {}), ...(friends ? { beside: friends.map((a) => a.key) } : {}), tall: born, strokes: strokes.map(({ pts, color: c, w: sw }) => ({ pts: pts.flatMap((q) => q.map((v) => Math.round(v * 100) / 100)), color: c, w: sw })) }) : sketch.clear());
    if (old) {
      strokes = old.strokes.map((s) => { const q = { ...s }; q.node = crayon(q); return q; });
      history.push(...strokes.map((_, i) => strokes.slice(0, i)).slice(-60)); // 이어 그릴 때도 하나씩 되돌릴 수 있다
      lay();
    }
    touchable(pad, { pad: true, enabled: () => !over, start: (p, from) => { down(from); }, move: go, end: () => { if (begun) up(); }, tap: (p) => { down(p); up(); } });
    show(); chrome(layer, { line: look.line, plain: true, panel: '#e4ebe2' });
    if (book && !old) tellBook(book, 'start');
    else say(...(old ? [SAY.again] : mode === 'free' ? [friends ? SAY.beside : SAY.free] : tellOf(copy ? copyStart : paintStart, name)));
    layer.sheet = () => ({ ...board.pos, w, h, strokes: strokes.length });
    const clock = setInterval(() => {
      if (!layer.isConnected || over) return clearInterval(clock);
      if (session.used >= settings.minutes * 60 + WAKE_AT && strokes.length) wake();
    }, 1000);

    // ---------- 다 그린 뒤 ----------
    async function wake() {
      if (over) return;
      if (begun) up();
      over = true; sketch.clear(); sound.good();
      const world = el('g', { opacity: 0 }, layer);
      const hello = { free: SAY.awake, copy: copyDone(label(name), model?.place), paint: paintDone(label(name)) }[mode];
      if (book || mode !== 'paint') {
        if (book) comeOut(world); else if (copy) comeAlive(world); else dance(world);
        await fade(world, 0, 1, 700);
        ground.remove(); desk.remove(); board.remove();
      } else {
        world.setAttribute('opacity', 1); fade(desk, 1, 0, 400).then(() => desk.remove());
        world.append(board); pad.remove();
        deal(strokes, cells, board); ink.remove(); above.remove();
        await settle(board, 900, (t) => fitIn(w, h, t ? [14, 120, 716, 800] : [40, 94, 1053, 552]));
        // 칠하는 동안에는 가려져 있던 자리도 종이 색이라 움직여도 빈틈이 보이지 않는다
        parts.forEach(({ inner, how, k, i }) => { if (how) live(inner, 1 / k, (t) => MOVES[how](t, Math.min(1, t / 1.5), i, 1 / k, w)); });
      }
      const tell = caption(world); tell(hello);
      if (book) tellBook(book, 'done'); else say(...(mode === 'free' ? [hello] : tellOf(copy ? copyDone : paintDone, name, model?.place)));
      chrome(world, { line: look.line, plain: true, ...(mode === 'paint' && !book ? { panel: '#e4ebe2' } : {}) });
      const skip = new Promise((next) => {
        const b = seat(put(world, `<circle r="54" fill="transparent"/><circle cy="5" r="44" fill="#4a6656"/><circle r="44" fill="#5f7f6c"/>${line('M-20 2L-6 16L21 -14', '#fbf8ee', 9)}`), (t) => (t ? [662, 948] : [1030, 688]));
        b.dataset.role = 'next'; onTap(b, () => { sound.soft(); next(); });
      });
      await Promise.race([wait(world, 13000), skip]);
      finish();
    }
    /** 그림책 그림: 칠한 그대로 스티커처럼 오려져 눈밭이나 바다에서 논다. 그림이 한 장이라 통째로 움직인다 */
    function comeOut(world) {
      const sea = book.place === 'sea', [x, y, k] = spot, id = `sticker${++clips}`;
      backdrop(world, sea ? places.sea.bg : ART.homes.winter.bg, { ky: 1.53 });
      if (!sea) weather(world, 'snow', 30, view);
      const at = seat(el('g', {}, world), (t) => { const s = Math.min((t ? 640 : 760) / book.w, (t ? 760 : 520) / book.h); return [t ? 372 : 566.5, t ? 920 : 632, s]; });
      const fig = el('g', {}, at), body = put(fig, '', -book.w / 2, -book.h);
      body.innerHTML = `<clipPath id="${id}"><path d="${book.edge}"/></clipPath><path d="${book.edge}" fill="#fff" stroke="#fff" stroke-width="12" stroke-linejoin="round"/><g clip-path="url(#${id})"><g data-role="painted" transform="scale(${1 / k}) translate(${-x} ${-y})">${bake(strokes)}</g></g>${bookLines(book)}`;
      live(fig, 1.2, (t) => {
        const a = Math.min(1, t / 1.5);
        if (sea) return `translate(${Math.sin(t * 0.8) * 26 * a} ${(Math.sin(t * 1.7) * 14 - 10) * a}) rotate(${Math.sin(t * 1.3) * 3 * a} 0 ${-book.h / 2})`;
        return `translate(${Math.sin(t * 1.1) * 10 * a} ${-Math.abs(Math.sin(t * 2.4)) * 22 * a}) rotate(${Math.sin(t * 2.4) * 2.5 * a}) scale(${1 - Math.cos(t * 4.8) * 0.012 * a} ${1 + Math.cos(t * 4.8) * 0.018 * a})`;
      });
    }
    /** 마음대로 그린 그림: 떨어져 있는 것끼리 따로 움직인다. 위쪽은 떠다니고, 아래쪽은 폴짝이거나 살랑거린다. */
    function dance(world) {
      backdrop(world, look.bg, { ky: 1.53 });
      const all = seat(el('g', {}, world), (t) => fitIn(w, h, t ? [32, 140, 680, 740] : [93, 100, 947, 536]));
      if (standing) put(all, standing).dataset.role = 'beside';
      const some = gather(strokes);
      for (const [i, s] of some.entries()) {
        const g = put(all, underlay(s.strokes, 13) + bake(s.strokes)), cx = (s.x1 + s.x2) / 2, cy = (s.y1 + s.y2) / 2, bw = s.x2 - s.x1, bh = s.y2 - s.y1, u = Math.min(1, 9 / some.length + 0.3);
        const f = (t, v, p = i) => Math.sin(t * v + p * 1.3);
        const squash = (t) => `translate(${cx} ${s.y2}) scale(${1 + f(t, 3) * 0.025} ${1 - f(t, 3) * 0.04}) translate(${-cx} ${-s.y2})`;
        live(g, 1, bw > w * 0.55 ? squash
          : cy < h * 0.42 ? (t) => `translate(${f(t, 0.8) * 24 * u} ${f(t, 1.6) * 12 * u}) rotate(${Math.max(bw, bh) < 1.4 * Math.min(bw, bh) ? t * 12 : f(t, 1.4) * 8} ${cx} ${cy})`
          : bh > bw * 1.25 && bw < 110 ? (t) => `rotate(${f(t, 2.4) * 10} ${cx} ${s.y2})`
          : bw > 170 || bh > 230 ? squash
          : (t) => `translate(${f(t, 1.2) * 46 * u} ${-Math.abs(f(t, 4)) * 30 * u}) rotate(${f(t, 4) * 7} ${cx} ${s.y2})`);
      }
    }
    /** 보고 그린 친구: 그린 그대로 오려져 숲이나 바다로 놀러 간다. */
    function comeAlive(world) {
      const { place, move: how, tail, x, y, k } = model, home = ART.homes[place];
      backdrop(world, (home ?? places[place]).bg, { ky: 1.53 });
      if (place === 'winter') weather(world, 'snow', 26, view);
      const wide = (p) => [(p[0] - x) / k, (p[1] - y) / k], help = settings.draw > 0;
      const [bx, by, bw, bh] = help ? [model.box.x * k + x, model.box.y * k + y, model.box.width * k, model.box.height * k] : (() => { const b = ink.getBBox(); return [b.x, b.y, b.width, b.height]; })();
      const cx = bx + bw / 2, foot = by + bh, swim = how !== 'walk';
      // 꼬리 쪽에 그린 선은 꼬리와 함께 흔들린다. 몸에서 이어 그렸으면 떼지 않는다
      const share = (s) => { const q = dense(s, 8).map(wide); return q.filter(([a, b]) => a > tail[0] && b > tail[1] && a < tail[2] && b < tail[3]).length / q.length; };
      const shares = help && tail ? strokes.map(share) : [], split = shares.some((v) => v > 0.75) && shares.every((v) => v > 0.75 || v < 0.3);
      if (!swim) { // 구경 나온 친구들과 그림자
        const pals = shuffle({ forest: ['squirrel', 'hedgehog', 'mouse'], farm: ['sheep', 'hen', 'cow'], winter: ['seal', 'reindeer', 'hare'] }[place]).slice(0, 2);
        pals.forEach((who, i) => { const q = put(seat(el('g', {}, world), (t) => (t ? [i ? 516 : 104, 984, 1] : [i ? 1040 : 916, 596 + i * 24, 1])), home.cast[who][0]); live(q, 1, (t) => `translate(0 ${-Math.abs(Math.sin(t * 3 + i)) * 12})`); });
      }
      const spot = seat(el('g', {}, world), (t) => { const s = Math.min((t ? 440 : 380) / bh, (t ? 560 : 520) / bw); return [t ? 372 : swim ? 566 : 470, swim ? (t ? 520 : 350) + (bh * s) / 2 : t ? 880 : 616, s]; });
      const shade = swim ? null : put(spot, `<ellipse rx="${bw * 0.36}" ry="13" fill="#40544c" opacity=".2"/>`);
      const fig = el('g', {}, spot), frame = put(fig, '', -cx, -foot), back = el('g', {}, frame), body = el('g', {}, frame);
      const shapes = help ? flat(body, model.art) : [], solid = shapes.filter(({ n }) => n.getAttribute('fill') !== 'none');
      const inTail = ({ mid: a }) => split && a[0] > tail[0] && a[1] > tail[1] && a[0] < tail[2] && a[1] < tail[3];
      for (const [g, mine] of [[back, true], [body, false]]) {
        const sil = put(g, '', x, y, k); sil.dataset.role = 'paper'; const own = strokes.filter((_, i) => (split && shares[i] > 0.75) === mine);
        for (const s of solid) if (inTail(s) === mine) { const q = alone(s.n); for (const [a, v] of Object.entries({ fill: CUT, stroke: CUT, 'stroke-width': 16 / k / s.size, 'stroke-linejoin': 'round' })) q.setAttribute(a, v); sil.append(q); }
        put(g, underlay(own, 14) + bake(own));
      }
      // 눈을 안 그렸으면 눈만 붙여 준다
      const face = put(body, '', x, y, k), seen = strokes.flatMap((s) => dense(s, 6).map(wide));
      for (const { n, mid: a, r } of shapes) if (n.getAttribute('fill') === DARK && !seen.some((q) => Math.hypot(q[0] - a[0], q[1] - a[1]) < Math.max(9, r * 1.8))) face.append(n);
      if (help && models[name].inked) put(body, models[name].inked, x, y, k).setAttribute('opacity', 0.7); // 도감 친구는 선 그림도 남겨 누구인지 알아보게 한다
      const s0 = () => spot.pos.k;
      live(fig, 1.5, (t) => {
        const come = Math.min(1, t / 3), far = (1 - come) * 760 / s0();
        if (how === 'fly') return `translate(${Math.sin(t * 1.1) * 40} ${-far * 0.8 + Math.sin(t * 2.6) * 18}) rotate(${Math.sin(t * 2.6) * 5} 0 ${-bh / 2})`;
        if (swim) return `translate(${far - Math.sin(t * 0.7) * 26} ${Math.sin(t * 2) * 16}) rotate(${Math.sin(t * 2 + 1) * 5} 0 ${-bh / 2})`;
        const step = come < 1 ? Math.abs(Math.sin(t * 6)) : Math.max(0, Math.sin((t - 3) * 3.4)) * 0.8;
        shade.setAttribute('transform', `translate(${-far} 6) scale(${1 - step * 0.18})`);
        return `translate(${-far} ${-step * 26}) rotate(${come < 1 ? Math.sin(t * 6) * 3 : 0})`;
      });
      if (split) { const [px, py] = [tail[4] * k + x, tail[5] * k + y]; everyFrame(back, (t) => back.setAttribute('transform', `rotate(${Math.sin(t * 7) * 10} ${px} ${py})`)); }
      if (place === 'sea') {
        const drops = Array.from({ length: 9 }, (_, i) => put(world, `<circle r="${5 + (i % 3) * 4}" fill="none" stroke="#e6f1f1" stroke-width="3"/>`));
        drops.forEach((n) => n.setAttribute('pointer-events', 'none'));
        everyFrame(world, (t) => drops.forEach((n, i) => { const r = (t * 0.16 + i * 0.137) % 1; n.setAttribute('transform', `translate(${((i * 0.618) % 1) * view.W + Math.sin(t * 2 + i) * 9} ${view.H * (0.9 - 0.75 * r)})`); n.setAttribute('opacity', 1 - r); }));
      }
    }
  }
}
