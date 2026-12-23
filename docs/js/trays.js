// 배우는 놀이가 함께 쓰는 쟁반: 숫자판, 글자 친구들, 함께 세기
import { put, el, move, glide, wiggle, wait, fade, touchable, onTap, sound, say, text, INK } from './core.js';
import { LETTER_NAMES } from './korean.js';
import { SAY, counting } from './lines.js';

/** 1부터 cap까지 숫자판. pick(n, 타일)이 참을 돌려주면 더 누를 수 없게 닫힌다. */
export function numberTray(layer, cap, pick, [edge, face] = ['#9d8a6e', '#c9b797']) {
  const tray = put(layer, `<rect x="60" y="648" width="1013" height="86" rx="26" fill="${edge}"/><rect x="60" y="642" width="1013" height="86" rx="26" fill="${face}"/>`);
  fade(tray, 0, 1);
  let open = true;
  const gap = Math.min(96, 985 / cap), w = Math.min(gap - 5, 68);
  for (let n = 1; n <= cap; n++) {
    const tile = put(tray, `<rect x="${-gap / 2}" y="-42" width="${gap}" height="84" fill="transparent"/><rect x="${-w / 2}" y="-28" width="${w}" height="60" rx="16" fill="#8a7462"/><rect x="${-w / 2}" y="-33" width="${w}" height="60" rx="16" fill="#f1eadb"/>`, 566.5 + (n - (cap + 1) / 2) * gap, 685);
    text(tile, n, 0, w < 50 ? 8 : 12, w < 50 ? 30 : 40);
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
      const n = put(g, '<circle r="15" fill="#fbf7ea" stroke="#8a7462" stroke-width="2.5"/>', item.pos.x, item.pos.y - 4);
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
  put(layer, `<rect x="76" y="630" width="981" height="100" rx="26" fill="${edge}"/><rect x="76" y="622" width="981" height="100" rx="26" fill="${face}"/>`);
  const front = el('g', {}, layer);
  const pitch = Math.min(132, 950 / letters.length);
  letters.forEach((ch, i) => {
    const hx = 566.5 + (i - (letters.length - 1) / 2) * pitch, hy = 676, k = 0.62;
    const n = letterFriend(front, bodyOf(ch), ch, hx, hy, k);
    n.insertAdjacentHTML('afterbegin', `<rect x="${-pitch / 2 / k}" y="-74" width="${pitch / k}" height="150" fill="transparent"/>`);
    n.dataset.letter = ch;
    let free = true;
    touchable(n, {
      enabled: () => free,
      tap: () => { sound.soft(); say(LETTER_NAMES[ch]); wiggle(n, 5); },
      start: () => { front.append(n); sound.soft(); },
      move: (p) => move(n, p.x, p.y - 18, 0.8),
      end: async (p, cancelled) => {
        free = false;
        if (!cancelled && accept(ch, { x: p.x, y: p.y - 18 })) move(n, hx, hy, k);
        else await glide(n, hx, hy, k, 450); // 맞지 않으면 꾸중 없이 제자리로 돌아온다
        free = true;
      },
    });
  });
}
