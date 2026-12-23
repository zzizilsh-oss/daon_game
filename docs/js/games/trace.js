// 한붓그리기: 점을 차례로 이어 그림을 깨우거나, 갈림길을 한 번씩 모두 지나거나, 글자를 획순대로 따라 쓴다.
import { ART } from '../art.js';
import { put, el, move, text, fade, wiggle, wait, touchable, onTap, everyFrame, pick, settings, sound, say, line, nextTheme, backdrop, seat, settle, adapt, either, local, view, INK } from '../core.js';
import { app, chrome, playRounds } from '../ui.js';
import { SAY, WAYS, dotsStart, dotsMore, dotsDone, forksDone, stroke, glyphDone } from '../lines.js';
import { stories } from '../stories.js';
import { josa, sino } from '../korean.js';

const REACH = 62; // 손가락이 선에서 이만큼 벗어나도 따라오는 것으로 본다
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const pathOf = (pts) => 'M' + pts.map((p) => `${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join('L');

/** 무대 아래쪽 말풍선. 돌려준 함수로 말을 바꾼다. */
function caption(layer) {
  const g = put(layer, '');
  either(g, '<rect x="196" y="662" width="740" height="66" rx="26" fill="#8a7462"/><rect x="196" y="656" width="740" height="66" rx="26" fill="#fbf7ea"/>', '<rect x="42" y="1016" width="660" height="86" rx="30" fill="#8a7462"/><rect x="42" y="1010" width="660" height="86" rx="30" fill="#fbf7ea"/>');
  const t = text(g, '', 0, 0, 29);
  const fit = (tall) => { // 세로에서는 크게 쓰되 긴 말은 칸에 맞게 줄인다
    const size = tall ? Math.min(33, 25 * 33 / Math.max(1, t.textContent.length)) : 29;
    for (const [a, v] of Object.entries(tall ? { x: 372, y: 1065, 'font-size': size } : { x: 566, y: 699, 'font-size': size })) t.setAttribute(a, v);
  };
  adapt(g, fit);
  g.setAttribute('pointer-events', 'none');
  return (str) => { t.textContent = str; fit(view.tall); };
}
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
  touchable(pad, { enabled, tap: tap && ((p) => tap(p && at(p))), start: (p) => { last = at(p); down?.(last); }, move: (p) => go(at(p)) });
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
/** 숫자를 길에서도 다른 숫자에서도 먼 쪽에 놓는다. */
function labelSpots(pts, idx) {
  const placed = [], n = pts.length - 1;
  return idx.map((j) => {
    const a = pts[(j - 4 + n) % n], b = pts[(j + 4) % n], d = dist(a, b) || 1, out = Math.atan2(-(b.x - a.x) / d, (b.y - a.y) / d);
    const spots = [0, 0.6, -0.6, 1.2, -1.2, Math.PI, 2.5, -2.5].map((t) => ({ x: pts[j].x + Math.cos(out + t) * 40, y: pts[j].y + Math.sin(out + t) * 40 }));
    const room = (q) => Math.min(...placed.map((l) => dist(l, q)), ...pts.map((l) => dist(l, q) * 1.15));
    const best = spots.find((q) => room(q) >= 36) ?? spots.reduce((x, y) => (room(y) > room(x) ? y : x));
    placed.push(best);
    return best;
  });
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
function dots(layer, sky, finish) {
  const name = nextTheme('trace-picture', ART.trace.pictures), { path, at, art } = ART.trace.pictures[name], count = settings.trace;
  const pts = Array.from({ length: path.length / 2 }, (_, i) => ({ x: path[i * 2], y: path[i * 2 + 1] }));
  pts.push(pts[0]);
  const stops = Array.from({ length: count }, (_, i) => Math.round((i * (pts.length - 1)) / count)), marks = labelSpots(pts, stops);
  const board = easel(layer, pts), guide = put(board, line(pathOf(pts), sky.dim, 4, 'stroke-dasharray="1 13" opacity=".85"')), lines = glow(board, sky.ink), ring = pulse(board, sky.ink);
  const nodes = stops.map((j) => { const n = put(board, sky.dot, pts[j].x, pts[j].y); n.style.color = sky.idle; return n; });
  const labels = stops.map((_, i) => text(board, i + 1, marks[i].x, marks[i].y + 10, count > 10 ? 28 : 34, sky.num));
  const tell = caption(layer);
  let reached = -1, spoke = 0, over = false;
  const point = (i) => { const j = i < count ? stops[i] : 0; move(ring, pts[j].x, pts[j].y); };
  const reach = (i) => {
    reached = i;
    if (i < count) { nodes[i].style.color = sky.ink; labels[i].setAttribute('fill', sky.ink); }
    point(i + 1);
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
    ring.remove(); sound.good();
    const pic = put(board, art, ...at); board.insertBefore(pic, lines[0].parentNode); pic.setAttribute('pointer-events', 'none');
    labels.forEach((l) => fade(l, 1, 0, 400)); guide.remove();
    await fade(pic, 0, 1, 900);
    const hello = dotsDone(name, sky);
    tell(hello); say(hello);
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
const SIDE = 400, LEFT = 366.5, TOP = 172, PALE = { night: '#5d7088', beach: '#cdbb92', snow: '#c3d1d8' };
const ways = (pts) => (pts.every((p) => Math.abs(p.y - pts[0].y) < 6) ? WAYS[0] : pts.every((p) => Math.abs(p.x - pts[0].x) < 6) ? WAYS[1] : WAYS[2]);
function letters(layer, sky, skyName, mode, finish) {
  const pool = Object.fromEntries(Object.keys(ART.trace.strokes).filter((ch) => /\d/.test(ch) === (mode === 'number')).map((ch) => [ch, 1]));
  const ch = nextTheme(`trace-${mode}`, pool), strokes = ART.trace.strokes[ch];
  const board = seat(el('g', {}, layer), (t) => (t ? [-477.75, -28, 1.5] : [0, 0, 1]));
  const k = SIDE / 100, sheet = put(board, '', LEFT, TOP, k);
  sheet.innerHTML = strokes.map((d) => line(d, PALE[skyName], 74 / k)).join('') + strokes.map((d) => `<g data-guide>${line(d, '#fff', 0.8, 'stroke-dasharray=".6 2.4" opacity=".95"')}</g>`).join('');
  const guides = [...sheet.querySelectorAll('[data-guide]')];
  const tracks = guides.map(({ firstChild: s }) => { const L = s.getTotalLength(), n = Math.max(12, Math.round((L * k) / 8)); return Array.from({ length: n + 1 }, (_, i) => { const q = s.getPointAtLength((L * i) / n); return { x: LEFT + q.x * k, y: TOP + q.y * k }; }); });
  const done = el('g', {}, board), ink = put(board, line('', sky.ink, 53)).firstChild, tags = el('g', { 'pointer-events': 'none' }, board);
  const tell = caption(layer);
  let now = 0, walk, over = false;
  const badge = (i) => { // 시작하는 곳의 숫자. 획이 같은 곳에서 시작하면 조금 안쪽에 둔다.
    const t = tracks[i], crowd = tracks.some((q, j) => j !== i && dist(q[0], t[0]) < 40), p = t[crowd ? Math.min(8, t.length - 1) : 0], live = i === now;
    const b = put(tags, `<circle r="28" fill="${live ? '#5f7f6c' : i < now ? sky.ink : '#fbf7ea'}" stroke="${live ? '#fbf7ea' : '#8a7462'}" stroke-width="3"/>`, p.x, p.y);
    text(b, i + 1, 0, 12, 34, i <= now ? '#fbf7ea' : '#8a7462');
    if (live) everyFrame(b, (s) => move(b, p.x, p.y, 1 + 0.07 * Math.sin(s * 3)));
  };
  const begin = (loud) => {
    tags.replaceChildren(); tracks.forEach((_, i) => i !== now && badge(i)); badge(now);
    guides.forEach((g, i) => g.setAttribute('opacity', i === now ? 1 : i < now ? 0 : 0.35));
    walk = follower(tracks[now], () => { ink.setAttribute('d', pathOf(tracks[now].slice(0, walk.at + 1))); if (walk.done) next(); });
    const lines = [stroke(ch, now, strokes.length), ways(tracks[now])];
    tell(lines.join(' ')); if (loud) say(...lines);
  };
  const next = async () => {
    sound.soft();
    done.insertAdjacentHTML('beforeend', line(pathOf(tracks[now]), sky.ink, 53)); ink.setAttribute('d', '');
    now += 1;
    if (now < strokes.length) begin(true); else { over = true; end(); }
  };
  const end = async () => {
    sound.good(); tags.remove(); guides.forEach((g) => g.remove());
    const whole = el('g', {}, board); whole.append(sheet, done); board.insertBefore(whole, ink.parentNode); move(whole, 0, 0);
    // 글자를 왼쪽(세로에서는 위쪽)으로 옮기고 그 옆에 낱말 그림을 놓는다
    await settle(whole, 800, (t) => (t ? [215, 21, 0.62] : [-145, 67, 0.82]));
    const right = seat(el('g', {}, layer), (t) => (t ? [-497, 306, 1.1] : [0, 0, 1]));
    if (mode === 'number') {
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
  begin(true);
}

const MODES = [['picture', '그림'], ['hangul', '한글'], ['number', '숫자']];
function choose(root) {
  const layer = el('g', { opacity: 0 }, root), { skies, pictures, strokes } = ART.trace;
  backdrop(layer, ART.bg.meadow, { ky: 1.53 }); chrome(layer);
  const title = seat(put(layer, ''), (t) => (t ? [372, 152, 0.95] : [566.5, 166, 1]));
  text(title, SAY.draw, 0, 0, 40);
  const glyph = (ch, n) => `<g transform="translate(-64 -69) scale(1.28)">${strokes[ch].map((d) => line(d, '#cdbb92', 23)).join('')}${strokes[ch].slice(0, n).map((d) => line(d, '#c97f5f', 16)).join('')}${strokes[ch].slice(n).map((d) => line(d, '#fff', 2, 'stroke-dasharray="1 6"')).join('')}</g>`;
  const whale = pictures['고래'].path;
  const art = { picture: `<rect x="-126" y="-115" width="252" height="230" rx="28" fill="#46586f"/><g transform="scale(.36) translate(-566.5 -370)">${line(`M${whale.join(' ')}Z`, '#f3d58c', 14)}<g color="#f3d58c">${Array.from({ length: 12 }, (_, i) => `<g transform="translate(${whale[i * 50]} ${whale[i * 50 + 1]}) scale(1.8)">${skies.night.dot}</g>`).join('')}</g></g>`, hangul: `<rect x="-126" y="-115" width="252" height="230" rx="28" fill="#e2d3b0"/>${glyph('ㅂ', 2)}`, number: `<rect x="-126" y="-115" width="252" height="230" rx="28" fill="#e2d3b0"/>${glyph('5', 1)}` };
  return new Promise((go) => {
    let picked = false;
    MODES.forEach(([mode, label], i) => {
      const b = put(layer, `<rect x="-150" y="-131" width="300" height="346" rx="40" fill="#93ab90"/><rect x="-150" y="-139" width="300" height="346" rx="40" fill="#f1eadb"/>${art[mode]}`);
      seat(b, (t) => (t ? [372, 306 + i * 290, 0.82] : [240 + i * 326.5, 345, 1]));
      text(b, label, 0, 175, 42);
      b.dataset.mode = mode;
      onTap(b, async () => { picked = true; sound.soft(); await fade(layer, 1, 0, 300); layer.remove(); go(mode); }, () => !picked);
    });
    fade(layer, 0, 1); say(SAY.draw);
  });
}
export async function start(root) {
  const mode = await choose(root), first = nextTheme('trace', ART.trace.skies);
  playRounds(root, mode === 'picture' ? 3 : 4, (layer, round) => new Promise((finish) => {
    const name = round ? nextTheme('trace', ART.trace.skies) : first, sky = ART.trace.skies[name];
    backdrop(layer, sky.bg, { ky: 1.53 });
    if (mode === 'picture') (settings.trace === 30 ? forks : dots)(layer, sky, finish); else letters(layer, sky, name, mode, finish);
    chrome(layer, sky.chrome); // 단추가 손가락 받는 판보다 위에 있어야 눌린다
  }), stories.trace(first, mode, settings.trace === 30));
}
