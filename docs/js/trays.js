// 배우는 놀이가 함께 쓰는 쟁반: 글자 친구들
import { el, move, touchable, sound, say, text, wiggle, seat, settle, either, adapt, put, line } from './core.js';
import { LETTER_NAMES } from './korean.js';
import { letterLook } from './letters.js';

export function letterFriend(parent, body, ch, x, y, k) {
  const n = put(parent, '', x, y, k);
  if (letterLook(n, ch, 0, 0, 124, 132)) return n; // 어른이 넣은 그림이 있으면 그 친구가 나온다
  n.innerHTML = body;
  text(n, ch, 0, 44, 72, '#f6f8f0');
  return n;
}
/** 들어갈 글자가 흐리게 비치는 빈칸. 마지막 자식이 흐린 글자다. */
export function letterHole(parent, ch, ink, x, y, k) {
  const n = put(parent, `<rect x="-62" y="-68" width="124" height="136" fill="transparent"/><rect x="-52" y="-58" width="104" height="116" rx="28" fill="none" stroke="${ink}" stroke-width="5" stroke-dasharray="2 12" stroke-linecap="round"/>`, x, y, k);
  const hint = put(n, '');
  const friend = letterLook(hint, ch, 0, 0, 104, 112);
  if (!friend) text(hint, ch, 0, 31, 88, ink);
  hint.setAttribute('opacity', friend ? 0.4 : 0.52);
  n.dataset.hole = ch;
  return n;
}
/** 글자 친구 쟁반. accept(ch, 손가락 위치)가 참이면 그 자리로 갔다는 뜻이고, 친구는 다시 쓸 수 있게 쟁반에 새로 나온다. 글자로 그 친구를 찾는 함수를 돌려준다. */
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
  return (ch) => front.querySelector(`[data-letter="${ch}"]`);
}
/** 같은 자리에서 자꾸 막히면 돕는다. 두 번 틀리면 그 자리의 소리를 들려주고, 네 번 틀리면 맞는 글자 친구가 몸을 흔든다. */
export function helpAt(slot, friend) {
  slot.misses = (slot.misses ?? 0) + 1;
  if (slot.misses < 2) return;
  slot.glow ??= put(slot.hole, `<rect x="-52" y="-58" width="104" height="116" rx="28" fill="#f3d58c" opacity=".5"/><rect x="-52" y="-58" width="104" height="116" rx="28" fill="none" stroke="#d9a85c" stroke-width="6"/>${slot.hint ? '' : line('M-24 -10v20h12l16 14v-48l-16 14z', '#8a6a34', 5) + line('M16 -12q10 12 0 24M26 -22q18 22 0 44', '#8a6a34', 5)}`);
  if (slot.hint) slot.hole.append(slot.hint); // 흐린 글자가 불빛에 가리지 않게
  say(...(slot.told ?? [slot.syllable]));
  if (slot.misses >= 4) wiggle(friend(slot.want), 14);
}
