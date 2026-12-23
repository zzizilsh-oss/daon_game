// 짝꿍 카드: 두 장씩 뒤집어 같은 그림을 찾는다.
import { ART } from '../art.js';
import { put, el, move, onTap, shuffle, settings, sound, say, nextTheme, tween, wait } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { stories } from '../stories.js';

const LAYOUT = { 12: [4, 3], 16: [4, 4], 20: [5, 4], 24: [6, 4] };
export function start(root) {
  const first = nextTheme('cards', ART.decks);
  playRounds(root, 2, (layer, round) => new Promise((done) => {
    const name = round ? nextTheme('cards', ART.decks) : first;
    const { faces, style: [back, trim, leaf, disc] } = ART.decks[name];
    put(layer, ART.bg.table);
    chrome(layer, { line: '#a99a7c', sun: '#e9c77f', fg: '#6e6350', bg: '#e3d9c3' });
    const [cols, rows] = LAYOUT[settings.cards], gap = 14;
    const cw = Math.min(188, (872 - gap * (cols - 1)) / cols), ch = (572 - gap * (rows - 1)) / rows;
    const x0 = (1133 - (cols * cw + (cols - 1) * gap)) / 2, y0 = 132;
    const k = Math.min((ch - 24) / 112, (cw - 18) / 118, 1.25);
    const box = `<rect x="${-cw / 2}" y="${-ch / 2 + 5}" width="${cw}" height="${ch}" rx="18" fill="#8a9880"/>`;
    const card = (fill, extra) => `${box}<rect x="${-cw / 2}" y="${-ch / 2}" width="${cw}" height="${ch}" rx="18" fill="${fill}"/>${extra}`;
    const hidden = card(back, `<rect x="${-cw / 2 + 9}" y="${-ch / 2 + 9}" width="${cw - 18}" height="${ch - 18}" rx="12" fill="none" stroke="${trim}" stroke-width="3"/>${ART.petals.replaceAll('#a9c0c0', leaf)}`);
    const shown = (i) => card('#f1eadb', `<circle r="${Math.min(cw, ch) / 2 - 10}" fill="${disc}"/><g transform="scale(${k})">${faces[i]}</g>`);
    const ring = `<rect x="${-cw / 2 + 4}" y="${-ch / 2 + 4}" width="${cw - 8}" height="${ch - 8}" rx="15" fill="none" stroke="#d9b86f" stroke-width="5"/>`;
    const kinds = shuffle(faces.map((_, i) => i)).slice(0, settings.cards / 2);
    let open = [], left = kinds.length, busy = false;

    async function flip(c, up) {
      c.up = up;
      await tween(c.n, 150, (t) => move(c.n, c.x, c.y, 1, 0, 1 - t * 0.96));
      c.n.innerHTML = up ? shown(c.kind) : hidden;
      await tween(c.n, 150, (t) => move(c.n, c.x, c.y, 1, 0, 0.04 + t * 0.96));
    }
    shuffle([...kinds, ...kinds]).forEach((kind, i) => {
      const c = { kind, up: false, x: x0 + cw / 2 + (i % cols) * (cw + gap), y: y0 + ch / 2 + Math.floor(i / cols) * (ch + gap) };
      c.n = put(layer, hidden, c.x, c.y);
      c.n.dataset.card = kind;
      onTap(c.n, async () => {
        open.push(c); sound.soft();
        const pair = open.length === 2 ? open : null;
        if (pair) { busy = true; open = []; }
        await flip(c, true);
        if (!pair) return;
        const [a, b] = pair;
        if (a.kind === b.kind) {
          a.n.insertAdjacentHTML('beforeend', ring); b.n.insertAdjacentHTML('beforeend', ring);
          sound.good(); busy = false;
          if (!--left) done();
        } else {
          await wait(c.n, 1200); // 기억할 시간을 준다
          await Promise.all([flip(a, false), flip(b, false)]);
          busy = false;
        }
      }, () => !busy && !c.up);
    });
  }), stories.cards(first));
}
