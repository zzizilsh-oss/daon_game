// 거울 꽃밭: 왼쪽을 보고 오른쪽에 거울처럼 심는다. '자유롭게'에서는 마음대로 꾸민다.
import { ART } from '../art.js';
import { put, el, move, wiggle, touchable, onTap, rand, settings, sound, say, line, nextTheme, tween, glide } from '../core.js';
import { chrome, playRounds } from '../ui.js';

const MID = 566.5;
export function start(root) {
  const free = settings.mirror === 0;
  const rows = free ? 3 : settings.mirror;
  playRounds(root, free ? 1 : 3, (layer, round) => new Promise((done) => {
    const theme = ART.mirror[nextTheme('mirror', ART.mirror)];
    put(layer, theme.bg);
    chrome(layer, { line: '#94ad92', sun: '#dfb878' });
    if (!free) layer.insertAdjacentHTML('beforeend', line(`M${MID} 250V578`, '#f0e8d3', 5, 'stroke-dasharray="1 15"'));
    const guide = put(layer, theme.guide, MID, 226, 1.05);
    const bed = el('g', {}, layer);
    const spots = [];
    let chosen = null, busy = false;

    function plant(s, kind, slow = true) {
      s.kind = kind;
      s.node?.remove();
      const g = s.node = put(s.g, '', 0, 24);
      g.setAttribute('pointer-events', 'none');
      const full = kind === 2 ? 1.05 : 0.95;
      const bloom = () => { g.innerHTML = theme.kinds[kind]; };
      if (!slow) { bloom(); move(g, 0, 24, full); return Promise.resolve(); }
      g.innerHTML = theme.start;
      return (async () => {
        await tween(g, 450, (t) => move(g, 0, 24, 0.4 + t * 0.7));
        bloom();
        await tween(g, 700, (t) => move(g, 0, 24, full * (0.35 + 0.65 * t)));
      })();
    }
    async function check() {
      if (free) return; // 자유 놀이는 정답도 끝도 없다. 해가 지거나 집 단추를 누르면 끝난다
      const mine = spots.filter((s) => s.side > 0);
      if (busy || mine.some((s) => s.kind === null)) return;
      const off = mine.filter((s) => s.kind !== s.want);
      if (off.length) { off.forEach((s) => wiggle(s.node, 9)); return; } // 다른 것만 살짝 흔들어 스스로 찾게 한다
      busy = true;
      sound.good();
      for (const y of [330, 430, 530, 226]) await glide(guide, MID + (y === 226 ? 0 : 24 * (y === 430 ? -1 : 1)), y, 1.05, 520);
      done();
    }
    async function sow(s, kind) {
      if (busy || !s || s.fixed || kind === null || s.kind === kind) return;
      sound.soft();
      await plant(s, kind);
      check();
    }
    for (let r = 0; r < rows; r++) for (let c = 0; c < 4; c++) {
      const kind = rand(5);
      for (const side of [-1, 1]) {
        const x = MID + side * (72 + c * 112), y = (rows === 2 ? 338 : 282) + r * 112;
        const g = put(bed, `<rect x="-55" y="-55" width="110" height="110" fill="transparent"/><ellipse cy="22" rx="40" ry="14" fill="${theme.hole}"/>`, x, y);
        const s = { x, y, g, side, kind: null, want: kind, fixed: side < 0 && !free, node: null };
        spots.push(s);
        if (s.fixed) plant(s, kind, false);
        else { g.spot = s; g.dataset.spot = `${r},${c},${side}`; onTap(g, () => (chosen === null ? packets.forEach((p) => wiggle(p.n, 3)) : sow(s, chosen))); }
      }
    }
    const packets = theme.packets.map((art, i) => {
      const n = put(layer, art, 322 + i * 122, 680, 0.94);
      n.dataset.packet = i;
      return { n, i };
    });
    const choose = (i) => { chosen = i; packets.forEach((p) => glide(p.n, p.n.pos.x, p.i === i ? 660 : 680, 0.94, 150)); };
    for (const { n, i } of packets) {
      let seed;
      touchable(n, {
        tap: () => { sound.soft(); choose(i); },
        start: () => { choose(i); seed = put(layer, theme.kinds[i], 0, 0, 0.9); seed.setAttribute('pointer-events', 'none'); },
        move: (p) => move(seed, p.x, p.y + 10),
        end: (p, cancelled) => {
          seed?.remove(); seed = null;
          if (!cancelled) sow(spots.find((s) => !s.fixed && Math.abs(s.x - p.x) < 56 && Math.abs(s.y - p.y) < 56), i);
        },
      });
    }
    if (round === 0) say(free ? '마음대로 꾸며 보자.' : '거울처럼 똑같이 만들어 보자.');
  }));
}
