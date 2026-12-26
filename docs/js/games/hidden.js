// 숨은그림: 꼼꼼한 큰 그림을 두 손가락으로 벌려 가며 아래 쟁반의 물건을 찾는다. 판은 tools/dense.py가 만든다.
import { THINGS, COLS, CELL, ORDER, DEEP, EDITION, board, card as picture } from '../boards.js';
import { put, el, onTap, rand, settings, sound, say, tween, wait, fade, wiggle, seat, adapt, text, move, view, stage, line, quest } from '../core.js';
import { app, chrome, playRounds } from '../ui.js';
import { SAY } from '../lines.js';
import { stories } from '../stories.js';

const W = 2496, H = 1664, SPRITE = 132, EACH = 3; // 큰 그림의 크기, 물건 그림의 긴 쪽(tools/dense.py와 같다), 종류마다 개수
const CLOSE = 3.2, PAD = 104, TAP = 12, HOLD = 700, REST = 700; // 가장 크게 볼 때의 배율, 위아래로 더 끌 수 있는 여유, 톡으로 보는 거리와 시간, 가만히 있는 손바닥으로 보는 시간
const HINT = 60000, AGAIN = 40000;
const CUT = 116; // 물건 하나와 그림자가 다 들어가는 네모의 한 변
const room = () => (view.tall ? 921 : 632); // 큰 그림이 보이는 높이
const between = (v, a, b) => Math.min(Math.max(a, b), Math.max(Math.min(a, b), v));
const load = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error(src)); i.src = src; });

const HAZE = .16, TOUCH = .5, CAST = .24, DUSK = '66,44,30'; // 둘레 빛이 섞이는 정도, 앞 물건 그늘과 뒤 그림자의 진하기, 그늘의 갈색
const spare = document.createElement('canvas');

/** 물건 하나를 큰 그림에 그린다. 앞 물건에 가려지는 곳은 빼고, 그 자리의 빛에 맞춰 그늘지게 한다(tools/dense.py의 melt와 같은 셈). */
function paint(ctx, art, [kind, x, y, size, rot, flip, front, light, haze]) {
  const d = spare.width = spare.height = CUT * DEEP, s = spare.getContext('2d'); // 크기를 다시 넣으면 비워진다
  const trace = (c, dx = 0) => { for (const p of front) { for (let i = 0; i < p.length; i += 2) c[i ? 'lineTo' : 'moveTo'](p[i] / 2 + dx, p[i + 1] / 2); c.closePath(); } };
  const thing = (how) => { s.save(); s.globalCompositeOperation = how; s.rotate((rot * Math.PI) / 180); s.scale((flip ? -size : size) / SPRITE, size / SPRITE); s.drawImage(art, (kind % COLS) * CELL, Math.floor(kind / COLS) * CELL, CELL, CELL, -CELL / 2, -CELL / 2, CELL, CELL); s.restore(); };
  const wash = (how, fill) => { s.globalCompositeOperation = how; s.fillStyle = fill; s.fillRect(-CUT, -CUT, 2 * CUT, 2 * CUT); };
  s.translate(d / 2, d / 2); s.scale(DEEP, DEEP);
  thing('source-over'); wash('multiply', `#${light}`); thing('destination-in');
  s.globalAlpha = HAZE; wash('source-atop', `#${haze}`); s.globalAlpha = 1;
  // 앞 물건에 닿은 쪽의 그늘: 화면 밖에 그린 모양의 번진 그림자만 물건 위에 떨어뜨린다
  s.save(); s.shadowColor = `rgba(${DUSK},${TOUCH})`; s.shadowBlur = 10 * DEEP; s.shadowOffsetX = 1000 * DEEP; s.fillStyle = '#000';
  s.beginPath(); trace(s, -1000); s.fill('nonzero'); s.restore();
  ctx.save(); ctx.translate(x, y); ctx.beginPath(); ctx.rect(-150, -150, 300, 300); trace(ctx); ctx.clip('evenodd');
  ctx.shadowColor = `rgba(${DUSK},${CAST})`; ctx.shadowBlur = 7 * DEEP; ctx.shadowOffsetX = 2 * DEEP; ctx.shadowOffsetY = 4 * DEEP;
  ctx.drawImage(spare, -CUT / 2, -CUT / 2, CUT, CUT); ctx.restore();
}

export async function start(root) {
  const { no, done } = quest.get(ORDER.length, EDITION), [name, nth] = board(no);
  const pictures = Promise.all([load(`./scenes/${name}.webp`), load(`./things/${name}.webp`), load(`./things/${name}-card.webp`)]);
  pictures.catch(() => {});
  const names = THINGS[name];
  const all = await fetch(`./boards/${name}.json`).then((r) => r.json()).then((list) => list[nth], () => null);
  if (!root.isConnected) return;
  if (!all) { app.go('home'); return; } // 판을 못 받았으면 첫 화면으로 돌아간다
  const items = all.slice(0, settings.seek);
  let found = new Set(done.filter((i) => i < items.length));
  if (found.size === items.length) found = new Set(); // 개수를 줄였더니 이미 다 찾은 판이면 처음부터
  const again = found.size > 0;
  playRounds(root, 1, (layer) => new Promise((finish) => {
    // 큰 그림은 무대 뒤의 캔버스에 한 번만 그리고, 옮기고 벌릴 때는 그 판만 움직인다
    const field = document.createElement('div'), world = document.createElement('div'), canvas = document.createElement('canvas');
    field.className = 'field'; world.className = 'world'; canvas.width = W * DEEP; canvas.height = H * DEEP; // 칸보다 촘촘히 그려 두어 크게 벌려도 또렷하다
    world.append(canvas); field.append(world); field.style.opacity = 0; stage.before(field);
    const at = { x: 0, y: 0, s: 1 }, labels = new Set();
    const least = () => Math.max(view.W / W, room() / H);
    const draw = () => {
      const min = least(), m = stage.getScreenCTM();
      at.s = between(at.s, min, min * CLOSE);
      at.x = between(at.x, 0, view.W - W * at.s);
      at.y = Math.min(PAD, Math.max(room() - H * at.s - PAD, at.y)); // 단추에 가린 곳도 끌어내려 볼 수 있다
      Object.assign(field.style, { left: `${m.e}px`, top: `${m.f}px`, width: `${view.W * m.a}px`, height: `${room() * m.a}px` });
      world.style.transform = `translate(${at.x * m.a}px, ${at.y * m.a}px) scale(${at.s * m.a})`;
      labels.forEach((f) => f());
      zoom?.show();
    };
    const spot = (it) => [it[1] * at.s + at.x, it[2] * at.s + at.y];
    /** 큰 그림의 (x, y)를 가운데에 두고 s배로 본다 */
    const look = (x, y, s) => { at.s = s; at.x = view.W / 2 - x * s; at.y = room() / 2 - y * s; draw(); };
    const centre = () => [(view.W / 2 - at.x) / at.s, (room() / 2 - at.y) / at.s];
    let trip = 0;
    const glideTo = (x, y, s, ms = 600) => {
      const mine = ++trip, [a, b] = centre(), from = at.s;
      return tween(layer, ms, (t) => { if (mine === trip) look(a + (x - a) * t, b + (y - b) * t, from * (s / from) ** t); });
    };

    // 손가락 하나는 옮기기, 둘은 벌리기. 옮기거나 벌린 손은 떼어도 누른 것으로 보지 않는다.
    const pad = el('rect', { fill: 'transparent' }, layer), touches = new Map();
    pad.dataset.role = 'field';
    pad.classList.add('grab');
    const here = (e) => { const m = stage.getScreenCTM(); return { x: (e.clientX - m.e) / m.a, y: (e.clientY - m.f) / m.d }; };
    const apart = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
    pad.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      if (e.isPrimary && e.pointerType === 'touch') touches.clear(); // 떼는 신호를 놓친 손가락은 잊는다
      trip++;
      try { pad.setPointerCapture(e.pointerId); } catch { /* 이미 뗀 손가락 */ }
      const p = here(e), now = performance.now(), others = [...touches.values()];
      const resting = others.every((t) => t.still && now - t.born > REST); // 화면에 올려 둔 손바닥
      others.forEach((t) => { t.clean = false; });
      touches.set(e.pointerId, { p, from: p, born: now, still: true, clean: resting });
    });
    pad.addEventListener('pointermove', (e) => {
      const t = touches.get(e.pointerId);
      if (!t) return;
      const q = here(e), pair = [...touches.values()].slice(0, 2);
      if (t.still && apart(q, t.from) < TAP) return; // 살짝 떨린 것은 움직인 것으로 보지 않는다
      if (t.still) { t.still = false; t.p = q; touches.forEach((o) => { o.clean = false; }); return; }
      if (touches.size === 1) { at.x += q.x - t.p.x; at.y += q.y - t.p.y; } else if (pair.includes(t)) {
        const o = pair.find((v) => v !== t).p, a = { x: (t.p.x + o.x) / 2, y: (t.p.y + o.y) / 2 }, b = { x: (q.x + o.x) / 2, y: (q.y + o.y) / 2 };
        const s = between((at.s * apart(q, o)) / Math.max(apart(t.p, o), 20), least(), least() * CLOSE);
        at.x = b.x - ((a.x - at.x) * s) / at.s; at.y = b.y - ((a.y - at.y) * s) / at.s; at.s = s;
      }
      t.p = q; draw();
    });
    const lift = (e, cancelled) => {
      const t = touches.get(e.pointerId);
      if (!t) return;
      touches.delete(e.pointerId);
      if (t.clean && !cancelled && performance.now() - t.born < HOLD) touch(t.from);
    };
    pad.addEventListener('pointerup', (e) => lift(e, false));
    pad.addEventListener('pointercancel', (e) => lift(e, true));

    // 쟁반: 물건마다 카드 하나와 남은 개수. 세로에서는 두 줄로 놓는다.
    const kinds = items.length / EACH, cards = new Map();
    const tray = el('g', {}, layer);
    adapt(tray, (t) => { tray.innerHTML = `<rect x="-600" y="${room()}" width="2400" height="900" fill="#54442f"/><rect x="-600" y="${room() + 5}" width="2400" height="900" fill="#7a6249"/>`; });
    const hud = el('g', {}, layer);
    const place = (i, t) => {
      const row = t ? Math.ceil(kinds / 2) : kinds, step = Math.min(t ? 102 : 104, (view.W - 16) / row), n = t && i >= row ? kinds - row : row;
      return { x: view.W / 2 + ((i % row) - (n - 1) / 2) * step, y: t ? 978 + 102 * Math.floor(i / row) : 688, w: Math.min(94, step - 7), h: t ? 94 : 96 };
    };
    for (let i = 0; i < kinds; i++) {
      const kind = items[i * EACH][0], label = names[kind];
      const card = seat(el('g', {}, hud), (t) => { const p = place(i, t); return [p.x, p.y]; });
      const face = el('g', {}, card), badge = put(card, '<circle r="15.5" fill="#54442f"/>'), number = text(badge, '', 0, 7.5, 22, '#fffaf0');
      adapt(face, (t) => {
        const { w, h } = place(i, t), a = w - 14, b = h - 24;
        face.innerHTML = `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="16" fill="#fffaf0" stroke="#54442f" stroke-width="3.5"/>${picture(name, kind, -a / 2, -h / 2 + 5, a, b)}`;
        move(badge, -w / 2 + 14, h / 2 - 13);
      });
      card.dataset.find = label;
      const count = () => items.filter((it, j) => it[0] === kind && !found.has(j)).length;
      const show = () => { card.dataset.left = number.textContent = count(); };
      show();
      if (!count()) { card.remove(); continue; }
      onTap(card, () => { say(label); wiggle(card, 5); });
      cards.set(kind, () => { show(); if (!count()) { card.setAttribute('pointer-events', 'none'); fade(card, 1, 0, 450).then(() => card.remove()); } });
    }
    chrome(layer, { line: '#97b09c', sun: '#d9a85c', panel: '#fffaf0', bg: '#fffaf0', fg: '#54442f' });
    // 크게 보기와 한눈에 보기. 손가락을 벌리기 어려울 때도 쓸 수 있다.
    const zoom = seat(put(layer, '<circle r="42" fill="transparent"/><circle r="31" fill="#fffaf0" stroke="#54442f" stroke-width="3"/><g></g>'), (t) => (t ? [698, 874] : [1087, 585]));
    zoom.dataset.role = 'zoom';
    zoom.show = () => {
      const near = at.s > least() * 1.05;
      if (zoom.near === near) return;
      zoom.near = near;
      zoom.lastChild.innerHTML = near ? line('M-15 -6V-15H-6M6 -15H15V-6M15 6V15H6M-6 15H-15V6', '#54442f', 4) : `<circle cx="-3" cy="-3" r="12" fill="none" stroke="#54442f" stroke-width="4"/>${line('M6 6L15 15M-3 -9V3M-9 -3H3', '#54442f', 4)}`;
    };
    onTap(zoom, () => { sound.soft(); const [x, y] = centre(); if (zoom.near) glideTo(W / 2, H / 2, least()); else glideTo(x, y, least() * 2); });

    let ctx = null, last = Date.now();
    /** 찾은 물건이 제자리에서 떠올라 온전한 모습과 이름을 보여 준 뒤 사라진다. 그림을 옮기면 따라간다. */
    const showFound = async (it) => {
      const label = names[it[0]], w = label.length * 30 + 56, g = el('g', { 'pointer-events': 'none' }, layer);
      g.dataset.name = label;
      const halo = put(g, '<circle r="100" fill="#fffaf0"/>'), thing = put(g, picture(name, it[0], -50, -50, 100));
      const tag = put(g, `<rect x="${-w / 2}" y="-24" width="${w}" height="56" rx="24" fill="#8a7462" opacity=".5"/><rect x="${-w / 2}" y="-28" width="${w}" height="56" rx="24" fill="#fbf7ea"/>`);
      text(tag, label, 0, 11, 33);
      const turn = ((it[4] + 540) % 360) - 180, edge = Math.max(w / 2, 84) + 14, mix = (a, b, t) => a + (b - a) * t;
      let up = 0, away = 0;
      const follow = () => {
        const [x, y] = spot(it), low = y < 300, size = mix(it[3] * at.s, 132, up) * (1 - away * 0.3), k = size / 100;
        g.setAttribute('display', y < 0 || y > room() || x < 0 || x > view.W ? 'none' : 'inline');
        const gx = mix(x, between(x, edge, view.W - edge), up);
        move(g, gx, mix(y, between(y, 190, room() - 96), up) - away * 14);
        thing.setAttribute('transform', `rotate(${turn * (1 - up)}) scale(${it[5] ? -k : k} ${k})`);
        halo.setAttribute('transform', `scale(${mix(0.3, 0.92, up)})`); halo.setAttribute('opacity', up * 0.86);
        move(tag, between(gx, edge, view.W - edge) - gx, low ? 122 : -122); tag.setAttribute('opacity', up);
      };
      labels.add(follow); follow();
      await tween(g, 420, (t) => { up = t; follow(); });
      await wait(g, 1000);
      await tween(g, 500, (t) => { away = t; follow(); g.setAttribute('opacity', 1 - t); });
      labels.delete(follow); g.remove();
    };
    /** 찾은 물건을 큰 그림에서 지운다: 물건을 놓기 전의 배경을 되돌리고, 그 네모에 걸친 남은 물건은 다시 그린다 */
    let erase = null;
    const touch = (p) => {
      if (!ctx || p.y > room()) return;
      const x = (p.x - at.x) / at.s, y = (p.y - at.y) / at.s;
      let best = -1, near = Infinity;
      items.forEach((it, i) => { const d = Math.hypot(it[1] - x, it[2] - y); if (!found.has(i) && d < it[3] * 0.55 + 9 / at.s && d < near) { near = d; best = i; } });
      if (best < 0) return; // 틀려도 아무 일도 일어나지 않는다
      const it = items[best], label = names[it[0]];
      found.add(best); last = Date.now();
      quest.keep(no, [...found], EDITION);
      erase(best); glow?.remove();
      sound.good(); say(label); showFound(it); cards.get(it[0])();
      if (found.size === items.length) {
        quest.keep(ORDER[(ORDER.indexOf(no) + 1) % ORDER.length], [], EDITION);
        pad.setAttribute('pointer-events', 'none');
        wait(layer, 900).then(() => glideTo(W / 2, H / 2, least(), 900)).then(finish);
      }
    };
    // 오래 못 찾으면 남은 물건 하나의 둘레가 은은하게 밝아진다. 지금 보고 있는 곳의 물건을 먼저 고른다.
    let glow = null;
    const hint = () => {
      const left = items.filter((_, i) => !found.has(i)), seen = left.filter((it) => { const [x, y] = spot(it); return x > 40 && x < view.W - 40 && y > 110 && y < room() - 40; });
      const list = seen.length ? seen : left, it = list[rand(list.length)];
      if (!seen.length) glideTo(it[1], it[2], at.s);
      glow?.remove(); glow = document.createElement('div'); glow.className = 'glow';
      Object.assign(glow.style, { left: `${it[1] - 120 + rand(80) - 40}px`, top: `${it[2] - 120 + rand(80) - 40}px` });
      glow.addEventListener('animationend', (e) => e.target.remove());
      world.append(glow);
    };
    const timer = setInterval(() => {
      if (!layer.isConnected) { clearInterval(timer); return; }
      if (document.hidden || !document.getElementById('adult').hidden) { last += 1000; return; }
      if (ctx && found.size < items.length && !touches.size && Date.now() - last > HINT) { last = Date.now() - HINT + AGAIN; hint(); }
    }, 1000);

    // 무대가 사라지면 큰 그림도 치우고, 있는 동안에는 밝기와 창 크기를 맞춘다
    let size = '';
    const keep = () => {
      if (!layer.isConnected) { field.remove(); canvas.width = canvas.height = 0; return; } // 큰 캔버스의 기억 자리를 바로 돌려준다
      field.style.opacity = ctx ? layer.getAttribute('opacity') ?? 1 : 0;
      const now = `${innerWidth}x${innerHeight}`;
      if (now !== size) { size = now; draw(); }
      requestAnimationFrame(keep);
    };
    let eye = [W / 2, H / 2, 1]; // 돌려도 보던 곳을 이어 본다
    adapt(pad, () => {
      touches.clear(); trip++;
      pad.setAttribute('width', view.W); pad.setAttribute('height', room());
      look(eye[0], eye[1], least() * eye[2]);
    });
    labels.add(() => { eye = [...centre(), at.s / least()]; });
    keep();
    pictures.then(([scene, art]) => {
      if (!layer.isConnected) return;
      const c = canvas.getContext('2d');
      c.drawImage(scene, 0, 0, canvas.width, canvas.height);
      const set = (it) => { c.save(); c.scale(DEEP, DEEP); paint(c, art, it); c.restore(); };
      // 물건마다 놓일 자리의 배경을 한 장에 모아 둔다. 찾을 때마다 큰 그림을 다시 풀지 않아도 된다.
      const under = document.createElement('canvas'), row = 8, cut = CUT * DEEP, corner = (it) => [between(Math.round(it[1] * DEEP - cut / 2), 0, canvas.width - cut), between(Math.round(it[2] * DEEP - cut / 2), 0, canvas.height - cut)];
      under.width = cut * row; under.height = cut * Math.ceil(items.length / row);
      const u = under.getContext('2d'), cell = (i) => [(i % row) * cut, Math.floor(i / row) * cut];
      items.forEach((it, i) => u.drawImage(canvas, ...corner(it), cut, cut, ...cell(i), cut, cut));
      items.forEach((it, i) => { if (!found.has(i)) set(it); });
      erase = (i) => {
        const [x, y] = corner(items[i]);
        c.save(); c.beginPath(); c.rect(x, y, cut, cut); c.clip();
        c.drawImage(under, ...cell(i), cut, cut, x, y, cut, cut);
        items.forEach((it, j) => { if (!found.has(j) && Math.abs(it[1] - items[i][1]) < CUT && Math.abs(it[2] - items[i][2]) < CUT) set(it); });
        c.restore();
      };
      ctx = c; last = Date.now();
      say(again ? SAY.resume : SAY.find);
    }, () => { if (layer.isConnected) app.go('home'); }); // 그림을 못 받았으면 첫 화면으로 돌아간다
    layer.seek = () => ({ no, ready: Boolean(ctx), zoom: at.s / least(), left: items.flatMap((it, i) => (found.has(i) ? [] : [[it[0], ...spot(it), names[it[0]]]])) }); // 자동 점검용
  }), again ? null : stories.hidden(name));
}
