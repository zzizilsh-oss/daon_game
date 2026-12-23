// 배우는 놀이가 함께 쓰는 쟁반: 숫자판, 글자 친구들, 함께 세기
import { put, el, move, wiggle, wait, fade, touchable, onTap, sound, say, text, seat, settle, either, adapt, where, INK } from './core.js';
import { LETTER_NAMES } from './korean.js';
import { SAY, counting } from './lines.js';

/** 1부터 cap까지 숫자판. pick(n)이 참을 돌려주면 더 누를 수 없게 닫힌다. 세로에서는 y 자리에 여러 줄로 놓는다. */
export function numberTray(layer, cap, pick, [edge, face] = ['#9d8a6e', '#c9b797'], y = 920) {
  const per = cap > 10 ? Math.ceil(cap / 2) : 5, rows = Math.ceil(cap / per), wide = 690 / per, h = 16 + rows * 80;
  const tray = el('g', {}, layer);
  either(tray, `<rect x="60" y="648" width="1013" height="86" rx="26" fill="${edge}"/><rect x="60" y="642" width="1013" height="86" rx="26" fill="${face}"/>`, `<rect x="24" y="${y + 7}" width="696" height="${h}" rx="26" fill="${edge}"/><rect x="24" y="${y}" width="696" height="${h}" rx="26" fill="${face}"/>`);
  fade(tray, 0, 1);
  let open = true;
  const gap = Math.min(96, 985 / cap), w = Math.min(gap - 5, 68);
  for (let n = 1; n <= cap; n++) {
    const tile = put(tray, '');
    adapt(tile, (tall) => { // 세로에서는 숫자판이 더 넓다
      const [g, q, up, down] = tall ? [wide, Math.min(wide - 8, 118), 40, 34] : [gap, w, 42, 33];
      const height = tall ? 66 : 60;
      tile.innerHTML = `<rect x="${-g / 2}" y="${-up}" width="${g}" height="${up * 2}" fill="transparent"/><rect x="${-q / 2}" y="${5 - down}" width="${q}" height="${height}" rx="16" fill="#8a7462"/><rect x="${-q / 2}" y="${-down}" width="${q}" height="${height}" rx="16" fill="#f1eadb"/>`;
      const small = !tall && w < 50;
      text(tile, n, 0, small ? 8 : 12, small ? 30 : 40);
    });
    seat(tile, (t) => (t ? [372 + ((n - 1) % per - (per - 1) / 2) * wide, y + 48 + Math.floor((n - 1) / per) * 80] : [566.5 + (n - (cap + 1) / 2) * gap, 685]));
    tile.dataset.num = n;
    onTap(tile, () => { if (pick(n)) open = false; else { sound.soft(); wiggle(tile, 5); } }, () => open);
  }
}
/** 물건마다 번호를 차례로 붙이며 함께 센다. 돌려준 그림을 지우면 멈춘다. */
export function countTogether(layer, items) {
  const g = el('g', { 'pointer-events': 'none' }, layer);
  say(SAY.together, ...counting(items.length));
  (async () => {
    for (const [i, item] of items.entries()) {
      const n = put(g, '<circle r="15" fill="#fbf7ea" stroke="#8a7462" stroke-width="2.5"/>', 0, 0);
      seat(n, () => { const p = where(item); return [p.x, p.y - 4]; });
      text(n, i + 1, 0, 7, 20, INK);
      await wait(n, 420);
    }
  })();
  return g;
}
export function letterFriend(parent, body, ch, x, y, k) {
  const n = put(parent, body, x, y, k);
  text(n, ch, 0, 44, 72, '#f6f8f0');
  return n;
}
/** 글자 친구 쟁반. accept(ch, 손가락 위치)가 참이면 그 자리로 갔다는 뜻이고, 친구는 다시 쓸 수 있게 쟁반에 새로 나온다. */
export function letterTray(layer, letters, bodyOf, [edge, face], accept) {
  either(layer, `<rect x="76" y="630" width="981" height="100" rx="26" fill="${edge}"/><rect x="76" y="622" width="981" height="100" rx="26" fill="${face}"/>`, `<rect x="24" y="915" width="696" height="200" rx="26" fill="${edge}"/><rect x="24" y="908" width="696" height="200" rx="26" fill="${face}"/>`);
  const front = el('g', {}, layer);
  const pitch = Math.min(132, 950 / letters.length), per = Math.ceil(letters.length / 2), wide = 680 / per; // 세로에서는 두 줄
  letters.forEach((ch, i) => {
    const n = letterFriend(front, bodyOf(ch), ch);
    n.insertAdjacentHTML('afterbegin', '<rect fill="transparent"/>');
    const home = (t) => (t ? [372 + (i % per - (per - 1) / 2) * wide, 956 + Math.floor(i / per) * 97, 0.58] : [566.5 + (i - (letters.length - 1) / 2) * pitch, 676, 0.62]);
    adapt(n, (t) => { const w = (t ? wide / 0.58 : pitch / 0.62); for (const [a, v] of Object.entries({ x: -w / 2, y: t ? -84 : -74, width: w, height: t ? 168 : 150 })) n.firstChild.setAttribute(a, v); });
    seat(n, home);
    n.dataset.letter = ch;
    let free = true;
    touchable(n, {
      enabled: () => free,
      tap: () => { sound.soft(); say(LETTER_NAMES[ch]); wiggle(n, 5); },
      start: () => { front.append(n); sound.soft(); },
      move: (p) => move(n, p.x, p.y - 18, 0.8),
      end: async (p, cancelled) => {
        free = false;
        if (!cancelled && accept(ch, { x: p.x, y: p.y - 18 })) seat(n, home);
        else await settle(n, 450); // 맞지 않으면 꾸중 없이 제자리로 돌아온다
        free = true;
      },
    });
  });
}
