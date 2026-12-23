// 마트 놀이: 손님이 부탁한 만큼 바구니에 담고 모두 몇 개인지 더한다. 돈이나 등급은 없고, 세 손님을 맞으면 문을 닫는다.
import { ART } from '../art.js';
import { put, el, move, glide, wiggle, wait, fade, touchable, onTap, shuffle, rand, settings, sound, say, line, text, nextTheme, INK } from '../core.js';
import { chrome, playRounds } from '../ui.js';

const COUNT = ['', '하나', '둘', '셋', '넷', '다섯', '여섯', '일곱', '여덟', '아홉', '열', '열하나', '열둘', '열셋', '열넷', '열다섯'];
const BEFORE = ['', '한', '두', '세', '네', '다섯', '여섯', '일곱', '여덟', '아홉', '열'];
const SINO = ['', '일', '이', '삼', '사', '오', '육', '칠', '팔', '구', '십', '십일', '십이', '십삼', '십사', '십오'];
const batchim = (s) => (s.charCodeAt(s.length - 1) - 0xac00) % 28 > 0;
/** 4, 3 → "사 더하기 삼은 칠" */
export const sentence = (a, b) => `${SINO[a]} 더하기 ${SINO[b]}${batchim(SINO[b]) ? '은' : '는'} ${SINO[a + b]}`;

/** 손님 셋의 주문. 답은 서로 다르고 정해 둔 수를 넘지 않는다. 15까지일 때도 첫 손님은 10 이하로 몸을 푼다. */
export function makeOrders(cap) {
  const [low, least] = { 5: [3, 1], 10: [5, 2], 15: [11, 2] }[cap];
  const sums = shuffle(Array.from({ length: cap - low + 1 }, (_, i) => low + i)).slice(0, 3);
  if (cap === 15) sums[0] = 8 + rand(3);
  return sums.map((sum) => {
    const from = Math.max(least, sum - 9), to = Math.min(9, sum - least);
    const a = from + rand(to - from + 1);
    return [a, sum - a];
  });
}

const COLORS = ['#b3776c', '#5f7f94'], CHALK = ['#efb9ad', '#b5cfdd'];
const BASKET = { x: 610, y: 566 };
const spot = (side, i) => ({ x: BASKET.x + (side ? 26 : -166) + (i % 5) * 35, y: 494 - Math.floor(i / 5) * 40 });

export function start(root) {
  const shop = ART.learn.shops[nextTheme('market', ART.learn.shops)];
  const { goods } = ART.learn;
  const queue = shuffle(Object.values(ART.homes[shop.cast].cast)).slice(0, 3);
  const cap = settings.market, orders = makeOrders(cap);
  const wants = shuffle(shop.goods);
  playRounds(root, 3, (layer, round) => new Promise((done) => {
    put(layer, shop.bg);
    chrome(layer, { panel: '#e4ebe2', line: '#97b09c', sun: '#d9a85c' });
    const visitors = queue.slice(round).map((who, i) => {
      const n = put(layer, who[0], [268, 150, 62][i], 524), tall = -n.getBBox().y; // 귀나 뿔이 긴 친구도 말풍선에 닿지 않게 키를 맞춘다
      return move(n, n.pos.x, 524, Math.min([1.1, 0.92, 0.8][i], 128 / tall));
    }).reverse();
    const customer = visitors.at(-1);
    const order = orders[round].map((n, i) => ({ id: wants[round * 2 + i], n, got: [] }));

    // 말풍선 주문서
    const bubble = put(layer, '<path d="M250 344L268 398L296 344Z" fill="#fbf7ea"/><rect x="44" y="140" width="292" height="212" rx="30" fill="#fbf7ea"/>' + line('M76 248H304', '#e6dfca', 3));
    order.forEach((o, i) => {
      o.row = put(bubble, goods[o.id][2], 112, 196 + i * 102, 0.92);
      Object.assign(o.row.dataset, { want: o.id, n: o.n });
      text(bubble, o.n, 210, 214 + i * 102, 58, COLORS[i]);
    });
    const phrase = order.map((o) => `${goods[o.id][0]} ${BEFORE[o.n]} ${goods[o.id][1]}`).join(', ') + ' 주세요.';
    onTap(bubble, () => say(phrase));
    onTap(customer, () => { wiggle(customer, 3); say(phrase); });

    const inside = el('g', { 'pointer-events': 'none' }, layer);
    put(layer, ART.learn.basket, BASKET.x, BASKET.y).setAttribute('pointer-events', 'none');
    const front = el('g', {}, layer);
    let shopping = true;

    async function drop(item, id, home, inBasket) {
      const side = order.findIndex((o) => o.id === id), o = order[side];
      if (!inBasket || !shopping || !o || o.got.length === o.n) { // 부탁하지 않았거나 다 담은 물건은 선반으로 돌아간다
        await glide(item, home.x, home.y, 0.5, 450);
        item.remove();
        return;
      }
      o.got.push(item);
      const count = o.got.length, to = spot(side, count - 1);
      inside.append(item);
      sound.soft(); say(COUNT[count]);
      const finished = order.every((q) => q.got.length === q.n);
      if (finished) shopping = false;
      await glide(item, to.x, to.y, 0.58, 260);
      if (count === o.n) put(bubble, `<circle r="17" fill="#7f9f7f"/>${line('M-8 0l6 6l11 -12', '#fffaf0', 4.5)}`, 284, 196 + side * 102);
      if (finished) { await wait(layer, 700); ask(); }
    }

    shop.goods.forEach((id, i) => {
      const home = { x: 446 + (i % 4) * 174, y: 190 + Math.floor(i / 4) * 152 };
      const crate = put(layer, '<rect x="-82" y="-76" width="164" height="124" fill="transparent"/>', home.x, home.y);
      for (let k = 0; k < 7; k++) put(crate, goods[id][2], -48 + (k % 4) * 32 + (k > 3 ? 16 : 0), -20 - (k > 3 ? 22 : 0), 0.48);
      crate.insertAdjacentHTML('beforeend', ART.learn.crate);
      crate.dataset.crate = id;
      let held = null;
      touchable(crate, {
        enabled: () => shopping,
        start: (p) => { held = put(front, goods[id][2], p.x, p.y, 0.95); held.setAttribute('pointer-events', 'none'); },
        move: (p) => move(held, p.x, p.y - 14),
        end: (p, cancelled) => { const item = held; held = null; drop(item, id, home, !cancelled && Math.abs(p.x - BASKET.x) < 230 && p.y > 415 && p.y < 660); },
        tap: () => { sound.soft(); say(goods[id][0]); },
      });
    });
    front.parentNode.append(front);

    // 칠판에서 더하기
    function ask() {
      const [a, b] = order.map((o) => o.n);
      const board = put(layer, '<rect x="850" y="430" width="252" height="146" rx="18" fill="#7f6a55"/><rect x="860" y="440" width="232" height="126" rx="12" fill="#4f625b"/>');
      [[a, 892, CHALK[0]], ['+', 930, '#e8e4d4'], [b, 968, CHALK[1]], ['=', 1006, '#e8e4d4']].forEach(([s, x, f]) => text(board, s, x, 520, 46, f));
      const blank = put(board, line('M1034 522h42', '#e8e4d4', 5, 'stroke-dasharray="1 10"'));
      const tray = put(layer, '<rect x="60" y="648" width="1013" height="86" rx="26" fill="#9d8a6e"/><rect x="60" y="642" width="1013" height="86" rx="26" fill="#c9b797"/>');
      fade(board, 0, 1); fade(tray, 0, 1);
      say(`모두 몇 개일까?`);
      let open = true, helped = null;
      const gap = Math.min(96, 985 / cap);
      for (let n = 1; n <= cap; n++) {
        const w = Math.min(gap - 5, 68);
        const tile = put(tray, `<rect x="${-gap / 2}" y="-42" width="${gap}" height="84" fill="transparent"/><rect x="${-w / 2}" y="-28" width="${w}" height="60" rx="16" fill="#8a7462"/><rect x="${-w / 2}" y="-33" width="${w}" height="60" rx="16" fill="#f1eadb"/>`, 566.5 + (n - (cap + 1) / 2) * gap, 685);
        text(tile, n, 0, 12, 40);
        tile.dataset.num = n;
        onTap(tile, async () => {
          if (n !== a + b) { // 틀리면 바구니를 함께 세어 본다
            sound.soft(); wiggle(tile, 5);
            if (!helped) { helped = el('g', { 'pointer-events': 'none' }, layer); countTogether(helped); }
            return;
          }
          open = false;
          helped?.remove(); blank.remove();
          text(board, n, 1056, 520, 46, '#f3e3b4');
          sound.good(); say(`${sentence(a, b)}. 고마워!`);
          await wiggle(customer, 5);
          await wait(layer, 900);
          if (round === 2) await close();
          done();
        }, () => open);
      }
    }
    async function countTogether(g) {
      const items = order.flatMap((o) => o.got);
      say(`같이 세어 볼까? ${items.map((_, i) => COUNT[i + 1]).join(', ')}`);
      for (const [i, item] of items.entries()) {
        const n = put(g, '<circle r="15" fill="#fbf7ea" stroke="#8a7462" stroke-width="2.5"/>', item.pos.x, item.pos.y - 4);
        text(n, i + 1, 0, 7, 20, INK);
        await wait(n, 420);
      }
    }
    /** 마지막 손님이 가면 가게 문을 내린다. */
    async function close() {
      say('손님이 모두 돌아갔어. 이제 가게 문을 닫자.');
      const shutter = el('g', {}, layer);
      for (let i = 0; i < 9; i++) {
        put(shutter, `<rect x="340" y="${112 + i * 33}" width="732" height="34" fill="${i % 2 ? '#d9d2be' : '#e2dccb'}"/>`);
        await wait(shutter, 150);
      }
      put(shutter, '<rect x="380" y="206" width="652" height="4" fill="#c4bca5"/>');
      await wait(layer, 900);
    }
    if (round === 0) say(`어서 오세요! ${phrase}`); else say(phrase);
  }));
}
