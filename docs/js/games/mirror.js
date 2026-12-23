// 쌍둥이 꽃밭: 왼쪽 꽃밭을 보고 오른쪽에 똑같이 심는다. (저장된 설정을 지키려고 안에서 쓰는 이름은 mirror 그대로 둔다)
// '자유롭게'에서는 마음대로 꾸민다.
import { ART } from '../art.js';
import { put, el, move, wiggle, touchable, onTap, rand, settings, sound, say, nextTheme, tween, glide } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { SAY } from '../lines.js';
import { stories } from '../stories.js';

const MID = 566.5, HALF = 236; // 가운데 울타리에서 두 꽃밭 한가운데까지
export function start(root) {
  const free = settings.mirror === 0;
  const rows = settings.mirror === 2 ? 2 : 3;
  const first = nextTheme('mirror', ART.mirror);
  playRounds(root, free ? 1 : 3, (layer, round) => new Promise((done) => {
    const theme = ART.mirror[round ? nextTheme('mirror', ART.mirror) : first];
    put(layer, theme.bg);
    chrome(layer, { line: '#94ad92', sun: '#dfb878' });
    const cols = !free && (settings.mirror === 4 || (settings.mirror === 3 && round === 2)) ? 5 : 4, gap = cols === 5 ? 86 : 104, big = cols === 5 ? 0.84 : 1;
    put(layer, `<rect x="${MID - 14}" y="232" width="28" height="362" fill="${theme.hole}"/>`);
    const guide = put(layer, theme.guide, MID, 226, 1.05);
    const bed = el('g', {}, layer);
    const spots = [];
    let chosen = null, busy = false;

    function plant(s, kind, slow = true) {
      s.kind = kind;
      s.node?.remove();
      const g = s.node = put(s.g, '', 0, 24);
      g.setAttribute('pointer-events', 'none');
      const full = (kind === 2 ? 1.05 : 0.95) * big;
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
      if (off.length) { off.forEach((s) => { wiggle(s.node, 9); wiggle(s.twin.node, 9); }); return; } // 다른 것과 왼쪽의 제 짝을 함께 흔들어 스스로 찾게 한다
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
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const kind = rand(5), pair = [];
      for (const side of [-1, 1]) {
        const x = MID + side * HALF + (c - (cols - 1) / 2) * gap, y = (rows === 2 ? 338 : 282) + r * 112;
        const g = put(bed, `<rect x="${-gap / 2}" y="-55" width="${gap}" height="110" fill="transparent"/><ellipse cy="22" rx="${gap * 0.38}" ry="14" fill="${theme.hole}"/>`, x, y);
        const s = { x, y, g, side, kind: null, want: kind, fixed: side < 0 && !free, node: null };
        spots.push(s); pair.push(s);
        if (s.fixed) plant(s, kind, false);
        else { g.spot = s; g.dataset.spot = `${r},${c},${side}`; onTap(g, () => (chosen === null ? packets.forEach((p) => wiggle(p.n, 3)) : sow(s, chosen))); }
      }
      [pair[0].twin, pair[1].twin] = [pair[1], pair[0]];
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
          if (!cancelled) sow(spots.find((s) => !s.fixed && Math.abs(s.x - p.x) < gap / 2 && Math.abs(s.y - p.y) < 56), i);
        },
      });
    }
    if (round === 0) say(free ? SAY.decorate : SAY.plant);
  }), stories.mirror(first, free));
}
