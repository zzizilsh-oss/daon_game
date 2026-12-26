// 칠교 놀이: 일곱 조각을 손가락으로 옮기고, 톡 눌러 돌려서 그림을 맞춘다. 다 맞추면 그림이 살아 움직인다.
import { ART } from '../art.js';
import { put, el, move, wiggle, wait, tween, fade, everyFrame, settings, sound, say, line, nextTheme, touchable, adapt, seat, settle, view, rand, INK } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { SAY, tangramStart, tangramDone } from '../lines.js';
import { stories } from '../stories.js';

const { kinds: KINDS, colors: COLORS, base: BASE, shapes: SHAPES } = ART.tangram;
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
const TRAY = { wide: 0.68, tall: 0.6 }; // 기다리는 조각은 조금 작게
const BOARD = { wide: [540, 412, 600, 608], tall: [372, 446, 680, 640] };
const poly = (kind, extra) => `<polygon points="${BASE[kind].map((v) => v.map((n) => n * 100).join(' ')).join(' ')}" stroke-linejoin="round" ${extra}/>`;

export function start(root) {
  const first = nextTheme('tangram', SHAPES);
  playRounds(root, 3, (layer, round) => new Promise((finish) => {
    const name = round ? nextTheme('tangram', SHAPES) : first, shape = SHAPES[name], level = settings.tangram;
    layer.dataset.tangram = name;
    const slots = shape.slots.map(([x, y, turn, flip], i) => ({ x, y, turn, flip, kind: KINDS[i], color: COLORS[i], by: null }));
    const whole = slots.map((s) => solid(s.kind, s));
    let unit = 90, cx = 0, cy = 0, over = false, clock = 0, since = 0;

    // 나무 책상, 조각 쟁반, 그림판
    const desk = el('g', { 'pointer-events': 'none' }, layer);
    adapt(desk, (t) => {
      const [bx, by, bw, bh] = BOARD[t ? 'tall' : 'wide'];
      cx = bx; cy = by; unit = Math.min((bw - 60) / shape.w, (bh - 60) / shape.h, t ? 108 : 100);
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

    const pieces = KINDS.map((kind, i) => {
      const flips = kind === 'P' ? 2 : 1, piece = { kind, i, turn: 0, flip: 0, slot: null, spot: null, loose: false };
      if (level === 1) Object.assign(piece, { turn: slots[i].turn, flip: slots[i].flip });
      // 처음부터 맞는 방향으로 놓인 조각이 없게 한다
      else do { piece.turn = rand(8); piece.flip = rand(flips); } while (slots.some((s) => s.kind === kind && same(kind, s, piece)));
      const g = piece.g = put(set, '');
      g.dataset.piece = i;
      const spin = piece.spin = el('g', {}, g);
      spin.innerHTML = poly(kind, 'fill="transparent" stroke="transparent" stroke-width="44"') + poly(kind, `fill="${COLORS[i]}" stroke="${COLORS[i]}" stroke-width="2"`) + poly(kind, 'fill="none" stroke="#fffaf0" stroke-opacity=".55" stroke-width="4" transform="scale(.86)"');
      // 기울기와 뒤집기는 안쪽 묶음이, 자리와 크기는 바깥 묶음이 맡는다
      const show = (deg, fx) => spin.setAttribute('transform', `rotate(${deg}) scale(${fx} 1)`);
      show(piece.turn * 45, piece.flip ? -1 : 1);
      const home = (t) => { const [x, y] = HOMES[t ? 'tall' : 'wide'][i]; return [x, y, (unit / 100) * TRAY[t ? 'tall' : 'wide']]; };
      const onBoard = () => [cx + piece.spot.x * unit, cy + piece.spot.y * unit, unit / 100];
      seat(g, home);

      const others = () => pieces.filter((p) => p !== piece && p.spot).map((p) => solid(p.kind, p.spot));
      /** 놓인 자리가 맞으면 붙인다. 아이가 놓거나 돌렸을 때만 부른다. */
      const check = () => {
        const at = { x: (g.pos.x - cx) / unit, y: (g.pos.y - cy) / unit, turn: piece.turn, flip: piece.flip };
        const reach = NEAR / unit, close = (s) => Math.hypot(s.x - at.x, s.y - at.y);
        let to = null;
        if (level === 3) to = fits(kind, at, whole, others(), reach);
        else {
          const s = slots.filter((q) => q.kind === kind && !q.by && close(q) < reach * 1.3).sort((a, b) => close(a) - close(b))[0];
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
        enabled: () => !over,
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
          if (check() === 'turn') hint(g.pos);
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
      const wrong = pieces.find((p) => p.spot && !slots.some((s) => s.kind === p.kind && Math.hypot(p.spot.x - s.x, p.spot.y - s.y) < 0.05));
      if (wrong) { wiggle(wrong.g, 8); return; }
      const s = slots.find((q) => !done(q)), p = s && pieces.find((q) => !q.spot && q.kind === s.kind);
      if (!p) return;
      const g = seat(el('g', {}, help), () => [cx + s.x * unit, cy + s.y * unit, unit / 100]);
      g.innerHTML = `<g transform="rotate(${s.turn * 45}) scale(${s.flip ? -1 : 1} 1)">${poly(s.kind, `fill="${COLORS[p.i]}" fill-opacity=".35" stroke="#5f7f6c" stroke-width="6" stroke-dasharray="14 12"`)}</g>`;
      everyFrame(g, (t) => g.setAttribute('opacity', 0.65 + 0.35 * Math.sin(t * 3)));
      wiggle(p.g, 9);
    }
    everyFrame(help, (t) => { clock = t; if (!over && t - since > STUCK) { since = t; show(); } });

    /** 일곱 조각이 한 덩어리가 되어 눈을 뜨고 움직인다. */
    async function alive() {
      help.remove();
      const body = seat(el('g', {}, layer), () => [cx, cy, unit / 100]), bob = el('g', {}, body);
      for (const p of pieces) { bob.append(p.g); seat(p.g, () => [p.spot.x * 100, p.spot.y * 100, 1]); }
      for (const [x, y] of shape.eyes) el('circle', { cx: x * 100, cy: y * 100, r: 10, fill: INK }, bob);
      say(tangramDone(name));
      const eyes = [...bob.querySelectorAll('circle')];
      await fade(target, 1, 0, 300);
      const h = shape.h * 50, act = {
        nod: (t) => `translate(0 ${h}) scale(${1 + 0.03 * Math.sin(t * 5)} ${1 - 0.05 * Math.sin(t * 5)}) translate(0 ${-h})`,
        swim: (t) => `translate(${-26 * Math.sin(t * 1.6)} ${7 * Math.sin(t * 3.2)}) rotate(${3 * Math.sin(t * 2.4)})`,
        walk: (t) => `translate(${24 * Math.sin(t * 1.5)} ${-6 * Math.abs(Math.sin(t * 5))}) rotate(${2.5 * Math.sin(t * 5)})`,
        hop: (t) => `translate(0 ${-34 * Math.abs(Math.sin(t * 3.4))})`,
        fly: (t) => `translate(${20 * Math.sin(t * 1.4)} ${-16 * Math.sin(t * 2.6)}) scale(${0.9 + 0.1 * Math.cos(t * 7)} 1)`,
        rise: (t) => `translate(${1.6 * Math.sin(t * 40)} ${-30 * (1 - Math.cos(t * 1.4))})`,
      }[shape.act];
      everyFrame(bob, (t) => {
        bob.setAttribute('transform', act(t));
        for (const e of eyes) e.setAttribute('r', t % 2.2 > 2.05 ? 3 : 10);
      });
      await wait(layer, 3600);
      finish();
    }
    // 자동 점검에서 읽는 것
    layer.peek = () => pieces.map((p) => {
      const s = p.slot ?? slots.find((q) => q.kind === p.kind && (level === 3 ? !pieces.some((o) => o.spot && Math.hypot(o.spot.x - q.x, o.spot.y - q.y) < 0.05) : !q.by));
      let taps = 0;
      if (s && !p.spot) for (const t = { turn: p.turn, flip: p.flip, n: p.taps ?? 0 }; !same(p.kind, s, t) && taps < 9; taps++) { t.turn += 1; t.n += 1; if (p.kind === 'P' && t.n % 4 === 0) t.flip = 1 - t.flip; }
      return { i: p.i, kind: p.kind, done: Boolean(p.spot), x: p.g.pos?.x, y: p.g.pos?.y, taps, to: s && [cx + s.x * unit, cy + s.y * unit] };
    });
    layer.stuck = () => { since = clock - STUCK - 1; };
    say(tangramStart(name));
    chrome(layer, { line: '#b9a47c', sun: '#d9a24f', panel: '#f3ead3' });
  }), stories.tangram?.(first));
}
