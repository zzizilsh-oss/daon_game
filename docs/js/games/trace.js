// 한붓그리기: 점을 차례로 이어 그림을 깨우거나, 갈림길을 한 번씩 모두 지나거나, 글자를 획순대로 따라 쓴다.
import { ART } from '../art.js';
import { put, el, move, text, fade, wiggle, wait, touchable, onTap, everyFrame, pick, settings, sound, say, line, nextTheme, backdrop, seat, settle, adapt, either, local, view, INK } from '../core.js';
import { app, chrome, playRounds, caption, chooser } from '../ui.js';
import { SAY, WAYS, TEENS, dotsStart, dotsMore, dotsDone, forksDone, stroke, glyphDone, teenStart } from '../lines.js';
import { palPicture, nameOf } from '../pals.js';
import { stories } from '../stories.js';
import { josa, sino } from '../korean.js';
import { train } from './train.js';
import { looksOf, into, numeral } from '../blocks.js';
import { letterLook } from '../letters.js';

const REACH = 62; // 손가락이 선에서 이만큼 벗어나도 따라오는 것으로 본다
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const pathOf = (pts) => 'M' + pts.map((p) => `${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join('L');

/** 그림이 놓이는 판. 세로에서는 그림을 화면 가운데에 되도록 크게 맞춘다. */
function easel(layer, pts, { w = 580, h = 760, y = 545, max = 1.35 } = {}) {
  const xs = pts.map((p) => p.x), ys = pts.map((p) => p.y), [x1, x2, y1, y2] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const k = Math.min(w / (x2 - x1), h / (y2 - y1), max);
  return seat(el('g', {}, layer), (t) => (t ? [372 - ((x1 + x2) / 2) * k, y - ((y1 + y2) / 2) * k, k] : [0, 0, 1]));
}
const onStage = (board, p) => ({ x: board.pos.x + p.x * board.pos.k, y: board.pos.y + p.y * board.pos.k });
/** 화면 전체로 손가락을 받는다. 받은 자리는 판 안의 점으로 바꿔 돌려준다. 빨리 움직여도 지나간 길을 촘촘히 돌려준다. */
function pencil(layer, board, { down, move: moved, tap, enabled }) {
  let last = null;
  const pad = el('rect', { x: 0, y: 100, fill: 'transparent' }, layer);
  adapt(pad, (t) => { pad.setAttribute('width', t ? 744 : 1133); pad.setAttribute('height', t ? 900 : 550); });
  const go = (p) => { const n = Math.max(1, Math.ceil(dist(last, p) / 9)), a = last; for (let i = 1; i <= n; i++) moved({ x: a.x + ((p.x - a.x) * i) / n, y: a.y + ((p.y - a.y) * i) / n }); last = p; };
  const at = (p) => local(board, p);
  touchable(pad, { pad: true, enabled, tap: tap && ((p) => tap(p && at(p))), start: (p) => { last = at(p); down?.(last); }, move: (p) => go(at(p)) });
  return pad;
}
/** 길 하나를 손가락으로 따라간다. 떼었다가 다시 대면 멈춘 곳에서 이어진다. */
export function follower(pts, onStep) {
  let at = 0, held = false;
  const len = [0];
  for (let i = 1; i < pts.length; i++) len.push(len[i - 1] + dist(pts[i - 1], pts[i]));
  return {
    get at() { return at; }, get tip() { return pts[at]; }, get done() { return at === pts.length - 1; },
    grab(p) { held = dist(p, pts[at]) < REACH + 14; },
    to(p) {
      if (this.done) return;
      if (!held) { if (dist(p, pts[at]) >= REACH - 14) return; held = true; }
      // 바로 앞쪽 길에서만 찾으므로 건너뛰거나 거꾸로 갈 수 없다
      let best = at, near = dist(p, pts[at]);
      for (let i = at + 1; i < pts.length && len[i] - len[at] < 64; i++) { const d = dist(p, pts[i]); if (d <= near) { near = d; best = i; } }
      if (near > REACH) { held = false; return; }
      if (len.at(-1) - len[best] < 14 && dist(p, pts.at(-1)) < 34) best = pts.length - 1;
      if (best !== at) { at = best; onStep(at); }
    },
  };
}
/** 점과 숫자의 자리. 점은 고르게 두되 겹치는 곳에서는 길을 따라 조금씩 떨어뜨리고, 숫자는 언제나 제 점에 가장 가깝게 놓는다. */
export function layDots(pts, count) {
  const n = pts.length - 1, step = n / count, even = Array.from({ length: count }, (_, i) => Math.round(i * step)), stops = [...even];
  const crowd = (i, j) => stops.reduce((c, s, k) => { const gap = k === i ? 54 : dist(pts[j], pts[s]); return gap < 54 ? c + (54 - gap) ** 2 : c; }, ((j - even[i]) / step) ** 2 * 60);
  for (let round = 0; round < 12; round++) for (let i = 1; i < count; i++) {
    const low = Math.max(stops[i - 1] + 3, Math.round(even[i] - step * 0.75)), high = Math.min((stops[i + 1] ?? n) - 3, even[i] + step * 0.75);
    let best = stops[i], least = crowd(i, best);
    for (let j = low; j <= high; j++) { const c = crowd(i, j); if (c < least - 1e-6) { least = c; best = j; } }
    stops[i] = best;
  }
  const around = stops.map((j) => [34, 38, 44].flatMap((far) => Array.from({ length: 24 }, (_, a) => ({ x: pts[j].x + Math.cos((a * Math.PI) / 12) * far, y: pts[j].y + Math.sin((a * Math.PI) / 12) * far, far }))));
  const marks = around.map((spots) => spots[0]);
  const cost = (i, q) => {
    let c = (q.far - 34) * 2, near = Infinity;
    stops.forEach((s, k) => { const d = dist(q, pts[s]); if (k !== i && d < q.far + 16) c += (q.far + 16 - d) ** 2 * 3; }); // 다른 점보다 제 점에 가깝게
    marks.forEach((m, k) => { const dx = Math.abs(m.x - q.x), dy = Math.abs(m.y - q.y); if (k !== i && dx < 40 && dy < 30) c += (40 - dx) * (30 - dy) * 2; });
    for (const p of pts) near = Math.min(near, dist(p, q));
    return c + (near < 27 ? (27 - near) ** 2 * 3 : 0) + (q.y < 118 ? (118 - q.y) ** 2 : 0);
  };
  for (let round = 0; round < 10; round++) around.forEach((spots, i) => { marks[i] = spots.reduce((a, q) => (cost(i, q) < cost(i, a) ? q : a)); });
  return { stops, marks };
}
const pulse = (layer, ink, r = 29) => {
  const ring = put(layer, `<circle r="${r}" fill="none" stroke="${ink}" stroke-width="5" opacity=".8"/>`);
  ring.setAttribute('pointer-events', 'none');
  everyFrame(ring, (t) => ring.pos && move(ring, ring.pos.x, ring.pos.y, 1 + 0.09 * Math.sin(t * 3)));
  return ring;
};
const glow = (layer, ink) => [line('', ink, 24, 'opacity=".22"'), line('', ink, 10)].map((s) => put(layer, s).firstChild);
const draw = (lines, pts) => lines.forEach((l) => l.setAttribute('d', pts.length > 1 ? pathOf(pts) : ''));

// ---------- 그림: 점 차례로 잇기 ----------
function dots(layer, sky, finish, guest) {
  const name = guest?.name ?? nextTheme('trace-picture', ART.trace.pictures), { path, at, art } = guest ?? ART.trace.pictures[name], count = settings.trace;
  const pts = Array.from({ length: path.length / 2 }, (_, i) => ({ x: path[i * 2], y: path[i * 2 + 1] }));
  pts.push(pts[0]);
  const { stops, marks } = layDots(pts, count);
  const board = easel(layer, pts), guide = put(board, line(pathOf(pts), sky.dim, 4, 'stroke-dasharray="1 13" opacity=".85"')), lines = glow(board, sky.ink), ring = pulse(board, sky.ink);
  const nodes = stops.map((j) => { const n = put(board, sky.dot, pts[j].x, pts[j].y, count > 10 ? 0.9 : 1); n.style.color = sky.idle; return n; });
  const labels = stops.map((_, i) => text(board, i + 1, marks[i].x, marks[i].y + 10, count > 10 ? 27 : 34, sky.num));
  const tell = caption(layer);
  let reached = -1, spoke = 0, over = false;
  // 넣은 그림이 있으면 다음에 이을 숫자의 친구가 구석에서 알려 준다. 점 옆은 좁아서 숫자를 그대로 둔다
  const helper = seat(el('g', {}, layer), (t) => (t ? [660, 955] : [1035, 610]));
  const invite = (n) => { helper.replaceChildren(); if (looksOf(n).length) { const g = el('g', {}, helper), small = numeral(g, n, [150, 180]); adapt(small, (t) => move(small, 0, 0, t ? 0.55 : 1)); wiggle(helper, 4); } };
  const point = (i) => { const j = i < count ? stops[i] : 0; move(ring, pts[j].x, pts[j].y); };
  const reach = (i) => {
    reached = i;
    if (i < count) { nodes[i].style.color = sky.ink; labels[i].setAttribute('fill', sky.ink); }
    point(i + 1); invite(i + 1 < count ? i + 2 : 1);
    tell(i + 1 < count ? `${i + 1} 다음은 ${i + 2}!` : `${count}까지 왔네. 이제 1로 돌아가자!`);
    if (!i) return;
    sound.soft();
    // 빨리 그리면 말이 밀리지 않게 숫자를 건너뛰며 읽는다
    if (performance.now() - spoke > 700 && i < count) { spoke = performance.now(); say(sino(i + 1)); }
  };
  const walk = follower(pts, (j) => {
    draw(lines, pts.slice(0, j + 1));
    while (reached + 1 < count && stops[reached + 1] <= j) reach(reached + 1);
    if (walk.done && !over) { over = true; end(); }
  });
  const end = async () => {
    ring.remove(); helper.remove(); sound.good();
    const pic = put(board, art, ...at); board.insertBefore(pic, lines[0].parentNode); pic.setAttribute('pointer-events', 'none');
    labels.forEach((l) => fade(l, 1, 0, 400)); guide.remove();
    await fade(pic, 0, 1, 900);
    const hello = dotsDone(name, sky);
    tell(hello); say(...(guest ? [...nameOf(guest.pal), dotsDone('친구', sky)] : [hello]));
    await wiggle(pic, 3);
    await wait(layer, 1500);
    finish();
  };
  pencil(layer, board, { down: (p) => walk.grab(p), move: (p) => walk.to(p), enabled: () => !over, tap: () => { wiggle(nodes[Math.max(reached, 0)], 14); say(dotsMore(Math.max(reached, 0) + 1)); } });
  layer.way = () => pts.map((p) => onStage(board, p));
  reach(0);
  tell(`${josa(sky.point, '을', '를')} 1부터 차례대로 이어 줘!`);
  say(dotsStart(sky));
}

// ---------- 갈림길: 모든 길을 한 번씩 ----------
function forks(layer, sky, finish) {
  const name = nextTheme('trace-shape', ART.trace.shapes), shape = ART.trace.shapes[name], first = pick([...shape.start]);
  const V = Object.fromEntries(Object.entries(shape.points).map(([k, [x, y]]) => [k, { x, y }]));
  const key = (a, b) => [a, b].sort().join('');
  const all = shape.edges.map(([a, b]) => key(a, b)), way = [first];
  const used = () => new Set(way.slice(1).map((v, i) => key(way[i], v)));
  const board = easel(layer, Object.values(V), { h: 640, y: 510 }), face = put(board, shape.fills.map(([vs, fill]) => `<polygon points="${[...vs].map((v) => `${V[v].x},${V[v].y}`).join(' ')}" fill="${fill}"/>`).join(''));
  face.setAttribute('opacity', 0);
  put(board, shape.edges.map(([a, b]) => line(pathOf([V[a], V[b]]), sky.dim, 5, 'stroke-dasharray="1 14"')).join(''));
  const lines = glow(board, sky.ink), ring = pulse(board, sky.ink, 36);
  const nodes = Object.fromEntries(Object.entries(V).map(([k, p]) => { const n = put(board, sky.dot, p.x, p.y, 1.3); n.style.color = sky.idle; return [k, n]; }));
  const high = V[first].y < 200, start = text(board, '시작', V[first].x + (high ? 78 : 0), V[first].y + (high ? 0 : V[first].y > 370 ? 62 : -46), 28, sky.num);
  const tell = caption(layer);
  let over = false, held = false;
  const paint = (tip) => {
    draw(lines, [...way.map((v) => V[v]), ...(tip ? [tip] : [])]);
    for (const [k, n] of Object.entries(nodes)) n.style.color = way.includes(k) ? sky.ink : sky.idle;
    move(ring, V[way.at(-1)].x, V[way.at(-1)].y);
  };
  const exits = () => { const u = used(), v = way.at(-1); return Object.keys(V).filter((w) => all.includes(key(v, w)) && !u.has(key(v, w))); };
  /** 지금 점에서 손가락 쪽으로 난 길 위의 자리 */
  const along = (p, w) => {
    const a = V[way.at(-1)], b = V[w], L = dist(a, b), t = Math.max(0, Math.min(1, ((p.x - a.x) * (b.x - a.x) + (p.y - a.y) * (b.y - a.y)) / L ** 2));
    const spot = { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t };
    return { w, spot, off: dist(p, spot), gone: t * L };
  };
  const goal = '같은 길은 한 번만! 모든 길을 지나가 봐.';
  const undo = seat(put(layer, '<circle r="50" fill="transparent"/><circle cy="4" r="38" fill="#4a6656"/><circle r="38" fill="#5f7f6c"/>' + line('M-8 -18L-20 -6L-8 6M-19 -6H6a11 11 0 0 1 0 22H-8', '#fbf8ee', 5.5)), (t) => (t ? [660, 940] : [1030, 690]));
  undo.dataset.role = 'undo';
  const back = () => { if (way.length < 2) return; way.pop(); held = false; paint(); sound.soft(); tell(goal); };
  const arrive = async (w) => {
    way.push(w); start.setAttribute('opacity', 0); paint(); sound.soft();
    if (used().size === all.length) {
      over = true; ring.remove(); undo.remove(); sound.good();
      await fade(face, 0, 1, 900);
      const hello = forksDone(name);
      tell(hello); say(hello);
      await wait(layer, 2400);
      finish();
    } else if (!exits().length) {
      tell(SAY.stuck); say(SAY.stuck); wiggle(undo, 12);
    }
  };
  const pad = pencil(layer, board, {
    enabled: () => !over,
    down: (p) => { held = dist(p, V[way.at(-1)]) < 80; if (!held) wiggle(nodes[way.at(-1)], 14); },
    move: (p) => {
      if (over || !held) return;
      const best = exits().map((w) => along(p, w)).filter((q) => q.off < 48 && q.gone > 26).sort((x, y) => x.off - y.off)[0];
      if (best && dist(p, V[best.w]) < 34) arrive(best.w); else paint(best?.spot);
    },
    tap: (p) => { const w = exits().find((v) => dist(p, V[v]) < 44); if (w) arrive(w); else wiggle(nodes[way.at(-1)], 14); }, // 이웃한 점을 톡 눌러도 이어진다
  });
  onTap(undo, back, () => !over);
  layer.append(undo); pad.dataset.role = 'pad';
  layer.puzzle = { get points() { return Object.fromEntries(Object.entries(V).map(([k, p]) => [k, onStage(board, p)])); }, edges: all, first };
  paint(); tell(goal); say(SAY.forks);
}

// ---------- 글자: 획순대로 따라 쓰기 ----------
// 두 자리 숫자는 두 글자를 나란히 놓고 앞 글자부터 쓴다
const PALE = { night: '#5d7088', beach: '#cdbb92', snow: '#c3d1d8' };
const ways = (pts) => (pts.every((p) => Math.abs(p.y - pts[0].y) < 6) ? WAYS[0] : pts.every((p) => Math.abs(p.x - pts[0].x) < 6) ? WAYS[1] : WAYS[2]);
function letters(layer, sky, skyName, mode, finish) {
  const pool = mode === 'teen' ? TEENS : Object.keys(ART.trace.strokes).filter((c) => /\d/.test(c) === (mode === 'number'));
  const ch = nextTheme(`trace-${mode}`, Object.fromEntries(pool.map((c) => [c, 1]))), teen = mode === 'teen';
  const [LEFT, TOP, k] = teen ? [236, 168, 3.7] : [366.5, 172, 4];
  const steps = [...ch].flatMap((c, at) => ART.trace.strokes[c].map((d, i, all) => ({ d, dx: at * 86, say: stroke(c, i, all.length) })));
  const board = seat(el('g', {}, layer), (t) => (t ? (teen ? [-192, 162, 1] : [-477.75, -28, 1.5]) : [0, 0, 1])), sheet = put(board, '', LEFT, TOP, k);
  sheet.innerHTML = steps.map(({ d, dx }) => line(d, PALE[skyName], (teen ? 70 : 74) / k, `transform="translate(${dx} 0)"`)).join('') + steps.map(({ d }) => `<g data-guide>${line(d, '#fff', 0.8, 'stroke-dasharray=".6 2.4" opacity=".95"')}</g>`).join('');
  const guides = [...sheet.querySelectorAll('[data-guide]')];
  const tracks = guides.map(({ firstChild: s }, j) => { const L = s.getTotalLength(), n = Math.max(12, Math.round((L * k) / 8)); return Array.from({ length: n + 1 }, (_, i) => { const q = s.getPointAtLength((L * i) / n); return { x: LEFT + (q.x + steps[j].dx) * k, y: TOP + q.y * k }; }); });
  guides.forEach((g, j) => g.setAttribute('transform', `translate(${steps[j].dx} 0)`));
  const done = el('g', {}, board), ink = put(board, line('', sky.ink, 53)).firstChild, tags = el('g', { 'pointer-events': 'none' }, board);
  const tell = caption(layer);
  let now = 0, walk, over = false;
  const badge = (i) => { // 시작하는 곳의 숫자. 획이 같은 곳에서 시작하면 조금 안쪽에 둔다.
    const t = tracks[i], crowd = tracks.some((q, j) => j !== i && dist(q[0], t[0]) < 40), p = t[crowd ? Math.min(8, t.length - 1) : 0], live = i === now;
    const b = put(tags, `<circle r="28" fill="${live ? '#5f7f6c' : i < now ? sky.ink : '#fbf7ea'}" stroke="${live ? '#fbf7ea' : '#8a7462'}" stroke-width="3"/>`, p.x, p.y);
    numeral(b, i + 1, [44, 50], (g) => text(g, i + 1, 0, 12, 34, i <= now ? '#fbf7ea' : '#8a7462'));
    if (live) everyFrame(b, (s) => move(b, p.x, p.y, 1 + 0.07 * Math.sin(s * 3)));
  };
  const begin = (loud, hello = []) => {
    tags.replaceChildren(); tracks.forEach((_, i) => i !== now && badge(i)); badge(now);
    guides.forEach((g, i) => g.setAttribute('opacity', i === now ? 1 : i < now ? 0 : 0.35));
    walk = follower(tracks[now], () => { ink.setAttribute('d', pathOf(tracks[now].slice(0, walk.at + 1))); if (walk.done) next(); });
    const lines = hello.length ? hello : [steps[now].say, ways(tracks[now])];
    tell(hello.length ? `${hello[0]} ${ch[0]}부터 먼저!` : lines.join(' ')); if (loud) say(...lines);
  };
  const next = async () => {
    sound.soft();
    done.insertAdjacentHTML('beforeend', line(pathOf(tracks[now]), sky.ink, 53)); ink.setAttribute('d', '');
    now += 1;
    if (now < steps.length) begin(true); else { over = true; end(); }
  };
  const end = async () => {
    sound.good(); tags.remove(); guides.forEach((g) => g.remove());
    const whole = el('g', {}, board); whole.append(sheet, done); board.insertBefore(whole, ink.parentNode); move(whole, 0, 0);
    // 글자를 왼쪽(세로에서는 위쪽)으로 옮기고 그 옆에 낱말 그림을 놓는다
    await settle(whole, 800, (t) => (teen ? (t ? [172, -113, 0.72] : [-110, 89, 0.72]) : t ? [215, 21, 0.62] : [-145, 67, 0.82]));
    const awake = mode === 'hangul' && letterLook(whole, ch, 566.5, 372, 430, 440); // 다 쓴 글자가 그 글자 친구로 깨어난다
    if (awake) { fade(awake, 0, 1, 500); fade(sheet, 1, 0, 500); fade(done, 1, 0, 500); }
    const right = seat(el('g', {}, layer), (t) => (t && !teen ? [-497, 306, 1.1] : [0, 0, 1]));
    const photos = mode === 'hangul' ? [] : looksOf(Number(ch));
    if (photos.length) { // 어른이 넣은 그림이 있으면 그 숫자의 모든 모습이 나란히 나온다
      photos.forEach((art, i, { length }) => { const g = put(right, art), at = (t) => (t && teen ? [372 + (i - (length - 1) / 2) * (640 / length), 740, 620 / length, 380] : [(teen ? 830 : 800) + (i - (length - 1) / 2) * ((teen ? 360 : 440) / length), t ? 410 : 350, (teen ? 360 : 440) / length - 12, t ? 380 : 400]); g.dataset.photo = ch; seat(g, (t) => into(g, ...at(t))); });
    } else if (teen) { // 열 칸 친구 옆에 나머지 친구가 선다
      [10, Number(ch) - 10].forEach((n, i) => seat(put(right, ART.learn.numbers.friends[n]), (t) => (t ? [205 + i * 334, 760, 1.35] : [700 + i * 268, 470, 1.1])));
    } else if (mode === 'number') {
      const n = Number(ch);
      if (n) put(right, ART.learn.numbers.friends[n], 790, 430, n > 5 ? 1.5 : 1.7); else put(right, ART.learn.basket, 790, 400, 0.8);
    } else {
      const [word, art] = ART.trace.samples[ch];
      put(right, art, 790, 340, 2.9); text(right, word, 790, 556, 58, skyName === 'night' ? sky.num : INK);
    }
    // 긴 말은 화면에 짧게 적고 소리로 다 들려준다
    const hello = glyphDone(ch), all = hello.join(' ');
    tell(all.length > 30 ? hello[0] : all);
    fade(right, 0, 1, 500);
    await Promise.race([Promise.all([say(...hello), wait(layer, 2600)]), wait(layer, 11000)]);
    finish();
  };
  pencil(layer, board, { down: (p) => { walk.grab(p); }, move: (p) => { if (!over) walk.to(p); }, enabled: () => !over, tap: () => begin(true) });
  layer.way = () => tracks[now].map((p) => onStage(board, p)); layer.letter = ch;
  begin(true, teen ? teenStart(ch) : []);
}

function choose(root) {
  const { skies, pictures, strokes } = ART.trace, whale = pictures['고래'].path;
  const sheet = (fill, inner) => `<rect x="-126" y="-115" width="252" height="230" rx="28" fill="${fill}"/>${inner}`;
  const glyph = (ch, n) => sheet('#e2d3b0', `<g transform="translate(-64 -69) scale(1.28)">${strokes[ch].map((d) => line(d, '#cdbb92', 23)).join('')}${strokes[ch].slice(0, n).map((d) => line(d, '#c97f5f', 16)).join('')}${strokes[ch].slice(n).map((d) => line(d, '#fff', 2, 'stroke-dasharray="1 6"')).join('')}</g>`);
  return chooser(root, SAY.draw, [
    ['picture', '그림', sheet('#46586f', `<g transform="scale(.36) translate(-566.5 -370)">${line(`M${whale.join(' ')}Z`, '#f3d58c', 14)}<g color="#f3d58c">${Array.from({ length: 12 }, (_, i) => `<g transform="translate(${whale[i * 50]} ${whale[i * 50 + 1]}) scale(1.8)">${skies.night.dot}</g>`).join('')}</g></g>`)],
    ['hangul', '한글', glyph('ㅂ', 2)], ['number', '숫자', glyph('5', 1)]]);
}
const NUMBERS = ['number', 'teen', 'teen', 'train']; // '숫자'의 네 판: 0~9 쓰기, 11~20 쓰기 두 번, 숫자 기차
export async function start(root) {
  const mode = await choose(root), first = nextTheme('trace', ART.trace.skies);
  playRounds(root, mode === 'picture' ? 3 : 4, (layer, round) => new Promise((finish) => {
    const name = round ? nextTheme('trace', ART.trace.skies) : first, sky = ART.trace.skies[name];
    const kind = mode === 'number' ? NUMBERS[round] : mode;
    if (kind === 'train') { train(layer, finish); chrome(layer); return; }
    backdrop(layer, sky.bg, { ky: 1.53 });
    if (kind === 'picture' && settings.trace === 30) forks(layer, sky, finish);
    else if (kind === 'picture') dots(layer, sky, finish, round % 2 ? null : palPicture()); // 도감 친구는 첫째와 셋째 판에 나온다
    else letters(layer, sky, name, kind, finish);
    chrome(layer, sky.chrome); // 단추가 손가락 받는 판보다 위에 있어야 눌린다
  }), stories.trace(first, mode, settings.trace === 30));
}
