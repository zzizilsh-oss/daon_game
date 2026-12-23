// 숲속 친구들: 문 옆 단서를 보고 친구를 제 집에 데려다준다.
import { ART } from '../art.js';
import { put, el, move, wiggle, backdrop, seat, settle, view, touchable, shuffle, rand, settings, sound, say, line, nextTheme } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { SAY } from '../lines.js';
import { stories, weather, lookInside } from '../stories.js';

/** 집의 자리. 가로는 두 줄, 세로는 두 칸씩 여러 줄 */
export const doorSpots = (n, tall = false) => {
  if (tall) { const [y0, step, k] = { 4: [380, 310, 1.35], 6: [300, 232, 1.18], 8: [262, 180, 1] }[n]; return Array.from({ length: n }, (_, i) => ({ x: 180 + (i % 2) * 330, y: y0 + Math.floor(i / 2) * step, k })); }
  const cols = n / 2, gap = cols === 4 ? 262 : 330, x0 = (1133 - gap * (cols - 1)) / 2 - 32;
  return Array.from({ length: n }, (_, i) => ({ x: x0 + (i % cols) * gap, y: 344 + Math.floor(i / cols) * 204, k: 1 }));
};
/** 친구들이 기다리는 자리 */
const waitSpot = (n, i, tall) => {
  if (!tall) return [(1133 / (n + 0.4)) * (i + 0.7), 712, n === 8 ? 0.78 : 0.9];
  const per = n === 6 ? 3 : 4, y = { 4: 1070, 6: 958, 8: 962 }[n];
  return [372 + ((i % per) - (per - 1) / 2) * (per === 3 ? 220 : 172), y + Math.floor(i / per) * 150, n === 8 ? 0.82 : 0.88];
};

export function start(root) {
  const first = nextTheme('friends', ART.homes);
  playRounds(root, 3, (layer, i) => new Promise((done) => {
    const n = settings.friends;
    const name = i ? nextTheme('friends', ART.homes) : first, theme = ART.homes[name];
    backdrop(layer, theme.bg, { ky: 1.4, ground: { forest: '#7f976f' }[name] ?? theme.ground });
    weather(layer, name === 'winter' ? 'snow' : 'rain', 18, view);
    chrome(layer, { line: theme.line, sun: '#e3c58c' });
    const cast = shuffle(Object.keys(theme.cast)).slice(0, n);
    const doors = shuffle(cast).map((who, d) => {
      const spot = () => doorSpots(n, view.tall)[d];
      const g = seat(put(layer, theme.door), () => { const { x, y, k } = spot(); return [x, y, k]; });
      g.dataset.door = who;
      const [, , like, mark] = theme.cast[who];
      // 첫째와 둘째 판은 먹이와 발자국 둘 다, 셋째 판은 하나씩 섞어서
      const show = i < 2 ? 'both' : rand(2) ? 'like' : 'mark';
      const s = put(g, ART.sign, 80, 0);
      if (show !== 'mark') put(s, like, 21, show === 'both' ? -107 : -85, show === 'both' ? 0.52 : 0.6);
      if (show !== 'like') put(s, mark, 21, show === 'both' ? -62 : -87, show === 'both' ? 0.82 : 1.05);
      const inside = lookInside(g, who, theme.cast[who][4]);
      return { who, spot, open: true, inside, sign: s };
    });
    const front = el('g', {}, layer);
    let left = n;
    const misses = {};
    shuffle(cast).forEach((who, a) => {
      const pet = put(front, `<rect x="-62" y="-150" width="124" height="165" fill="transparent"/>` + theme.cast[who][0]);
      seat(pet, (t) => waitSpot(n, a, t));
      pet.dataset.pet = who;
      let home = true;
      touchable(pet, {
        enabled: () => home,
        tap: () => { sound.soft(); wiggle(pet, 4); },
        start: () => { front.append(pet); sound.soft(); },
        move: (p) => move(pet, p.x, p.y + 55, waitSpot(n, a, view.tall)[2] * 1.06),
        end: async (p, cancelled) => {
          const d = !cancelled && doors.find((q) => { const { x, y, k } = q.spot(); return q.open && Math.abs(p.x - x) < 95 * k && p.y > y - 165 * k && p.y < y + 40 * k; });
          home = false;
          if (!d || d.who !== who) { // 틀려도 꾸중 없이 제자리로 걸어 돌아온다
            await settle(pet, 550);
            if (d && (misses[who] = (misses[who] ?? 0) + 1) >= 2) doors.filter((q) => q.who === who).forEach((q) => { wiggle(q.sign, 5); wiggle(q.inside, 5); }); // 두 번 헤매면 제집이 살짝 흔들린다
            home = true;
            return;
          }
          d.open = false; left--; d.inside.remove();
          await settle(pet, 300, () => { const { x, y, k } = d.spot(); return [x, y - 4 * k, 0.84 * k]; });
          pet.innerHTML = theme.cast[who][1];
          const { x, y, k } = d.spot(), q = put(front, theme.quilt, x, y + 30 * k, k);
          sound.good();
          await settle(q, 400, () => { const at = d.spot(); return [at.x, at.y, at.k]; });
          if (!left) done();
        },
      });
    });
    if (i === 0) say(SAY.who);
  }), stories.friends(first));
}
