// 숫자 기차: 차례로 늘어선 11~20 사이의 숫자에서 빈칸에 맞는 숫자를 태운다. 한붓그리기 '숫자'의 마지막 판이다.
import { ART } from '../art.js';
import { put, el, text, move, glide, wiggle, wait, shuffle, rand, sound, say, line, backdrop, seat, settle, either, touchable, onTap, view, tween } from '../core.js';
import { SAY } from '../lines.js';
import { sino } from '../korean.js';
import { looksOf, numeral } from '../blocks.js';

const COLORS = ['#8fa9b8', '#94ad92', '#d9b27a', '#b196b0', '#c98f86'], CARS = 5, LOW = 11, HIGH = 20;
const wheels = (xs, y, r) => xs.map((x) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#5d5348"/><circle cx="${x}" cy="${y}" r="${r * 0.38}" fill="#d9ccad"/>`).join('');
const ENGINE = `<g data-smoke><circle cx="-34" cy="-128" r="13" fill="#fbf7ea" opacity=".85"/><circle cx="-10" cy="-156" r="19" fill="#fbf7ea" opacity=".7"/></g><rect x="-52" y="-104" width="26" height="54" rx="6" fill="#5d5348"/><rect x="-72" y="-54" width="104" height="100" rx="22" fill="#c96f5f"/><rect x="6" y="-104" width="64" height="150" rx="14" fill="#b5604f"/><rect x="18" y="-88" width="40" height="46" rx="10" fill="#dfe9e6"/><circle cx="-46" cy="-10" r="5" fill="#33413f"/><circle cx="-16" cy="-10" r="5" fill="#33413f"/>${line('M-42 8q11 11 22 0', '#33413f', 4)}${wheels([-42, 34], 52, 21)}`;
const car = (color, who) => `<path d="M-86 34H-66" stroke="#5d5348" stroke-width="8" stroke-linecap="round"/><g transform="translate(0 -46) scale(.72)">${who}</g><rect x="-68" y="-52" width="136" height="100" rx="16" fill="${color}"/><rect x="-68" y="30" width="136" height="18" rx="8" fill="#40544c" opacity=".18"/>${wheels([-38, 38], 54, 18)}`;
const PLATE = '<rect x="-46" y="-42" width="92" height="74" rx="18" fill="#fbf7ea"', GAP = `${PLATE} opacity=".55"/>${PLATE.replace('#fbf7ea', 'none')} stroke="#fbf7ea" stroke-width="5" stroke-dasharray="2 12" stroke-linecap="round"/>`;

/** 이어진 숫자 다섯과 빈칸 둘, 쟁반의 숫자 넷. 빈칸 앞에는 언제나 보이는 숫자가 하나는 있다. */
export function makeTrain() {
  const first = LOW + rand(HIGH - LOW - CARS + 2), numbers = Array.from({ length: CARS }, (_, i) => first + i);
  const blanks = shuffle([1, 2, 3, 4]).slice(0, 2).sort(), answers = blanks.map((i) => numbers[i]);
  const others = shuffle(Array.from({ length: HIGH - LOW + 1 }, (_, i) => LOW + i).filter((n) => !numbers.includes(n))).slice(0, 2);
  return { numbers, blanks, tray: shuffle([...answers, ...others]) };
}

export function train(layer, finish) {
  const { numbers, blanks, tray } = makeTrain(), riders = shuffle(Object.values(ART.homes.forest.cast)).slice(0, CARS);
  backdrop(layer, ART.bg.meadow, { ky: 1.53 });
  const rail = (y, k) => `<rect y="${y + 72 * k}" width="1133" height="10" fill="#8a7462"/>${Array.from({ length: 29 }, (_, i) => `<rect x="${i * 40}" y="${y + 72 * k + 8}" width="18" height="9" fill="#a58d66"/>`).join('')}`;
  either(layer, rail(430, 1.12), rail(560, 0.74));
  const all = seat(el('g', {}, layer), () => [0, 0, 1]);
  const spot = (i) => (t) => (t ? [64 + 114 * i + (i ? 6 : 0), 560, 0.74] : [120 + 172 * i + (i ? 10 : 0), 430, 1.12]);
  const engine = seat(put(all, ENGINE), spot(0));
  let left = blanks.length, over = false;
  // 숫자 그림을 넣은 기기에서는 동물 대신 그 숫자의 친구가 차에 탄다. 빈칸의 친구는 맞는 숫자를 태울 때 나타난다
  const board = (c) => { if (!looksOf(c.n).length) return; const who = numeral(c.g, c.n, [124, 118]); c.g.insertBefore(who, c.g.firstChild); move(who, 0, -108); };
  const cars = numbers.map((n, i) => {
    const g = seat(put(all, car(COLORS[i], looksOf(n).length ? '' : riders[i][0])), spot(i + 1)), c = { n, i, g, open: blanks.includes(i), misses: 0 };
    if (c.open) { c.gap = put(g, GAP); g.dataset.gap = n; } else { put(g, `${PLATE}/>`); text(g, n, 0, 16, 54); board(c); }
    onTap(g, () => { wiggle(g, 3); if (!c.open) say(sino(n)); }, () => !over);
    return c;
  });
  const bubble = seat(put(layer, '<rect x="-250" y="-34" width="500" height="68" rx="28" fill="#fbf7ea"/>'), (t) => [t ? 372 : 566.5, t ? 200 : 166]);
  bubble.setAttribute('pointer-events', 'none');
  const told = text(bubble, SAY.train, 0, 11, 31);
  const box = either(layer, '<rect x="226" y="600" width="680" height="126" rx="28" fill="#8a7462"/><rect x="226" y="592" width="680" height="126" rx="28" fill="#dcc9a9"/>', '<rect x="42" y="916" width="660" height="150" rx="28" fill="#8a7462"/><rect x="42" y="908" width="660" height="150" rx="28" fill="#dcc9a9"/>');
  const tiles = el('g', {}, layer);
  /** 손가락에 가장 가까운 빈 차 */
  const under = (p) => cars.filter((c) => c.open).map((c) => ({ c, d: Math.hypot(p.x - c.g.pos.x, (p.y - c.g.pos.y) * 0.7) })).filter(({ d }) => d < (view.tall ? 66 : 104)).sort((a, b) => a.d - b.d)[0]?.c;
  tray.forEach((n, i) => {
    const home = (t) => (t ? [132 + i * 160, 984] : [326 + i * 160, 658]);
    const g = seat(put(tiles, '<rect x="-58" y="-42" width="116" height="90" rx="20" fill="#a58d66"/><rect x="-58" y="-47" width="116" height="90" rx="20" fill="#fbf7ea"/>'), home);
    if (looksOf(n).length) { move(numeral(g, n, [56, 80]), -26, -3); text(g, n, 28, 11, 38); } else text(g, n, 0, 17, 56);
    g.dataset.number = n;
    let free = true;
    touchable(g, {
      enabled: () => free && !over,
      tap: () => { sound.soft(); say(sino(n)); wiggle(g, 5); },
      start: () => { tiles.append(g); sound.soft(); },
      move: (p) => move(g, p.x, p.y - 18, 0.95),
      end: async (p, cancelled) => {
        free = false;
        const c = cancelled ? null : under({ x: p.x, y: p.y - 18 });
        if (c?.n === n) { await ride(c, g); return; }
        if (c) miss(c);
        await settle(g, 450);
        free = true;
      },
    });
  });
  /** 자꾸 막히면 앞에서부터 함께 읽어 준다. */
  function miss(c) {
    c.misses += 1;
    if (c.misses < 2) return;
    say(...numbers.slice(0, c.i).map(sino));
    cars.slice(0, c.i).forEach(async (q) => { await wait(layer, 150 + q.i * 750); wiggle(q.g, 4); });
    if (c.misses >= 4) wiggle(tiles.querySelector(`[data-number="${c.n}"]`), 12);
  }
  async function ride(c, g) {
    c.open = false; left -= 1;
    const last = !left;
    if (last) over = true;
    sound.good(); say(sino(c.n));
    const [x, y, k] = c.g.seatAt(view.tall);
    await glide(g, x, y - 5 * k, 0.8 * k, 220);
    g.remove(); c.gap.remove(); delete c.g.dataset.gap;
    put(c.g, `${PLATE}/>`); text(c.g, c.n, 0, 16, 54); board(c);
    if (last) leave();
  }
  async function leave() {
    await wait(layer, 700);
    tween(box, 400, (t) => { box.setAttribute('opacity', 1 - t); tiles.setAttribute('opacity', 1 - t); });
    const read = say(...numbers.map(sino));
    for (const c of cars) { wiggle(c.g, 4); await wait(layer, 800); }
    await Promise.race([read, wait(layer, 4000)]);
    told.textContent = SAY.leave; say(SAY.leave);
    // 처음에는 천천히, 점점 빠르게 왼쪽으로 떠난다
    const far = 1240, smoke = engine.querySelector('[data-smoke]');
    await tween(all, 4200, (t) => { move(all, -far * t * t, -Math.abs(Math.sin(t * 40)) * 3); smoke.setAttribute('transform', `translate(${t * 60} ${-t * 26})`); });
    finish();
  }
  layer.train = () => cars.filter((c) => c.open).map((c) => c.n);
  say(SAY.train);
}
