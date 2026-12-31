// 첫 화면, 자러 가는 길, 끝 화면
import { ART } from './art.js';
import { put, el, move, text, onTap, tween, wait, fade, shuffle, calling, say, sound, session, line, adapt, seat, backdrop, view } from './core.js';
import { app, sunTrack, lockButton } from './ui.js';
import { SAY } from './lines.js';
import { dexPack, hasDex, TITLE } from './dex.js';
import { letterPack } from './letters.js';
import { changerPack } from './changers.js';
import { lookOf, looksOf } from './blocks.js';

const drawn = (name, u, x, y) => { const { kinds, colors, base, shapes } = ART.tangram, q = shapes[name]; return q.slots.map(([i, a, b, turn, flip]) => `<polygon transform="translate(${x + a * u} ${y + b * u}) rotate(${turn * 45}) scale(${flip ? -u : u} ${u})" points="${base[kinds[i]].join(' ')}" fill="${colors[i]}" stroke="#fbf7ea" stroke-width=".045" stroke-linejoin="round"/>`).join('') + q.eyes.map(([a, b]) => `<circle cx="${x + a * u}" cy="${y + b * u}" r="${u * 0.1}" fill="#33413f"/>`).join(''); };
const at = (svg, x, y, k = 1) => `<g transform="translate(${x} ${y}) scale(${k})">${svg}</g>`;
const face = (who, theme = 'forest') => ART.homes[theme].cast[who][0];
// 이름, 조각 그림, 보여 줄 부분(x, y, 너비)
const GAMES = [
  ['puzzle', '퍼즐 맞추기', () => ART.puzzle.tile, 0, 38, 400],
  ['maze', '미로 빠져나가기', () => { const { floor, wall, light, ink } = ART.crossing.pond.maze, d = 'M190 100V250H330V170M470 100V330H330M190 330V470M330 470V400H470M610 400V250'; return `<rect width="800" height="560" fill="${floor}"/>${line(d, wall, 26)}${line(d, light, 9)}${line('M120 180V290H260V435M260 290H400V210', ink, 20, 'opacity=".25"')}${line('M120 210V290H260V360H540V200', ink, 18)}` + at(ART.crossing.pond.hero, 126, 196, 1.15) + at(ART.flag, 520, 190, 1.5); }, 60, 64, 560],
  ['mirror', '쌍둥이 꽃밭', () => ART.mirror.garden.bg + '<rect x="553" y="232" width="28" height="362" fill="#8f7663"/>' + [[350, 330, 0], [460, 330, 4], [674, 330, 0], [784, 330, 4], [350, 460, 2], [460, 460, 1], [674, 460, 2], [784, 460, 1]].map(([x, y, k]) => at(ART.mirror.garden.kinds[k], x, y)).join('') + at(ART.mirror.garden.guide, 566, 300, 1.2), 300, 240, 532],
  ['cards', '짝꿍 카드', () => ART.bg.table + [['#f1eadb', 'bear'], ['#6f8f93'], ['#6f8f93'], ['#f1eadb', 'bear']].map(([f, who], i) => at(`<rect x="-90" y="-66" width="180" height="132" rx="18" fill="${f}"/>` + (who ? at(face(who), 0, 52, 0.88) : ART.petals), 400 + (i % 2) * 196, 300 + Math.floor(i / 2) * 148)).join(''), 292, 226, 412],
  ['hidden', '숨은그림', () => ART.village, 380, 180, 400],
  ['draw', '그림 그리기', () => `<rect width="1133" height="744" fill="#fdfaf1"/>${ART.draw.doodle.map(([d, q, w]) => line(d, q, w + 6)).join('')}`, 100, 90, 740],
  ['market', '마트 놀이', () => ART.learn.shops.grocery.bg + ['apple', 'carrot', 'strawberry', 'milk'].map((n, i) => [-40, 0, 40].map((dx) => at(ART.learn.goods[n][2], 446 + (i % 2) * 174 + dx, 168 + Math.floor(i / 2) * 152, 0.62)).join('') + at(ART.learn.crate, 446 + (i % 2) * 174, 190 + Math.floor(i / 2) * 152)).join('') + at(face('bear'), 440, 522, 0.95) + at(ART.learn.basket, 640, 512, 0.6), 350, 262, 400],
  ['blend', '글자 합치기', () => ART.learn.blend.meadow.bg + `<path d="M402 372L566 288L730 372Z" fill="${ART.learn.blend.meadow.roofs[0]}"/><rect x="420" y="366" width="292" height="222" fill="#f1eadb"/>` + [['consonant', 'ㄴ', 500], ['vowel', 'ㅏ', 632]].map(([b, ch, x]) => at(`${ART.learn.blend.meadow[b]}<text y="44" font-size="72" fill="#f6f8f0" text-anchor="middle">${ch}</text>`, x, 456)).join(''), 376, 272, 380],
  ['sounds', '초성 찾기', () => ART.learn.letters.sky.bg + at(ART.learn.words['나비'], 566, 322, 1.35) + ['ㄴ', 'ㅂ'].map((ch, i) => at(`${ART.learn.letters.sky.body}<text y="44" font-size="72" fill="#f6f8f0" text-anchor="middle">${ch}</text>`, 506 + i * 120, 436)).join(''), 386, 266, 360],
  ['trace', '한붓그리기', () => { const { bg, ink, dot } = ART.trace.skies.night, { path } = ART.trace.pictures['고래']; return bg + `<polygon points="${path.join(' ')}" fill="none" stroke="${ink}" stroke-width="12" stroke-linejoin="round"/><g color="${ink}">` + Array.from({ length: 12 }, (_, i) => at(dot, path[i * 50], path[i * 50 + 1], 1.7)).join('') + '</g>'; }, 196, 134, 740],
  ['fishing', '바다 낚시', () => { const { seas, cast, hook } = ART.fishing; return seas.coral.wide + at(seas.coral.reef[0], 330, 610, 1.5) + at(seas.coral.reef[4], 790, 616, 1.2) + `<path d="M560 176V330" stroke="#f6f3e8" stroke-width="5"/>` + at(hook, 566, 330, 1.7) + at(cast.tang.art, 720, 400, 1.5) + at(cast.octopus.art, 424, 380, 1.5) + at(cast.clown.art, 590, 520, 1.4); }, 310, 232, 520],
  ['dig', '공룡 발굴', () => { const { sites, dinos, brush } = ART.dig, q = sites.desert; return `<rect width="1133" height="744" fill="${q.soil}"/><path d="M0 0H1133V744H0ZM250 250Q300 190 420 205T690 200Q800 230 790 370T720 560Q560 610 420 580T250 520Q190 380 250 250Z" fill="${q.crust[0]}" fill-rule="evenodd" stroke="${q.line}" stroke-width="10"/>` + at(dinos.trike.bones.skull, 770, 712, 2.05) + at(brush, 660, 520, 1.6); }, 230, 190, 560],
  ['tangram', '칠교 놀이', () => `<rect width="1133" height="744" fill="#d9c7a3"/><path d="M0 250H1133M0 430H1133" stroke="#cdb98f" stroke-width="5"/>` + drawn('고양이', 72, 520, 330), 236, 146, 560],
  ['numbers', '숫자 친구', () => ART.bg.meadow + [[2, 250], [3, 400]].map(([n, x]) => at(lookOf(n), x, 560, n === 3 && lookOf(3).startsWith('<image') ? 1.5 : 1.3)).join(''), 130, 330, 390],
];
/** 넣어 둔 도감이 있으면 맨 뒤에 한 칸 더 보여 준다. 그림은 도감의 첫 그림과 숫자 1의 친구다. */
const dexTile = () => {
  if (!hasDex()) return [];
  const first = (dexPack() ?? letterPack())?.items[0].picture ?? changerPack()?.items[0].looks[0].picture, one = looksOf(1)[0], both = first && one;
  return [['dex', TITLE, () => '<rect width="400" height="400" fill="#fff"/>' + (first ? `<image href="${first}" x="${both ? 6 : 60}" y="${both ? 10 : 0}" width="${both ? 226 : 280}" height="${both ? 226 : 280}"/>` : '') + (one ? at(one, both ? 310 : 200, 232, both ? 1.2 : 1.45) : ''), 0, 0, 400]];
};
export function home(root) {
  adapt(root, (tall) => {
    root.replaceChildren();
    backdrop(root, ART.bg.meadow, { ky: 1.53 });
    const who = calling(), mid = tall ? 372 : 566.5;
    text(root, '다온게임천국', mid, tall ? 134 : 128, tall ? 42 : 40);
    text(root, who ? `${who}, 뭐 하고 놀까?` : '오늘은 뭐 하고 놀까?', mid, tall ? 168 : 161, 24, '#5f7a68');
    sunTrack(root);
    lockButton(root);
    // 가로는 일곱 칸 두 줄, 세로는 다섯 줄. 도감까지 열다섯 칸이면 가로는 다섯 칸 세 줄로 놓아 빈칸이 생기지 않는다
    const w = tall ? 184 : 134, h = tall ? 112 : 113, m = tall ? 8 : 7, games = [...GAMES, ...dexTile()], full = games.length > 14, rows = tall ? (full ? [3, 3, 3, 3, 3] : [3, 3, 2, 3, 3]) : full ? [5, 5, 5] : [7, 7];
    games.forEach((game, i) => {
      let row = 0, first = 0;
      while (i >= first + rows[row]) first += rows[row++];
      const gap = tall ? 226 : full ? 190 : 156, x = (tall ? 372 : 566.5) + (i - first - (rows[row] - 1) / 2) * gap - w / 2, y = tall ? 196 + row * 184 : full ? 190 + row * 182 : 196 + row * 218;
      const [id, label, art, vx, vy, vw] = game;
      const box = `${vx} ${vy} ${vw} ${(vw * h) / w}`;
      const b = put(root, `<rect x="${-m}" y="-3" width="${w + 2 * m}" height="${h + (tall ? 52 : 56)}" rx="28" fill="#93ab90"/><rect x="${-m}" y="${-m}" width="${w + 2 * m}" height="${h + (tall ? 52 : 56)}" rx="28" fill="#f1eadb"/>`
        + `<clipPath id="c${i}"><rect width="${w}" height="${h}" rx="20"/></clipPath><g clip-path="url(#c${i})"><svg width="${w}" height="${h}" viewBox="${box}">${art()}</svg></g>`, x, y);
      text(b, label, w / 2, h + (tall ? 32 : 33), (tall ? 27 : 24) * Math.min(1, (tall ? 7.4 : 5.8) / label.length)); // 긴 이름은 조금 작게
      b.dataset.game = id;
      onTap(b, () => { sound.soft(); app.go(id); });
    });
  });
}

/** 놀이 시간이 끝나면 친구들이 등불을 따라 줄지어 자러 간다. */
export async function sleep(root) {
  session.ended = true; session.save();
  const land = el('g', {}, root), ROAD = 'M60 1300Q90 1150 120 1100Q240 1010 470 960Q690 910 560 800Q440 720 250 690Q90 650 210 560Q330 500 548 474';
  let road = null;
  adapt(land, (tall) => {
    land.innerHTML = tall ? `<rect width="744" height="1133" fill="#dcc3b0"/><circle class="sun" cx="220" r="56" fill="#f0d6a2"/><path d="M0 330Q200 250 420 310T744 290V1133H0Z" fill="#a9a58c"/><path d="M0 500Q240 440 460 490T744 470V1133H0Z" fill="#8d9a7c"/><path d="M0 760Q240 710 440 750T744 730V1133H0Z" fill="#7a8a6c"/>${line(ROAD, '#b3a583', 74)}`
      : '<rect width="1133" height="744" fill="#dcc3b0"/><circle class="sun" cx="800" r="60" fill="#f0d6a2"/><path d="M0 380Q220 300 480 356T1133 330V744H0Z" fill="#a9a58c"/><path d="M0 500Q300 440 640 484T1133 466V744H0Z" fill="#8d9a7c"/><path d="M0 640Q300 600 566 626T1133 604V744H0Z" fill="#7a8a6c"/>';
    road = tall ? land.lastChild : null;
  });
  const dusk = el('rect', { width: 1133, height: 1133, fill: '#2c4068', opacity: 0, 'pointer-events': 'none' }, root);
  const sky = put(root, ART.stars);
  sky.setAttribute('opacity', 0);
  const house = put(root, ART.homes.forest.door);
  seat(house, (t) => (t ? [548, 474, 1.35] : [1010, 610, 1.5]));
  put(house, '<path d="M-62 0V-60Q-58 -132 0 -132Q58 -132 62 -60V0Z" fill="#e3bd78"/>');
  const walkers = el('g', {}, root);
  say(SAY.sleep);
  tween(land, 5000, (t) => land.querySelector('.sun')?.setAttribute('cy', view.tall ? 190 + 170 * t : 290 + 150 * t));
  tween(dusk, 8000, (t) => { dusk.setAttribute('opacity', 0.62 * t); sky.setAttribute('opacity', Math.max(0, t * 2 - 1)); });
  const lamp = line('M30 -52L58 -66V-50', '#6f5c48', 5) + '<circle cx="58" cy="-34" r="26" fill="#f3d58c" opacity=".35"/><rect x="48" y="-50" width="20" height="28" rx="6" fill="#f3d58c"/>';
  /** 집까지 가는 길의 u(0~1)만큼 온 자리. i번째 친구는 그만큼 뒤에서 출발한다. */
  const along = (u, i) => {
    if (road) { // 세로에서는 굽은 길을 따라 멀어지며 올라간다
      const all = road.getTotalLength(), d = u * (all + i * 125) - i * 125, q = road.getPointAtLength(Math.max(0, d));
      return [q.x, q.y + 26 + Math.max(0, -d), 0.74 + 0.36 * Math.max(0, Math.min(1, (q.y - 474) / 620)), d];
    }
    const from = -90 - i * 125, d = (1010 - from) * u, near = Math.min(1, Math.max(0, (d + from - 800) / 210));
    return [from + d, 690 - 78 * near, 1 - 0.25 * near, d];
  };
  await Promise.all(['bear', 'rabbit', 'fox', 'hedgehog', 'squirrel', 'mouse'].map(async (name, i) => {
    const flip = name === 'hedgehog' ? -1 : 1; // 고슴도치 그림은 왼쪽을 보고 있어 뒤집는다
    const p = put(walkers, `<g transform="scale(${flip} 1)">${face(name)}</g>` + (i ? '' : lamp), -300, 690, 1);
    await tween(p, (1100 + i * 125) * 8, (t) => { // 일정한 걸음으로 걷도록 완급을 되돌린다
      const [x, y, k, d] = along(t < 0.5 ? Math.sqrt(t / 2) : 1 - Math.sqrt((1 - t) / 2), i);
      move(p, x, y - Math.abs(Math.sin(d / 26)) * 7, k, Math.sin(d / 26) * 2.5);
    });
    sound.soft();
    await fade(p, 1, 0, 300);
  }));
  await wait(root, 500);
  app.go('end');
}

/** 끝 화면. 아이가 누를 수 있는 '다시 하기'는 없다. */
export function end(root) {
  backdrop(root, ART.bg.night, { y: 210, ground: '#33473f' });
  // 세로에서는 밤하늘이 위로 더 넓다
  const above = el('rect', { width: 744, height: 212, fill: '#41545c' }, root), all = el('g', {}, root);
  adapt(above, (t) => above.setAttribute('display', t ? 'inline' : 'none'));
  adapt(all, (t) => all.setAttribute('transform', t ? 'translate(-194.5 210)' : 'scale(1)'));
  text(all, '오늘은 여기까지', 566.5, 186, 58, '#ece4d0');
  const who = calling();
  text(all, who ? `${who}, 잘 놀았어` : '재미있게 잘 놀았어', 566.5, 244, 32, '#c3ccc2');
  ['z', 'z', 'z'].forEach((z, i) => {
    const t = text(all, z, 560 + i * 18, 440 - i * 22, 22 + i * 6, '#c3ccc2');
    const breathe = async () => { for (;;) await tween(t, 4200, (u) => t.setAttribute('opacity', 0.15 + 0.65 * Math.sin(Math.PI * Math.max(0, Math.min(1, u * 1.2 - i * 0.1))))); };
    breathe();
  });
  lockButton(root, '#c3ccc2', '#53686c');
}
