// 숫자 친구: 한 자리 수의 더하기와 빼기. 블록을 하나씩 눌러 세어 보고, 답이 되는 친구를 고른다.
import { ART } from '../art.js';
import { put, el, move, glide, wiggle, wait, fade, tween, onTap, shuffle, rand, settings, sound, say, text, line, nextTheme, backdrop, seat, adapt, either, view } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { SAY, plusAsk, minusAsk, plusDone, minusDone } from '../lines.js';
import { stories } from '../stories.js';
import { COUNT } from '../korean.js';
import { buddy, into, numeral, looksOf } from '../blocks.js';

const LAST = 9; // 문제에 나오는 수와 답은 모두 한 자리다
/** 문제 넷: 더하기와 빼기가 번갈아 나온다. 수와 답은 cap을 넘지 않고, 빼서 0보다 작아지지 않는다. */
export function makeProblems(cap) {
  const top = Math.min(cap, LAST), seen = new Set(), out = [];
  while (out.length < 4) {
    const plus = out.length % 2 === 0, big = 2 + rand(top - 1), part = 1 + rand(plus ? big - 1 : big);
    const q = plus ? { op: '+', a: part, b: big - part, answer: big } : { op: '-', a: big, b: part, answer: big - part };
    const key = `${q.op}${q.a},${q.b}`;
    if (seen.has(key) || (q.answer === 0 && out.some((o) => o.answer === 0))) continue;
    seen.add(key); out.push(q);
  }
  return out;
}
/** 고를 답 셋. 정답과 가까운 수로 만들고 작은 수부터 놓는다. */
export function makeChoices(answer) {
  const near = [answer - 2, answer - 1, answer + 1, answer + 2].filter((n) => n >= 0 && n <= LAST);
  return [answer, ...shuffle(near).slice(0, 2)].sort((x, y) => x - y);
}

const card = (w, h) => `<rect x="${-w / 2}" y="${8 - h / 2}" width="${w}" height="${h}" rx="30" fill="#93ab90"/><rect data-face="" x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="30" fill="#f1eadb"/>`;
const cube = (c) => `<rect x="-33" y="-33" width="66" height="66" fill="transparent"/><rect x="-29" y="-25" width="58" height="58" rx="13" fill="#33413f" opacity=".18"/><rect x="-29" y="-30" width="58" height="58" rx="13" fill="${c}"/>${line('M-16 -19H8', '#ffffff', 5, 'opacity=".35"')}`;
const HOLE = `<rect x="-27" y="-28" width="54" height="54" rx="12" fill="none" stroke="#8a7462" stroke-width="4" stroke-dasharray="1 10" stroke-linecap="round"/>`;
const SIGN = { '+': 'M-15 0H15M0 -15V15', '-': 'M-15 0H15' };
// 큰 카드 둘, 답 카드 셋의 자리: [가로, 세로]
const BOX = { x: [[336, 797], [196, 548]], y: [356, 440], w: [400, 326], h: [340, 480] };
const PICK = { x: [[336, 566.5, 797], [138, 372, 606]], y: [632, 860], w: [206, 214], h: [192, 300] };
/** 블록 다섯 개씩 한 줄 */
const cell = (i, n) => { const row = Math.floor(i / 5), long = Math.min(5, n - row * 5); return [(i % 5) - (long - 1) / 2, row]; };

export function start(root) {
  const { looks, colors } = ART.learn.numbers, name = nextTheme('numbers', looks), problems = makeProblems(settings.numbers);
  playRounds(root, problems.length, (layer, round) => new Promise((done) => {
    const { op, a, b, answer } = problems[round], plus = op === '+';
    backdrop(layer, looks[name].bg, { ky: 1.53 });
    chrome(layer, { line: looks[name].line });
    const sign = seat(put(layer, '<rect x="-270" y="-32" width="540" height="64" rx="28" fill="#fbf7ea"/>'), (t) => [t ? 372 : 566.5, t ? 156 : 138]);
    const words = text(sign, '', 0, 11, 31);
    const ask = plus ? plusAsk(a, b) : minusAsk(a, b);
    const tell = (lines) => { words.textContent = lines.join(' '); say(...lines); };
    const boxes = [0, 1].map((i) => {
      const g = seat(el('g', {}, layer), (t) => [BOX.x[+t][i], BOX.y[+t]]);
      either(g, card(BOX.w[0], BOX.h[0]), card(BOX.w[1], BOX.h[1]));
      return g;
    });
    const mark = seat(put(layer, `<circle r="36" fill="#5f7f6c"/>${line(SIGN[op], '#fbf8ee', 9)}`), (t) => [t ? 372 : 566.5, BOX.y[+t]]);
    mark.setAttribute('pointer-events', 'none');
    /** 큰 카드 안에 친구를 놓는다. 누르면 이름을 말한다 */
    const stand = (box, n, spot) => { const g = buddy(box, n); seat(g, (t) => into(g, ...spot(t))); onTap(g, () => { sound.soft(); wiggle(g, 3); say(COUNT[n]); }, () => !over); return g; };
    /** 친구 옆에 숫자를 크게 적는다. spot은 [가로, 세로, 크기] */
    const digit = (box, n, spot) => { const label = text(box, n, 0, 0, 60, '#5f7f6c'); label.setAttribute('pointer-events', 'none'); label.dataset.digit = n; adapt(label, (t) => { const [x, y, size] = spot(t); label.setAttribute('x', x); label.setAttribute('y', y); label.setAttribute('font-size', size); }); };
    let over = false, counted = 0;
    const blocks = [];
    const pile = (box, n, color, top) => Array.from({ length: n }, (_, i) => {
      const [cx, row] = cell(i, n), g = seat(put(box, cube(color)), (t) => [cx * (t ? 60 : 68), top(t) + row * (t ? 60 : 68), t ? 0.9 : 1]);
      return { g, i };
    });
    const count = (q) => { // 아무 블록이나 하나씩 누르면 차례로 센다
      if (q.no) { wiggle(q.g, 4); say(COUNT[q.no]); return; }
      q.no = ++counted; 
      if (looksOf(q.no).length) { move(numeral(q.g, q.no, [32, 50]), -11, -1); text(q.g, q.no, 17, 10, 29, '#fbf7ea'); } else text(q.g, q.no, 0, 11, 36, '#fbf7ea');
      q.g.dataset.counted = q.no;
      sound.soft(); say(COUNT[q.no]); wiggle(q.g, 4);
    };
    const ready = (list) => list.forEach((q) => { blocks.push(q); q.g.dataset.block = ''; onTap(q.g, () => count(q), () => !over); });
    let leaving = null;
    if (plus) {
      [a, b].forEach((n, i) => {
        stand(boxes[i], n, (t) => (t ? [-30, -84, 168, 274] : [-48, -62, 230, 186]));
        digit(boxes[i], n, (t) => (t ? [110, -70, 88] : [130, -44, 96]));
        ready(pile(boxes[i], n, i ? '#8fa9b8' : '#d9b27a', (t) => (t ? 96 : 68)));
      });
    } else {
      stand(boxes[0], a, (t) => (t ? [-44, 0, 196, 430] : [-48, 0, 240, 300]));
      digit(boxes[0], a, (t) => (t ? [108, -70, 88] : [134, -60, 96]));
      const all = pile(boxes[1], a, '#d9b27a', (t) => (t ? -180 : -122)), stay = all.slice(0, a - b), go = all.slice(a - b);
      ready(stay);
      const guest = stand(boxes[1], b, (t) => (t ? [0, 128, 140, 200] : [30, 78, 140, 150]));
      digit(boxes[1], b, (t) => (t ? [108, 150, 72] : [140, 104, 72]));
      // 떠나는 만큼 블록이 친구를 따라가고, 빈자리만 남는다
      leaving = async () => {
        await wait(layer, 1700);
        await Promise.all(go.map(async ({ g }, k) => {
          const [x, y] = [g.pos.x, g.pos.y], hole = put(boxes[1], HOLE, x, y, g.pos.k);
          boxes[1].insertBefore(hole, g); hole.setAttribute('pointer-events', 'none'); hole.dataset.gone = '';
          seat(hole, g.seatAt);
          await wait(g, k * 110);
          await glide(g, guest.pos.x + 40, guest.pos.y - 30, 0.4, 520); g.remove();
        }));
      };
    }

    let misses = 0;
    const picks = makeChoices(answer).map((n, i) => {
      const g = seat(el('g', {}, layer), (t) => [PICK.x[+t][i], PICK.y[+t]]);
      either(g, card(PICK.w[0], PICK.h[0]), card(PICK.w[1], PICK.h[1]));
      const pal = buddy(g, n);
      seat(pal, (t) => into(pal, ...(t ? [0, -38, 180, 196] : [-38, 0, 116, 168])));
      digit(g, n, (t) => (t ? [0, 130, 72] : [62, 25, 72]));
      g.dataset.pick = n;
      onTap(g, () => choose(n, g), () => !over);
      return g;
    });
    layer.sum = { op, a, b, answer };
    async function choose(n, g) {
      if (n !== answer) {
        misses += 1; sound.soft(); wiggle(g, 5); tell([SAY.countUp]);
        blocks.filter((q) => !q.no).forEach((q) => wiggle(q.g, 6));
        if (misses > 1) wiggle(picks.find((p) => Number(p.dataset.pick) === answer), 3); // 두 번 막히면 답이 살짝 움직인다
        return;
      }
      over = true; sound.good();
      g.querySelectorAll('[data-face]').forEach((r) => r.setAttribute('fill', '#fbf0c8'));
      picks.filter((p) => p !== g).forEach((p) => fade(p, 1, 0.25, 400));
      const lines = plus ? plusDone(answer) : minusDone(answer);
      words.textContent = lines.join(' ');
      const hop = async () => { for (let i = 0; i < 2; i++) await tween(g, 420, (t) => { const [x, y] = g.seatAt(view.tall); move(g, x, y - Math.sin(Math.PI * t) * 22); }); };
      await Promise.race([Promise.all([say(...lines), hop(), wait(layer, 2200)]), wait(layer, 7000)]);
      done();
    }
    tell(ask); leaving?.();
  }), stories.numbers(name));
}
