// 숫자 친구: 두 친구를 열 칸 판에 태워 합치고, 모두 몇인지 고른다. 10이 넘으면 '열 한 판과 낱개'로 보인다.
import { ART } from '../art.js';
import { put, el, move, glide, wiggle, wait, fade, touchable, shuffle, rand, settings, sound, say, line, text, nextTheme } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { stories } from '../stories.js';
import { COUNT, sentence } from '../korean.js';
import { numberTray, countTogether } from '../trays.js';

/** 문제 넷. 답은 서로 다르다. 20까지일 때도 첫 문제는 10 이하로 몸을 푼다. */
export function makeSums(cap) {
  const low = { 5: 2, 10: 4, 20: 11 }[cap];
  const sums = shuffle(Array.from({ length: cap - low + 1 }, (_, i) => low + i)).slice(0, 4);
  if (cap === 20) sums[0] = 7 + rand(4);
  return sums.map((sum) => {
    const from = Math.max(1, sum - 10), to = Math.min(10, sum - 1);
    const a = from + rand(to - from + 1);
    return [a, sum - a];
  });
}

export function start(root) {
  const name = nextTheme('numbers', ART.learn.numbers.looks), look = ART.learn.numbers.looks[name];
  const { friends, colors } = ART.learn.numbers;
  const cap = settings.numbers, sums = makeSums(cap);
  playRounds(root, 4, (layer, round) => new Promise((done) => {
    const pair = sums[round], total = pair[0] + pair[1], two = total > 10;
    put(layer, look.bg);
    chrome(layer, { line: look.line });
    const sign = put(layer, '<rect x="376" y="118" width="381" height="96" rx="24" fill="#8a7462"/><rect x="376" y="112" width="381" height="96" rx="24" fill="#f1eadb"/>');
    [[pair[0], 434, colors[pair[0]][1]], ['+', 498], [pair[1], 562, colors[pair[1]][1]], ['=', 626]].forEach(([s, x, f]) => text(sign, s, x, 178, 54, f));
    const blank = put(sign, line('M668 184h52', '#8fa67f', 6, 'stroke-dasharray="1 11"'));

    // 열 칸 판
    const cs = two ? 60 : 68, y0 = two ? 446 : 440, cells = [], centers = two ? [394, 739] : [566.5];
    for (const cx of centers) {
      const x0 = cx - 2.5 * cs;
      put(layer, `<rect x="${x0 - 14}" y="${y0 - 14}" width="${5 * cs + 28}" height="${2 * cs + 28}" rx="28" fill="#8f7663"/><rect x="${x0 - 6}" y="${y0 - 6}" width="${5 * cs + 12}" height="${2 * cs + 12}" rx="22" fill="#a58a74"/>`);
      for (let i = 0; i < 10; i++) {
        const c = { x: x0 + (i % 5 + 0.5) * cs, y: y0 + (Math.floor(i / 5) + 0.5) * cs };
        put(layer, `<rect x="${4 - cs / 2}" y="${4 - cs / 2}" width="${cs - 8}" height="${cs - 8}" rx="18" fill="#957a65"/>`, c.x, c.y);
        cells.push(c);
      }
    }
    const blocks = el('g', { 'pointer-events': 'none' }, layer), front = el('g', {}, layer);
    const seated = [];
    let busy = false, arrived = 0;
    pair.forEach((n, side) => {
      const hx = side ? 883 : 250, hy = 402, k = 1.3;
      const tag = put(layer, '<rect x="-24" y="-22" width="48" height="45" rx="13" fill="#8a7462"/><rect x="-24" y="-26" width="48" height="45" rx="13" fill="#f1eadb"/>', side ? (two ? 983 : 883) : (two ? 150 : 250), 454);
      text(tag, n, 0, 8, 30);
      const w = Math.min(n, 5) * 46 + 20, h = (n > 5 ? 92 : 46) + 50;
      const pet = put(front, `<rect x="${-w / 2}" y="${-h}" width="${w}" height="${h + 14}" fill="transparent"/>` + friends[n], hx, hy, k);
      pet.dataset.friend = n;
      let home = true;
      touchable(pet, {
        enabled: () => home && !busy,
        tap: () => { sound.soft(); wiggle(pet, 4); say(`${COUNT[n]}!`); },
        start: () => { front.append(pet); sound.soft(); },
        move: (p) => move(pet, p.x, p.y + 40),
        end: async (p, cancelled) => {
          home = false;
          if (cancelled || p.x < centers[0] - 2.5 * cs - 50 || p.x > centers.at(-1) + 2.5 * cs + 50 || p.y < y0 - 70 || p.y > y0 + 2 * cs + 50) { await glide(pet, hx, hy, k, 450); home = true; return; }
          busy = true;
          const from = seated.length;
          // 둘째 친구는 앞의 수에 이어서 센다: 셋, 그다음 넷 다섯 여섯
          say(Array.from({ length: n }, (_, i) => COUNT[from + i + 1]).join(', '));
          const at = { ...pet.pos };
          pet.remove(); tag.setAttribute('opacity', 0.35);
          for (let i = 0; i < n; i++) {
            const size = cs - 8, cell = cells[from + i];
            const b = put(blocks, `<rect x="${-size / 2}" y="${-size / 2}" width="${size}" height="${size}" rx="18" fill="${colors[n][0]}"/>` + line(`M${14 - size / 2} ${11 - size / 2}h${size - 32}`, '#ffffff', 4, 'opacity=".28"'), at.x + ((i % 5) - 2) * 46, at.y - 40);
            b.dataset.block = n;
            seated.push(b);
            glide(b, cell.x, cell.y, 1, 300);
            await wait(b, 190);
          }
          await wait(layer, 300);
          busy = false;
          if (++arrived === 2) ask();
        },
      });
    });

    function ask() {
      let help = null;
      say('모두 몇일까?');
      numberTray(layer, cap, (n) => {
        if (n !== total) { help ??= countTogether(layer, seated); return false; }
        help?.remove(); blank.remove();
        text(sign, n, 694, 178, 54, '#5f7f6c');
        sound.good(); say(`${sentence(...pair)}!`);
        finish();
        return true;
      });
    }
    /** 칸을 채운 조각들이 새 숫자 친구가 된다. */
    async function finish() {
      await fade(blocks, 1, 0, 300);
      const born = (two ? [10, total - 10] : [total]).map((n, i) => put(layer, friends[n], centers[i], y0 + 2 * cs - (n > 5 ? 8 : 38), two ? 1.16 : 1.3));
      await Promise.all(born.map((b) => wiggle(b, 4)));
      await wait(layer, 1100);
      done();
    }
  }), stories.numbers(name));
}
