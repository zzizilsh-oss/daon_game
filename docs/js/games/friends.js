// 숲속 친구들: 문 옆 단서를 보고 친구를 제 집에 데려다준다.
import { ART } from '../art.js';
import { put, el, move, glide, wiggle, touchable, shuffle, rand, settings, sound, say, line, nextTheme, tween } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { stories, weather, lookInside } from '../stories.js';

export const doorSpots = (n) => {
  const cols = n / 2, gap = cols === 4 ? 262 : 330, x0 = (1133 - gap * (cols - 1)) / 2 - 32;
  return Array.from({ length: n }, (_, i) => ({ x: x0 + (i % cols) * gap, y: 344 + Math.floor(i / cols) * 204 }));
};

export function start(root) {
  const first = nextTheme('friends', ART.homes);
  playRounds(root, 3, (layer, i) => new Promise((done) => {
    const n = settings.friends;
    const name = i ? nextTheme('friends', ART.homes) : first, theme = ART.homes[name];
    put(layer, theme.bg);
    weather(layer, name === 'winter' ? 'snow' : 'rain', 18);
    chrome(layer, { line: theme.line, sun: '#e3c58c' });
    const cast = shuffle(Object.keys(theme.cast)).slice(0, n);
    const doors = shuffle(cast).map((who, d) => {
      const { x, y } = doorSpots(n)[d];
      const g = put(layer, theme.door, x, y);
      g.dataset.door = who;
      const [, , like, mark] = theme.cast[who];
      // 첫 판은 단서 두 개, 둘째 판은 한 개씩 섞어서, 셋째 판은 발자국이나 무늬만
      const show = i === 0 ? 'both' : i === 1 ? (rand(2) ? 'like' : 'mark') : 'mark';
      const s = put(layer, ART.sign, x + 80, y);
      if (show !== 'mark') put(s, like, 21, show === 'both' ? -107 : -85, show === 'both' ? 0.52 : 0.6);
      if (show !== 'like') put(s, mark, 21, show === 'both' ? -62 : -87, show === 'both' ? 0.82 : 1.05);
      // 문 안에 비치는 모습. 셋째 판은 머리만 빼꼼 보인다
      const inside = lookInside(g, theme.cast[who][4], i === 2);
      return { who, x, y, open: true, inside, sign: s };
    });
    const front = el('g', {}, layer);
    let left = n;
    const misses = {};
    const k = n === 8 ? 0.78 : 0.9;
    shuffle(cast).forEach((who, a) => {
      const hx = (1133 / (n + 0.4)) * (a + 0.7), hy = 712;
      const pet = put(front, `<rect x="-62" y="-150" width="124" height="165" fill="transparent"/>` + theme.cast[who][0], hx, hy, k);
      pet.dataset.pet = who;
      let home = true;
      touchable(pet, {
        enabled: () => home,
        tap: () => { sound.soft(); wiggle(pet, 4); },
        start: () => { front.append(pet); sound.soft(); },
        move: (p) => move(pet, p.x, p.y + 55, k * 1.06),
        end: async (p, cancelled) => {
          const d = !cancelled && doors.find((q) => q.open && Math.abs(p.x - q.x) < 95 && p.y > q.y - 165 && p.y < q.y + 40);
          home = false;
          if (!d || d.who !== who) { // 틀려도 꾸중 없이 제자리로 걸어 돌아온다
            await glide(pet, hx, hy, k, 550);
            if (d && (misses[who] = (misses[who] ?? 0) + 1) >= 2) doors.filter((q) => q.who === who).forEach((q) => { wiggle(q.sign, 5); wiggle(q.inside, 5); }); // 두 번 헤매면 제집이 살짝 흔들린다
            home = true;
            return;
          }
          d.open = false; left--; d.inside.remove();
          await glide(pet, d.x, d.y - 4, 0.84, 300);
          pet.innerHTML = theme.cast[who][1];
          const q = put(front, theme.quilt, d.x, d.y + 30);
          sound.good();
          await tween(q, 400, (t) => move(q, d.x, d.y + 30 * (1 - t)));
          if (!left) done();
        },
      });
    });
    if (i === 0) say('누구 집일까? 문에 비친 모습을 잘 봐.');
  }), stories.friends(first));
}
