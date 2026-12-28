// 짝꿍 카드: 두 장씩 뒤집어 같은 그림을 찾는다.
import { ART } from '../art.js';
import { put, move, onTap, shuffle, settings, sound, nextTheme, tween, wait, either, adapt, place, view } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { palDeck } from '../pals.js';
import { stories } from '../stories.js';

const LAYOUT = { 12: [4, 3], 16: [4, 4], 20: [5, 4], 24: [6, 4] };
export function start(root) {
  // 도감 친구들이 있으면 첫 판은 그 친구들, 둘째 판은 원래 그림
  const guests = palDeck(settings.cards / 2), first = guests ? null : nextTheme('cards', ART.decks);
  playRounds(root, 2, (layer, round) => new Promise((done) => {
    const { faces, style: [back, trim, leaf, disc] } = !round && guests ? guests : ART.decks[!round && first ? first : nextTheme('cards', ART.decks)];
    either(layer, ART.bg.table, ART.bg.tableTall);
    chrome(layer, { line: '#a99a7c', sun: '#e9c77f', fg: '#6e6350', bg: '#e3d9c3' });
    const gap = 14, count = settings.cards;
    /** 카드의 크기와 자리. 세로에서는 줄을 늘리고 카드를 더 크게 한다. */
    const sizes = (tall) => {
      const [cols, rows] = tall ? [count === 12 ? 3 : 4, count === 12 ? 4 : count / 4] : LAYOUT[count];
      const cw = tall ? Math.min(200, (640 - gap * (cols - 1)) / cols) : Math.min(188, (872 - gap * (cols - 1)) / cols);
      const ch = tall ? Math.min(226, (950 - gap * (rows - 1)) / rows) : (572 - gap * (rows - 1)) / rows;
      const x0 = ((tall ? 744 : 1133) - (cols * cw + (cols - 1) * gap)) / 2, y0 = tall ? 608 - (rows * ch + (rows - 1) * gap) / 2 : 132;
      return { cw, ch, at: (i) => [x0 + cw / 2 + (i % cols) * (cw + gap), y0 + ch / 2 + Math.floor(i / cols) * (ch + gap)] };
    };
    const looks = (tall) => {
      const { cw, ch } = sizes(tall), k = Math.min((ch - 24) / 112, (cw - 18) / 118, 1.25);
      const box = `<rect x="${-cw / 2}" y="${-ch / 2 + 5}" width="${cw}" height="${ch}" rx="18" fill="#8a9880"/>`;
      const card = (fill, extra) => `${box}<rect x="${-cw / 2}" y="${-ch / 2}" width="${cw}" height="${ch}" rx="18" fill="${fill}"/>${extra}`;
      const hidden = card(back, `<rect x="${-cw / 2 + 9}" y="${-ch / 2 + 9}" width="${cw - 18}" height="${ch - 18}" rx="12" fill="none" stroke="${trim}" stroke-width="3"/>${ART.petals.replaceAll('#a9c0c0', leaf)}`);
      const shown = (i) => card('#f1eadb', `<circle r="${Math.min(cw, ch) / 2 - 10}" fill="${disc}"/><g transform="scale(${k})">${faces[i]}</g>`);
      const ring = `<rect x="${-cw / 2 + 4}" y="${-ch / 2 + 4}" width="${cw - 8}" height="${ch - 8}" rx="15" fill="none" stroke="#d9b86f" stroke-width="5"/>`;
      return { hidden, shown, ring };
    };
    const faceOf = { true: looks(true), false: looks(false) };
    const kinds = shuffle(faces.map((_, i) => i)).slice(0, settings.cards / 2);
    let open = [], left = kinds.length, busy = false;

    async function flip(c, up) {
      c.up = up;
      await tween(c.n, 150, (t) => move(c.n, ...c.at, 1, 0, 1 - t * 0.96));
      c.face = up; c.draw();
      await tween(c.n, 150, (t) => move(c.n, ...c.at, 1, 0, 0.04 + t * 0.96));
    }
    shuffle([...kinds, ...kinds]).forEach((kind, i) => {
      const c = { kind, up: false, face: false, matched: false, n: put(layer, '') };
      c.draw = () => { const f = faceOf[view.tall]; c.n.innerHTML = (c.face ? f.shown(kind) : f.hidden) + (c.matched ? f.ring : ''); };
      adapt(c.n, (tall) => { c.at = sizes(tall).at(i); c.draw(); place(c.n, ...c.at); });
      c.n.dataset.card = kind;
      onTap(c.n, async () => {
        open.push(c); sound.soft();
        const pair = open.length === 2 ? open : null;
        if (pair) { busy = true; open = []; }
        await flip(c, true);
        if (!pair) return;
        const [a, b] = pair;
        if (a.kind === b.kind) {
          for (const q of pair) { q.matched = true; q.draw(); }
          sound.good(); busy = false;
          if (!--left) done();
        } else {
          await wait(c.n, 1200); // 기억할 시간을 준다
          await Promise.all([flip(a, false), flip(b, false)]);
          busy = false;
        }
      }, () => !busy && !c.up);
    });
  }), stories.cards(first, guests ?? undefined));
}
