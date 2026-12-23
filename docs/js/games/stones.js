// 징검다리: 조각을 돌리고 놓아 이쪽 물가에서 저쪽 집까지 길을 잇는다.
import { ART } from '../art.js';
import { put, el, move, glide, wiggle, touchable, onTap, everyFrame, shuffle, rand, pick, settings, sound, say, line, nextTheme, tween } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { stories, CROSSERS } from '../stories.js';
import { josa } from '../korean.js';

export const COLS = 8, ROWS = 5;
const C = 94, X = (1133 - COLS * C) / 2, Y = 122;
const at = (x, y) => ({ x: X + C * x + C / 2, y: Y + C * y + C / 2 });
const key = (x, y) => `${x},${y}`;
const DIRS = [[1, 0], [-1, 0], [0, 1], [0, -1]];
const inside = (x, y) => x >= 0 && x < COLS && y >= 0 && y < ROWS;

/** 왼쪽 끝에서 오른쪽 끝까지, 스스로 닿지 않는 구불구불한 길을 찾는다. */
function findPath(min, max) {
  for (;;) {
    const path = [[0, rand(ROWS)]], used = new Set([key(...path[0])]);
    let steps = 0;
    const grow = () => {
      if (++steps > 3000) return false;
      const [x, y] = path.at(-1);
      if (x === COLS - 1) return path.length >= min;
      if (path.length + (COLS - 1 - x) > max) return false;
      for (const [dx, dy] of shuffle(DIRS)) {
        const nx = x + dx, ny = y + dy;
        if (!inside(nx, ny) || used.has(key(nx, ny))) continue;
        if (DIRS.filter(([a, b]) => used.has(key(nx + a, ny + b))).length > 1) continue;
        path.push([nx, ny]); used.add(key(nx, ny));
        if (grow()) return true;
        path.pop(); used.delete(key(nx, ny));
      }
      return false;
    };
    if (grow()) return path;
  }
}
const spin = (cells, r) => { let c = cells; for (let i = 0; i < r; i++) c = c.map(([x, y]) => [-y, x]); return c; };
/** 정답 길을 먼저 만들고 조각으로 자르므로 언제나 풀 수 있다. 조각 하나는 남는 조각이다. */
export function makePuzzle(count) {
  const n = count - 1;
  const [min, max] = { 3: [8, 9], 5: [12, 15], 7: [16, 20] }[n];
  const path = findPath(min, max);
  const sizes = Array(n).fill(2);
  for (let extra = path.length - 2 * n; extra > 0; extra--) sizes[pick(sizes.map((s, i) => (s === 2 ? i : -1)).filter((i) => i >= 0))] = 3;
  let from = 0;
  const pieces = sizes.map((s) => {
    const cells = path.slice(from, from + s); from += s;
    const [px, py] = cells[1];
    return { cells: cells.map(([x, y]) => [x - px, y - py]), answer: [px, py] };
  });
  pieces.push({ cells: pick([[[-1, 0], [0, 0]], [[-1, 0], [0, 0], [1, 0]], [[-1, 0], [0, 0], [0, 1]]]), answer: null });
  for (const p of pieces) { p.turn = rand(4); p.cells = spin(p.cells, p.turn); }
  const onPath = new Set(path.map((c) => key(...c)));
  const pads = [];
  for (let x = 0; x < COLS; x++) for (let y = 0; y < ROWS; y++) if (!onPath.has(key(x, y)) && Math.random() < 0.55) pads.push([x, y]);
  return { path, pieces: shuffle(pieces), pads, start: path[0], goal: path.at(-1) };
}
/** 놓인 칸만 밟아 처음부터 끝까지 가는 가장 짧은 길 */
export function route(filled, start, goal) {
  if (!filled.has(key(...start)) || !filled.has(key(...goal))) return null;
  const prev = new Map([[key(...start), null]]), queue = [start];
  while (queue.length) {
    const c = queue.shift();
    if (key(...c) === key(...goal)) { const out = []; for (let q = c; q; q = prev.get(key(...q))) out.unshift(q); return out; }
    for (const [dx, dy] of DIRS) {
      const q = [c[0] + dx, c[1] + dy];
      if (filled.has(key(...q)) && !prev.has(key(...q))) { prev.set(key(...q), c); queue.push(q); }
    }
  }
  return null;
}

export function start(root) {
  const first = nextTheme('stones', ART.crossing);
  playRounds(root, 3, (layer, round) => new Promise((done) => {
    const name = round ? nextTheme('stones', ART.crossing) : first, theme = ART.crossing[name], { who, home, tile } = CROSSERS[name];
    const puzzle = makePuzzle(settings.stones);
    layer.puzzle = puzzle;
    put(layer, theme.bg);
    const pads = new Set(puzzle.pads.map((c) => key(...c)));
    for (let x = 0; x < COLS; x++) for (let y = 0; y < ROWS; y++) {
      const p = at(x, y);
      if (pads.has(key(x, y))) put(layer, theme.pads[(x * 2 + y) % 3 ? 0 : 1], p.x, p.y);
      else el('circle', { cx: p.x, cy: p.y, r: 4.5, fill: theme.dot }, layer);
    }
    chrome(layer, { line: theme.line, sun: theme.done });
    const slotW = Math.min(130, 900 / settings.stones), trayW = slotW * settings.stones + 20, x0 = (1133 - trayW) / 2;
    el('rect', { x: x0, y: 626, width: trayW, height: 108, rx: 26, fill: '#9d8a6e' }, layer);
    el('rect', { x: x0, y: 618, width: trayW, height: 108, rx: 26, fill: '#c9b797' }, layer);
    const goal = at(...puzzle.goal), begin = at(...puzzle.start);
    // 출발과 도착을 한눈에: 주인공의 생각 풍선, 깃발, 첫 칸과 끝 칸의 고리
    const flagY = goal.y < 200 ? goal.y + 118 : goal.y - 24;
    put(layer, line('M0 0V-62', '#8a7462', 6) + '<path d="M2 -62Q18 -72 32 -62T60 -62V-32Q46 -24 32 -32T2 -32Z" fill="#c96f5f"/>', 1040, flagY).dataset.role = 'flag';
    put(layer, theme.goal, 1062, goal.y);
    const guide = `${who}부터 깃발이 있는 ${home}까지 ${josa(tile, '을', '를')} 이어 줘.`;
    const wish = put(layer, `<circle cx="22" cy="${begin.y < 300 ? -44 : 44}" r="7" fill="#fbf7ea"/><ellipse rx="58" ry="37" fill="#fbf7ea"/><g transform="translate(0 6) scale(.62)">${theme.goal}</g>`, 74, begin.y < 300 ? begin.y + 96 : begin.y - 118);
    onTap(wish, () => { wiggle(wish, 3); say(guide); });
    for (const [c, mark] of [[begin, '<path d="M-14 -16L6 0L-14 16M4 -16L24 0L4 16"/>'], [goal, '<path d="M-10 22V-20M-10 -20H18L10 -9L18 2H-10"/>']]) {
      const ring = put(layer, `<circle r="39" fill="#fbf7ea" fill-opacity=".35" stroke="${theme.mark}" stroke-width="6"/><g fill="none" stroke="${theme.mark}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">${mark}</g>`, c.x, c.y);
      ring.dataset.role = 'end';
      everyFrame(ring, (t) => move(ring, c.x, c.y, 1 + 0.06 * Math.sin(t * 2.2)));
    }
    const ghost = el('g', { opacity: 0.55 }, layer), board = el('g', {}, layer), walkers = el('g', { 'pointer-events': 'none' }, layer);
    const crew = [[106, 4, 0.95], [60, 24, 0.6], [30, 38, 0.46]].map(([x, dy, k]) => put(walkers, theme.hero, x, begin.y + dy, k));
    const steps = el('g', { 'pointer-events': 'none' }, layer);
    let solved = false;

    const pieces = puzzle.pieces.map((p, i) => {
      const slot = { x: x0 + 10 + slotW * (i + 0.5), y: 672 };
      el('rect', { x: slot.x - slotW / 2 + 5, y: 626, width: slotW - 10, height: 92, rx: 16, fill: '#d6c7a9' }, board);
      const n = put(board, '', slot.x, slot.y);
      n.piece = p;
      const area = el('rect', { fill: 'transparent' }, n), art = el('g', {}, n);
      const draw = () => {
        art.innerHTML = p.cells.slice(1).map(([x, y], j) => line(`M${p.cells[j][0] * C} ${p.cells[j][1] * C}L${x * C} ${y * C}`, theme.link, 17)).join('')
          + p.cells.map(([x, y], j) => `<g transform="translate(${x * C} ${y * C})"><circle r="${C / 2}" fill="transparent"/>${theme.tiles[j % 2]}</g>`).join('');
      };
      // 쟁반에서는 조각의 한가운데를 칸 가운데에 맞춘다
      const rest = () => {
        const xs = p.cells.map((c) => c[0]), ys = p.cells.map((c) => c[1]);
        const span = Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)) + 1;
        const small = Math.min(0.42, (slotW - 14) / (span * C), 84 / (span * C));
        // 쟁반에서는 칸 전체가 눌린다
        const cx = ((Math.max(...xs) + Math.min(...xs)) / 2) * C, cy = ((Math.max(...ys) + Math.min(...ys)) / 2) * C, aw = (slotW - 10) / small, ah = 92 / small;
        for (const [a, v] of Object.entries({ x: cx - aw / 2, y: cy - ah / 2, width: aw, height: ah, display: 'inline' })) area.setAttribute(a, v);
        return [slot.x - ((Math.max(...xs) + Math.min(...xs)) / 2) * C * small, slot.y - ((Math.max(...ys) + Math.min(...ys)) / 2) * C * small, small];
      };
      p.spot = null;
      draw(); move(n, ...rest());
      return { p, n, draw, rest, area };
    });
    const filled = (skip) => new Set(pieces.filter((q) => q !== skip && q.p.spot).flatMap(({ p }) => p.cells.map(([x, y]) => key(x + p.spot[0], y + p.spot[1]))));
    const fits = (q, sx, sy) => { const f = filled(q); return q.p.cells.every(([x, y]) => inside(x + sx, y + sy) && !pads.has(key(x + sx, y + sy)) && !f.has(key(x + sx, y + sy))); };
    const cellOf = (x, y) => [Math.round((x - X - C / 2) / C), Math.round((y - Y - C / 2) / C)];

    /** 출발에서 이어진 곳까지 발자국 점을 찍어 어디까지 왔는지 보여 준다. */
    function trail() {
      const f = filled(), seen = new Set(), queue = [puzzle.start];
      while (queue.length) {
        const [x, y] = queue.pop();
        if (seen.has(key(x, y)) || !f.has(key(x, y))) continue;
        seen.add(key(x, y));
        DIRS.forEach(([a, b]) => queue.push([x + a, y + b]));
      }
      steps.innerHTML = [...seen].map((k) => { const p = at(...k.split(',').map(Number)); return `<ellipse cx="${p.x - 8}" cy="${p.y + 3}" rx="6" ry="9" fill="${theme.mark}"/><ellipse cx="${p.x + 8}" cy="${p.y - 5}" rx="6" ry="9" fill="${theme.mark}"/>`; }).join('');
    }
    async function check() {
      trail();
      const way = route(filled(), puzzle.start, puzzle.goal);
      if (!way || solved) return;
      solved = true;
      sound.good();
      const stops = [...way.map((c) => at(...c)), { x: 1040, y: goal.y }];
      await Promise.all(crew.map(async (d, i) => {
        await tween(d, 1 + i * 420, () => {});
        for (const s of stops) {
          const a = { ...d.pos }, ty = s.y - 6 + i * 3, tx = s.x - i * 4;
          await tween(d, 300, (t) => move(d, a.x + (tx - a.x) * t, a.y + (ty - a.y) * t - Math.sin(t * Math.PI) * 20));
        }
      }));
      done();
    }
    for (const q of pieces) {
      const { p, n } = q;
      let grip = { x: 0, y: 0 };
      const back = () => { p.spot = null; return glide(n, ...q.rest(), 300); };
      touchable(n, {
        enabled: () => !solved,
        tap: async () => { // 톡 누르면 돌아간다
          p.cells = spin(p.cells, 1); q.draw(); sound.soft();
          if (p.spot) { const s = p.spot; p.spot = null; if (fits(q, ...s)) { p.spot = s; check(); } else { back(); trail(); } } else move(n, ...q.rest());
        },
        start: (pt) => {
          const from = p.spot;
          p.spot = null; trail(); board.append(n); q.area.setAttribute('display', 'none');
          grip = from ? { x: n.pos.x - pt.x, y: n.pos.y - pt.y } : { x: 0, y: -26 };
          sound.soft();
        },
        move: (pt) => {
          move(n, pt.x + grip.x, pt.y + grip.y, 1);
          const s = cellOf(n.pos.x, n.pos.y);
          ghost.innerHTML = fits(q, ...s) ? p.cells.map(([x, y]) => { const c = at(x + s[0], y + s[1]); return `<rect x="${c.x - 42}" y="${c.y - 40}" width="84" height="80" rx="24" fill="${theme.ghost}"/>`; }).join('') : '';
        },
        end: async (_, cancelled) => {
          ghost.innerHTML = '';
          const s = cellOf(n.pos.x, n.pos.y);
          if (cancelled || !fits(q, ...s)) return back();
          p.spot = s;
          const c = at(...s);
          await glide(n, c.x, c.y, 1, 140);
          sound.soft(); check();
        },
      });
    }
    say(round ? guide : `${guide} 조각을 톡 누르면 돌아가.`);
  }), stories.stones(first));
}
