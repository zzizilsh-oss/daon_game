// 공룡 발굴: 톡 누르면 곡괭이로 땅을 깨고, 문지르면 솔로 흙을 털어 뼈를 찾는다. 알을 톡톡 깨면 아기 공룡이 나온다. 틀리는 일이 없다.
import { ART } from '../art.js';
import { put, el, move, line, text, wait, tween, glide, fade, wiggle, everyFrame, settings, sound, say, note, nextTheme, touchable, onTap, adapt, either, seat, view, rand, pick, shuffle } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { SAY, FOSSILS, dinoFound, babyBorn } from '../lines.js';
import { stories } from '../stories.js';

// 땅의 칸 수, 땅을 깨는 곡괭이질 수, 알과 다른 화석의 수, 솔질 한 번에 털리는 정도
export const LEVELS = { 1: { cols: 4, rows: 3, hits: 1, eggs: 1, finds: 1, rub: 0.035 }, 2: { cols: 4, rows: 4, hits: 2, eggs: 2, finds: 2, rub: 0.022 }, 3: { cols: 5, rows: 4, hits: 3, eggs: 2, finds: 2, rub: 0.015 } };
const STUCK = 14, SWING = 0.4, REACH = 40, CLEAN = 0.88, TAPS = 3; // 이만큼(초) 막히면 알려 주기, 누르고 있을 때 곡괭이질 간격, 솔의 크기, 이만큼 털면 다 턴 것, 알을 깨는 횟수
// 바닷속에서 배웅하는 아기들은 공기 방울 안에 있다
const BUBBLE = '<circle cx="4" cy="-52" r="72" fill="#fff" opacity=".22"/><circle cx="4" cy="-52" r="72" fill="none" stroke="#fff" stroke-width="4" opacity=".75"/>' + line('M-46 -78Q-36 -102 -14 -110', '#fff', 7, 'opacity=".85"');
const LAND = (t) => (t ? { x: 26, y: 118, w: 692, h: 644 } : { x: 36, y: 118, w: 690, h: 604 });
const BOARD = (t) => (t ? { x: 24, y: 788, w: 416, h: 322 } : { x: 750, y: 112, w: 362, h: 306 });
const NEST = (t) => (t ? { x: 456, y: 788, w: 264, h: 322 } : { x: 750, y: 434, w: 362, h: 290 });
const box = (n, f, r, attrs) => { const b = el('rect', { rx: r, fill: f, ...attrs }, n); return (at) => adapt(b, (t) => { const q = at(t); for (const [k, v] of Object.entries({ x: q.x, y: q.y, width: q.w, height: q.h })) b.setAttribute(k, v); }); };
const turned = (x, y, deg) => { const a = (deg * Math.PI) / 180; return [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)]; };
const between = (v, a, b) => Math.max(a, Math.min(b, v));

export function start(root) {
  const { dinos, order, groups, eggs, finds, worm, pick: PICK, brush: BRUSH, sites, scenes } = ART.dig;
  const opening = nextTheme('digsite', sites);
  // 한 번 할 때 땅, 바다, 하늘에 살던 친구를 하나씩 만난다
  const homes = shuffle(['land', 'sea', 'sky']), living = (home) => Object.fromEntries(Object.entries(dinos).filter(([, d]) => d.home === home));
  playRounds(root, 3, (layer, round) => new Promise((finish) => {
    const level = LEVELS[settings.dig], home = homes[round % 3], kind = nextTheme(`dig-${home}`, living(home)), dino = dinos[kind], site = sites[round ? nextTheme('digsite', sites) : opening];
    layer.dataset.dino = kind;
    either(layer, site.wide, site.tall);
    const { cols, rows } = level, parts = (dino.groups ?? groups)[settings.dig].map((g) => g.filter((n) => dino.bones[n]));
    const drawn = (names) => order.filter((n) => names.includes(n)).map((n) => dino.bones[n]).join('');

    // ---- 뼈가 모이는 판. 아직 못 찾은 자리는 흐리게 보인다 ----
    box(layer, '#7d624a', 30)((t) => { const b = BOARD(t); return { ...b, y: b.y + 6 }; });
    box(layer, '#a5835f', 30)(BOARD);
    box(layer, '#55666b', 20)((t) => { const b = BOARD(t); return { x: b.x + 13, y: b.y + 13, w: b.w - 26, h: b.h - 26 }; });
    const board = el('g', {}, layer);
    for (const n of order) if (dino.bones[n]) { const b = put(board, dino.bones[n]); b.dataset.part = n; b.setAttribute('opacity', 0.17); }
    const whole = board.getBBox();
    seat(board, (t) => { const b = BOARD(t), k = Math.min((b.w - 50) / whole.width, (b.h - 50) / whole.height); return [b.x + b.w / 2 - (whole.x + whole.width / 2) * k, b.y + b.h / 2 - (whole.y + whole.height / 2) * k, k]; });

    // ---- 아기 공룡이 노는 풀밭. 알 자리가 몇 개인지 보인다 ----
    box(layer, '#6f8a62', 30)((t) => { const b = NEST(t); return { ...b, y: b.y + 6 }; });
    box(layer, '#a3b98d', 30)(NEST);
    box(layer, '#b6c89f', 60)((t) => { const b = NEST(t); return { x: b.x + 22, y: b.y + b.h * 0.24, w: b.w - 44, h: b.h * 0.42 }; });
    const nestAt = (i) => (t) => { const b = NEST(t), n = level.eggs; return [b.x + b.w * (n === 1 ? 0.5 : 0.27 + 0.47 * i), b.y + b.h * (t && n > 1 ? 0.4 + 0.22 * i : 0.56), t ? 0.88 : 1.02]; };
    const holes = Array.from({ length: level.eggs }, (_, i) => { const h = put(layer, `<ellipse cy="4" rx="54" ry="14" fill="#8ba377"/><g transform="translate(0 -48) scale(.86)"><path d="M0 -62C30 -62 46 -20 46 6C46 36 26 52 0 52C-26 52 -46 36 -46 6C-46 -20 -30 -62 0 -62Z" fill="#c9d6b6" stroke="#8ba377" stroke-width="4" stroke-dasharray="2 11" stroke-linecap="round"/></g>`); return seat(h, nestAt(i)); });
    const shelfAt = (i) => (t) => { const b = NEST(t); return [b.x + b.w * (level.finds === 1 ? 0.5 : 0.32 + 0.36 * i), b.y + b.h * 0.86, 0.6]; };
    const babies = el('g', {}, layer);

    // ---- 땅. 칸의 모서리를 흔들어 돌처럼 만든다. 세로로 돌리면 가로 칸과 세로 칸이 바뀐다 ----
    const jog = (edge) => (edge ? 0.03 : 0.12) * (Math.random() * 2 - 1), dots = new Map();
    const dot = (c, r) => { const key = `${c},${r}`; if (!dots.has(key)) dots.set(key, [c + jog(c === 0 || c === cols), r + jog(r === 0 || r === rows)]); return dots.get(key); };
    const place = ([c, r], t) => { const q = LAND(t); return t ? [q.x + (r / rows) * q.w, q.y + (c / cols) * q.h] : [q.x + (c / cols) * q.w, q.y + (r / rows) * q.h]; };
    const spot = (cell) => (t) => { const [x, y] = place([cell.c + 0.5, cell.r + 0.5], t), q = LAND(t), w = t ? q.w / rows : q.w / cols, h = t ? q.h / cols : q.h / rows; return [x, y, Math.min(w, h) / 151]; };
    const cells = Array.from({ length: cols * rows }, (_, i) => ({ c: i % cols, r: Math.floor(i / cols), hits: 0, item: null }));
    const soil = el('g', {}, layer), things = el('g', {}, layer), crust = el('g', {}, layer);
    const shape = (cell, t) => { const { c, r } = cell; return [[c, r], [c + 0.5, r], [c + 1, r], [c + 1, r + 0.5], [c + 1, r + 1], [c + 0.5, r + 1], [c, r + 1], [c, r + 0.5]].map(([x, y]) => place(dot(x, y), t)); };
    const path = (pts) => `M${pts.map((q) => q.map((v) => v.toFixed(1)).join(' ')).join('L')}Z`;
    for (const cell of cells) {
      const bed = el('path', { fill: site.soil, stroke: site.soil, 'stroke-width': 15, 'stroke-linejoin': 'round' }, soil);
      adapt(bed, (t) => bed.setAttribute('d', path(shape(cell, t))));
    }
    for (const cell of cells) {
      seat(put(soil, Array.from({ length: 6 }, () => `<ellipse cx="${rand(130) - 65}" cy="${rand(110) - 55}" rx="${4 + rand(8)}" ry="${3 + rand(4)}" fill="${site.deep}"/>`).join('')), spot(cell));
      cell.slab = el('g', {}, crust); cell.slab.dataset.slab = '';
      const top = el('path', { fill: pick(site.crust), stroke: site.line, 'stroke-width': 5, 'stroke-linejoin': 'round' }, cell.slab);
      adapt(top, (t) => top.setAttribute('d', path(shape(cell, t))));
      const specks = Array.from({ length: 3 }, () => `<ellipse cx="${rand(96) - 48}" cy="${rand(84) - 42}" rx="${4 + rand(6)}" ry="4" fill="${site.line}" opacity=".45"/>`).join('');
      seat(put(cell.slab, specks + (rand(4) ? '' : line('M-9 0q-1 -10 -6 -15M0 0v-20M9 0q1 -10 6 -15', site.plant, 4, `transform="translate(${rand(70) - 35} ${rand(50) - 10})"`))), spot(cell));
      cell.cracks = seat(put(cell.slab), spot(cell));
    }

    // ---- 땅속에 묻기 ----
    const nestling = shuffle(Object.keys(dinos).filter((n) => n !== kind && dinos[n].baby)), shell = shuffle(Object.keys(eggs)), odd = shuffle(Object.keys(finds));
    const buried = [...parts.map((names) => ({ type: 'bone', names, art: drawn(names) })), ...Array.from({ length: level.eggs }, (_, i) => ({ type: 'egg', baby: nestling[i], shell: eggs[shell[i]], art: eggs[shell[i]].whole })), ...Array.from({ length: level.finds }, (_, i) => ({ type: 'find', name: odd[i], art: finds[odd[i]] }))];
    const beds = shuffle(cells);
    const bury = (item, cell) => {
      cell.item = item; item.cell = cell; item.left = 1; item.taps = 0;
      item.n = seat(put(things), spot(cell)); item.n.dataset.item = item.type; item.n.setAttribute('visibility', 'hidden'); // 땅이 열리기 전에는 보이지 않는다
      const art = put(item.n, item.art), b = art.getBBox(), rot = item.type === 'bone' ? rand(50) - 25 : rand(24) - 12;
      const [aw, ah] = [Math.abs(turned(b.width, 0, rot)[0]) + Math.abs(turned(0, b.height, rot)[0]), Math.abs(turned(b.width, 0, rot)[1]) + Math.abs(turned(0, b.height, rot)[1])];
      const k = Math.min(1.25, 136 / aw, 122 / ah), [ox, oy] = turned(b.x + b.width / 2, b.y + b.height / 2, rot);
      move(art, -ox * k, -oy * k, k, rot); item.look = art; item.w = aw * k; item.h = ah * k;
      // 고운 흙 알갱이로 덮는다. 문지른 곳의 알갱이부터 없어진다
      const dust = el('g', {}, item.n), step = 16; item.grains = [];
      for (let y = -item.h / 2 - 6, odd2 = 0; y <= item.h / 2 + 10; y += step * 0.88, odd2 ^= 1) for (let x = -item.w / 2 - 6 + (odd2 ? step / 2 : 0); x <= item.w / 2 + 10; x += step) {
        if ((Math.abs(x) / (item.w / 2 + 12)) ** 3 + (Math.abs(y) / (item.h / 2 + 12)) ** 3 > 1) continue;
        const px = x + rand(5) - 2, py = y + rand(5) - 2;
        item.grains.push({ x: px, y: py, hp: 0.7 + Math.random() * 0.5, n: el('circle', { cx: px, cy: py, r: 14 + rand(3), fill: site.dust }, dust) });
      }
      shuffle(item.grains).slice(0, 9).forEach((q) => { const s = el('circle', { cx: q.x, cy: q.y, r: 3, fill: site.soil, opacity: 0.5 }, dust); q.speck = s; });
      item.all = item.grains.length;
    };
    buried.forEach((item, i) => bury(item, beds[i]));
    beds.slice(buried.length).forEach((cell, i) => { if (i % 3 === 0) cell.worm = true; });

    // ---- 도움 고리와 연장 ----
    const halo = put(layer, '<circle r="66" fill="none" stroke="#fdf3c8" stroke-width="7" stroke-dasharray="2 20" stroke-linecap="round"/>');
    halo.setAttribute('opacity', 0); halo.setAttribute('pointer-events', 'none'); halo.dataset.role = 'ring';
    const air = el('g', { 'pointer-events': 'none' }, layer);
    const bar = el('g', {}, layer);
    chrome(bar, { panel: '#eef2ea', plain: true });
    const field = el('rect', { fill: 'transparent' }, layer); field.dataset.role = 'field';
    adapt(field, (t) => { const q = LAND(t); for (const [k, v] of Object.entries({ x: q.x - 12, y: q.y - 12, width: q.w + 24, height: q.h + 24 })) field.setAttribute(k, v); });
    const tools = el('g', { 'pointer-events': 'none' }, layer), axe = put(tools, PICK), sweep = put(tools, BRUSH);
    axe.setAttribute('opacity', 0); sweep.setAttribute('opacity', 0);

    let held = false, last = null, idle = 0, swung = -9, now = 0, over = false, sway = 0, shown = 0, bones = 0, hatched = 0, kept = 0, lift = -9, rustle = -9;
    const cellAt = (p) => { const q = LAND(view.tall), u = (p.x - q.x) / q.w, v = (p.y - q.y) / q.h, [c, r] = view.tall ? [v * cols, u * rows] : [u * cols, v * rows]; return cells[between(Math.floor(r), 0, rows - 1) * cols + between(Math.floor(c), 0, cols - 1)]; };
    /** 흙이 톡톡 튄다 */
    const crumbs = (x, y, n, colour, far = 60) => { for (let i = 0; i < n; i++) { const a = Math.random() * 6.3, d = far * (0.4 + Math.random() * 0.8), c = put(air, `<circle r="${3 + rand(5)}" fill="${colour}"/>`, x, y); tween(c, 420 + rand(200), (t) => { move(c, x + Math.cos(a) * d * t, y + Math.sin(a) * d * t - Math.sin(Math.PI * t) * 34 + t * t * 26); c.setAttribute('opacity', 1 - t * t); }).then(() => c.remove()); } };

    // ---- 곡괭이 ----
    const strike = (p, cell) => {
      swung = now; shown = 1; idle = 0;
      tween(axe, 210, (t) => move(axe, p.x + 43 + 30 * (1 - t), p.y + 85 - 20 * (1 - t), 1, -34 + 62 * (1 - t))).then(() => {
        if (!cell.slab) return;
        cell.hits += 1; crumbs(p.x, p.y, 6, pick(site.crust), 52); note(150, 0, 0.14, 0.12); note(98, 0.01, 0.2, 0.1);
        if (cell.hits >= level.hits) { open(cell); return; }
        const s = cell.cracks, x = (p.x - s.pos.x) / s.pos.k, y = (p.y - s.pos.y) / s.pos.k;
        for (let i = 0; i < 3; i++) { const a = i * 2.1 + Math.random(), bit = (r, da) => `L${(x + Math.cos(a + da) * r).toFixed(0)} ${(y + Math.sin(a + da) * r).toFixed(0)}`; s.insertAdjacentHTML('beforeend', line(`M${x.toFixed(0)} ${y.toFixed(0)}${bit(20, 0.35)}${bit(36, -0.2)}${bit(54, 0.15)}`, site.deep, 4)); }
      });
    };
    const open = (cell) => {
      const pts = shape(cell, view.tall), [mx, my] = spot(cell)(view.tall), fill = cell.slab.firstChild.getAttribute('fill');
      cell.slab.remove(); cell.slab = null; cell.item?.n.setAttribute('visibility', 'visible');
      note(196, 0, 0.3, 0.07);
      for (let i = 0; i < 8; i += 2) { // 네 조각으로 갈라져 비켜난다
        const a = pts[i], b = pts[(i + 1) % 8], c = pts[(i + 2) % 8], gx = (a[0] + b[0] + c[0] + mx) / 4, gy = (a[1] + b[1] + c[1] + my) / 4;
        const s = put(air, `<path d="${path([a, b, c, [mx, my]].map(([x, y]) => [x - gx, y - gy]))}" fill="${fill}" stroke="${site.line}" stroke-width="4" stroke-linejoin="round"/>`, gx, gy);
        const dx = (gx - mx) * 0.9, dy = (gy - my) * 0.7, r = rand(60) - 30;
        tween(s, 620, (t) => { move(s, gx + dx * t, gy + dy * t - Math.sin(Math.PI * t) * 34, 1 - 0.45 * t, r * t); s.setAttribute('opacity', 1 - t ** 3); }).then(() => s.remove());
      }
      if (cell.worm) hello(cell);
    };
    /** 빈 땅에서는 가끔 지렁이가 인사하고 들어간다 */
    const hello = async (cell) => { const n = put(things, worm, ...spot(cell)(view.tall).slice(0, 2), 0.2); await glide(n, n.pos.x, n.pos.y, 1.2, 400); await wiggle(n, 14); await wait(n, 500); await wiggle(n, 14); await glide(n, n.pos.x, n.pos.y, 0.1, 400); n.remove(); };

    // ---- 솔 ----
    const rub = (p, far) => {
      if (now - rustle > 0.16) { rustle = now; note(520 + rand(160), 0, 0.07, 0.018); }
      for (const cell of cells) {
        const it = cell.item;
        if (!it || cell.slab || it.done) continue;
        const { x, y, k } = it.n.pos, lx = (p.x - x) / k, ly = (p.y - y) / k;
        if (Math.abs(lx) > 130 || Math.abs(ly) > 130) continue;
        let gone = 0;
        it.grains = it.grains.filter((q) => {
          const d = Math.hypot(q.x - lx, q.y - ly);
          if (d > REACH) return true;
          q.hp -= far * level.rub * (1.15 - d / REACH * 0.6); idle = 0;
          if (q.hp > 0) { q.n.setAttribute('opacity', (0.35 + 0.65 * Math.min(1, q.hp)).toFixed(2)); return true; }
          q.n.remove(); q.speck?.remove(); gone += 1; return false;
        });
        if (gone) crumbs(p.x, p.y, Math.min(2, gone), site.dust, 56);
        if (it.grains.length <= it.all * (1 - CLEAN)) clean(it);
      }
    };
    const clean = async (it) => {
      it.done = true; const rest = it.grains; it.grains = [];
      rest.forEach((q) => { q.speck?.remove(); fade(q.n, 0.6, 0, 250).then(() => q.n.remove()); });
      it.n.dataset.clean = '';
      if (it.type === 'egg') { sound.soft(); say(SAY.digEgg); await wiggle(it.look, 7); return; }
      sound.good();
      const from = it.look.pos, k = it.n.pos.k;
      const flier = put(air, it.art, it.n.pos.x + from.x * k, it.n.pos.y + from.y * k, from.k * k, from.rot);
      it.n.remove(); it.cell.item = null;
      if (it.type === 'find') {
        const at = shelfAt(kept++); say(FOSSILS[it.name]);
        await glide(flier, flier.pos.x, flier.pos.y - 24, flier.pos.k * 1.2, 380); await glide(flier, ...at(view.tall), 800, 0);
        flier.remove(); seat(put(babies, it.art), at); return;
      }
      bones += 1; const lastOne = bones === parts.length;
      await glide(flier, flier.pos.x, flier.pos.y - 22, flier.pos.k * 1.12, 420);
      await glide(flier, board.pos.x, board.pos.y, board.pos.k, 900, 0);
      flier.remove(); note(262, 0, 0.3, 0.07);
      for (const n of it.names) { const b = board.querySelector(`[data-part=${n}]`); b.setAttribute('opacity', 1); b.dataset.on = ''; }
      it.home = true; if (lastOne && !over && hatched < level.eggs) say(SAY.digEggs);
      check();
    };

    // ---- 알 ----
    const knock = async (it) => {
      if (it.taps >= TAPS || now - lift < 0.1) return;
      lift = now; it.taps += 1; idle = 0; note(330 + it.taps * 60, 0, 0.12, 0.08); note(880, 0, 0.05, 0.03);
      if (it.taps < TAPS) { it.look.querySelector('[data-crack]')?.remove(); it.look.insertAdjacentHTML('beforeend', `<g data-crack="">${it.shell.crack[it.taps]}</g>`); wiggle(it.look, 8); return; }
      const { x, y, k } = it.n.pos, size = it.look.pos.k * k, all = put(air, '', x, y, size);
      it.n.remove(); it.cell.item = null;
      const inside = put(all, dinos[it.baby].baby, 6, 46, 0.62), cup = put(all, it.shell.cup), lid = put(all, it.shell.lid + it.shell.crack[3]);
      sound.good(); say(babyBorn(dinos[it.baby].name));
      crumbs(x, y - 20, 7, '#f4ead4', 70);
      await Promise.all([glide(lid, 34, -92, 0.9, 520, 50).then(() => fade(lid, 1, 0, 260)), glide(inside, 4, 20, 0.8, 620)]);
      for (let i = 0; i < 2; i++) await tween(inside, 380, (t) => move(inside, 4, 20 - Math.sin(Math.PI * t) * 20, 0.8));
      const at = nestAt(hatched), hole = holes[hatched]; hatched += 1;
      const n = put(air, dinos[it.baby].baby, x + 4 * size, y + 20 * size, 0.8 * size); all.remove();
      const shellLeft = put(air, it.shell.cup, x, y, size); fade(shellLeft, 1, 0, 700).then(() => shellLeft.remove());
      const a = { ...n.pos };
      for (let i = 0; i < 3; i++) await tween(n, 330, (t) => { const u = (i + t) / 3, [ex, ey, ek] = at(view.tall); move(n, a.x + (ex - a.x) * u, a.y + (ey - a.y) * u - Math.sin(Math.PI * t) * 60, a.k + (ek - a.k) * u); });
      fade(hole.lastChild, 1, 0, 300); n.remove();
      const pal = seat(put(babies, `<g>${dinos[it.baby].baby}</g>`), at); pal.dataset.baby = it.baby; pal.seed = Math.random() * 6; pal.hop = 0;
      onTap(pal, () => { if (over) return; pal.hop = 1; note(523, 0, 0.14, 0.06); note(659, 0.1, 0.2, 0.05); say(dinos[it.baby].name); });
      it.home = true; check();
    };

    // ---- 다 찾으면 뼈대가 일어서고, 살아 있던 모습으로 바뀌어 아기들과 걸어간다 ----
    const check = () => { if (!over && buried.every((it) => it.type === 'find' || it.home)) { over = true; finale(); } };
    const finale = async () => {
      await wait(layer, 700);
      const show = el('g', { opacity: 0 }, layer); show.dataset.role = 'show';
      either(show, ...(home === 'land' ? site.stage : scenes[home]));
      const sink = home === 'land' ? 0 : 30, centre = (t) => (t ? [372 - (whole.x + whole.width / 2) * 1.55, 860 - sink, 1.55] : [566 - (whole.x + whole.width / 2) * 1.5, 640 - sink, Math.min(1.5, 470 / whole.height)]);
      const big = put(layer, `<g>${drawn(order)}</g>`, board.pos.x, board.pos.y, board.pos.k);
      board.setAttribute('opacity', 0); layer.append(bar);
      await Promise.all([fade(show, 0, 1, 900), glide(big, ...centre(view.tall), 1300)]);
      seat(big, centre);
      const sign = seat(put(layer, '<rect x="-250" y="-46" width="500" height="92" rx="34" fill="#8a7462"/><rect x="-250" y="-53" width="500" height="92" rx="34" fill="#fbf7ea"/>'), (t) => (t ? [372, 1010, 1.2] : [566, 698, 0.86]));
      text(sign, dino.name, 0, 12, 50); sign.dataset.role = 'name'; fade(sign, 0, 1, 400);
      sound.done(); await Promise.all([say(dinoFound(dino.name)), wait(layer, 2600)]);
      // 살을 입힌다
      const alive = put(big, ''), { far, near, body, head, neck } = dino.live;
      const legs = [], leg = ([x, y, art], i, back) => { const g = el('g', {}, alive); g.innerHTML = art; legs.push({ g, x, y, turn: (i + back) % 2 ? 1 : -1 }); };
      far.forEach((l, i) => leg(l, i, 0)); el('g', {}, alive).innerHTML = body; near.forEach((l, i) => leg(l, i, 1)); const face = el('g', {}, alive); face.innerHTML = head;
      say({ land: SAY.digLive, sea: SAY.digSea, sky: SAY.digSky }[home]);
      await Promise.all([fade(alive, 0, 1, 1500), fade(big.firstChild, 1, 0, 1900)]);
      const nod = (deg) => face.setAttribute('transform', `rotate(${deg.toFixed(2)} ${neck[0]} ${neck[1]})`);
      await tween(big, 1500, (t) => nod(Math.sin(t * Math.PI * 4) * 5));
      await wait(layer, 500);
      // 아기들이 뛰어와 곁에 선다
      await fade(sign, 1, 0, 400); say(SAY.digBye);
      const side = (i) => [view.W - (view.tall ? 100 : 100) - 172 * i, view.tall ? 1010 : 716];
      const pals = [...babies.querySelectorAll('[data-baby]')].reverse().map((n) => put(layer, (home === 'sea' ? `<g transform="translate(2 -9) scale(.82)">${dinos[n.dataset.baby].baby}</g>${BUBBLE}` : dinos[n.dataset.baby].baby), view.W + 160, side(0)[1], 1.15));
      await Promise.all(pals.map((n, i) => tween(n, 1300, (t) => { const [x, y] = side(i); move(n, view.W + 160 + (x - view.W - 160) * t, y - Math.abs(Math.sin(t * Math.PI * 4)) * 26, 1.15); })));
      await wait(layer, 500);
      // 땅에서는 아기들도 함께 걸어가고, 바다와 하늘의 친구는 아기들이 제자리에서 배웅한다
      const step = home === 'land' ? 34 : 48, swing = { land: 13, sea: 16, sky: 15 }[home];
      const x0 = big.pos.x, y0 = big.pos.y, k0 = big.pos.k, goal = view.W + (home === 'land' ? 90 : 140), tall0 = view.tall;
      await tween(big, 6000, (e) => { // 일정한 걸음으로 걷도록 완급을 되돌린다
        const u = e < 0.5 ? Math.sqrt(e / 2) : 1 - Math.sqrt((1 - e) / 2), d = u * goal, warm = Math.min(1, d / 60);
        legs.forEach((l) => l.g.setAttribute('transform', `rotate(${(Math.sin(d / step) * swing * l.turn * warm).toFixed(2)} ${l.x} ${l.y})`));
        nod(Math.sin(d / step) * 2.5);
        move(big, (tall0 === view.tall ? x0 : centre(view.tall)[0]) - d, (tall0 === view.tall ? y0 : centre(view.tall)[1]) - (home === 'land' ? Math.abs(Math.sin(d / step)) * 5 : (Math.sin(d / step) * (home === 'sky' ? 16 : 9) + d * (home === 'sky' ? 0.16 : 0.03)) * warm), k0, home === 'land' ? 0 : Math.sin(d / step) * 2);
        pals.forEach((n, i) => move(n, side(i)[0] - (home === 'land' ? d : 0), side(i)[1] - Math.abs(Math.sin(d / 20 + i)) * 12, 1.15));
      });
      finish();
    };

    // ---- 손가락 ----
    const press = (p) => {
      held = true; last = p; const cell = cellAt(p);
      if (cell.slab) { if (now - swung > 0.1) strike(p, cell); return; }
      if (cell.item?.type === 'egg' && cell.item.done) { knock(cell.item); return; }
      rub(p, 14);
    };
    touchable(field, { down: press, start: () => {}, move: (p) => { if (!last) return; const d = Math.hypot(p.x - last.x, p.y - last.y), n = Math.ceil(d / 22); sway += (p.x - last.x) * 0.5; if (!cellAt(p).slab) for (let i = 1; i <= n; i++) rub({ x: last.x + ((p.x - last.x) * i) / n, y: last.y + ((p.y - last.y) * i) / n }, d / n); last = p; }, end: () => { held = false; }, tap: () => { held = false; }, enabled: () => !over });

    layer.stuck = () => { idle = STUCK; }; // 자동 점검용
    layer.peek = () => cells.filter((q) => q.item).map((q) => { const [x, y, k] = spot(q)(view.tall); return { x, y, w: q.item.w * k, h: q.item.h * k, type: q.item.type, slab: Boolean(q.slab), done: Boolean(q.item.done) }; });
    say(SAY.dig);
    let before = 0;
    everyFrame(layer, (t) => {
      const dt = Math.min(0.06, t - before); before = t; now = t;
      const hard = held && last && cellAt(last).slab;
      if (hard && !over && t - swung > SWING) strike(last, cellAt(last));
      shown = held ? 1 : Math.max(0, shown - dt * 2.2);
      const axing = t - swung < 0.5;
      axe.setAttribute('opacity', axing ? 1 : 0);
      sweep.setAttribute('opacity', !axing && last && !cellAt(last).slab ? shown : 0);
      sway *= 1 - Math.min(1, dt * 9); if (last) move(sweep, last.x, last.y + 4, 1.1, between(sway, -26, 26));
      babies.querySelectorAll('[data-baby]').forEach((n) => { n.hop = Math.max(0, n.hop - dt * 1.8); n.firstChild.setAttribute('transform', `translate(0 ${(-Math.abs(Math.sin(n.hop * Math.PI * 2)) * 26).toFixed(1)}) rotate(${(Math.sin(t * 1.6 + n.seed) * 2.5).toFixed(2)})`); });
      idle += dt;
      const want = idle > STUCK && !over && (buried.find((it) => it.cell.item === it && !it.cell.slab && it.type !== 'find') ?? buried.find((it) => it.cell.item === it && it.type !== 'find'));
      halo.setAttribute('opacity', want ? 0.55 + 0.35 * Math.sin(t * 3) : 0);
      if (want) move(halo, ...spot(want.cell)(view.tall).slice(0, 2), 1, (t * 20) % 360);
    });
  }), stories.dig(opening));
}
