// 퍼즐 맞추기: 공룡 뼈 맞추기와 그림 퍼즐 가운데 하나를 고른다. 뼈 맞추기는 흩어진 뼈를 끌어다 뼈대를 완성하면 살아 있던 모습으로 바뀐다.
import { ART } from '../art.js';
import { put, el, move, wiggle, wait, fade, tween, everyFrame, rand, pick, shuffle, settings, sound, note, say, text, nextTheme, touchable, seat, settle, adapt, either, view } from '../core.js';
import { chrome, playRounds, chooser } from '../ui.js';
import { SAY, dinoFound } from '../lines.js';
import { stories } from '../stories.js';
import { start as jigsaw } from './jigsaw.js';

const STUCK = 16, NEAR = 64, FAINT = 0.62; // 이만큼(초) 막히면 알려 주기, 이만큼 가까이 놓으면 붙는다, 뼈가 들어갈 자리를 이만큼 흐리게 보여 준다
const EASEL = { 1: { wide: [[30, 112, 660, 602]], tall: [[26, 110, 692, 610]] }, 2: { wide: [[30, 112, 522, 330], [580, 112, 522, 330]], tall: [[26, 110, 338, 440], [380, 110, 338, 440]] } };
const TRAY = { 1: { wide: [712, 112, 392, 602], tall: [26, 742, 692, 366] }, 2: { wide: [30, 460, 1072, 256], tall: [26, 574, 692, 534] } };
const way = (t) => (t ? 'tall' : 'wide');
const frame = ([x, y, w, h], edge, face, foot) => `<rect x="${x}" y="${y + 7}" width="${w}" height="${h}" rx="30" fill="${foot}"/><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="30" fill="${edge}"/><rect x="${x + 13}" y="${y + 13}" width="${w - 26}" height="${h - 26}" rx="20" fill="${face}"/>`;
const allOf = ({ far, body, near, head }) => far.map((l) => l[2]).join('') + body + near.map((l) => l[2]).join('') + head;
/** 아직 맞추지 않은 자리의 뼈: 테두리를 노랗고 조금 굵게 */
const guide = (art) => art.replaceAll('#a8946c" stroke-width="2.4"', '#e3a92b" stroke-width="3.6"').replaceAll('#a8946c" stroke-width="2.2"', '#e3a92b" stroke-width="3.3"').replaceAll('#a8946c', '#e3a92b');
/** 살아 있는 모습을 한 가지 색의 그림자로 */
const shadow = (live, q) => allOf(live).replace(/#[0-9a-f]{3,6}\b/gi, q).replace(/opacity="[^"]*"/g, '');
/** 뼈들을 겹치지 않게 줄지어 놓는다. 모두 들어갈 때까지 함께 줄인다. 뼈마다 [가운데 x, 가운데 y, 크기]를 돌려준다. */
export function layOut(sizes, [x0, y0, w, h], most, keys) {
  const tall = sizes.map((_, i) => i).sort((a, b) => sizes[b][1] - sizes[a][1]), GAP = 16;
  for (let k = most; ; k *= 0.95) {
    const rows = [];
    for (const i of tall) {
      const [pw, ph] = sizes[i].map((v) => Math.max(v * k, 52)), row = rows.at(-1);
      if (row && row.w + pw + GAP <= w) { row.w += pw + GAP; row.is.push(i); } else rows.push({ w: pw + GAP, h: ph, is: [i] });
    }
    const high = rows.reduce((s, r) => s + r.h + GAP, 0);
    if ((high > h || rows.some((r) => r.w > w)) && k > 0.2) continue;
    const spots = [], extra = Math.max(0, h - high) / rows.length;
    rows.sort((a, b) => keys[a.is[0]] - keys[b.is[0]]);
    let y = y0;
    for (const r of rows) {
      const gap = (w - r.w) / r.is.length; let x = x0;
      for (const i of r.is.sort((a, b) => keys[a] - keys[b])) { const pw = Math.max(sizes[i][0] * k, 52) + GAP + gap; spots[i] = [x + pw / 2, y + (r.h + GAP + extra) / 2, k]; x += pw; }
      y += r.h + GAP + extra;
    }
    return spots;
  }
}

function bones(root) {
  const { dinos, order, groups, sites, scenes } = ART.dig, level = settings.puzzle, two = level === 3, homes = shuffle(['land', 'sea', 'sky']);
  playRounds(root, two ? 2 : 3, (layer, round) => new Promise((finish) => {
    const home = homes[round], living = Object.fromEntries(Object.entries(dinos).filter(([, d]) => d.home === home)), count = two ? 2 : 1;
    const who = [nextTheme(`bones-${home}`, living)];
    if (two) { delete living[who[0]]; who.push(pick(Object.keys(living))); }
    layer.dataset.dino = who.join(' ');
    either(layer, ...ART.puzzle.hall);
    const desk = el('g', { 'pointer-events': 'none' }, layer);
    adapt(desk, (t) => { desk.innerHTML = EASEL[count][way(t)].map((b) => frame(b, '#c3a67e', '#efe7d3', '#9c8361')).join('') + frame(TRAY[count][way(t)], '#a98d6b', '#8d7354', '#8a7358'); });

    // ---- 뼈대가 설 판. 그림자가 있고, 뼈마다 들어갈 자리가 노란 테두리로 흐리게 보인다 ----
    const boards = who.map((k, i) => {
      const d = dinos[k], b = put(layer, `<g opacity=".42">${shadow(d.live, i ? '#8fa39b' : '#a3957a')}</g>`), at = {};
      for (const n of order) if (d.bones[n]) { at[n] = put(b, guide(d.bones[n])); at[n].dataset.part = n; at[n].setAttribute('opacity', 1); }
      const whole = b.getBBox();
      for (const n of Object.values(at)) n.setAttribute('opacity', FAINT);
      b.setAttribute('pointer-events', 'none');
      const spot = (t) => { const [x, y, w, h] = EASEL[count][way(t)][i], z = Math.min((w - 60) / whole.width, (h - 60) / whole.height, 1.6); return [x + w / 2 - (whole.x + whole.width / 2) * z, y + h / 2 - (whole.y + whole.height / 2) * z, z]; };
      return { k, d, g: seat(b, spot), at, whole, spot };
    });
    chrome(layer, { panel: '#eef2ea', plain: true });

    // ---- 흩어진 뼈 ----
    const set = el('g', {}, layer);
    let over = false, clock = 0, since = 0;
    const pieces = boards.flatMap((b) => {
      const names = level === 2 ? order.filter((n) => b.d.bones[n]).map((n) => [n]) : (b.d.groups ?? groups)[2].map((g) => g.filter((n) => b.d.bones[n])).filter((g) => g.length);
      return names.map((some) => {
        const g = put(set, ''), art = put(g, order.filter((n) => some.includes(n)).map((n) => b.d.bones[n]).join('')), q = art.getBBox(), cx = q.x + q.width / 2, cy = q.y + q.height / 2;
        move(art, -cx, -cy);
        const z = Math.min(...boards.map((s) => s.spot(view.tall)[2])), hw = Math.max(q.width + 14, 60 / z), hh = Math.max(q.height + 14, 60 / z); // 작은 뼈도 손가락으로 잡기 쉽게
        g.insertAdjacentHTML('afterbegin', `<rect x="${-hw / 2}" y="${-hh / 2}" width="${hw}" height="${hh}" rx="12" fill="transparent"/>`);
        g.dataset.bone = some.join(' ');
        return { b, names: some, g, cx, cy, size: [q.width + 8, q.height + 8], miss: 0 };
      });
    });
    const keys = pieces.map(() => Math.random()), spots = Object.fromEntries([false, true].map((t) => {
      const [x, y, w, h] = TRAY[count][way(t)];
      return [way(t), layOut(pieces.map((p) => p.size), [x + 22, y + 22, w - 44, h - 44], Math.min(...boards.map((b) => b.spot(t)[2])) * (two ? 1.6 : 1), keys)];
    }));
    const target = (p) => { const [x, y, k] = p.b.spot(view.tall); return [x + p.cx * k, y + p.cy * k, k]; };
    /** 뼈가 갈 자리를 세 번 또렷하게 비춰 준다 */
    const flash = (p) => p.names.forEach((n) => { const s = p.b.at[n]; tween(s, 2600, (t) => { if (!p.done) s.setAttribute('opacity', FAINT + 0.38 * Math.sin(3 * Math.PI * t) ** 2); }); });
    pieces.forEach((p, i) => {
      const { g } = p, lay = (t) => spots[way(t)][i];
      seat(g, lay);
      let hold = { x: 0, y: 0 }, k = 1;
      touchable(g, {
        enabled: () => !over && !p.done,
        tap: () => { sound.soft(); wiggle(g, 6); },
        start: (q, from) => { set.append(g); sound.soft(); k = p.b.spot(view.tall)[2]; const r = k / g.pos.k; hold = { x: (g.pos.x - from.x) * r, y: (g.pos.y - from.y) * r }; move(g, q.x + hold.x, q.y + hold.y, k); },
        move: (q) => move(g, Math.max(20, Math.min(view.W - 20, q.x + hold.x)), Math.max(110, Math.min(view.H - 20, q.y + hold.y)), k),
        end: async (q, cancelled) => {
          const [x, y] = target(p);
          if (cancelled || Math.hypot(g.pos.x - x, g.pos.y - y) > NEAR) { // 틀려도 꾸중 없이 제자리로 돌아온다
            const [tx, ty, tw, th] = TRAY[count][way(view.tall)], tray = g.pos.x > tx && g.pos.x < tx + tw && g.pos.y > ty && g.pos.y < ty + th;
            if (!cancelled && !tray && ++p.miss % 2 === 0) { flash(p); since = clock; } // 두 번 헤매면 자리를 알려 준다
            settle(g, 450, lay); return;
          }
          p.done = true; since = clock; sound.good(); note(262, 0, 0.3, 0.05);
          if (pieces.every((s) => s.done)) over = true;
          await settle(g, 170, () => target(p));
          p.names.forEach((n) => { p.b.at[n].innerHTML = p.b.d.bones[n]; p.b.at[n].setAttribute('opacity', 1); p.b.at[n].dataset.on = ''; }); g.remove();
          if (over && !set.childElementCount) alive();
        },
      });
    });
    const help = () => { const p = pick(pieces.filter((q) => !q.done)); if (p) { wiggle(p.g, 10); flash(p); } };
    everyFrame(set, (t) => { clock = t; if (!over && t - since > STUCK) { since = t; help(); } });

    // ---- 다 맞추면 뼈대가 들판(바다, 하늘)에 서고 살아 있던 모습으로 바뀐다 ----
    const alive = async () => {
      await wait(layer, 500);
      const show = el('g', { opacity: 0 }, layer); show.dataset.role = 'show';
      either(show, ...(home === 'land' ? sites[pick(Object.keys(sites))].stage : scenes[home]));
      const stand = ({ whole }, i) => (t) => {
        const wide = t ? 690 : two ? 510 : 900, high = t ? (two ? 330 : 620) : two ? 400 : 470, k = Math.min(1.6, wide / whole.width, high / whole.height);
        return [(t || !two ? view.W / 2 : [290, 845][i]) - (whole.x + whole.width / 2) * k, (t ? (two ? [506, 996][i] : 860) : home === 'land' ? 640 : 610) - (whole.y + whole.height) * k, k];
      };
      const big = boards.map((b) => { const g = put(layer, `<g>${order.filter((n) => b.d.bones[n]).map((n) => b.d.bones[n]).join('')}</g>`, b.g.pos.x, b.g.pos.y, b.g.pos.k); b.g.setAttribute('opacity', 0); return g; });
      chrome(layer, { panel: '#eef2ea', plain: true });
      await Promise.all([fade(show, 0, 1, 800), ...big.map((g, i) => settle(g, 1200, stand(boards[i], i)))]);
      const signs = boards.map((b, i) => {
        const s = seat(put(layer, '<rect x="-210" y="-38" width="420" height="76" rx="30" fill="#8a7462"/><rect x="-210" y="-44" width="420" height="76" rx="30" fill="#fbf7ea"/>'), (t) => (t ? [372, two ? [560, 1050][i] : 980, two ? 0.95 : 1.2] : [two ? [290, 845][i] : 566, 694, 0.95]));
        text(s, b.d.name, 0, 9, 42).dataset.role = 'name'; fade(s, 0, 1, 400); return s;
      });
      sound.done();
      const heads = big.map((g, i) => {
        const { live } = boards[i].d, body = el('g', { opacity: 0 }, g), legs = [];
        const leg = ([x, y, art], j, back) => { const n = put(body, art); legs.push({ n, x, y, turn: (j + back) % 2 ? 1 : -1 }); };
        live.far.forEach((l, j) => leg(l, j, 0)); put(body, live.body); live.near.forEach((l, j) => leg(l, j, 1));
        return { g, body, legs, face: put(body, live.head), neck: live.neck };
      });
      const told = say(...boards.map((b) => dinoFound(b.d.name)), { land: SAY.digLive, sea: SAY.digSea, sky: SAY.digSky }[home]);
      await wait(layer, 1200);
      await Promise.all(heads.map(({ g, body }) => Promise.all([fade(body, 0, 1, 1300), fade(g.firstChild, 1, 0, 1700)])));
      // 아기가 있는 친구는 아기가 옆에서 콩콩 뛴다
      const kid = !two && dinos[who[0]].baby && put(layer, dinos[who[0]].baby, view.W + 120, 0, 1.2);
      if (kid) everyFrame(kid, (t) => { const u = Math.min(1, t / 1.2), [x, y] = view.tall ? [630, 1090] : [1010, 716]; move(kid, view.W + 120 + (x - view.W - 120) * u, y - Math.abs(Math.sin(t * 4)) * 22, 1.2); });
      everyFrame(show, (t) => heads.forEach(({ legs, face, neck }, i) => {
        const warm = Math.min(1, t * 2), s = Math.sin(t * 3 + i);
        legs.forEach((l) => l.n.setAttribute('transform', `rotate(${(s * l.turn * warm * (home === 'land' ? 5 : 12)).toFixed(2)} ${l.x} ${l.y})`));
        face.setAttribute('transform', `rotate(${(Math.sin(t * 4.2 + i) * 4 * warm).toFixed(2)} ${neck[0]} ${neck[1]})`);
      }));
      await Promise.all([told, wait(layer, 3400)]);
      finish();
    };
    // 자동 점검에서 읽는 것
    layer.peek = () => pieces.filter((p) => !p.done).map((p) => ({ id: p.g.dataset.bone, x: p.g.pos.x, y: p.g.pos.y, to: target(p) }));
    layer.stuck = () => { since = clock - STUCK - 1; };
    say(two ? SAY.bonesTwo : SAY.bones);
  }), stories.puzzle('bones'));
}

export async function start(root) {
  const { dinos, order } = ART.dig, { places } = ART.puzzle, trex = dinos.trex.bones, sheet = (q, inner) => `<rect x="-126" y="-115" width="252" height="230" rx="28" fill="${q}"/>${inner}`;
  const lines = (d) => `<path d="${d}" fill="none" stroke="#fbf7ea" stroke-width="7"/>`;
  const mode = await chooser(root, SAY.puzzle, [
    ['bones', '공룡 뼈 맞추기', sheet('#8d7354', `<g transform="translate(16 80) scale(.5)">${order.filter((n) => trex[n]).map((n) => trex[n]).join('')}</g>`)],
    ['picture', '그림 퍼즐', sheet('#a9bfb3', `<clipPath id="pz"><rect width="640" height="480" rx="26"/></clipPath><g transform="translate(-112 -84) scale(.35)"><g clip-path="url(#pz)">${places.castle.art}<g transform="translate(220 460) scale(1.7)">${ART.homes.forest.cast.bear[0]}</g><g transform="translate(430 460) scale(1.7)">${ART.homes.forest.cast.rabbit[0]}</g>${lines('M213 0V190c-60 -30 -60 90 0 60V480M427 0V60c60 -30 60 90 0 60V480M0 240H80c-30 -60 90 -60 60 0H500c-30 60 90 60 60 0H640')}</g></g>`)]], 36);
  (mode === 'bones' ? bones : jigsaw)(root);
}
