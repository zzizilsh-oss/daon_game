// 바다 낚시: 손가락으로 낚싯바늘을 움직여 바다 친구를 데려온다. 놓치거나 틀리는 일이 없고, 부탁하지 않은 친구는 인사하고 바다로 돌아간다.
import { ART } from '../art.js';
import { put, el, move, place, line, wait, tween, glide, fade, everyFrame, settings, sound, say, note, nextTheme, touchable, adapt, either, seat, view, rand, pick, shuffle } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { SAY } from '../lines.js';
import { palSwimmers } from '../pals.js';
import { stories } from '../stories.js';

// 몇 마리를 부탁하는지, 부탁하지 않은 친구 수, 빠르기, 무는 거리, 놀라 달아나는지
export const LEVELS = { 1: { ask: 5, extra: 2, pace: 0.7, bite: 78, any: true }, 2: { ask: 7, extra: 4, pace: 1.1, bite: 52 }, 3: { ask: 9, extra: 4, pace: 1.45, bite: 46, shy: true } };
const STUCK = 20, SNIFF = 0.55, LIFT = 46; // 이만큼(초) 못 잡으면 알려 주기, 부탁하지 않은 친구가 매달리기까지, 손가락에 가리지 않게 바늘을 올리는 높이
const area = (t) => (t ? { l: 60, r: 684, top: 292, y: 385, end: 905, bed: 962, W: 744, H: 1133 } : { l: 70, r: 1063, top: 176, y: 262, end: 552, bed: 612, W: 1133, H: 744 });
const spots = { boat: (t) => (t ? [188, 286, 0.94] : [258, 170, 0.94]), tip: (t) => (t ? [372, 226] : [436, 122]), tub: (t) => (t ? [556, 298, 0.98] : [866, 182, 0.98]) };
const between = (v, a, b) => Math.max(a, Math.min(b, v));
const flying = new Set(['swim', 'slow', 'puff']);

/** 물 위로 튀는 물방울 */
async function splash(layer, x, y, k = 1.6) {
  const g = put(layer, ART.fishing.splash, x, y, k * 0.5);
  g.setAttribute('pointer-events', 'none');
  await Promise.all([glide(g, x, y - 14, k, 420), fade(g, 1, 0, 520)]);
  g.remove();
}

const CALM = 1.5; // 판이 열리고 이만큼(초)은 아무도 물지 않는다. 그 사이 친구들이 바다로 헤엄쳐 들어온다

export function start(root) {
  const { seas, hook: HOOK, tub: TUB } = ART.fishing;
  const opening = nextTheme('fishing', seas);
  playRounds(root, 3, (layer, round) => new Promise((finish) => {
    const level = LEVELS[settings.fishing], name = round ? nextTheme('fishing', seas) : opening, sea = seas[name], deep = name === 'deep';
    const guests = palSwimmers(level.ask === 5 ? 3 : 4) ?? {}, cast = { ...ART.fishing.cast, ...guests };
    let box = area(view.tall), over = false;
    either(layer, sea.wide, sea.tall);

    // ---- 바위와 산호, 물풀 ----
    const weeds = [], dens = {}, back = el('g', {}, layer), swimmers = el('g', {}, layer), front = el('g', {}, layer);
    const stand = (parent, art, u, dy, k) => seat(put(parent, art), (t) => { const b = area(t); return [b.l + (b.r - b.l) * u, b.bed + dy, t ? k * 0.88 : k]; });
    const slots = [0.03, 0.2, 0.38, 0.58, 0.77, 0.96].map((u) => u + (rand(7) - 3) / 100), order = shuffle(slots.slice(1, 5));
    for (const [who, art] of Object.entries(sea.den)) { const u = order.pop(); dens[who] = { u }; stand(front, art, u, 14, 1.05); }
    shuffle(sea.reef).slice(0, 4).forEach((art, i) => { const u = [slots[0], slots[5], ...order][i]; stand(i % 2 ? front : back, art, u, i % 2 ? 26 : 4, 1 + rand(3) / 10); });
    [...slots.slice(0, 2), slots[4], slots[5]].forEach((u, i) => { const w = stand(back, pick(sea.kelp), u + (i % 2 ? 0.055 : -0.03), 8, 1); weeds.push(w); });
    const bubbles = Array.from({ length: 9 }, (_, i) => ({ n: put(front, '<circle r="7" fill="#fff" opacity=".28"/><circle cx="-2" cy="-2" r="2" fill="#fff" opacity=".7"/>'), u: (i * 0.618 + 0.1) % 1, v: 34 + (i % 4) * 9, at: (i * 0.377) % 1 }));

    swimmers.dataset.swim = '';
    // ---- 바다 친구들 ----
    const pals = Object.keys(guests), sorted = shuffle(sea.cast), kinds = [...shuffle([...pals, ...sorted.slice(0, level.ask - pals.length)]), ...sorted.slice(level.ask - pals.length)], wanted = kinds.slice(0, level.ask), others = kinds.slice(level.ask);
    const crowd = [...wanted, ...Array.from({ length: level.extra }, (_, i) => others[i % others.length])];
    const spread = shuffle(crowd.map((_, i) => (i + 0.5) / crowd.length));
    const dusk = deep ? put(layer, '<radialGradient id="lamp" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="250"><stop offset="0" stop-color="#14223c" stop-opacity="0"/><stop offset=".55" stop-color="#14223c" stop-opacity=".12"/><stop offset="1" stop-color="#14223c" stop-opacity=".66"/></radialGradient>') : null;
    const lights = el('g', { 'pointer-events': 'none' }, layer);
    if (dusk) { // 깊은 바다는 바늘에 달린 등불 둘레만 밝다. 물 위는 어두워지지 않는다
      const id = `sea${rand(1e9)}`, clip = el('clipPath', { id }, layer), hole = el('rect', { width: 1133 }, clip), inner = el('g', { 'clip-path': `url(#${id})`, 'pointer-events': 'none' }, layer);
      adapt(inner, (t) => { hole.setAttribute('y', area(t).top + 6); hole.setAttribute('height', 1200); });
      inner.append(dusk); dusk.insertAdjacentHTML('beforeend', '<rect x="-1500" y="-1500" width="3000" height="3000" fill="url(#lamp)"/>');
      layer.insertBefore(inner, lights);
    }
    /** 처음에는 바다가 비어 있고, 가까운 쪽 화면 밖에서 제자리까지 헤엄쳐 들어온다. */
    const enter = (f, t) => {
      const u = between((t - f.late) / 1.9, 0, 1), from = f.side < 0 ? -60 - 110 * f.size : box.W + 60 + 110 * f.size;
      f.x = from + (f.to.x - from) * (1 - (1 - u) ** 2); f.y = f.lane;
      if (u === 1) f.state = 'free';
    };
    const make = (kind, i, asked) => {
      const { art, move: way, glow, size } = cast[kind], n = put(swimmers, `<g>${art}</g>`), den = dens[kind];
      const f = { kind, asked, way: level.any && way === 'hide' ? 'swim' : way, n, light: glow ? put(lights, glow) : null, dir: rand(2) ? 1 : -1, turn: 0, x: 0, y: 0, k: size, size, rot: 0, seed: Math.random() * 9, v: (26 + rand(20)) * level.pace, state: 'free', sniff: 0, clock: Math.random() * 3, scare: 0, den };
      f.turn = f.dir; n.dataset.fish = kind; if (asked) n.dataset.asked = '';
      f.x = box.l + (box.r - box.l) * spread[i]; f.lane = box.y + (box.end - box.y) * ((i * 0.618 + 0.13) % 1); f.y = f.lane;
      if (f.way === 'floor') f.y = f.lane = box.bed - 14 + rand(20);
      if (f.way === 'slow') f.v *= 0.8;
      if (f.way === 'hide') { f.x = box.l + (box.r - box.l) * den.u; f.y = f.lane = box.bed - 26; f.hidden = true; f.seed = -Math.PI / 2 - Math.random() * 0.8; return f; } // 집에 숨은 채로 시작한다
      f.state = 'come'; f.to = { x: f.x, y: 0 }; f.side = f.x < (box.l + box.r) / 2 ? -1 : 1; f.dir = f.turn = -f.side; f.late = 0.2 + Math.random() * 1.1; enter(f, 0);
      return f;
    };
    const fish = crowd.map((kind, i) => make(kind, i, i < level.ask));
    [...fish].sort((a, b) => b.size - a.size).forEach((f) => swimmers.append(f.n)); // 큰 친구가 작은 친구를 가리지 않게 뒤에 둔다
    const halo = put(lights, '<circle r="66" fill="none" stroke="#fdf3c8" stroke-width="7" stroke-dasharray="2 20" stroke-linecap="round"/>');
    halo.setAttribute('opacity', 0); halo.dataset.role = 'ring';

    // ---- 배와 낚싯대, 튜브 ----
    const tubBack = seat(put(layer, TUB[0]), spots.tub), aboard = el('g', { 'pointer-events': 'none' }, layer), tubFront = seat(put(layer, TUB[1]), spots.tub);
    const boat = seat(put(layer, `<g transform="translate(-6 -30) scale(.86)">${sea.captain}</g>${sea.boat}`), spots.boat);
    const rod = el('path', { fill: 'none', stroke: '#7a5f49', 'stroke-width': 7, 'stroke-linecap': 'round' }, layer), string = el('path', { fill: 'none', stroke: '#f6f3e8', 'stroke-width': 3 }, layer);
    const lure = put(layer, HOOK), pull = { x: 0, y: 0 };
    lure.dataset.role = 'hook';
    chrome(layer, { panel: '#eef2ea', plain: true });

    // ---- 부탁한 친구들 ----
    either(layer, '<rect x="166" y="662" width="800" height="72" rx="28" fill="#8a7462"/><rect x="166" y="655" width="800" height="72" rx="28" fill="#fbf7ea"/>', '<rect x="32" y="1016" width="680" height="96" rx="32" fill="#8a7462"/><rect x="32" y="1009" width="680" height="96" rx="32" fill="#fbf7ea"/>');
    const wish = wanted.map((kind, i) => {
      const n = put(layer, level.any ? '<circle r="40" fill="#cfe3e6"/><circle cx="-12" cy="-13" r="8" fill="#fff"/>' : cast[kind].art);
      const b = n.getBBox(), wide = Math.max(b.width, b.height * 1.12);
      seat(n, (t) => { const s = (t ? 660 : 780) / level.ask, k = Math.min((t ? 76 : 62) / b.height, (s - 16) / wide, 0.8); return [(t ? 372 : 566) + (i - (level.ask - 1) / 2) * Math.min(s, 124) - (b.x + b.width / 2) * k, (t ? 1057 : 691) - (b.y + b.height / 2) * k, k]; });
      n.dataset.wish = kind;
      return n;
    });
    let caught = 0;

    // ---- 손가락과 바늘 ----
    const hook = { x: 0, y: 0, vx: 0, vy: 0 }, goal = { x: 0, y: 0 };
    let held = false, touched = false, load = null, idle = 0, lag = 0;
    const rest = () => { const [x] = spots.tip(view.tall); goal.x = x + 40; goal.y = box.top + (view.tall ? 190 : 130); };
    const aim = (p, up = LIFT) => { goal.x = between(p.x, 30, box.W - 30); goal.y = between(p.y - up, box.top + 6, box.bed - 24); };
    rest(); hook.x = goal.x; hook.y = box.top - 30;
    const water = el('rect', { fill: 'transparent' }, layer);
    water.dataset.role = 'water';
    adapt(water, (t) => { const a = area(t); for (const [k, v] of Object.entries({ y: a.top - 40, width: a.W, height: a.bed + 40 - a.top + 40 })) water.setAttribute(k, v); });
    touchable(water, { down: (p) => { held = touched = true; aim(p); }, start: (p) => { held = touched = true; aim(p); }, move: aim, end: () => { held = false; }, tap: (p) => { held = false; touched = true; aim(p, 0); }, enabled: () => !over });
    adapt(water, (t) => { // 돌리면 바다 안의 자리를 새 바다의 같은 비율 자리로 옮긴다
      const b = area(t), old = box;
      if (b.W === old.W) return;
      const fit = (q) => { q.x = b.l + ((q.x - old.l) / (old.r - old.l)) * (b.r - b.l); q.y = b.y + ((q.y - old.y) / (old.end - old.y)) * (b.end - b.y); };
      for (const f of fish) { const gap = old.bed - f.lane; fit(f); if (f.to) fit(f.to); f.lane = f.way === 'floor' || f.way === 'hide' ? b.bed - gap : between(f.y, b.y, b.end); f.goal = null; if (f.way === 'floor' || f.way === 'hide') f.y = f.lane; }
      box = b; fit(hook); held = false; rest(); hook.vx = hook.vy = 0;
    });

    // ---- 헤엄 ----
    const swim = (f, t, dt) => {
      const near = Math.hypot(f.x - hook.x, f.y - hook.y), quick = Math.hypot(hook.vx, hook.vy);
      f.clock -= dt;
      if (level.shy && !load && near < 150 && quick > 420 && f.way !== 'floor' && f.way !== 'hide' && f.scare <= 0) { f.scare = 0.7; f.dir = f.x > hook.x ? 1 : -1; }
      f.scare -= dt;
      if (flying.has(f.way)) {
        f.x += f.dir * f.v * (f.scare > 0 ? 6 : 1) * dt;
        f.y = f.lane + Math.sin(t * (f.way === 'slow' ? 0.7 : 1.3) + f.seed) * (f.way === 'slow' ? 34 : 16);
        f.rot = f.dir * Math.cos(t * 1.3 + f.seed) * 5;
        if (f.way === 'puff') f.k += ((near < 150 ? 1.42 : 1) * f.size - f.k) * Math.min(1, dt * 7);
      } else if (f.way === 'dart') { // 가만히 떠 있다가 한 번씩 쑥 움직인다
        if (f.clock <= 0 || (f.scare > 0.6 && f.clock < 1)) { f.clock = (2.6 + Math.random() * 2) / level.pace; f.goal = { x: between(f.x + f.dir * (150 + rand(150)), box.l, box.r), y: box.y + rand(box.end - box.y) }; f.dir = f.goal.x > f.x ? 1 : -1; f.lane = f.y; }
        if (f.goal) { const s = Math.min(1, dt * 2.4); f.x += (f.goal.x - f.x) * s; f.lane += (f.goal.y - f.lane) * s; }
        f.y = f.lane + Math.sin(t * 1.8 + f.seed) * 8;
      } else if (f.way === 'bob') { f.x += f.dir * f.v * 0.45 * (f.scare > 0 ? 6 : 1) * dt; f.y = f.lane + Math.sin(t * 0.9 + f.seed) * 46; f.rot = Math.sin(t * 0.9 + f.seed) * 5; }
      else if (f.way === 'floor') { if (f.clock <= 0) { f.rests = !f.rests; f.clock = f.rests ? 1 + Math.random() * 1.6 : 2 + Math.random() * 3; if (!f.rests && rand(3) === 0) f.dir *= -1; } if (!f.rests) { f.x += f.dir * f.v * 1.5 * dt; f.y = f.lane - Math.abs(Math.sin(t * 9 + f.seed)) * 5; } }
      else { // 집에서 나왔다 들어갔다 한다
        const out = Math.sin((t * level.pace) / 1.9 + f.seed) * 1.7, u = between((out + 1) / 1.5, 0, 1), home = box.l + (box.r - box.l) * f.den.u, side = f.den.u > 0.6 ? -1 : 1;
        f.hidden = u < 0.35; f.dir = f.scare > 0 ? -side : side; f.x = home + side * 128 * u; f.y = f.lane - 84 * u + Math.sin(t * 2) * 5;
      }
      if (f.way !== 'hide') { const wall = Math.max(0, f.size - 1) * 75; if (f.x < box.l + wall) f.dir = 1; if (f.x > box.r - wall) f.dir = -1; } // 큰 친구는 벽에서 더 일찍 돌아선다
      f.turn += (f.dir - f.turn) * Math.min(1, dt * 6);
    };
    /** 그림은 왼쪽을 본다. 오른쪽으로 갈 때는 뒤집는다. */
    const pose = (f, wag) => {
      const flat = Math.abs(f.turn) < 0.12 ? 0.12 * Math.sign(f.turn || 1) : f.turn, upright = cast[f.kind].mouth[0] === 0;
      const k = f.k * (view.tall ? 0.92 : 1);
      move(f.n, f.x, f.y, k, f.rot, upright ? 1 : -flat);
      if (!upright) f.n.firstChild.setAttribute('transform', `scale(${1 + wag * 0.035} 1)`); // 꼬리를 치듯 몸이 살짝 늘었다 준다
      if (f.light) { f.light.setAttribute('transform', f.n.getAttribute('transform')); f.light.setAttribute('opacity', (f.state === 'free' || f.state === 'come') && !f.hidden ? 1 : 0); }
    };

    // ---- 물기, 끌어올리기 ----
    const bite = (f) => { load = f; f.state = 'up'; f.k = f.size; f.n.removeAttribute('opacity'); front.after(f.n); idle = 0; note(330, 0, 0.3, 0.06); note(440, 0.1, 0.4, 0.06); if (deep) f.n.dataset.lit = ''; };
    const hang = (f, t) => {
      const [mx, my] = cast[f.kind].mouth, upright = mx === 0, sway = between(-hook.vx * 0.04, -26, 26) + Math.sin(t * 7) * 7;
      f.rot = upright ? sway : 90 + sway; f.turn = -1;
      const a = (f.rot * Math.PI) / 180, k = f.k * (view.tall ? 0.92 : 1);
      f.x = hook.x + 8 - (mx * Math.cos(a) - my * Math.sin(a)) * k; f.y = hook.y + 44 - (mx * Math.sin(a) + my * Math.cos(a)) * k;
    };
    const hop = (n, to, high, ms, rot) => { const a = { ...n.pos }; return tween(n, ms, (t) => move(n, a.x + (to[0] - a.x) * t, a.y + (to[1] - a.y) * t - Math.sin(Math.PI * t) * high, a.k + (to[2] - a.k) * t, a.rot + (rot - a.rot) * t)); };
    const seatIn = (i, size) => (t) => { const [x, y, k] = spots.tub(t), n = level.ask; return [x + (i - (n - 1) / 2) * Math.min(50, 212 / n) * k, y - 20 * k + (i % 2 ? 6 : -4), 0.56 * between(size, 0.8, 1.3)]; };
    const land = async (f) => {
      load = null; f.state = 'air'; f.n.firstChild.removeAttribute('transform');
      splash(layer, f.x, box.top);
      const i = level.any ? wish.findIndex((n) => !n.dataset.met) : wanted.indexOf(f.kind), ours = i >= 0 && !wish[i].dataset.met;
      rest();
      if (ours) {
        wish[i].dataset.met = '1'; const spot = seatIn(caught, f.size); f.n.size = f.size; caught += 1;
        over = caught === level.ask;
        fish.splice(fish.indexOf(f), 1);
        layer.insertBefore(f.n, tubBack.nextSibling.nextSibling); move(f.n, f.x, f.y, f.k, f.rot);
        sound.good(); if (!over) say(...(cast[f.kind].told ?? [cast[f.kind].name]));
        const gone = wish[i]; glide(gone, gone.pos.x, gone.pos.y - 20, gone.pos.k * 1.15, 500); fade(gone, 1, 0, 500).then(() => gone.setAttribute('display', 'none'));
        await hop(f.n, spot(view.tall), 90, 900, 0);
        f.n.dataset.home = ''; aboard.append(f.n); seat(f.n, spot); f.state = 'home'; splash(layer, f.n.pos.x, f.n.pos.y + 20, 1.1);
        if (over) farewell();
      } else { // 부탁하지 않은 친구는 한 바퀴 돌고 바다로 돌아간다
        sound.soft(); say(SAY.fishBack);
        const x = between(f.x + (f.x > box.W / 2 ? -190 : 190), box.l + 40, box.r - 40);
        await hop(f.n, [x, box.top + 20, f.k], 120, 1000, f.rot + 270);
        splash(layer, x, box.top); if (f.size > 1) swimmers.prepend(f.n); else swimmers.append(f.n);
        Object.assign(f, { x, y: box.y, rot: 0, turn: f.dir, sniff: -3, clock: 1 }); // 잠시 동안은 다시 매달리지 않는다
        f.lane = f.way === 'floor' || f.way === 'hide' ? box.bed - 14 : box.y + rand(box.end - box.y);
        await tween(f.n, 900, (t) => { f.y = box.top + 20 + (f.lane - box.top - 20) * t; move(f.n, f.x, f.y, f.k, 0); });
        f.state = 'free';
      }
    };
    /** 다 모이면 인사하고 모두 바다로 돌아간다. */
    const farewell = async () => {
      say(SAY.fishDone);
      await wait(layer, 1600);
      const all = [...aboard.childNodes];
      for (let r = 0; r < 2; r++) await Promise.all(all.map(async (n, i) => { await wait(n, 1 + i * 60); const [x, y, k] = n.pos ? [n.pos.x, n.pos.y, n.pos.k] : []; await tween(n, 420, (t) => move(n, x, y - Math.sin(Math.PI * t) * 22, k)); }));
      await Promise.all(all.map(async (n, i) => {
        await wait(n, 1 + i * 170);
        layer.append(n);
        const t = view.tall, x = box.l + (box.r - box.l) * ((i + 0.7) / (level.ask + 0.4));
        await hop(n, [x, box.top + 16, n.size * 0.85], 80 + (i % 3) * 20, 850, -200);
        splash(layer, x, box.top); note([392, 440, 523, 587][i % 4], 0, 0.5, 0.05);
        move(n, x, box.top + 16, n.size * 0.85, 0);
        if (t === view.tall) await Promise.all([glide(n, x + (i % 2 ? 70 : -70), box.y + 90 + (i % 3) * 80, n.size, 1300, 0), fade(n, 1, 0, 1500)]); else n.remove();
      }));
      finish();
    };

    layer.stuck = () => { idle = STUCK; }; // 자동 점검용
    say(level.any ? SAY.fishAny : SAY.fish);
    let last = 0;
    everyFrame(layer, (t) => {
      const dt = Math.min(0.06, t - last); last = t;
      // 바늘은 손가락을 부드럽게 따라간다. 친구가 매달리면 저절로 올라오고, 손으로 더 빨리 올려도 된다
      if (load) { goal.y = Math.min(goal.y, hook.y - 60); if (!held) goal.x += (box.W * 0.5 - goal.x) * dt * 0.6; }
      const s = 1 - Math.exp(-dt * (load ? 4.6 : 9)), ox = hook.x, oy = hook.y;
      hook.x += (goal.x - hook.x) * s; hook.y += (goal.y - hook.y) * s;
      if (dt > 0) { hook.vx += ((hook.x - ox) / dt - hook.vx) * 0.3; hook.vy += ((hook.y - oy) / dt - hook.vy) * 0.3; }
      const idleSway = held || load ? 0 : Math.sin(t * 1.4) * 3;
      move(lure, hook.x, hook.y, view.tall ? 1.05 : 1.12, between(-hook.vx * 0.03, -22, 22) + idleSway);
      const [bx, by] = spots.boat(view.tall), [tx, ty0] = spots.tip(view.tall), rock = Math.sin(t * 1.1) * 2.4, bend = load ? 20 + Math.sin(t * 9) * 3 : between(hook.vy * 0.012, -5, 9), ty = ty0 + rock + bend;
      lag += (hook.x - lag) * Math.min(1, dt * 5);
      rod.setAttribute('d', `M${bx + 20} ${by - 62 + rock}Q${(bx + tx) / 2 + 30} ${ty0 - 34 + rock} ${tx} ${ty}`);
      string.setAttribute('d', `M${tx} ${ty}Q${(tx + lag) / 2 + (lag - hook.x) * 0.4} ${(ty + hook.y) / 2 + (load ? 0 : 26)} ${hook.x - 6} ${hook.y - 6}`);
      place(boat, bx, by + rock, spots.boat(view.tall)[2], Math.sin(t * 0.8) * 1.2);
      dusk?.setAttribute('transform', `translate(${hook.x.toFixed(1)} ${(hook.y + 20).toFixed(1)})`);
      weeds.forEach((w, i) => { const [x, y, k] = w.seatAt(view.tall); w.setAttribute('transform', `translate(${x} ${y}) scale(${k}) skewX(${(Math.sin(t * 0.8 + i * 1.7) * 5).toFixed(2)})`); });
      bubbles.forEach(({ n, u, v, at }, i) => { const span = box.bed - box.top - 20, y = (at * span + v * t) % span; n.setAttribute('transform', `translate(${(u * box.W + Math.sin(t + i) * 9).toFixed(1)} ${(box.bed - y).toFixed(1)}) scale(${0.6 + (i % 3) * 0.3})`); });

      for (const f of [...fish]) {
        if (f.state === 'come') { enter(f, t); pose(f, Math.sin(t * 11 + f.seed)); } else if (f.state === 'free') { swim(f, t, dt); pose(f, Math.sin(t * 8 + f.seed)); } else if (f.state === 'up') { hang(f, t); pose(f, Math.sin(t * 16)); if (hook.y < box.top + 14) land(f); }
      }
      if (load || over) { halo.setAttribute('opacity', 0); return; }
      // 바늘 끝에서 가까운 친구가 문다. 부탁한 친구는 닿자마자, 다른 친구는 잠깐 머물러야 매달린다
      const ex = hook.x + 12, ey = hook.y + 34, reach = (f) => { const [mx, my] = cast[f.kind].mouth.map((v) => v * f.size); return Math.min(Math.hypot(f.x + (mx ? -mx * Math.sign(f.turn || 1) : 0) - ex, f.y + my - ey), Math.hypot(f.x - ex, f.y - ey) + 6 - Math.max(0, f.size - 1) * 40); };
      if (t > CALM && touched && hook.y > box.top + 24) { // 바늘을 한 번이라도 움직여야 잡힌다
        const open = fish.filter((f) => (f.state === 'free' || (f.state === 'come' && f.x > box.l && f.x < box.r)) && !f.hidden && f.scare <= 0).map((f) => [reach(f), f]).sort((a, b) => a[0] - b[0]);
        const hit = open.find(([d, f]) => (level.any || f.asked) && d < level.bite);
        if (hit) bite(hit[1]);
        else for (const [d, f] of open) { f.sniff = d < 44 ? f.sniff + dt : Math.min(f.sniff + dt, 0); if (f.sniff > SNIFF) { f.sniff = 0; bite(f); break; } }
      }
      idle += dt;
      const lost = idle > STUCK && fish.find((f) => f.asked && !f.hidden && f.state === 'free');
      halo.setAttribute('opacity', lost ? 0.55 + 0.35 * Math.sin(t * 3) : 0);
      if (lost) move(halo, lost.x, lost.y, Math.max(0.8, lost.size), (t * 20) % 360);
    });
  }), stories.fishing(opening));
}
