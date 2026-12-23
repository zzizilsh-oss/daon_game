// 첫 화면, 자러 가는 길, 끝 화면
import { ART } from './art.js';
import { put, el, move, text, onTap, tween, wait, fade, shuffle, calling, say, sound, session, line, W } from './core.js';
import { app, sunTrack, lockButton } from './ui.js';

const at = (svg, x, y, k = 1) => `<g transform="translate(${x} ${y}) scale(${k})">${svg}</g>`;
const face = (who, theme = 'forest') => ART.homes[theme].cast[who][0];
// 이름, 조각 그림, 보여 줄 부분(x, y, 너비)
const GAMES = [
  ['friends', '숲속 친구들', () => ART.homes.forest.bg + at(ART.homes.forest.door, 640, 548) + at(face('fox'), 520, 640) + at(face('rabbit'), 770, 640), 430, 390, 430],
  ['stones', '징검다리', () => ART.crossing.pond.bg + [[230, 320], [324, 320], [418, 320], [418, 414]].map(([x, y], i) => at(ART.crossing.pond.tiles[i % 2], x, y)).join('') + at(ART.crossing.pond.pads[1], 324, 420) + at(ART.crossing.pond.hero, 224, 316), 90, 200, 430],
  ['mirror', '쌍둥이 꽃밭', () => ART.mirror.garden.bg + '<rect x="553" y="232" width="28" height="362" fill="#8f7663"/>' + [[350, 330, 0], [460, 330, 4], [674, 330, 0], [784, 330, 4], [350, 460, 2], [460, 460, 1], [674, 460, 2], [784, 460, 1]].map(([x, y, k]) => at(ART.mirror.garden.kinds[k], x, y)).join('') + at(ART.mirror.garden.guide, 566, 300, 1.2), 300, 240, 532],
  ['cards', '짝꿍 카드', () => ART.bg.table + [['#f1eadb', 'bear'], ['#6f8f93'], ['#6f8f93'], ['#f1eadb', 'bear']].map(([f, who], i) => at(`<rect x="-90" y="-66" width="180" height="132" rx="18" fill="${f}"/>` + (who ? at(face(who), 0, 52, 0.88) : ART.petals), 400 + (i % 2) * 196, 300 + Math.floor(i / 2) * 148)).join(''), 292, 226, 412],
  ['hidden', '숨은그림', () => ART.hidden.village.bg, 380, 180, 400],
  ['numbers', '숫자 친구', () => ART.learn.numbers.looks.meadow.bg + at(ART.learn.numbers.friends[3], 496, 418, 1.25) + at(ART.learn.numbers.friends[4], 610, 540, 1.25), 370, 316, 400],
  ['market', '마트 놀이', () => ART.learn.shops.grocery.bg + ['apple', 'carrot', 'strawberry', 'milk'].map((n, i) => [-40, 0, 40].map((dx) => at(ART.learn.goods[n][2], 446 + (i % 2) * 174 + dx, 168 + Math.floor(i / 2) * 152, 0.62)).join('') + at(ART.learn.crate, 446 + (i % 2) * 174, 190 + Math.floor(i / 2) * 152)).join('') + at(face('bear'), 440, 522, 0.95) + at(ART.learn.basket, 640, 512, 0.6), 350, 262, 400],
  ['blend', '글자 합치기', () => ART.learn.blend.meadow.bg + `<path d="M402 372L566 288L730 372Z" fill="${ART.learn.blend.meadow.roofs[0]}"/><rect x="420" y="366" width="292" height="222" fill="#f1eadb"/>` + [['consonant', 'ㄴ', 500], ['vowel', 'ㅏ', 632]].map(([b, ch, x]) => at(`${ART.learn.blend.meadow[b]}<text y="44" font-size="72" fill="#f6f8f0" text-anchor="middle">${ch}</text>`, x, 456)).join(''), 376, 272, 380],
  ['sounds', '초성 찾기', () => ART.learn.letters.sky.bg + at(ART.learn.words['나비'], 566, 322, 1.35) + ['ㄴ', 'ㅂ'].map((ch, i) => at(`${ART.learn.letters.sky.body}<text y="44" font-size="72" fill="#f6f8f0" text-anchor="middle">${ch}</text>`, 506 + i * 120, 436)).join(''), 386, 266, 360],
  ['trace', '한붓그리기', () => { const { bg, ink, dot } = ART.trace.skies.night, { path } = ART.trace.pictures['고래']; return bg + `<polygon points="${path.join(' ')}" fill="none" stroke="${ink}" stroke-width="12" stroke-linejoin="round"/><g color="${ink}">` + Array.from({ length: 12 }, (_, i) => at(dot, path[i * 50], path[i * 50 + 1], 1.7)).join('') + '</g>'; }, 196, 134, 740],
];
export function home(root) {
  put(root, ART.bg.meadow);
  const who = calling();
  text(root, '다온게임천국', 566.5, 128, 40);
  text(root, who ? `${who}, 뭐 하고 놀까?` : '오늘은 뭐 하고 놀까?', 566.5, 161, 24, '#5f7a68');
  sunTrack(root);
  lockButton(root);
  const w = 180, h = 128;
  GAMES.forEach((game, i) => {
    const top = i < 5, x = 64.5 + (i % 5) * 206, y = top ? 186 : 410; // 윗줄은 놀이, 아랫줄은 숫자와 한글
    const [id, label, art, vx, vy, vw] = game;
    const b = put(root, `<rect x="-8" y="-3" width="${w + 16}" height="${h + 56}" rx="28" fill="#93ab90"/><rect x="-8" y="-8" width="${w + 16}" height="${h + 56}" rx="28" fill="#f1eadb"/>`
      + `<clipPath id="c${i}"><rect width="${w}" height="${h}" rx="20"/></clipPath><g clip-path="url(#c${i})"><svg width="${w}" height="${h}" viewBox="${vx} ${vy} ${vw} ${(vw * h) / w}">${art()}</svg></g>`, x, y);
    text(b, label, w / 2, h + 33, 25);
    b.dataset.game = id;
    onTap(b, () => { sound.soft(); app.go(id); });
  });
}

/** 놀이 시간이 끝나면 친구들이 등불을 따라 줄지어 자러 간다. */
export async function sleep(root) {
  session.ended = true; session.save();
  put(root, `<rect width="1133" height="744" fill="#dcc3b0"/><circle class="sun" cx="800" cy="290" r="60" fill="#f0d6a2"/><path d="M0 380Q220 300 480 356T1133 330V744H0Z" fill="#a9a58c"/><path d="M0 500Q300 440 640 484T1133 466V744H0Z" fill="#8d9a7c"/><path d="M0 640Q300 600 566 626T1133 604V744H0Z" fill="#7a8a6c"/>`);
  const dusk = el('rect', { width: W, height: 744, fill: '#2c4068', opacity: 0, 'pointer-events': 'none' }, root);
  const sky = put(root, ART.stars);
  sky.setAttribute('opacity', 0);
  const house = put(root, ART.homes.forest.door, 1010, 610, 1.5);
  put(house, '<path d="M-62 0V-60Q-58 -132 0 -132Q58 -132 62 -60V0Z" fill="#e3bd78"/>');
  const walkers = el('g', {}, root);
  const who = calling();
  say(`해가 졌네. 친구들이 이제 자러 갈 시간이야. ${who ? `${who}, ` : ''}우리도 이제 쉬자.`);
  const sun = root.querySelector('.sun');
  tween(sun, 5000, (t) => sun.setAttribute('cy', 290 + 150 * t));
  tween(dusk, 8000, (t) => { dusk.setAttribute('opacity', 0.62 * t); sky.setAttribute('opacity', Math.max(0, t * 2 - 1)); });
  const lamp = line('M30 -52L58 -66V-50', '#6f5c48', 5) + '<circle cx="58" cy="-34" r="26" fill="#f3d58c" opacity=".35"/><rect x="48" y="-50" width="20" height="28" rx="6" fill="#f3d58c"/>';
  await Promise.all(['bear', 'rabbit', 'fox', 'hedgehog', 'squirrel', 'mouse'].map(async (name, i) => {
    const flip = name === 'hedgehog' ? -1 : 1; // 고슴도치 그림은 왼쪽을 보고 있어 뒤집는다
    const p = put(walkers, `<g transform="scale(${flip} 1)">${face(name)}</g>` + (i ? '' : lamp), -90 - i * 125, 690, 1);
    const from = p.pos.x, dist = 1010 - from;
    await tween(p, dist * 8, (t) => { // 일정한 걸음으로 걷도록 완급을 되돌린다
      const u = t < 0.5 ? Math.sqrt(t / 2) : 1 - Math.sqrt((1 - t) / 2);
      const near = Math.max(0, (u * dist + from - 800) / 210);
      move(p, from + dist * u, 690 - 78 * Math.min(near, 1) - Math.abs(Math.sin(u * dist / 26)) * 7, 1 - 0.25 * Math.min(near, 1), Math.sin(u * dist / 26) * 2.5);
    });
    sound.soft();
    await fade(p, 1, 0, 300);
  }));
  await wait(root, 500);
  app.go('end');
}

/** 끝 화면. 아이가 누를 수 있는 '다시 하기'는 없다. */
export function end(root) {
  put(root, ART.bg.night);
  text(root, '오늘은 여기까지', 566.5, 186, 58, '#ece4d0');
  const who = calling();
  text(root, who ? `${who}, 잘 놀았어` : '재미있게 잘 놀았어', 566.5, 244, 32, '#c3ccc2');
  ['z', 'z', 'z'].forEach((z, i) => {
    const t = text(root, z, 560 + i * 18, 440 - i * 22, 22 + i * 6, '#c3ccc2');
    const breathe = async () => { for (;;) await tween(t, 4200, (u) => t.setAttribute('opacity', 0.15 + 0.65 * Math.sin(Math.PI * Math.max(0, Math.min(1, u * 1.2 - i * 0.1))))); };
    breathe();
  });
  lockButton(root, '#c3ccc2', '#53686c');
}
