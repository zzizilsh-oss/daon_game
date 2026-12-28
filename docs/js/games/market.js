// 마트 놀이: 손님이 부탁한 물건을 그림만큼 세어 바구니에 담는다. 합계는 묻지 않는다. 돈이나 등급은 없고, 세 손님을 맞으면 문을 닫는다.
import { ART } from '../art.js';
import { put, el, move, glide, wiggle, wait, touchable, onTap, shuffle, rand, pick, settings, sound, say, line, fade, nextTheme, seat, settle, either, local } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { SAY, order as request } from '../lines.js';
import { invite, portrait } from '../pals.js';
import { stories } from '../stories.js';
import { COUNT } from '../korean.js';
import { numberGuests } from '../blocks.js';

/** 손님 셋의 주문. 여러 가지를 조금씩: 한 물건은 다섯 개까지, 바구니 전체는 cap개까지. 네 가지일 때도 첫 손님은 10개 이하로 몸을 푼다. */
export function makeOrders(cap) {
  const [low, kinds] = { 5: [3, 2], 10: [6, 3], 15: [11, 4] }[cap];
  const sums = shuffle(Array.from({ length: cap - low + 1 }, (_, i) => low + i)).slice(0, 3);
  if (cap === 15) sums[0] = 8 + rand(3);
  return sums.map((sum) => {
    const counts = Array(kinds).fill(1);
    for (let left = sum - kinds; left > 0; left--) counts[pick(counts.map((n, i) => (n < 5 ? i : -1)).filter((i) => i >= 0))] += 1;
    return counts;
  });
}

// 물건마다 바구니에 제 자리가 있어 묶음이 눈에 보인다 (바구니 가운데가 기준)
const spot = (kinds, side, i) => ({ x: -172 + (344 / kinds) * (side + 0.5) + ((i % 3) - 1) * 28, y: -72 - Math.floor(i / 3) * 36 });
/** 말풍선 속 칸의 가운데와 그림 크기: 두 가지면 두 줄, 더 많으면 두 칸씩. gap은 그림 사이, wide면 다섯 개를 한 줄로 놓는다 */
const cell = (kinds, i, tall) => {
  const wide = kinds === 2 || (kinds === 3 && i === 2), row = kinds === 2 ? i : Math.floor(i / 2);
  const x = tall ? 518 : 190, side = wide ? 0 : (i % 2 ? 1 : -1) * (tall ? 101 : 72);
  return { wide, x: x + side, y: tall ? 173 + row * 116 : 172 + row * 120, gap: tall ? (wide ? 72 : 56) : (wide ? 52 : 43), k: tall ? (wide ? 0.82 : 0.56) : (wide ? 0.6 : 0.48) };
};
/** 물건 n개를 세기 쉽게 놓는 자리: 한 줄, 또는 셋씩 두 줄 */
const row = (n, i, { wide, gap }) => {
  if (wide || n < 4) return [(i - (n - 1) / 2) * gap, 0];
  const top = Math.ceil(n / 2), up = i < top;
  return [((up ? i : i - top) - ((up ? top : n - top) - 1) / 2) * gap, (up ? -0.5 : 0.5) * gap * (gap > 50 ? 0.94 : 1.04)];
};
const SHIFT = [-335, 262]; // 세로에서는 가게가 화면 가운데로 내려오고, 위에 손님과 주문서가 놓인다

export function start(root) {
  const name = nextTheme('market', ART.learn.shops), shop = ART.learn.shops[name];
  const { goods } = ART.learn;
  // 어른이 넣은 그림이 있으면 그 친구들이 손님으로 온다. 도감 친구와 숫자 친구가 다 있으면 섞이고, 모자라면 동물이 함께 온다
  const friends = shuffle([shuffle(numberGuests(3)), (invite('market', 3) ?? []).map((a) => [portrait(a, 138, 150, true)])]).filter((q) => q.length);
  const guests = friends.length > 1 ? [friends[0][0], friends[1][0], friends[0][1] ?? friends[1][1]].filter(Boolean) : friends[0] ?? [];
  const queue = shuffle([...guests, ...shuffle(Object.values(ART.homes[shop.cast].cast))].slice(0, 3));
  const cap = settings.market, orders = makeOrders(cap);
  playRounds(root, 3, (layer, round) => new Promise((done) => {
    either(layer, shop.bg, `<rect width="744" height="1133" fill="${shop.floor}"/><g transform="translate(${SHIFT})">${shop.bg}</g><rect width="744" height="372" fill="${shop.outside}"/><path d="M0 372H744" stroke="#a08163" stroke-width="10"/>`);
    chrome(layer, { panel: '#e4ebe2', line: '#97b09c', sun: '#d9a85c' });
    const visitors = queue.slice(round).map((who, i) => {
      const n = put(layer, who[0]), size = n.getBBox(), tall = -size.y; // 귀나 뿔이 긴 친구도 말풍선에 닿지 않게 키를 맞춘다
      const k = Math.min([1.1, 0.92, 0.8][i], 128 / tall);
      // 넣은 그림은 옆으로 넓은 모습도 있어, 서로 겹치거나 화면 밖으로 나가지 않게 너비도 맞춘다
      if (guests.length) return seat(n, (t) => (t ? [[194, 88, 30][i], 366, Math.min(k * 1.4, [130, 74, 46][i] / size.width)] : [[268, 150, 56][i], 524, Math.min(k, [120, 100, 80][i] / size.width)]));
      return seat(n, (t) => (t ? [[190, 84, 10][i], 366, k * 1.15] : [[268, 150, 62][i], 524, k]));
    }).reverse();
    const customer = visitors.at(-1);
    const wants = shuffle(shop.goods), kinds = orders[round].length;
    const order = orders[round].map((n, i) => ({ id: wants[i], n, got: [] }));

    // 말풍선 주문서
    const bubble = put(layer, '');
    either(bubble, '<path d="M250 344L268 398L296 344Z" fill="#fbf7ea"/><rect x="40" y="108" width="300" height="246" rx="30" fill="#fbf7ea"/>' + line(kinds === 2 ? 'M72 232H308' : 'M64 232H316' + (kinds === 4 ? 'M190 126V336' : 'M190 126V220'), '#e6dfca', 3),
      '<path d="M330 226L262 262L330 286Z" fill="#fbf7ea"/><rect x="316" y="116" width="404" height="230" rx="32" fill="#fbf7ea"/>' + line(kinds === 2 ? 'M348 231H690' : 'M348 231H690' + (kinds === 4 ? 'M520 138V326' : 'M520 138V224'), '#e6dfca', 3));
    order.forEach((o, i) => {
      // 몇 개인지 숫자로 적지 않고 물건을 그만큼 그려 보고 셀 수 있게 한다
      const at = (t) => cell(kinds, i, t);
      o.row = seat(put(bubble, ''), (t) => [at(t).x, at(t).y]);
      Object.assign(o.row.dataset, { want: o.id, n: o.n });
      for (let q = 0; q < o.n; q++) seat(put(o.row, goods[o.id][2]), (t) => [...row(o.n, q, at(t)), at(t).k]);
      o.tick = (t) => [at(t).x, at(t).y, t ? 1.5 : 1.3];
    });
    const phrase = request(order.map((o) => [o.id, o.n]));
    onTap(bubble, () => say(...phrase));
    onTap(customer, () => { wiggle(customer, 3); say(...phrase); });

    const cart = seat(el('g', { 'pointer-events': 'none' }, layer), (t) => (t ? [372, 848] : [610, 566])), inside = el('g', {}, cart);
    cart.dataset.role = 'basket';
    put(cart, ART.learn.basket);
    const front = el('g', {}, layer);
    let shopping = true;

    async function drop(item, id, crate, inBasket) {
      const side = order.findIndex((o) => o.id === id), o = order[side];
      if (!inBasket || !shopping || !o || o.got.length === o.n) { // 부탁하지 않았거나 다 담은 물건은 선반으로 돌아간다
        await settle(item, 450, () => [crate.pos.x, crate.pos.y, 0.5]);
        item.remove();
        return;
      }
      o.got.push(item);
      const count = o.got.length, to = spot(kinds, side, count - 1);
      const now = local(cart, item.pos);
      inside.append(item); move(item, now.x, now.y, item.pos.k);
      sound.soft(); say(COUNT[count]);
      const finished = order.every((q) => q.got.length === q.n);
      if (finished) shopping = false;
      await glide(item, to.x, to.y, 0.54, 260);
      if (count === o.n) { fade(o.row, 1, 0.3, 300); seat(put(bubble, `<circle r="17" fill="#7f9f7f"/>${line('M-8 0l6 6l11 -12', '#fffaf0', 4.5)}`), o.tick); }
      if (finished) { await wait(layer, 700); sound.good(); say(SAY.thanks); leave(); }
    }

    shop.goods.forEach((id, i) => {
      const home = { x: 446 + (i % 4) * 174, y: 190 + Math.floor(i / 4) * 152 };
      const crate = put(layer, '<rect x="-82" y="-76" width="164" height="124" fill="transparent"/>');
      seat(crate, (t) => (t ? [home.x + SHIFT[0], home.y + SHIFT[1]] : [home.x, home.y]));
      for (let k = 0; k < 7; k++) put(crate, goods[id][2], -48 + (k % 4) * 32 + (k > 3 ? 16 : 0), -20 - (k > 3 ? 22 : 0), 0.48);
      crate.insertAdjacentHTML('beforeend', ART.learn.crate);
      crate.dataset.crate = id;
      let held = null;
      touchable(crate, {
        enabled: () => shopping,
        start: (p) => { held = put(front, goods[id][2], p.x, p.y, 0.95); held.setAttribute('pointer-events', 'none'); },
        move: (p) => move(held, p.x, p.y - 14),
        end: (p, cancelled) => { const item = held; held = null; drop(item, id, crate, !cancelled && Math.abs(p.x - cart.pos.x) < 230 && p.y > cart.pos.y - 151 && p.y < cart.pos.y + 94); },
        tap: () => { sound.soft(); say(goods[id][0]); },
      });
    });
    front.parentNode.append(front);

    async function leave() {
      await wiggle(customer, 5);
      await wait(layer, 900);
      if (round === 2) await close();
      done();
    }
    /** 마지막 손님이 가면 가게 문을 내린다. */
    async function close() {
      say(SAY.closed);
      const shutter = seat(el('g', {}, layer), (t) => (t ? SHIFT : [0, 0]));
      for (let i = 0; i < 9; i++) {
        put(shutter, `<rect x="340" y="${112 + i * 33}" width="732" height="34" fill="${i % 2 ? '#d9d2be' : '#e2dccb'}"/>`);
        await wait(shutter, 150);
      }
      put(shutter, '<rect x="380" y="206" width="652" height="4" fill="#c4bca5"/>');
      await wait(layer, 900);
    }
    say(...phrase);
  }), stories.market(name, queue));
}
