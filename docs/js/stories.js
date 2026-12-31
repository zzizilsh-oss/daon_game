// 게임마다 왜 하는지 들려주는 짧은 시작 이야기. 장면을 그리고 [말, 움직임]의 목록을 돌려준다.
import { ART } from './art.js';
import { THINGS, card } from './boards.js';
import { put, el, move, glide, wiggle, wait, fade, tween, shuffle, pick, line, text, everyFrame, view, W, H } from './core.js';
import { josa } from './korean.js';
import { cutUp } from './cut.js';
import { letterFriend, letterHole } from './trays.js';
import { buddy, into } from './blocks.js';

/** 천천히 내리는 비나 눈 */
export function weather(layer, kind, count = 26, sky = { W, H }) {
  const g = el('g', { 'pointer-events': 'none' }, layer), snow = kind === 'snow';
  const drops = Array.from({ length: count }, (_, i) => ({
    n: put(g, snow ? '<circle r="4" fill="#fbfcfa" opacity=".85"/>' : line('M0 0L-4 20', '#e6eef0', 3, 'opacity=".5"')),
    x: (i * 0.618) % 1, y: (i * 0.377) % 1, v: (snow ? 45 : 250) * (0.8 + ((i * 7) % 5) / 10),
  }));
  everyFrame(g, (t) => drops.forEach(({ n, x, y, v }, i) => {
    const { W, H } = sky, down = (y * H + v * t) % (H + 40);
    n.setAttribute('transform', `translate(${(x * W + (snow ? Math.sin(t + i) * 14 : -down / 5) + W) % W} ${down - 30})`);
  }));
  return g;
}
const bob = async (n, times = 2) => { for (let i = 0; i < times; i++) await wiggle(n, 4); };

export const stories = {
  puzzle: (mode) => (layer) => {
    const tip = '<circle r="34" fill="#fffaf0" stroke="#54442f" stroke-width="5" opacity=".92"/><circle r="15" fill="#d9785f"/>';
    /** 손가락이 조각들을 차례로 제자리에 끌어다 놓는다 */
    const fix = async (pieces, spot) => {
      const hand = put(layer, tip, 566, 700); fade(hand, 0, 1, 250);
      for (const [i, n] of pieces.entries()) {
        const q = i ? 0.6 : 1; await glide(hand, ...spot(n), 1, 420 * q);
        const [x, y, k] = n.home, dx = x - n.pos.x, dy = y - n.pos.y; await Promise.all([glide(n, x, y, k, 800 * q, 0), glide(hand, hand.pos.x + dx, hand.pos.y + dy, 1, 800 * q)]);
      }
      fade(hand, 1, 0, 250).then(() => hand.remove());
    };
    if (mode === 'bones') {
      const { dinos, order } = ART.dig, d = dinos.trike, K = 1.25, all = order.filter((n) => d.bones[n]);
      put(layer, ART.puzzle.hall[0]); put(layer, '<rect x="206" y="612" width="720" height="64" rx="16" fill="#8a7358"/><rect x="206" y="602" width="720" height="60" rx="16" fill="#c3a67e"/>');
      const probe = put(layer, all.map((n) => d.bones[n]).join('')), b = probe.getBBox(); probe.remove();
      const X = 566 - (b.x + b.width / 2) * K, Y = 604 - (b.y + b.height) * K, loose = [['tail', 'tip'], ['ribs', 'plates'], ['skull']], away = [[150, 470, -24], [980, 330, 20], [180, 250, 16]];
      const fixed = put(layer, all.filter((n) => !loose.flat().includes(n)).map((n) => d.bones[n]).join(''), X, Y, K);
      const pieces = loose.map((some) => {
        const n = put(layer, ''), art = put(n, all.filter((q) => some.includes(q)).map((q) => d.bones[q]).join('')), q = art.getBBox(), x = q.x + q.width / 2, y = q.y + q.height / 2;
        move(art, -x, -y); move(n, X + x * K, Y + y * K, K); n.home = [n.pos.x, n.pos.y, K]; return n;
      });
      return [
        ['박물관에 있던 뼈대가\n와르르 흩어져 버렸어!', async () => { await wait(layer, 500); await Promise.all(pieces.map((n) => wiggle(n, 3))); await Promise.all(pieces.map((n, i) => glide(n, away[i][0], away[i][1], K * 0.8, 900, away[i][2]))); }],
        ['뼈를 손가락으로 끌어서\n맞는 자리에 놓아 줘.', () => fix(pieces, (n) => [n.pos.x, n.pos.y])],
        ['모두 맞추면 짠!\n살아 있던 모습으로 변신해!', async () => {
          await wait(layer, 400);
          const { far, body, near, head } = d.live, live = put(layer, far.map((l) => l[2]).join('') + body + near.map((l) => l[2]).join('') + head, X, Y, K);
          await Promise.all([fade(live, 0, 1, 900), ...[fixed, ...pieces].map((n) => fade(n, 1, 0, 1000))]);
          for (let i = 0; i < 3; i++) await tween(live, 420, (t) => move(live, X, Y - Math.sin(Math.PI * t) * 24, K));
        }],
      ];
    }
    const { art, cast } = ART.puzzle.places.castle, K = 0.86, X = 566 - 320 * K, Y = 112, who = ['bear', 'rabbit', 'fox'], stand = [[180, 446], [330, 460], [480, 446]];
    const scene = `${art}${who.map((n, i) => `<g transform="translate(${stand[i]}) scale(1.4)">${ART.homes[cast].cast[n][0]}</g>`).join('')}`, cut = cutUp(3, 2, 640, 480);
    put(layer, `<rect width="1133" height="744" fill="#a9bfb3"/>${line('M0 110H1133M0 230H1133M0 350H1133M0 470H1133M0 590H1133M0 710H1133', '#9fb6aa', 4)}<rect x="${X - 14}" y="${Y - 14}" width="${640 * K + 28}" height="${480 * K + 28}" rx="20" fill="#c3a67e"/><rect x="${X}" y="${Y}" width="${640 * K}" height="${480 * K}" fill="#ece4d0"/>`);
    const pieces = cut.map((p, i) => { const n = put(layer, `<clipPath id="tale${i}"><path d="${p.d}"/></clipPath><g transform="translate(${-p.x} ${-p.y})"><g clip-path="url(#tale${i})">${scene}</g><path d="${p.d}" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="2.4"/></g>`, X + p.x * K, Y + p.y * K, K); n.home = [n.pos.x, n.pos.y, K]; return n; });
    const loose = [0, 2, 4].map((i) => pieces[i]), away = [[140, 480, -14], [996, 260, 12], [985, 480, -10]];
    return [
      ['친구들 그림이\n퍼즐 조각으로 흩어져 버렸어!', async () => { await wait(layer, 500); await Promise.all(loose.map((n) => wiggle(n, 3))); await Promise.all(loose.map((n, i) => glide(n, ...away[i].slice(0, 2), K, 900, away[i][2]))); }],
      ['조각을 손가락으로 끌어서\n꼭 맞는 자리에 끼워 줘.', () => fix(loose, (n) => [n.pos.x, n.pos.y])],
      ['모두 맞추면 짠!\n그림 속 친구들이 움직여!', async () => {
        await wait(layer, 400);
        const all = put(layer, `<clipPath id="tale"><rect width="640" height="480"/></clipPath><g clip-path="url(#tale)">${art}</g>`, X, Y, K), pets = who.map((n, i) => put(all, ART.homes[cast].cast[n][0], ...stand[i], 1.4));
        await fade(all, 0, 1, 700);
        await tween(all, 1900, (t) => pets.forEach((n, i) => move(n, stand[i][0], stand[i][1] - Math.abs(Math.sin(t * 9 + i)) * 22 * Math.min(1, 6 * (1 - t)), 1.4)));
      }],
    ];
  },
  maze: (name, visit) => (layer) => {
    const theme = { ...ART.crossing[name], ...visit }, { ground, floor, wall, light, ink } = theme.maze, { who, home, wish } = visit ? VISIT : CROSSERS[name];
    put(layer, theme.bg); put(layer, `<rect y="100" width="1133" height="644" fill="${ground}"/>`);
    // 가로 다섯 칸, 세로 세 칸의 작은 미로. 이어진 칸을 적고 나머지 사이에는 벽을 세운다
    const S = 132, L = 236, T = 164, open = ['00-01', '01-02', '01-11', '02-12', '10-11', '10-20', '20-21', '21-22', '22-32', '32-42', '20-30', '30-40', '40-41', '31-41'], walls = [];
    for (let u = 0; u < 5; u++) for (let v = 0; v < 3; v++) {
      if (u < 4 && !open.includes(`${u}${v}-${u + 1}${v}`)) walls.push(`M${L + S * (u + 1)} ${T + S * v}v${S}`);
      if (v < 2 && !open.includes(`${u}${v}-${u}${v + 1}`)) walls.push(`M${L + S * u} ${T + S * (v + 1)}h${S}`);
    }
    put(layer, `<rect x="${L - 24}" y="${T - 24}" width="708" height="444" rx="36" fill="${wall}"/><rect x="${L}" y="${T}" width="660" height="396" rx="18" fill="${floor}"/>${line(walls.join(''), wall, 24)}${line(walls.join(''), light, 8, 'transform="translate(0 -2)"')}<rect x="${L - 26}" y="${T + S + 12}" width="28" height="108" fill="${floor}"/><rect x="${L + 658}" y="${T + 2 * S + 12}" width="28" height="108" fill="${floor}"/>`);
    const road = [[-0.78, 1], [0, 1], [1, 1], [1, 0], [2, 0], [2, 1], [2, 2], [4, 2], [5.05, 2]].map(([u, v]) => [L + S * (u + 0.5), T + S * (v + 0.5)]), end = road.at(-1);
    const drawn = put(layer, line('', ink, 20)).firstChild, goal = put(layer, theme.goal, ...end, 1.05);
    put(layer, ART.flag, end[0] - 24, end[1] - 34);
    const hero = put(layer, theme.hero, ...road[0], 1.25);
    const track = put(layer, `<path d="M${road.map((q) => q.join(' ')).join('L')}" fill="none"/>`).firstChild, all = track.getTotalLength(), on = (t) => track.getPointAtLength(all * t);
    return [
      [`${wish ?? `${josa(who, '이', '가')} 집에 가고 싶은데`}\n어머! 길이 꼬불꼬불 미로가 됐어.`, async () => { await wait(layer, 700); await bob(hero); }],
      [`길을 따라 손가락으로 선을 그어서\n깃발이 있는 ${home}까지 데려다주자!`, async () => {
        await tween(drawn, 3400, (t) => drawn.setAttribute('d', 'M' + Array.from({ length: 1 + Math.ceil(60 * t) }, (_, i) => { const q = on(Math.min(t, i / 60)); return `${q.x.toFixed(1)} ${q.y.toFixed(1)}`; }).join('L')));
        await tween(hero, 2400, (t) => { const q = on(t); move(hero, q.x, q.y - Math.abs(Math.sin(t * 26)) * 8, 1.15); });
        wiggle(goal, 3);
      }],
      ['벽이 나오면 되돌아가면 돼.\n손을 떼도 선은 그대로 있어.', null],
    ];
  },
  mirror: (name, free, forced, guests) => Object.assign((layer) => {
    const tall = forced ?? view.tall; // 세로에서는 두 꽃밭이 위아래로 놓인다
    const theme = { ...ART.mirror[name], ...guests }, { guide, thing, verb, gone, place } = { ...GARDENS[name], ...(guests && { thing: '친구들', verb: '놓으면' }) };
    put(layer, tall ? theme.bg.replace(/<rect x="(?:94|108|230)" y="(?:226|238|622)"[^>]*>/g, '') : theme.bg);
    if (tall) put(layer, `<rect x="300" y="60" width="533" height="640" rx="34" fill="${theme.hole}"/><rect x="312" y="72" width="509" height="616" rx="26" fill="${theme.soil}"/>`);
    const at = (side, c, r) => (tall ? [566.5 + (c - 1) * 150, 166 + (side + 1) * 156 + r * 126] : [566.5 + side * 236 + (c - 1) * 132, 330 + r * 130]); // 두 꽃밭은 같은 차례로 놓인다
    const spots = [0, 1, 2].flatMap((c) => [0, 1].map((r) => ({ c, r, kind: (c * 2 + r) % 5 })));
    put(layer, tall ? `<rect x="324" y="362" width="485" height="24" fill="${theme.hole}"/>` : `<rect x="552.5" y="232" width="28" height="362" fill="${theme.hole}"/>`);
    const flower = (side, s) => put(layer, theme.kinds[s.kind], ...at(side, s.c, s.r), 1.05);
    spots.forEach((s) => [-1, 1].forEach((side) => { const [x, y] = at(side, s.c, s.r); el('ellipse', { cx: x, cy: y, rx: 46, ry: 15, fill: theme.hole }, layer); }));
    const friend = (x, y) => put(layer, theme.guide, x, y, 1.6);
    if (free) return [[`${josa(guide, '이', '가')} 놀러 올 수 있게\n마음대로 꾸며 보자!`, async () => { const f = friend(200, 260); for (const s of shuffle(spots).slice(0, 5)) { const [x, y] = at(1, s.c, s.r); await glide(f, x, y - 90, 1.6, 500); flower(1, s); } }]];
    spots.forEach((s) => { s.left = flower(-1, s); s.right = flower(1, s); });
    const f = tall ? friend(900, 372) : friend(566, 190);
    const show = async (s) => { // 왼쪽과 같은 자리를 이어 보여 준다
      const [lx, y] = at(-1, s.c, s.r), [rx] = at(1, s.c, s.r);
      const [, ry] = at(1, s.c, s.r);
      const ring = (x, y) => `<circle cx="${x}" cy="${y - 20}" r="56" fill="none" stroke="#fbf7ea" stroke-width="6"/>`;
      const g = put(layer, line(tall ? `M${lx + 58} ${y - 20}Q${lx + 120} ${(y + ry) / 2 - 20} ${rx + 58} ${ry - 20}` : `M${lx} ${y - 84}Q${(lx + rx) / 2} ${y - 170} ${rx} ${y - 84}`, '#fbf7ea', 6, 'stroke-dasharray="1 15"') + ring(lx, y) + ring(rx, ry));
      await fade(g, 0, 1, 400);
      const n = put(layer, theme.kinds[s.kind], lx, y, 1.05);
      await glide(n, rx, ry, 1.05, 1000);
      await fade(g, 1, 0, 300); g.remove();
    };
    return [
      [`두 꽃밭은 똑 닮은 쌍둥이였어. 그런데\n앗! ${gone} ${tall ? '아래쪽' : '오른쪽'} ${josa(thing, '이', '가')} 다 사라졌대!`.replace('꽃밭', place), async () => { bob(f, 1); await wait(layer, 1600); await Promise.all(spots.map(async (s, i) => { await wait(layer, 1 + i * 90); glide(s.right, 1200, s.right.pos.y - 130, 0.9, 1100); await fade(s.right, 1, 0, 1000); s.right.remove(); })); }],
      [`${tall ? '위쪽 첫째 자리는 아래쪽도' : '왼쪽 첫째 자리는 오른쪽도'} 첫째 자리,\n셋째 자리는 셋째 자리에 ${verb} 돼.`, async () => { await show(spots[0]); await show(spots[4]); }],
      [`${tall ? '위쪽을' : '왼쪽을'} 잘 보고\n다시 똑같은 쌍둥이로 만들어 주자!`, async () => { for (const i of [1, 2, 3, 5]) { const s = spots[i]; fade(flower(1, s), 0, 1, 300); await wait(layer, 260); } bob(f, 1); }],
    ];
  }, { sided: true }),
  cards: (name, deck = ART.decks[name]) => (layer) => {
    const { faces, style: [back, trim, leaf, disc] } = deck;
    put(layer, ART.bg.table);
    const box = (fill, inner) => `<rect x="-66" y="-83" width="132" height="172" rx="18" fill="#8a9880"/><rect x="-66" y="-88" width="132" height="172" rx="18" fill="${fill}"/>${inner}`;
    const front = (i) => box('#f1eadb', `<circle cy="-2" r="56" fill="${disc}"/><g transform="translate(0 -2) scale(.95)">${faces[i]}</g>`), hidden = box(back, `<rect x="-57" y="-79" width="114" height="154" rx="12" fill="none" stroke="${trim}" stroke-width="3"/>${ART.petals.replaceAll('#a9c0c0', leaf)}`);
    const spots = Array.from({ length: 6 }, (_, i) => [205 + (i % 6) * 144, 290 + (i % 2) * 6]);
    const set = shuffle(faces.map((_, i) => i)).slice(0, 3).flatMap((k, i) => [0, 1].map((j) => put(layer, front(k), 225 + i * 270 + j * 142, 350)));
    return [
      ['사이좋은 짝꿍 그림들이\n나란히 붙어 있었어.', async () => { for (let i = 0; i < 6; i += 2) { wiggle(set[i], 3); await wiggle(set[i + 1], 3); } }],
      ['어? 바람이 휘이익!\n앗! 모두 섞이고 뒤집혀 버렸어.', async () => {
        const mixed = [set[2], set[5], set[0], set[3], set[4], set[1]];
        await Promise.all(mixed.map((n, i) => glide(n, spots[i][0], 230 + ((i * 97) % 250), 0.95, 1300, ((i * 7) % 5) * 5 - 10)));
        for (const n of mixed) { n.innerHTML = hidden; await wait(layer, 120); }
        await Promise.all(mixed.map((n, i) => glide(n, spots[i][0], 350, 1, 700, 0)));
      }],
      ['두 장씩 뒤집어서\n짝꿍끼리 다시 만나게 해 주자!', null],
    ];
  },
  hidden: (name) => (layer) => {
    const scene = put(layer, `<image href="./scenes/${name}-small.webp" width="1133" height="755"/>`);
    const things = shuffle(THINGS[name].map((_, k) => k)).slice(0, 7).map((k, i) => put(layer, card(name, k, -55, -55, 110), 170 + i * 132, 330 + (i % 2) * 70, 0));
    const tips = [-1, 1].map(() => put(layer, '<circle r="34" fill="#fffaf0" stroke="#54442f" stroke-width="5" opacity=".92"/><circle r="15" fill="#d9a85c"/>', 566, 330, 0));
    return [
      [PLACES[name], async () => {
        await Promise.all(things.map((n, i) => glide(n, n.pos.x, n.pos.y, 1.15, 500 + i * 90)));
        await wait(layer, 1500);
        await Promise.all(things.map((n, i) => { glide(n, 130 + ((i * 397) % 880), 170 + ((i * 131) % 380), 0.25, 1300, i * 70); return fade(n, 1, 0, 1400); }));
      }],
      ['두 손가락으로 쭈욱 벌리면 그림이 커져.\n구석구석 살펴보며 같이 찾아 주자!', async () => {
        await Promise.all(tips.map((n, i) => glide(n, 566 + (i ? 60 : -60), 330 + (i ? -40 : 40), 1, 400)));
        // 두 손가락 사이를 가운데에 두고 그림이 함께 커진다
        const spread = (from, to, ms) => tween(scene, ms, (t) => { const k = from + (to - from) * t; move(scene, 566 - 566 * k, 330 - 330 * k, k); tips.forEach((n, i) => move(n, 566 + (i ? 60 : -60) * k * k, 330 + (i ? -40 : 40) * k * k, 1)); });
        await spread(1, 2.2, 1700); await wait(layer, 900); await spread(2.2, 1, 1300);
      }],
    ];
  },
  draw: (mode) => (layer) => {
    const { crayons, doodle } = ART.draw;
    put(layer, ART.learn.numbers.looks.meadow.bg);
    put(layer, '<rect x="-300" y="8" width="600" height="380" rx="26" fill="#93ab90"/><rect x="-300" width="600" height="380" rx="26" fill="#fdfaf1"/>', 566, 124);
    const sheet = put(layer, doodle.map(([d, q, w]) => line(d, q, w)).join(''), 296, 150, 0.6), strokes = [...sheet.childNodes].map((n) => ({ n, len: n.getTotalLength() }));
    const show = ({ n, len }, t) => { n.setAttribute('stroke-dasharray', `${len * t} ${len + 99}`); n.setAttribute('opacity', t > 0 ? 1 : 0); };
    strokes.forEach((s) => show(s, 0));
    const pals = [1, 3, 6, 8].map((c, i) => put(layer, `<path d="M-30 0V-104L-13 -146H13L30 -104V0Z" fill="${crayons[c][1]}"/><rect x="-30" y="-84" width="60" height="58" fill="#fff" opacity=".28"/><circle cx="-11" cy="-62" r="4.5" fill="#33413f"/><circle cx="11" cy="-62" r="4.5" fill="#33413f"/>${line('M-7 -48q7 7 14 0', '#33413f', 3)}`, [110, 205, 928, 1023][i], 590, 1));
    return [
      ['크레용 친구들이\n하얀 종이를 찾아왔어.', async () => { await Promise.all(pals.map((p, i) => bob(p, 1 + (i % 2)))); }],
      ['쓱쓱 그림을 그리면\n어? 그림이 살아서 움직인대!', async () => {
        await tween(sheet, 2600, (t) => strokes.forEach((s, i) => show(s, Math.max(0, Math.min(1, t * 1.8 - (i / strokes.length) * 0.8)))));
        await wiggle(sheet, 3);
      }],
      [{ free: '무엇이든 좋아.\n마음대로 그려 보자!', copy: '그림을 잘 보고\n똑같이 그려 보자!', paint: '하얀 곳을 모두\n알록달록 칠해 보자!' }[mode], async () => { await Promise.all(pals.map((p) => bob(p, 1))); }],
    ];
  },
  market: (name, queue) => (layer) => {
    const shop = ART.learn.shops[name], { goods, crate, basket } = ART.learn;
    put(layer, shop.bg);
    shop.goods.forEach((id, i) => { const g = put(layer, '', 446 + (i % 4) * 174, 190 + Math.floor(i / 4) * 152); for (let k = 0; k < 4; k++) put(g, goods[id][2], -48 + k * 32, -20, 0.5); g.insertAdjacentHTML('beforeend', crate); });
    const guests = queue.map((q, i) => put(layer, q[0], -80 - i * 130, 524, 0.95));
    const inside = el('g', {}, layer);
    put(layer, basket, 640, 560);
    return [
      ['오늘은 친구들이 다 함께\n잔치를 여는 날이야.', () => Promise.all(guests.map((g, i) => glide(g, 340 - i * 125, 524, 0.95, 2200)))],
      ['잔치에 쓸 물건을 사러 왔대.\n부탁한 만큼 바구니에 담아 주자!', async () => { for (let i = 0; i < 5; i++) { const id = shop.goods[i % 3], n = put(inside, goods[id][2], 446 + (i % 3) * 174, 170, 0.6); await glide(n, 530 + i * 54, 488, 0.8, 520); } }],
    ];
  },
  blend: (name) => (layer) => {
    const look = ART.learn.blend[name];
    put(layer, look.bg);
    const house = put(layer, `<path d="M-190 -250L0 -350L190 -250Z" fill="${look.roofs[0]}"/><rect x="-168" y="-256" width="336" height="266" rx="18" fill="#f1eadb"/>`, 566, 560);
    const a = letterFriend(layer, look.consonant, 'ㄴ', 200, 440, 1.15), b = letterFriend(layer, look.vowel, 'ㅏ', 930, 440, 1.15);
    let made = null;
    return [
      ['글자 친구들은 혼자 있으면\n무슨 말인지 잘 안 들린대.', async () => { await bob(a, 1); await bob(b, 1); }],
      ['자음 친구와 모음 친구가 한집에 살면\n짠! 글자가 태어나. 나!', async () => {
        await Promise.all([glide(a, 492, 410, 1.05, 1500), glide(b, 640, 410, 1.05, 1500)]);
        made = text(layer, '나', 566, 548, 62); fade(made, 0, 1, 400); wiggle(house, 1);
      }],
      ['빈칸에 흐린 글자가 보이지?\n누르면 소리를 들려줄게.', async () => {
        made?.remove(); glide(a, 200, 440, 1.15, 700); await glide(b, 930, 440, 1.15, 700);
        const holes = [['ㄴ', 492], ['ㅏ', 640]].map(([ch, x], i) => letterHole(layer, ch, look.ink[i], x, 410, 1.05));
        const hand = put(layer, '<circle r="34" fill="#fffaf0" stroke="#54442f" stroke-width="5" opacity=".92"/><circle r="15" fill="#d9785f"/>', 566, 640); fade(hand, 0, 1, 250);
        for (const [i, x] of [492, 640].entries()) { await glide(hand, x + 26, 478, 1, 600); glide(hand, x + 26, 478, 0.8, 120); await wiggle(holes[i].lastChild, 6); await glide(hand, x + 26, 478, 1, 120); }
        fade(hand, 1, 0, 250);
      }],
      ['그림 이름이 되도록\n친구들을 집에 넣어 주자!', null],
    ];
  },
  sounds: (name) => (layer) => {
    const look = ART.learn.letters[name];
    put(layer, look.bg);
    put(layer, `<rect x="-150" y="126" width="300" height="456" rx="34" fill="${look.edge}"/><rect x="-150" y="118" width="300" height="456" rx="34" fill="#fbf7ea"/><rect x="-126" y="142" width="252" height="232" rx="24" fill="#e6ebe0"/><g transform="translate(0 258) scale(2.1)">${ART.learn.words['나비']}</g>`, 566, 0);
    [505, 627].forEach((x) => put(layer, `<rect x="-52" y="-58" width="104" height="116" rx="28" fill="none" stroke="${look.slot}" stroke-width="5" stroke-dasharray="2 12" stroke-linecap="round"/>`, x, 456, 0.86));
    const a = letterFriend(layer, look.body, 'ㄴ', 505, 456, 0.86), b = letterFriend(layer, look.body, 'ㅂ', 627, 456, 0.86);
    return [
      ['그림 카드에 살던 첫소리 친구들이\n어머, 밖으로 놀러 나가 버렸어.', () => Promise.all([glide(a, 200, 440, 1.1, 1700), glide(b, 940, 440, 1.1, 1700)])],
      ['그림 이름을 말해 보고\n첫소리 친구를 데려다주자. 나, 비!', async () => {
        await wait(layer, 1500);
        await glide(a, 505, 456, 0.86, 1000); text(layer, '나', 505, 556, 40);
        await glide(b, 627, 456, 0.86, 1000); text(layer, '비', 627, 556, 40);
      }],
    ];
  },
  trace: (name, mode, forked) => (layer) => {
    const sky = ART.trace.skies[name], { pictures, strokes } = ART.trace;
    put(layer, sky.bg);
    if (mode === 'picture') {
      const { path, at, art } = pictures['고래'], pts = Array.from({ length: path.length / 2 }, (_, i) => [path[i * 2], path[i * 2 + 1]]), n = 12, step = pts.length / n;
      const pic = put(layer, art, ...at), drawn = put(layer, line('', sky.ink, 10)).firstChild;
      const nodes = Array.from({ length: n }, (_, i) => { const d = put(layer, sky.dot, ...pts[i * step]); d.style.color = sky.idle; d.setAttribute('opacity', 0); return d; });
      return [
        [sky.lost, async () => { await wait(layer, 1400); nodes.forEach((d) => fade(d, 0, 1, 900)); await fade(pic, 1, 0, 1300); }],
        [forked ? '같은 길을 두 번 지나지 않고\n한 번에 그리면 그림이 돌아온대!' : `${josa(sky.point, '을', '를')} 차례대로 이으면\n그림이 다시 돌아온대!`, async () => {
          await tween(drawn, 3600, (t) => { const j = Math.max(1, Math.round(t * pts.length)); drawn.setAttribute('d', 'M' + pts.slice(0, j).map((q) => q.join(' ')).join('L') + (t >= 1 ? 'Z' : '')); nodes.forEach((d, i) => { if (i * step <= j) d.style.color = sky.ink; }); });
          await fade(pic, 0, 1, 700); bob(pic, 1);
        }],
        ['손을 떼도 괜찮아.\n멈춘 곳에서 다시 이어 그리면 돼.', null],
      ];
    }
    const ch = mode === 'number' ? '4' : 'ㄷ', sheet = put(layer, strokes[ch].map((d) => line(d, sky.dim, 18, 'opacity=".45"')).join('') + strokes[ch].map((d) => line(d, sky.ink, 13, 'pathLength="100" stroke-dasharray="100 200"')).join(''), 366, 170, 4);
    const inks = [...sheet.childNodes].slice(-strokes[ch].length), show = (p, t) => { p.setAttribute('stroke-dasharray', `${100 * t} 200`); p.setAttribute('opacity', t > 0 ? 1 : 0); };
    return [
      [mode === 'number' ? '숫자 친구들이 이름표를 써 놨는데\n어? 글씨가 스르르 지워져 버렸어.' : '글자 친구들이 이름표를 써 놨는데\n어? 글씨가 스르르 지워져 버렸어.', async () => { await wait(layer, 1300); await Promise.all(inks.map((p) => fade(p, 1, 0, 1300))); inks.forEach((p) => show(p, 0)); }],
      ['번호 순서대로 한 획씩\n천천히 따라 쓰면 돼.', async () => { for (const [i, p] of inks.entries()) { await tween(p, 1300, (t) => show(p, t)); await wait(layer, 200 + i); } }],
      ['우리가 다시 예쁘게 써 주자!', null],
    ];
  },
  fishing: (name) => (layer) => {
    const { seas, cast, hook, tub } = ART.fishing, sea = seas[name];
    put(layer, sea.wide);
    [[90, 0], [1040, 1], [300, 2]].forEach(([x, i]) => put(layer, sea.reef[i], x, 622, 1.2));
    const [first, ...rest] = shuffle(sea.cast.filter((n) => cast[n].move !== 'floor')).slice(0, 4), look = (n, x, y, k = 1.15 * cast[n].size) => put(layer, cast[n].art + cast[n].glow, x, y, k), K = 1.3 * Math.max(0.7, Math.min(1.15, cast[first].size));
    const others = rest.map((n, i) => look(n, [190, 470, 1000][i], [440, 520, 400][i])), pal = look(first, 720, 440, K), [mx, my] = cast[first].mouth;
    put(layer, tub[0], 866, 182); const bath = el('g', {}, layer); put(layer, tub[1], 866, 182);
    const boat = put(layer, `<g transform="translate(-6 -30) scale(.66)">${sea.captain}</g>${sea.boat}`, 258, 170);
    put(layer, line('M278 108Q390 86 436 122', '#7a5f49', 7));
    const string = put(layer, line('', '#f6f3e8', 3)).firstChild, lure = put(layer, hook, 460, 260, 1.4), tip = put(layer, '<circle r="34" fill="#fffaf0" stroke="#54442f" stroke-width="5" opacity=".92"/><circle r="15" fill="#d9a85c"/>', 474, 390, 0);
    everyFrame(string, () => string.setAttribute('d', `M436 122Q${(436 + lure.pos.x) / 2} ${(122 + lure.pos.y) / 2 + 20} ${lure.pos.x - 8} ${lure.pos.y - 6}`));
    everyFrame(boat, (t) => others.forEach((n, i) => n.setAttribute('transform', `translate(${n.pos.x + Math.sin(t * 0.6 + i * 2) * 40} ${n.pos.y + Math.sin(t * 1.1 + i) * 12}) scale(${n.pos.k})`)));
    return [
      [SAILORS[name], async () => { await wait(layer, 500); await bob(boat, 1); await bob(pal, 1); }],
      ['손가락으로 바늘을 움직여서\n친구한테 살짝 대면 꼭 매달려!', async () => {
        await glide(tip, 474, 390, 1, 400);
        const x = pal.pos.x + mx * K - 12, y = pal.pos.y + my * K - 62;
        await Promise.all([glide(lure, x, y, 1.4, 1700), glide(tip, x + 14, y + 130, 1, 1700)]);
        await wiggle(pal, 5);
        const turn = mx ? 90 : 0, a = [lure.pos.x + 12 - (mx ? 0 : mx) * K, y + 62 + (mx ? -mx : -my) * K];
        await glide(pal, ...a, K, 250, turn);
        fade(tip, 1, 0, 500);
        await Promise.all([glide(lure, 700, 190, 1.4, 1300), glide(pal, 700 + a[0] - x, 190 + a[1] - y, K, 1300, turn)]);
      }],
      ['튜브에 모두 모이면\n신나게 놀고 바다로 보내 주자!', async () => {
        const from = { ...pal.pos };
        await tween(pal, 800, (t) => move(pal, from.x + (866 - from.x) * t, from.y + (160 - from.y) * t - Math.sin(Math.PI * t) * 110, from.k + (0.7 - from.k) * t, from.rot * (1 - t)));
        bath.append(pal); await bob(pal, 2);
      }],
    ];
  },
  dig: (name) => (layer) => {
    const { sites, dinos, eggs, pick: PICK, brush } = ART.dig, site = sites[name], [who, came] = DIGGERS[name], q = site.dust;
    put(layer, site.stage[0]);
    const pal = put(layer, ART.homes.forest.cast[who][0], 210, 590, 1.35);
    const hole = (x, w) => put(layer, `<path d="M${-w} 0Q${-w * 0.9} -56 ${-w * 0.3} -62T${w * 0.7} -54Q${w * 1.1} -30 ${w} 14Q${w * 0.8} 56 ${w * 0.1} 58T${-w} 0Z" fill="${site.soil}" stroke="${site.line}" stroke-width="8"/>`, x, 536);
    hole(560, 150);
    const skull = put(layer, dinos.trike.bones.skull, 0, 0, 0.86), b = skull.getBBox(); move(skull, 560 - (b.x + b.width / 2) * 0.86, 532 - (b.y + b.height / 2) * 0.86, 0.86);
    const dust = Array.from({ length: 40 }, (_, i) => put(layer, `<circle r="25" fill="${q}"/>`, 462 + (i % 10) * 22, 500 + Math.floor(i / 10) * 24)), cap = put(layer, `<path d="M-168 4Q-150 -74 -50 -78T124 -68Q182 -30 168 20Q138 74 14 72T-168 4Z" fill="${site.crust[0]}" stroke="${site.line}" stroke-width="6"/>`, 560, 536), cracks = put(layer, line('M-20 -6L-52 -26L-88 -14M-20 -6L14 -30L62 -22M-20 -6L-8 30L36 44', site.deep, 6), 560, 536);
    cracks.setAttribute('opacity', 0);
    const shell = put(layer, '', 890, 536, 1.35), inside = put(shell, dinos.stego.baby, 6, 46, 0.62), cup = put(shell, eggs.mint.cup), lid = put(shell, eggs.mint.lid), mark = put(shell, ''); shell.setAttribute('opacity', 0);
    const axe = put(layer, PICK, 700, 560, 1.3, 20), sweep = put(layer, brush, 480, 520, 1.5), tip = put(layer, '<circle r="34" fill="#fffaf0" stroke="#54442f" stroke-width="5" opacity=".92"/><circle r="15" fill="#d9785f"/>', 640, 700);
    [axe, sweep, tip].forEach((n) => n.setAttribute('opacity', 0));
    const hop = async (n, times) => { const { x, y, k } = n.pos; for (let i = 0; i < times; i++) await tween(n, 420, (t) => move(n, x, y - Math.sin(Math.PI * t) * 26, k)); };
    return [
      [`${came}\n땅속에 공룡 뼈가 잠자고 있대!`, async () => { await wait(layer, 500); await hop(pal, 3); }],
      ['땅을 톡톡 두드린 다음\n쓱쓱 문질러서 흙을 털어 줘.', async () => {
        fade(axe, 0, 1, 250); await Promise.all([fade(tip, 0, 1, 250), glide(tip, 540, 530, 1, 500)]);
        for (let i = 0; i < 2; i++) { await tween(axe, 330, (t) => move(axe, 596 + 40 * (1 - t), 640 - 26 * (1 - t), 1.3, -34 + 62 * (1 - t))); if (i) { fade(cap, 1, 0, 300); fade(cracks, 1, 0, 300); } else cracks.setAttribute('opacity', 1); await wait(layer, 260); }
        fade(axe, 1, 0, 250); await fade(sweep, 0, 1, 250);
        await tween(sweep, 2300, (t) => {
          const x = 560 + Math.sin(t * Math.PI * 5 - Math.PI / 2) * 112, y = 492 + t * 92; move(sweep, x, y, 1.5, Math.cos(t * Math.PI * 5) * 12); move(tip, x, y, 1);
          dust.forEach((n) => { if (n.isConnected && Math.hypot(n.pos.x - x, n.pos.y - y) < 46) n.remove(); });
        });
        dust.forEach((n) => n.remove()); fade(sweep, 1, 0, 250); await fade(tip, 1, 0, 250);
      }],
      ['알이 나오면 톡톡 깨서\n귀여운 아기를 만나 보자!', async () => {
        await fade(shell, 0, 1, 400); move(tip, 900, 600); await fade(tip, 0, 1, 200);
        for (let i = 1; i < 4; i++) { await glide(tip, 900, 546, 1, 220); mark.innerHTML = eggs.mint.crack[i]; await glide(tip, 900, 580, 1, 200); }
        fade(tip, 1, 0, 300); mark.innerHTML = '';
        await Promise.all([glide(lid, 34, -92, 0.9, 520, 50).then(() => fade(lid, 1, 0, 250)), glide(inside, 4, 20, 0.8, 620)]);
        await hop(inside, 3);
      }],
    ];
  },
  numbers: (look) => (layer) => {
    put(layer, ART.learn.numbers.looks[look].bg);
    const stand = (n, x) => { const g = buddy(layer, n); return move(g, ...into(g, x, 430, 220, 280)); };
    const a = stand(3, -160), b = stand(4, 1290), at = (g, x) => glide(g, g.pos.x + x, g.pos.y, g.pos.k, 1700);
    const cube = (i, c) => { const g = put(layer, `<rect x="-29" y="-29" width="58" height="58" rx="13" fill="${c}"/>`, 356 + i * 70 + (i > 2 ? 20 : 0), 590, 0); text(g, i + 1, 0, 13, 38, '#fbf7ea').setAttribute('opacity', 0); return g; };
    const cubes = Array.from({ length: 7 }, (_, i) => cube(i, i < 3 ? '#d9b27a' : '#8fa9b8'));
    return [
      ['블록 친구들이 놀러 왔어.\n둘이 만나면 모두 몇 개일까?', () => Promise.all([at(a, 560), at(b, -540)])],
      ['블록을 하나씩 눌러서\n하나, 둘, 셋 세어 보자.', async () => { for (const n of cubes) { await glide(n, n.pos.x, 590, 1, 160); n.lastChild.setAttribute('opacity', 1); await wait(n, 230); } }],
      ['친구가 집에 가면\n남은 블록만 세면 돼.', () => Promise.all([at(b, 700), ...cubes.slice(3).map((n) => fade(n, 1, 0, 1200))])],
    ];
  },
  tangram: (tale) => (layer) => {
    const { kinds, colors, base, few, pictures } = ART.tangram, name = TALES[tale], shape = few[name], K = Math.min(4.2 / shape.w, 3.6 / shape.h), X = 566, Y = 350;
    put(layer, `<rect width="1133" height="744" fill="#e3d3b0"/>${line('M0 60H1133M0 210H1133M0 360H1133M0 510H1133M0 660H1133', '#d8c69f', 4)}<rect x="296" y="125" width="540" height="458" rx="34" fill="#cdbc95"/><rect x="296" y="118" width="540" height="458" rx="34" fill="#f3ead3"/>`);
    const tile = (i, extra) => `<polygon points="${base[kinds[i]].map((v) => v.map((n) => n * 100).join(' ')).join(' ')}" stroke-linejoin="round" ${extra}/>`;
    const marks = put(layer, shape.slots.map(([i, x, y, turn]) => `<g transform="translate(${x * 100} ${y * 100}) rotate(${turn * 45})">${tile(i, 'fill="#cdbc95" stroke="#fbf7ea" stroke-width="5"')}</g>`).join(''), X, Y, K);
    const away = [[160, 300, -90], [975, 210, 135], [965, 440, -135]];
    const pieces = shape.slots.map(([i, x, y, turn]) => { const n = put(layer, tile(i, `fill="${colors[i]}" stroke="${colors[i]}" stroke-width="2"`) + tile(i, 'fill="none" stroke="#fffaf0" stroke-opacity=".55" stroke-width="4" transform="scale(.86)"'), X + x * 100 * K, Y + y * 100 * K, K, turn * 45); n.home = [n.pos.x, n.pos.y, turn * 45]; return n; });
    const tip = put(layer, '<circle r="34" fill="#fffaf0" stroke="#54442f" stroke-width="5" opacity=".92"/><circle r="15" fill="#d9785f"/>', 566, 660, 0);
    return [
      [`조각 친구들이 모여서 ${josa(name, '을', '를')} 만들었어.\n앗! 데굴데굴 다 흩어져 버렸어.`, async () => {
        await Promise.all(pieces.map((n) => glide(n, n.pos.x, n.pos.y - 16, K, 380, n.home[2]))); await Promise.all(pieces.map((n) => glide(n, ...n.home.slice(0, 2), K, 300, n.home[2]))); await wait(layer, 1500);
        await Promise.all(pieces.map((n, i) => glide(n, away[i][0], away[i][1], K * 0.62, 1200, n.home[2] + away[i][2])));
      }],
      ['톡 누르면 빙글 돌아가.\n손가락으로 끌어서 제자리에 놓아 보자!', async () => {
        for (const [i, n] of pieces.entries()) {
          const [hx, hy, turn] = n.home, [ax, ay, off] = away[i], quick = i ? 0.6 : 1;
          await glide(tip, ax, ay + 24, 1, 420 * quick);
          for (let left = Math.abs(off) - 45, s = Math.sign(off); left >= 0; left -= 45) { await glide(tip, ax, ay + 6, 0.88, 110 * quick); await glide(n, ax, ay, K * 0.62, 240 * quick, turn + s * left); await glide(tip, ax, ay + 24, 1, 110 * quick); }
          await Promise.all([glide(n, hx, hy, K, 800 * quick, turn), glide(tip, hx, hy + 24, 1, 800 * quick)]);
        }
        fade(tip, 1, 0, 250);
      }],
      ['모두 맞추면 짠!\n조각이 그림으로 변신해!', async () => {
        await wait(layer, 500);
        const holder = put(layer, ''), pic = put(holder, pictures[name][0]), b = pic.getBBox(), k = Math.min(400 / b.width, 380 / b.height);
        move(pic, -(b.x + b.width / 2), -(b.y + b.height / 2), 1); move(holder, X, Y, k * 0.4);
        [marks, ...pieces].forEach((n) => fade(n, 1, 0, 450)); fade(holder, 0, 1, 450);
        await glide(holder, X, Y, k, 700); await bob(holder, 2);
      }],
    ];
  },
};
/** 칠교 이야기에서 흩어졌다 다시 모이는 세 조각 모양 */
export const TALES = { heart: '하트', pine: '소나무', duck: '오리' };
export const DIGGERS = { desert: ['fox', '여우가 붉은 사막에 왔어.'], valley: ['bear', '곰이 깊은 골짜기에 왔어.'], coast: ['rabbit', '토끼가 바닷가 절벽에 왔어.'] };
export const SAILORS = { coral: '고양이가 배를 타고 바다에 나왔어.\n바다 친구들이랑 같이 놀고 싶대!', ice: '펭귄이 배를 타고 얼음 바다에 나왔어.\n바다 친구들이랑 같이 놀고 싶대!', deep: '곰이 배를 타고 깊은 바다에 나왔어.\n어머, 캄캄해! 바늘에 달린 등불로 비춰 보자.' };
export const CROSSERS = { pond: { who: '오리', home: '둥지' }, winter: { who: '펭귄', home: '얼음집' }, autumn: { who: '개구리', home: '나무 집' } };
/** 도감 친구가 다른 친구를 만나러 갈 때 */
export const VISIT = { who: '친구', home: '친구네 집', wish: '친구가 친구를 만나러 가는데' };
const GARDENS = {
  garden: { guide: '나비', place: '꽃밭', thing: '꽃', verb: '심으면', gone: '바람이 불어서' }, beach: { guide: '꽃게', place: '모래밭', thing: '조개', verb: '놓으면', gone: '파도가 쳐서' }, veg: { guide: '무당벌레', place: '채소밭', thing: '채소', verb: '심으면', gone: '바람이 불어서' },
};
const PLACES = {
  shop: '동물 마을 가게에 손님이 북적북적!\n그런데 물건들이 뒤죽박죽 섞여 버렸어.', toys: '장난감 방에서 친구들이 신나게 놀고 있어.\n그런데 물건들이 여기저기 숨어 버렸어.',
  green: '채소가 쑥쑥 자라는 온실이야.\n그런데 물건들이 채소 사이로 숨어 버렸어.', harbor: '바닷가 시장에 배가 들어왔어.\n그런데 바람에 물건들이 날아가 버렸어.',
  winter: '눈 내리는 겨울 축제가 열렸어!\n그런데 물건들이 눈밭 사이로 숨어 버렸어.', glass: '햇살이 반짝이는 유리 온실이야.\n그런데 물건들이 꽃 사이로 숨어 버렸어.',
  camp: '별이 총총한 밤, 숲속에서 야영을 해.\n그런데 물건들이 텐트 사이로 숨어 버렸어.', market: '항구 시장에 맛있는 냄새가 솔솔 나.\n그런데 물건들이 데굴데굴 굴러가 버렸어.',
  library: '쉿! 책이 가득한 도서관이야.\n그런데 물건들이 책 사이로 숨어 버렸어.', train: '칙칙폭폭, 가을 기차역에 기차가 들어왔어.\n그런데 물건들이 짐 사이로 숨어 버렸어.',
  clock: '똑딱똑딱, 다락방 시계 공방이야.\n그런데 물건들이 시계 사이로 숨어 버렸어.',
  space: '우주선이 곧 하늘로 날아갈 거래!\n그런데 물건들이 연장 사이로 숨어 버렸어.',
  bakery: '고소한 냄새가 솔솔 나는 과자 부엌이야.\n그런데 물건들이 과자 사이로 숨어 버렸어.',
  balloon: '알록달록 열기구가 두둥실 떠올라!\n그런데 물건들이 풀밭 여기저기에 숨어 버렸어.',
  undersea: '여기는 바닷속 마을이야. 보글보글!\n그런데 물건들이 산호 사이로 숨어 버렸어.',
  windmill: '하늘섬 농장에서 풍차가 빙글빙글 돌아.\n그런데 물건들이 바람에 날려 숨어 버렸어.',
  herbs: '숲속 약초 가게에 향긋한 냄새가 가득해.\n그런데 물건들이 병 사이로 숨어 버렸어.',
  night: '반짝반짝, 등불 켜진 밤 시장이야.\n그런데 물건들이 골목 여기저기에 숨어 버렸어.',
  jungle: '정글로 탐험을 떠나 볼까?\n그런데 물건들이 나뭇잎 사이로 숨어 버렸어.',
  mill: '졸졸졸, 물레방아가 도는 마을이야.\n그런데 물건들이 냇가 여기저기에 숨어 버렸어.',
  spa: '단풍이 곱게 물든 온천에 놀러 왔어.\n그런데 물건들이 김이 모락모락 나는 사이에 숨어 버렸어.',
  desert: '뜨거운 사막에 시장이 열렸어.\n그런데 물건들이 양탄자 사이로 숨어 버렸어.',
  sheep: '메에, 양 목장의 아침이 바빠.\n그런데 물건들이 목장 여기저기에 숨어 버렸어.',
  post: '숲속 우체국에 편지가 잔뜩 왔어.\n그런데 물건들이 소포 사이로 숨어 버렸어.',
  toymaker: '친구들이 새 장난감을 만들고 있어.\n그런데 물건들이 장난감 사이로 숨어 버렸어.',
  canal: '비가 주룩주룩, 배가 다니는 마을이야.\n그런데 물건들이 물가 여기저기에 숨어 버렸어.',
  pottery: '흙으로 그릇을 빚는 공방이야.\n그런데 물건들이 그릇 사이로 숨어 버렸어.',
  music: '음악 교실에서 고운 소리가 들려.\n그런데 물건들이 악기 사이로 숨어 버렸어.',
  museum: '커다란 공룡 뼈가 있는 박물관이야.\n그런데 물건들이 유리 상자 사이로 숨어 버렸어.',
  ship: '돛을 활짝 펴고 바다로 나가자!\n그런데 물건들이 갑판 여기저기에 숨어 버렸어.',
};
