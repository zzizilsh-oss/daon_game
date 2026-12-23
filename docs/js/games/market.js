// 마트 놀이: 손님이 부탁한 만큼 바구니에 담고 모두 몇 개인지 더한다. 돈이나 등급은 없고, 세 손님을 맞으면 문을 닫는다.
import { ART } from '../art.js';
import { put, el, move, glide, wiggle, wait, fade, touchable, onTap, shuffle, rand, pick, settings, sound, say, line, text, nextTheme, seat, settle, either, local } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { SAY, adding, order as request } from '../lines.js';
import { stories } from '../stories.js';
import { COUNT } from '../korean.js';
import { numberTray, countTogether } from '../trays.js';

/** 손님 셋의 주문. 여러 가지를 조금씩: 한 물건은 다섯 개까지, 모두 더해 정해 둔 수까지. 15까지일 때도 첫 손님은 10 이하로 몸을 푼다. */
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

const COLORS = ['#b3776c', '#5f7f94', '#8a7a3f', '#84688c'], CHALK = ['#efb9ad', '#b5cfdd', '#e6d79a', '#d6bfdc'];
// 물건마다 바구니에 제 자리가 있어 묶음이 눈에 보인다 (바구니 가운데가 기준)
const spot = (kinds, side, i) => ({ x: -172 + (344 / kinds) * (side + 0.5) + ((i % 3) - 1) * 28, y: -72 - Math.floor(i / 3) * 36 });
/** 말풍선 속 자리: 두 가지면 두 줄, 더 많으면 두 칸씩. x는 그림, nx는 숫자, cx는 다 담았다는 표시 */
const cell = (kinds, i, tall) => {
  if (tall) {
    if (kinds === 2) return { x: 424, nx: 540, cx: 636, cy: 0, y: 177 + i * 110, k: 1, size: 1.1, ck: 1 };
    const x = kinds === 3 && i === 2 ? 476 : 380 + (i % 2) * 200;
    return { x, nx: x + 68, cx: x + 108, cy: -28, y: 177 + Math.floor(i / 2) * 110, k: 0.92, size: 1.2, ck: 0.85 };
  }
  if (kinds === 2) return { x: 112, nx: 210, cx: 284, cy: 0, y: 196 + i * 102, k: 0.92, size: 1, ck: 1 };
  const x = kinds === 3 && i === 2 ? 152 : 84 + (i % 2) * 140;
  return { x, nx: x + 56, cx: x + 88, cy: -26, y: 196 + Math.floor(i / 2) * 102, k: 0.72, size: 1, ck: 0.8 };
};
const SHIFT = [-335, 262]; // 세로에서는 가게가 화면 가운데로 내려오고, 위에 손님과 주문서가 놓인다

export function start(root) {
  const name = nextTheme('market', ART.learn.shops), shop = ART.learn.shops[name];
  const { goods } = ART.learn;
  const queue = shuffle(Object.values(ART.homes[shop.cast].cast)).slice(0, 3);
  const cap = settings.market, orders = makeOrders(cap);
  playRounds(root, 3, (layer, round) => new Promise((done) => {
    either(layer, shop.bg, `<rect width="744" height="1133" fill="${shop.floor}"/><g transform="translate(${SHIFT})">${shop.bg}</g><rect width="744" height="372" fill="${shop.outside}"/><path d="M0 372H744" stroke="#a08163" stroke-width="10"/>`);
    chrome(layer, { panel: '#e4ebe2', line: '#97b09c', sun: '#d9a85c' });
    const visitors = queue.slice(round).map((who, i) => {
      const n = put(layer, who[0]), tall = -n.getBBox().y; // 귀나 뿔이 긴 친구도 말풍선에 닿지 않게 키를 맞춘다
      const k = Math.min([1.1, 0.92, 0.8][i], 128 / tall);
      return seat(n, (t) => (t ? [[190, 84, 10][i], 366, k * 1.15] : [[268, 150, 62][i], 524, k]));
    }).reverse();
    const customer = visitors.at(-1);
    const wants = shuffle(shop.goods), kinds = orders[round].length;
    const order = orders[round].map((n, i) => ({ id: wants[i], n, got: [] }));

    // 말풍선 주문서
    const bubble = put(layer, '');
    either(bubble, '<path d="M250 344L268 398L296 344Z" fill="#fbf7ea"/><rect x="44" y="140" width="292" height="212" rx="30" fill="#fbf7ea"/>' + line(kinds === 2 ? 'M76 248H304' : 'M70 248H310' + (kinds === 4 ? 'M190 164V332' : 'M190 164V234'), '#e6dfca', 3),
      '<path d="M330 226L262 262L330 286Z" fill="#fbf7ea"/><rect x="316" y="116" width="404" height="230" rx="32" fill="#fbf7ea"/>' + line(kinds === 2 ? 'M348 231H690' : 'M348 231H690' + (kinds === 4 ? 'M520 138V326' : 'M520 138V224'), '#e6dfca', 3));
    order.forEach((o, i) => {
      const at = (t) => cell(kinds, i, t);
      o.row = seat(put(bubble, goods[o.id][2]), (t) => { const c = at(t); return [c.x, c.y, c.k]; });
      o.tick = (t) => { const c = at(t); return [c.cx, c.y + c.cy, c.ck]; };
      Object.assign(o.row.dataset, { want: o.id, n: o.n });
      const num = seat(put(bubble, ''), (t) => { const c = at(t); return [c.nx, c.y, c.size]; });
      text(num, o.n, 0, 17, kinds === 2 ? 58 : 46, COLORS[i]);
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
      if (count === o.n) seat(put(bubble, `<circle r="17" fill="#7f9f7f"/>${line('M-8 0l6 6l11 -12', '#fffaf0', 4.5)}`), o.tick);
      if (finished) { await wait(layer, 700); ask(); }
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

    // 칠판에서 더하기
    function ask() {
      const counts = order.map((o) => o.n), total = counts.reduce((a, b) => a + b);
      const board = put(layer, '<rect x="830" y="430" width="284" height="146" rx="18" fill="#7f6a55"/><rect x="840" y="440" width="264" height="126" rx="12" fill="#4f625b"/>');
      seat(board, (t) => (t ? [-843, -34, 1.25] : [0, 0, 1]));
      const parts = counts.flatMap((n, i) => [...(i ? [['+', '#e8e4d4']] : []), [n, CHALK[i]]]).concat([['=', '#e8e4d4']]);
      const gap = kinds === 2 ? 42 : kinds === 3 ? 34 : 26, size = [46, 40, 33][kinds - 2], x0 = 972 - (parts.length * gap + 8) / 2;
      parts.forEach(([s, f], i) => text(board, s, x0 + i * gap, 518, size, f));
      const answerAt = x0 + parts.length * gap + 10;
      const blank = put(board, line(`M${answerAt - 16} 522h32`, '#e8e4d4', 5, 'stroke-dasharray="1 10"'));
      fade(board, 0, 1);
      say(SAY.totalGoods);
      let help = null;
      numberTray(layer, cap, (n) => {
        if (n !== total) { help ??= countTogether(layer, order.flatMap((o) => o.got)); return false; } // 틀리면 바구니를 함께 세어 본다
        help?.remove(); blank.remove();
        text(board, n, answerAt, 518, size, '#f3e3b4');
        sound.good(); say(...adding(...counts), SAY.thanks);
        leave();
        return true;
      }, undefined, 946);
    }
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
