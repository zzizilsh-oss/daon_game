// 칠교 놀이: 조각은 처음부터 맞는 방향으로 놓여 있어, 손가락으로 옮기기만 하면 그림이 맞는다(톡 누르면 돌기도 한다). 다 맞추면 둥근 그림으로 바뀌어 움직인다.
// 조각을 두 개에서 여섯 개만 쓰는 모양이 대부분이고, 마지막 판에는 가끔 일곱 조각 모양이 나온다.
import { ART } from '../art.js';
import { put, el, move, wiggle, wait, tween, fade, everyFrame, pick, shuffle, settings, sound, say, line, nextTheme, touchable, adapt, seat, settle, view, INK } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { SAY, tangramStart, tangramDone } from '../lines.js';
import { stories, TALES } from '../stories.js';

const { kinds: KINDS, colors: COLORS, base: BASE, shapes: SHAPES, few: FEW, pictures: PICTURES } = ART.tangram;
/** 난이도마다 세 판에 나올 수 있는 것. '3'은 세 조각으로 만드는 모양, 'fill4'는 일곱 조각 모양에서 네 조각만 채우기, '7'은 처음부터 모두 */
const PLAN = {
  1: [['2'], ['3'], ['4', '4', '5', 'fill3']],
  2: [['2', '3'], ['4', '5'], ['5', '6', '6', 'fill4', '7']],
  3: [['3', '4'], ['5', '6'], ['6', '6', 'fill5', '7']],
};
const COUNTS = {}; // 조각 수마다 모아 둔 모양
for (const [name, q] of Object.entries(FEW)) (COUNTS[q.slots.length] ??= {})[name] = q;
/** 이번 판에 할 것. 같은 조각 수 안에서는 모든 모양이 한 번씩 돌아가며 나온다. */
const choose = (level, round) => { const part = pick(PLAN[level][round]); return { part, name: COUNTS[part] ? nextTheme(`tangram${part}`, COUNTS[part]) : nextTheme('tangram', SHAPES) }; };
const NEAR = 46, STUCK = 25; // 이만큼 가까이 놓으면 자리에 붙고, 이만큼(초) 막히면 자리 하나를 알려 준다
const WOOD = { mat: '#e3d3b0', grain: '#d8c69f', tray: '#cbb48a', board: '#f3ead3', shade: '#cdbc95', seam: '#fbf7ea' };

// ---------- 모양 계산 ----------
/** 조각을 45도씩 turn번 돌리고 flip이면 뒤집은 꼭짓점 (가운데가 원점) */
export function corners(kind, turn, flip) {
  const a = (turn * Math.PI) / 4, c = Math.cos(a), s = Math.sin(a);
  return BASE[kind].map(([x, y]) => { const u = flip ? -x : x; return [u * c - y * s, u * s + y * c]; });
}
/** 정사각형은 두 번, 평행사변형은 네 번 돌리면 같은 모양으로 돌아온다. */
const same = (kind, a, b) => a.flip === b.flip && (a.turn - b.turn) % ({ Q: 2, P: 4 }[kind] ?? 8) === 0;
const inside = ([x, y], poly, slack = 0) => {
  let side = 0;
  return poly.every(([ax, ay], i) => {
    const [bx, by] = poly[(i + 1) % poly.length], d = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / Math.hypot(bx - ax, by - ay);
    if (Math.abs(d) <= Math.abs(slack)) return slack > 0;
    side ||= Math.sign(d);
    return Math.sign(d) === side;
  });
};
/** 조각 안쪽을 고루 찍은 점. 그림 밖으로 나가거나 다른 조각과 겹치는지 볼 때 쓴다. */
const DOTS = Object.fromEntries(Object.entries(BASE).map(([k, poly]) => {
  const all = [];
  for (let x = -1.45; x < 1.5; x += 0.13) for (let y = -1.45; y < 1.5; y += 0.13) if (inside([x, y], poly, -0.06)) all.push([x, y]);
  return [k, [...all, ...poly.map(([x, y]) => [x * 0.9, y * 0.9])]];
}));
const dots = (kind, { x, y, turn, flip }) => {
  const a = (turn * Math.PI) / 4, c = Math.cos(a), s = Math.sin(a);
  return DOTS[kind].map(([p, q]) => { const u = flip ? -p : p; return [x + u * c - q * s, y + u * s + q * c]; });
};
const solid = (kind, at) => corners(kind, at.turn, at.flip).map(([x, y]) => [x + at.x, y + at.y]);
/** 그림자만 있는 판: 그림 안에 들어가고 다른 조각과 겹치지 않으면 어떻게 채워도 맞다. 꼭짓점끼리 맞닿는 자리 가운데 가장 가까운 곳을 찾는다. */
export function fits(kind, at, whole, placed, reach) {
  const mine = solid(kind, at), points = [...whole, ...placed].flat();
  const moves = mine.flatMap(([x, y]) => points.map(([a, b]) => [a - x, b - y])).map((d) => [...d, Math.hypot(...d)]).filter((d) => d[2] < reach).sort((a, b) => a[2] - b[2]);
  for (const [dx, dy] of moves) {
    const to = { ...at, x: at.x + dx, y: at.y + dy };
    if (dots(kind, to).every((p) => whole.some((q) => inside(p, q, 0.02)) && !placed.some((q) => inside(p, q, -0.02)))) return to;
  }
  return null;
}

// ---------- 자리 ----------
/** 조각이 기다리는 자리. 가로는 그림 양옆, 세로는 그림 아래 두 줄 */
const HOMES = {
  wide: [[122, 218], [122, 408], [122, 610], [922, 232], [1046, 232], [984, 392], [984, 584]],
  tall: [[140, 880], [372, 880], [604, 880], [96, 1046], [238, 1046], [404, 1046], [606, 1046]],
};
const BOARD = { wide: [540, 412, 600, 608], tall: [372, 446, 680, 640] };
/** 다 맞춘 뒤 그림 뒤에 깔리는 곳. 가운데가 원점이고 x, y는 판의 반 너비와 반 높이다. */
const oval = (x, y, rx, ry, q, o = 1) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${q}" opacity="${o}"/>`;
const flat = (x, y, q) => `<rect x="${-x}" y="${-y}" width="${2 * x}" height="${2 * y}" fill="${q}"/>`;
const cloud = (x, y, k) => `<g transform="translate(${x} ${y}) scale(${k})">${oval(-26, 6, 26, 17, '#f4f3ea')}${oval(4, -4, 30, 24, '#f4f3ea')}${oval(32, 7, 24, 16, '#f4f3ea')}</g>`;
const LANDS = {
  meadow: (x, y) => flat(x, y, '#cfdfe0') + cloud(-x * 0.6, -y * 0.72, 1.1) + cloud(x * 0.62, -y * 0.8, 0.8) + `<path d="M${-x} ${y * 0.38}Q0 ${y * 0.2} ${x} ${y * 0.36}V${y}H${-x}Z" fill="#b7cbb0"/><path d="M${-x} ${y * 0.62}Q0 ${y * 0.46} ${x} ${y * 0.64}V${y}H${-x}Z" fill="#a5bc9a"/>`,
  water: (x, y) => flat(x, y, '#d6e2e0') + cloud(x * 0.6, -y * 0.76, 1) + `<path d="M${-x} ${y * 0.24}Q${-x / 2} ${y * 0.18} 0 ${y * 0.24}T${x} ${y * 0.24}V${y}H${-x}Z" fill="#9fc0c6"/><path d="M${-x} ${y * 0.56}Q${-x / 2} ${y * 0.48} 0 ${y * 0.56}T${x} ${y * 0.56}V${y}H${-x}Z" fill="#8bb0b9"/>`,
  deep: (x, y) => flat(x, y, '#a9cdd3') + `<path d="M${-x} ${y * 0.7}Q0 ${y * 0.58} ${x} ${y * 0.72}V${y}H${-x}Z" fill="#dccfa8"/>` + [[-0.7, -0.5, 9], [-0.62, -0.66, 6], [0.7, -0.3, 8], [0.76, -0.5, 12], [0.66, -0.64, 6]].map(([a, b, r]) => `<circle cx="${a * x}" cy="${b * y}" r="${r}" fill="#dcebec"/>`).join(''),
  shore: (x, y) => flat(x, y, '#cfe0e2') + cloud(-x * 0.55, -y * 0.76, 1) + `<path d="M${-x} ${y * 0.1}H${x}V${y}H${-x}Z" fill="#9fc0c6"/><path d="M${-x} ${y * 0.4}Q0 ${y * 0.26} ${x} ${y * 0.42}V${y}H${-x}Z" fill="#e3d4ac"/>`,
  night: (x, y) => flat(x, y, '#4a5f78') + Array.from({ length: 22 }, (_, i) => `<circle cx="${(((i * 0.618) % 1) * 2 - 1) * x * 0.94}" cy="${(((i * i * 0.137 + 0.1) % 1) * 2 - 1) * y * 0.92}" r="${2 + (i % 3)}" fill="#e6dcc0"/>`).join('') + oval(x * 0.66, -y * 0.66, 38, 38, '#e6dcc0'),
  sky: (x, y) => flat(x, y, '#c3dbe2') + cloud(-x * 0.62, -y * 0.66, 1.3) + cloud(x * 0.66, -y * 0.2, 1) + cloud(-x * 0.7, y * 0.26, 0.9) + cloud(x * 0.5, y * 0.72, 1.4),
  road: (x, y) => flat(x, y, '#cfdfe0') + cloud(-x * 0.6, -y * 0.74, 1.1) + cloud(x * 0.6, -y * 0.8, 0.8) + `<path d="M${-x} ${y * 0.36}Q0 ${y * 0.18} ${x} ${y * 0.34}V${y}H${-x}Z" fill="#b1c6a6"/><path d="M${-x} ${y * 0.48}H${x}V${y * 0.74}H${-x}Z" fill="#c2b49a"/><path d="M${-x} ${y * 0.74}H${x}V${y}H${-x}Z" fill="#a5bc9a"/>`,
  ice: (x, y) => flat(x, y, '#d3e2e8') + `<path d="M${-x} ${y * 0.2}L${-x * 0.6} ${-y * 0.14}L${-x * 0.3} ${y * 0.12}L${x * 0.2} ${-y * 0.04}L${x * 0.6} ${y * 0.14}L${x} ${-y * 0.06}V${y}H${-x}Z" fill="#bdd3dd"/><path d="M${-x} ${y * 0.42}Q0 ${y * 0.28} ${x} ${y * 0.44}V${y}H${-x}Z" fill="#f1f4f2"/>`,
  room: (x, y) => flat(x, y, '#efdfc9') + `<path d="M${-x} ${y * 0.42}H${x}V${y}H${-x}Z" fill="#d3b593"/>` + oval(0, y * 0.56, x * 0.72, y * 0.17, '#c5d2c0'),
};
const poly = (kind, extra) => `<polygon points="${BASE[kind].map((v) => v.map((n) => n * 100).join(' ')).join(' ')}" stroke-linejoin="round" ${extra}/>`;

export function start(root) {
  const first = choose(settings.tangram, 0);
  playRounds(root, 3, (layer, round) => new Promise((finish) => {
    const level = settings.tangram, { part, name } = round ? choose(level, round) : first, few = Boolean(COUNTS[part]), shape = (few ? FEW : SHAPES)[name];
    layer.dataset.tangram = name;
    const slots = shape.slots.map(([i, x, y, turn, flip]) => ({ x, y, turn, flip, kind: KINDS[i], color: COLORS[i], i, by: null }));
    // 채워 넣는 판에서는 고른 몇 조각만 비우고 나머지는 미리 놓아 둔다
    const open = part.startsWith('fill') ? shuffle(slots).slice(0, Number(part.at(-1))) : slots;
    const whole = slots.map((s) => solid(s.kind, s));
    let unit = 90, tray = 0.6, cx = 0, cy = 0, over = false, clock = 0, since = 0;

    // 나무 책상, 조각 쟁반, 그림판
    const desk = el('g', { 'pointer-events': 'none' }, layer);
    adapt(desk, (t) => {
      const [bx, by, bw, bh] = BOARD[t ? 'tall' : 'wide'];
      cx = bx; cy = by; unit = Math.min((bw - 60) / shape.w, (bh - 60) / shape.h, (t ? 108 : 100) * (few ? 1.8 : 1)); tray = Math.min(unit * 0.68, t ? 60 : 66) / 100;
      desk.innerHTML = `<rect width="${view.W}" height="${view.H}" fill="${WOOD.mat}"/>` + line(Array.from({ length: 8 }, (_, i) => `M0 ${60 + i * 150}H${view.W}`).join(''), WOOD.grain, 4)
        + (t ? `<rect x="24" y="782" width="696" height="332" rx="34" fill="${WOOD.tray}"/>` : `<rect x="20" y="112" width="204" height="608" rx="34" fill="${WOOD.tray}"/><rect x="856" y="112" width="257" height="608" rx="34" fill="${WOOD.tray}"/>`)
        + `<rect x="${bx - bw / 2}" y="${by - bh / 2 + 7}" width="${bw}" height="${bh}" rx="34" fill="${WOOD.shade}"/><rect x="${bx - bw / 2}" y="${by - bh / 2}" width="${bw}" height="${bh}" rx="34" fill="${WOOD.board}"/>`;
    });
    // 맞출 그림. 쉬움은 조각 색까지, 보통은 조각 선까지, 어려움은 그림자만 보인다.
    const target = put(layer, slots.map((s) => {
      const at = `transform="translate(${s.x * 100} ${s.y * 100}) rotate(${s.turn * 45}) scale(${s.flip ? -1 : 1} 1)"`;
      return `<g ${at}>${poly(s.kind, `fill="${WOOD.shade}" stroke="${WOOD.shade}" stroke-width="3"`)}</g>`;
    }).join('') + (level === 3 ? '' : slots.map((s) => `<g transform="translate(${s.x * 100} ${s.y * 100}) rotate(${s.turn * 45}) scale(${s.flip ? -1 : 1} 1)">${poly(s.kind, `fill="${level === 1 ? s.color : 'none'}" fill-opacity=".42" stroke="${WOOD.seam}" stroke-width="5"`)}</g>`).join('')));
    target.setAttribute('pointer-events', 'none');
    seat(target, () => [cx, cy, unit / 100]);
    const help = el('g', { 'pointer-events': 'none' }, layer), set = el('g', {}, layer), front = el('g', { 'pointer-events': 'none' }, layer);

    const pieces = slots.map((slot) => {
      const { kind, i } = slot, given = !open.includes(slot);
      const piece = { kind, i, turn: slot.turn, flip: slot.flip, slot: null, spot: null, loose: false }; // 제자리와 같은 방향으로 시작한다
      const g = piece.g = put(set, '');
      g.dataset.piece = i;
      const spin = piece.spin = el('g', {}, g);
      spin.innerHTML = poly(kind, 'fill="transparent" stroke="transparent" stroke-width="44"') + poly(kind, `fill="${COLORS[i]}" stroke="${COLORS[i]}" stroke-width="2"`) + poly(kind, 'fill="none" stroke="#fffaf0" stroke-opacity=".55" stroke-width="4" transform="scale(.86)"');
      // 기울기와 뒤집기는 안쪽 묶음이, 자리와 크기는 바깥 묶음이 맡는다
      const show = (deg, fx) => spin.setAttribute('transform', `rotate(${deg}) scale(${fx} 1)`);
      show(piece.turn * 45, piece.flip ? -1 : 1);
      const home = (t) => { const [x, y] = HOMES[t ? 'tall' : 'wide'][i]; return [x, y, tray]; };
      const onBoard = () => [cx + piece.spot.x * unit, cy + piece.spot.y * unit, unit / 100];
      if (given) { piece.spot = { x: slot.x, y: slot.y, turn: slot.turn, flip: slot.flip }; piece.slot = slot; slot.by = piece; piece.given = true; seat(g, onBoard); } else seat(g, home);

      const others = () => pieces.filter((p) => p !== piece && p.spot).map((p) => solid(p.kind, p.spot));
      /** 놓인 자리가 맞으면 붙인다. 아이가 놓거나 돌렸을 때만 부른다. */
      const check = () => {
        const at = { x: (g.pos.x - cx) / unit, y: (g.pos.y - cy) / unit, turn: piece.turn, flip: piece.flip };
        const reach = NEAR / unit, close = (s) => Math.hypot(s.x - at.x, s.y - at.y);
        let to = null;
        if (level === 3) to = fits(kind, at, whole, others(), reach);
        else {
          const s = slots.filter((q) => q.kind === kind && !q.by && close(q) < reach * 1.3).sort((a, b) => close(a) - close(b))[0];
          piece.near = s;
          if (s && same(kind, s, piece)) { to = { x: s.x, y: s.y, turn: piece.turn, flip: piece.flip }; s.by = piece; piece.slot = s; } else if (s) return 'turn';
        }
        if (!to) return null;
        piece.spot = to; piece.loose = false; since = clock;
        sound.good(); settle(g, 160, onBoard); help.replaceChildren();
        if (pieces.every((p) => p.spot)) { over = true; wait(layer, 420).then(alive); }
        return 'fit';
      };
      const lift = () => {
        if (piece.slot) piece.slot.by = null;
        piece.slot = piece.spot = null;
        set.append(g);
      };
      let turning = false;
      const rotate = async () => {
        if (turning) return;
        // 맞게 붙은 조각은 톡 눌러도 빠지지 않는다. 옮기고 싶으면 끌어낸다
        if (piece.spot) { sound.soft(); wiggle(g, 3); return; }
        turning = true; sound.soft();
        const from = piece.turn * 45, fx = piece.flip ? -1 : 1;
        piece.turn += 1; piece.taps = (piece.taps ?? 0) + 1;
        // 평행사변형은 한 바퀴(네 번) 돌면 저절로 뒤집힌다. 뒤집기 단추를 따로 배우지 않아도 된다
        const over2 = kind === 'P' && piece.taps % 4 === 0;
        if (over2) piece.flip = 1 - piece.flip;
        await tween(spin, over2 ? 420 : 220, (t) => show(from + 45 * t, over2 ? fx * (1 - 2 * t) || 0.01 : fx));
        turning = false;
        if (piece.loose && !over) check();
      };
      let hold = { x: 0, y: 0 };
      piece.drop = check;
      touchable(g, {
        enabled: () => !over && !given,
        tap: rotate,
        start: (p, from) => {
          lift(); sound.soft(); help.replaceChildren();
          const k = unit / 100 / g.pos.k; // 쟁반의 작은 조각이 커져도 잡은 곳이 손가락 밑에 남는다
          hold = { x: (g.pos.x - from.x) * k, y: (g.pos.y - from.y) * k };
          move(g, p.x + hold.x, p.y + hold.y, unit / 100);
        },
        move: (p) => move(g, Math.max(20, Math.min(view.W - 20, p.x + hold.x)), Math.max(110, Math.min(view.H - 20, p.y + hold.y)), unit / 100),
        end: (p, cancelled) => {
          const [bx, by, bw, bh] = BOARD[view.tall ? 'tall' : 'wide'];
          if (cancelled || Math.abs(g.pos.x - bx) > bw / 2 || Math.abs(g.pos.y - by) > bh / 2) { piece.loose = false; settle(g, 380, home); return; }
          // 판 위에 놓은 조각은 그 자리에 남아, 거기서 돌려 가며 맞춰 볼 수 있다
          piece.loose = true;
          const at = { x: (g.pos.x - cx) / unit, y: (g.pos.y - cy) / unit };
          seat(g, () => [cx + at.x * unit, cy + at.y * unit, unit / 100]);
          if (check() !== 'turn') return;
          // 똑같이 생긴 조각과 자리가 바뀐 것이면, 돌리라고 하지 않고 이 자리에 맞는 조각이 흔들린다
          const twin = pieces.find((q) => q !== piece && !q.spot && q.kind === kind && same(kind, piece.near, q));
          if (twin) wiggle(twin.g, 9); else hint(g.pos);
        },
      });
      return piece;
    });

    /** 자리는 맞고 방향이 다를 때 조각 둘레에 도는 화살표를 잠깐 보여 준다. */
    function hint({ x, y }) {
      help.replaceChildren();
      const g = put(front, line('M-62 -34A70 70 0 0 1 58 -40M62 34A70 70 0 0 1 -58 40', '#fffaf0', 17) + line('M-62 -34A70 70 0 0 1 58 -40M62 34A70 70 0 0 1 -58 40M60 -66L60 -38L32 -40M-60 66L-60 38L-32 40', '#5f7f6c', 8), x, y, 1);
      say(SAY.tangramTurn);
      tween(g, 1700, (t) => { move(g, x, y, 1, 100 * t); g.setAttribute('opacity', Math.min(1, (1 - t) * 3)); }).then(() => g.remove());
    }
    /** 오래 막히면 아직 안 쓴 조각 하나와 그 자리를 함께 알려 준다. 잘못 놓여 길을 막은 조각이 있으면 그 조각이 흔들린다. */
    function show() {
      help.replaceChildren();
      const done = (s) => pieces.some((p) => p.spot && p.kind === s.kind && Math.hypot(p.spot.x - s.x, p.spot.y - s.y) < 0.05 && same(s.kind, s, p));
      const wrong = pieces.find((p) => p.spot && !p.given && !slots.some((s) => s.kind === p.kind && Math.hypot(p.spot.x - s.x, p.spot.y - s.y) < 0.05));
      if (wrong) { wiggle(wrong.g, 8); return; }
      const s = slots.find((q) => !done(q)), rest = s ? pieces.filter((q) => !q.spot && q.kind === s.kind) : [], p = rest.find((q) => same(s.kind, s, q)) ?? rest[0];
      if (!p) return;
      const g = seat(el('g', {}, help), () => [cx + s.x * unit, cy + s.y * unit, unit / 100]);
      g.innerHTML = `<g transform="rotate(${s.turn * 45}) scale(${s.flip ? -1 : 1} 1)">${poly(s.kind, `fill="${COLORS[p.i]}" fill-opacity=".35" stroke="#5f7f6c" stroke-width="6" stroke-dasharray="14 12"`)}</g>`;
      everyFrame(g, (t) => g.setAttribute('opacity', 0.65 + 0.35 * Math.sin(t * 3)));
      wiggle(p.g, 9);
    }
    everyFrame(help, (t) => { clock = t; if (!over && t - since > STUCK) { since = t; show(); } });

    /** 조각이 한 번 반짝 모였다가 둥근 그림으로 바뀐다. 맞춘 칠교는 왼쪽 아래에 작게 남아, 무엇이 무엇이 되었는지 견주어 볼 수 있다. */
    async function alive() {
      help.remove();
      const [art, land] = PICTURES[name], box = () => BOARD[view.tall ? 'tall' : 'wide'];
      const scene = put(layer, ''), body = seat(el('g', {}, layer), () => [cx, cy, unit / 100]);
      scene.setAttribute('opacity', 0);
      adapt(scene, (t) => { const [bx, by, bw, bh] = BOARD[t ? 'tall' : 'wide']; scene.innerHTML = `<clipPath id="tg"><rect x="${bx - bw / 2}" y="${by - bh / 2}" width="${bw}" height="${bh}" rx="34"/></clipPath><g clip-path="url(#tg)"><g transform="translate(${bx} ${by})">${LANDS[land](bw / 2, bh / 2)}</g></g>`; });
      for (const p of pieces) { body.append(p.g); seat(p.g, () => [p.spot.x * 100, p.spot.y * 100, 1]); }
      say(tangramDone(name));
      fade(target, 1, 0, 300);
      const { x, y, k } = body.pos;
      await tween(body, 520, (t) => move(body, x, y, k * (1 + 0.07 * Math.sin(Math.PI * t))));
      // 그림은 크기가 제각각이라 재어서 판에 맞춘다
      const holder = put(layer, ''), bob = el('g', {}, holder), pic = put(bob, art);
      holder.setAttribute('opacity', 0);
      const b = pic.getBBox(), big = () => { const [bx, by, bw, bh] = box(), q = Math.min((bw * 0.62) / b.width, (bh * 0.56) / b.height); return [bx, /nod|walk|hop/.test(shape.act) && land !== 'water' ? by + bh * 0.27 - (b.height * q) / 2 : by - bh * 0.05, q]; }; // 땅에 사는 것은 땅을 딛고 선다
      move(pic, -(b.x + b.width / 2), -(b.y + b.height / 2), 1);
      seat(holder, big);
      const [hx, hy, hk] = big(), small = () => { const [bx, by, bw, bh] = box(), q = 104 / Math.max(shape.w, shape.h) / 100; return [bx - bw / 2 + 84, by + bh / 2 - 84, q]; };
      sound.good();
      fade(scene, 0, 1, 700);
      const card = put(layer, '<rect x="-66" y="-66" width="132" height="132" rx="26" fill="#fbf7ea"/>');
      card.setAttribute('opacity', 0); seat(card, small); layer.insertBefore(card, body);
      seat(card, () => [...small().slice(0, 2), 1]);
      settle(body, 800, small); fade(card, 0, 1, 800);
      fade(holder, 0, 1, 500);
      await tween(bob, 800, (t) => { move(holder, hx, hy, hk * (0.35 + 0.65 * t + 0.1 * Math.sin(Math.PI * t))); });
      seat(holder, big);
      const h = b.height / 2, act = {
        nod: (t) => `translate(0 ${h}) scale(${1 + 0.02 * Math.sin(t * 4)} ${1 - 0.035 * Math.sin(t * 4)}) translate(0 ${-h})`,
        swim: (t) => `translate(${-h * 0.18 * Math.sin(t * 1.6)} ${h * 0.05 * Math.sin(t * 3.2)}) rotate(${3 * Math.sin(t * 2.4)})`,
        walk: (t) => `translate(${h * 0.2 * Math.sin(t * 1.5)} ${-h * 0.05 * Math.abs(Math.sin(t * 5))}) rotate(${2 * Math.sin(t * 5)})`,
        hop: (t) => `translate(0 ${-h * 0.22 * Math.abs(Math.sin(t * 3.4))})`,
        fly: (t) => `translate(${h * 0.2 * Math.sin(t * 1.4)} ${-h * 0.14 * Math.sin(t * 2.6)}) scale(${0.86 + 0.14 * Math.cos(t * 7)} 1)`,
        rise: (t) => `translate(${h * 0.012 * Math.sin(t * 40)} ${-h * 0.12 * (1 - Math.cos(t * 1.4))})`,
      }[shape.act];
      everyFrame(bob, (t) => bob.setAttribute('transform', act(t)));
      await wait(layer, 3400);
      finish();
    }
    // 자동 점검에서 읽는 것
    layer.peek = () => pieces.map((p) => {
      const free = open.filter((q) => q.kind === p.kind && (level === 3 ? !pieces.some((o) => o.spot && Math.hypot(o.spot.x - q.x, o.spot.y - q.y) < 0.05) : !q.by));
      const s = p.slot || free.find((q) => q.i === p.i) || free[0];
      let taps = 0;
      if (s && !p.spot) for (const t = { turn: p.turn, flip: p.flip, n: p.taps ?? 0 }; !same(p.kind, s, t) && taps < 9; taps++) { t.turn += 1; t.n += 1; if (p.kind === 'P' && t.n % 4 === 0) t.flip = 1 - t.flip; }
      return { i: p.i, kind: p.kind, done: Boolean(p.spot), x: p.g.pos?.x, y: p.g.pos?.y, taps, to: s && [cx + s.x * unit, cy + s.y * unit] };
    });
    layer.stuck = () => { since = clock - STUCK - 1; };
    say(tangramStart(name));
    chrome(layer, { line: '#b9a47c', sun: '#d9a24f', panel: '#f3ead3' });
  }), stories.tangram(nextTheme('tangramTale', TALES)));
}
