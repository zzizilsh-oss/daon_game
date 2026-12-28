// 미로 빠져나가기: 손가락으로 길을 따라 선을 그어 깃발이 있는 출구까지 간다. 벽에 닿으면 선이 멈출 뿐 처음으로 돌아가지 않는다.
import { ART } from '../art.js';
import { put, el, move, wiggle, wait, tween, everyFrame, settings, sound, say, line, nextTheme, touchable, adapt, either, seat, view, rand } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { SAY, mazeStart, mazeDone } from '../lines.js';
import { stories, CROSSERS, VISIT } from '../stories.js';
import { invite, portrait } from '../pals.js';

export const SIZES = { 1: [8, 5], 2: [11, 7], 3: [14, 9] }; // 쉬움, 보통, 어려움의 칸 수
const SIDES = [[1, 0], [-1, 0], [0, 1], [0, -1]], STUCK = 40; // 이만큼(초) 나아가지 못하면 갈 길이 반짝인다
const key = (x, y) => `${x},${y}`;

/** 모든 칸이 한 길로만 이어진 미로. 길의 길이가 전체 칸의 42% 안팎인 것을 골라 너무 곧거나 너무 길지 않게 한다. */
export function makeMaze(cols, rows) {
  const carve = () => {
    const links = new Map([[key(0, 0), []]]), trail = [[0, 0]];
    while (trail.length) {
      // 대개 마지막 칸에서 이어 파고, 가끔은 다른 칸에서 가지를 낸다
      const at = Math.random() < 0.8 ? trail.length - 1 : rand(trail.length), [x, y] = trail[at];
      const next = SIDES.map(([a, b]) => [x + a, y + b]).filter(([a, b]) => a >= 0 && b >= 0 && a < cols && b < rows && !links.has(key(a, b)));
      if (!next.length) { trail.splice(at, 1); continue; }
      const n = next[rand(next.length)];
      links.set(key(...n), [[x, y]]); links.get(key(x, y)).push(n); trail.push(n);
    }
    return links;
  };
  let best = null; // 문은 둥근 모서리를 피해 낸다
  for (let i = 0; i < 40; i++) {
    const links = carve(), start = [0, 1 + rand(rows - 2)], goal = [cols - 1, 1 + rand(rows - 2)], off = Math.abs(route(links, start, goal).length / (cols * rows) - 0.42);
    if (!best || off < best.off) best = { links, start, goal, off };
  }
  // 바깥의 출발하는 곳과 도착하는 곳도 한 칸으로 친다
  const { links, start, goal } = best, enter = [-1, start[1]], exit = [cols, goal[1]];
  links.get(key(...start)).push(enter); links.get(key(...goal)).push(exit);
  links.set(key(...enter), [start]); links.set(key(...exit), [goal]);
  return { cols, rows, links, enter, exit };
}
/** 두 칸을 잇는 하나뿐인 길 */
export function route(links, from, to) {
  const back = new Map([[key(...from), null]]), queue = [from];
  while (queue.length) {
    const c = queue.shift();
    if (key(...c) === key(...to)) { const way = []; for (let k = c; k; k = back.get(key(...k))) way.unshift(k); return way; }
    for (const n of links.get(key(...c))) if (!back.has(key(...n))) { back.set(key(...n), c); queue.push(n); }
  }
  return null;
}

/** 선의 끝이 손가락을 따라간다. 열린 길로만 가고, 온 길로 되돌아가면 선이 지워진다. 자리는 칸 단위(소수)다. */
export function walker(maze) {
  const { links, enter, exit } = maze, open = (a, b) => links.get(key(...a))?.some((n) => key(...n) === key(...b));
  let head = enter, lean = [0, 0], held = false;
  const tip = () => [head[0] + lean[0], head[1] + lean[1]];
  const off = (p) => Math.hypot(p[0] - tip()[0], p[1] - tip()[1]);
  /** 손가락 쪽으로 난 길이 있으면 그쪽으로 반 칸까지 내민다. */
  const reach = (p) => {
    const d = [p[0] - head[0], p[1] - head[1]], side = (i) => { const to = [...head]; to[i] += Math.sign(d[i]); return d[i] && open(head, to); };
    const wide = Math.abs(d[0]) * (lean[0] ? 1.4 : 1) >= Math.abs(d[1]) * (lean[1] ? 1.4 : 1) ? 0 : 1; // 갈림길에서 떨리지 않게 가던 쪽을 조금 더 친다
    const i = [wide, 1 - wide].find(side);
    lean = [0, 0];
    if (i !== undefined) lean[i] = Math.max(-0.5, Math.min(0.5, d[i]));
  };
  const step = (p) => {
    const cell = [Math.round(p[0]), Math.round(p[1])];
    if (key(...cell) !== key(...head)) {
      // 바로 옆 칸이거나, 모퉁이를 비스듬히 돌아 두 칸 떨어진 곳이면 따라간다. 벽 너머로는 가지 않는다
      const near = open(head, cell) || SIDES.some(([a, b]) => { const m = [head[0] + a, head[1] + b]; return open(head, m) && open(m, cell); });
      if (near) { head = cell; lean = [0, 0]; }
    }
    reach(p);
  };
  return {
    get head() { return head; }, get tip() { return tip(); }, get held() { return held; }, get done() { return key(...head) === key(...exit); },
    /** 지금까지 그은 선이 지나는 자리들 */
    get way() {
      const cells = route(links, enter, head), t = tip(), before = cells.at(-2);
      if (before && lean.some((v, i) => v && Math.sign(v) === Math.sign(before[i] - head[i]))) cells.pop(); // 되돌아가는 중
      return [...cells, t];
    },
    grab(p) { held = off(p) < 1.3; return held; },
    to(from, p) {
      const n = Math.max(1, Math.ceil(Math.hypot(p[0] - from[0], p[1] - from[1]) / 0.2));
      for (let i = 1; i <= n && !this.done; i++) {
        const q = [from[0] + ((p[0] - from[0]) * i) / n, from[1] + ((p[1] - from[1]) * i) / n];
        if (!held && off(q) < 0.8) held = true;
        if (held) step(q);
      }
    },
    drop() { held = false; },
    left() { return route(links, head, exit); },
  };
}

// ---------- 그리기 ----------
/** 미로판의 자리. 세로에서는 가로와 세로 칸을 바꿔 위에서 아래로 내려간다. */
function plan({ cols, rows, enter, exit }, tall) {
  const [x, y, w, h] = tall ? [27, 206, 690, 836] : [122, 108, 889, 622], [c, r] = tall ? [rows, cols] : [cols, rows];
  const s = Math.min((w - 34) / c, (h - 34) / r), x0 = x + (w - s * c) / 2, y0 = y + (h - s * r) / 2;
  const cell = ([u, v]) => (tall ? [x0 + s * (v + 0.5), y0 + s * (u + 0.5)] : [x0 + s * (u + 0.5), y0 + s * (v + 0.5)]);
  // 출발과 도착은 벽 두께만큼 더 바깥에 있다
  const away = tall ? [52 - s / 2, 58 - s / 2] : [62 - s / 2, 62 - s / 2];
  const at = (p) => { const q = cell(p), i = tall ? 1 : 0; if (p[0] < 0) q[i] -= away[0] * Math.min(1, -p[0]); if (p[0] > cols - 1) q[i] += away[1] * Math.min(1, p[0] - cols + 1); return q; };
  const back = ({ x: px, y: py }) => { const a = (px - x0) / s - 0.5, b = (py - y0) / s - 0.5, q = tall ? [b, a] : [a, b]; return [Math.max(-1, Math.min(cols, q[0])), Math.max(-0.5, Math.min(rows - 0.5, q[1]))]; };
  return { s, x0, y0, c, r, at, back, tall, start: at(enter), goal: at(exit), k: tall ? 0.8 : 0.86 };
}
const pathOf = (pts) => 'M' + pts.map((p) => p.map((v) => v.toFixed(1)).join(' ')).join('L');
/** 바닥과 벽. 들어가고 나가는 곳은 바깥 벽을 튼다. */
export function drawMaze(maze, look, m) {
  const { s, x0, y0, c, r, at, tall } = m, { cols, rows, links, enter, exit } = maze, wall = Math.max(13, s * 0.2), h = s / 2;
  const linked = (a, b) => links.get(key(...a)).some((n) => key(...n) === key(...b));
  let d = '';
  for (let u = 0; u < cols; u++) for (let v = 0; v < rows; v++) {
    const [px, py] = at([u, v]);
    for (const [a, b] of [[1, 0], [0, 1]]) {
      const n = [u + a, v + b];
      if (n[0] >= cols || n[1] >= rows || linked([u, v], n)) continue;
      d += (tall ? b : a) ? `M${px + h} ${py - h}V${py + h}` : `M${px - h} ${py + h}H${px + h}`;
    }
  }
  const door = ([u, v], out) => {
    const [px, py] = at([Math.max(0, Math.min(cols - 1, u)), v]), half = (s - wall) / 2, edge = out ? h - 2 : -h - 22;
    return tall ? `<rect x="${px - half}" y="${py + edge}" width="${2 * half}" height="24" fill="${look.floor}"/>` : `<rect x="${px + edge}" y="${py - half}" width="24" height="${2 * half}" fill="${look.floor}"/>`;
  };
  const board = (dy, fill, extra = '') => `<rect x="${x0 - 20}" y="${y0 + dy}" width="${s * c + 40}" height="${s * r + 40}" rx="34" fill="${fill}" ${extra}/>`;
  return board(-12, '#000', 'opacity=".12"') + board(-20, look.wall) + `<rect x="${x0}" y="${y0}" width="${s * c}" height="${s * r}" rx="18" fill="${look.floor}"/>`
    + line(d, '#000', wall, 'opacity=".12" transform="translate(0 5)"') + line(d, look.wall, wall) + line(d, look.light, wall * 0.34, 'transform="translate(0 -2)"') + door(enter, false) + door(exit, true);
}

export function start(root) {
  const first = nextTheme('maze', ART.crossing);
  /** 도감 친구들이 있으면 한 친구가 다른 친구를 만나러 간다 */
  const pair = () => { const two = invite('maze', 2); return two && { hero: portrait(two[0], 108, 100), goal: portrait(two[1], 112, 104) }; };
  const opening = pair();
  playRounds(root, 3, (layer, round) => new Promise((finish) => {
    const name = round ? nextTheme('maze', ART.crossing) : first, visit = round ? pair() : opening, theme = { ...ART.crossing[name], ...visit }, who = visit ? VISIT : CROSSERS[name], look = theme.maze;
    const maze = makeMaze(...SIZES[settings.maze]), walk = walker(maze);
    let map = null, over = false, last = null, near = walk.left().length, since = 0, lit = 0;
    either(layer, theme.bg, theme.tall);
    el('rect', { y: 100, width: 1133, height: 1040, fill: look.ground }, layer);
    const board = el('g', {}, layer);
    adapt(board, (t) => { map = plan(maze, t); board.innerHTML = drawMaze(maze, look, map); });
    const goal = seat(put(layer, `<g transform="translate(0 6)">${theme.goal}</g>`), () => [...map.goal, map.k * 1.02]);
    const flag = seat(put(layer, ART.flag), (t) => (t ? [map.goal[0] + 52, map.goal[1] + 26, 0.85] : [map.goal[0] - 22, map.goal[1] - 28, 0.85]));
    const shine = el('g', { 'pointer-events': 'none' }, layer);
    const [halo, ink] = [0.28, 1].map((a) => el('path', { fill: 'none', stroke: look.ink, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', opacity: a }, layer));
    const dot = el('g', { 'pointer-events': 'none' }, layer);
    const hero = seat(put(layer, theme.hero), () => [map.start[0], map.start[1] - 4 * map.k, map.k * 1.05]);
    const show = () => {
      const { s, at } = map, way = walk.way.map(at), d = way.length > 2 || walk.tip[0] > maze.enter[0] ? pathOf(way) : '';
      halo.setAttribute('d', d); ink.setAttribute('d', d);
      halo.setAttribute('stroke-width', s * 0.36); ink.setAttribute('stroke-width', s * 0.17);
      move(dot, ...at(walk.tip));
    };
    adapt(dot, () => {
      dot.innerHTML = `<g><circle r="${map.s * 0.24}" fill="none" stroke="${look.ink}" stroke-width="5"/></g><circle r="${map.s * 0.12}" fill="#fbf7ea" stroke="${look.ink}" stroke-width="5"/>`;
      show();
    });
    everyFrame(dot, (t) => { dot.firstChild.setAttribute('transform', `scale(${1 + 0.12 * Math.sin(t * 3.4)})`); });

    // 단추만 빼고 화면 어디를 짚어도 된다
    const pad = el('rect', { y: 100, fill: 'transparent' }, layer);
    adapt(pad, (t) => { pad.setAttribute('width', t ? 744 : 1133); pad.setAttribute('height', t ? 1033 : 644); });
    const go = (p) => {
      const q = map.back(p), was = walk.head;
      walk.to(last, q); last = q; show();
      if (walk.head !== was) {
        const togo = walk.left().length;
        if (togo < near) { near = togo; since = lit; shine.replaceChildren(); } else if (shine.childNodes.length) light();
      }
      if (walk.done && !over) { over = true; arrive(); }
    };
    touchable(pad, {
      pad: true, enabled: () => !over,
      start: (p, from) => { last = map.back(from); if (!walk.grab(last)) wiggle(dot, 14); },
      move: (p) => { if (!over) go(p); },
      end: () => walk.drop(),
      tap: () => { wiggle(walk.head === maze.enter ? hero : dot, 12); sound.soft(); },
    });
    say(mazeStart(who));

    /** 지금 자리에서 갈 길 세 칸을 반짝인다. 막다른 길이면 되돌아가는 쪽이 반짝이고, 움직이면 따라 옮겨 간다. */
    function light() {
      shine.replaceChildren();
      walk.left().slice(1, 4).forEach((c, i) => {
        const g = el('g', {}, shine), star = put(g, '<path d="M0 -18Q3 -3 18 0Q3 3 0 18Q-3 3 -18 0Q-3 -3 0 -18Z" fill="#f3b94e" stroke="#fffaf0" stroke-width="3"/>');
        seat(g, () => [...map.at(c), map.s / 60]);
        everyFrame(star, (u) => star.setAttribute('transform', `scale(${0.75 + 0.35 * Math.sin(u * 4 - i)})`));
      });
    }
    everyFrame(shine, (t) => {
      lit = t;
      if (over || t - since < STUCK) return;
      since = t; light(); say(SAY.shine);
    });
    async function arrive() {
      sound.good(); shine.remove(); dot.remove();
      const way = route(maze.links, maze.enter, maze.exit), n = way.length - 1;
      layer.append(hero);
      await tween(hero, Math.min(5200, 900 + n * 190), (t) => {
        const u = t * n, i = Math.min(n - 1, Math.floor(u)), [a, b] = [way[i], way[i + 1]], f = u - i, size = Math.min(map.k * 1.05, map.s / 92);
        const [x, y] = map.at([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
        move(hero, x, y - 4 * map.k - Math.abs(Math.sin(u * Math.PI)) * 7, size, Math.sin(u * Math.PI) * 5);
      });
      seat(hero, () => [...map.goal, map.k * 1.05]);
      say(mazeDone(who));
      wiggle(flag, 14); wiggle(goal, 3);
      await wiggle(hero, 8);
      await wait(layer, 1400);
      finish();
    }
    layer.maze = () => ({ way: walk.left().map((c) => map.at(c)), tip: map.at(walk.tip), head: walk.head, cell: map.s });
    layer.stuck = () => { since = lit - STUCK; }; // 자동 점검에서 오래 막힌 것으로 친다
    chrome(layer, { line: theme.line, sun: theme.done });
  }), stories.maze(first, opening));
}
