// 숨은그림: 빽빽한 장면에서 아래 쟁반의 물건을 찾는다.
import { ART } from '../art.js';
import { put, el, onTap, shuffle, rand, settings, sound, say, nextTheme, tween, fade, wiggle, seat, either, adapt, W } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { SAY } from '../lines.js';
import { stories } from '../stories.js';

// 세로에서는 장면을 가운데서 둘로 나눠 위아래에 놓는다. 물건의 크기는 가로와 같다.
const tallAt = (x, y) => { const s = x > W / 2 ? 1 : 0; return [87 + x - 563 * s, y - 12 + 508 * s]; };
/** 단추나 해, 그리고 세로에서 나뉘는 자리와 겹치지 않는 곳인지 */
export const clear = ([x, y], flip) => { const q = flip ? W - x : x; return y < 600 && y > 128 && Math.abs(x - W / 2) > 34 && !(y < 118 && (q < 124 || q > 1010 || (q > 390 && q < 745))); };

export function start(root) {
  const first = nextTheme('hidden', ART.hidden);
  playRounds(root, 2, (layer, round) => new Promise((done) => {
    const scene = ART.hidden[round ? nextTheme('hidden', ART.hidden) : first];
    const flip = rand(2) === 1; // 같은 장면도 좌우가 바뀌면 새로 살펴보게 된다
    const art = flip ? `<g transform="translate(${W} 0) scale(-1 1)">${scene.bg}</g>` : scene.bg;
    const half = (s) => `<clipPath id="half${s}"><rect x="87" y="${108 + s * 508}" width="570" height="496" rx="26"/></clipPath><g clip-path="url(#half${s})"><g transform="translate(${87 - s * 563} ${s * 508 - 12})">${art}</g></g>`;
    const bg = either(layer, art, '<rect width="744" height="1133" fill="#e4d9c0"/>' + half(0) + half(1));
    bg.setAttribute('pointer-events', 'none');
    const names = shuffle(Object.keys(ART.items).filter((n) => !scene.skip.includes(n))).slice(0, settings.hidden);
    const slots = shuffle(scene.slots.filter((s) => clear(s, flip)));
    const things = el('g', {}, layer), rings = el('g', { 'pointer-events': 'none' }, layer);
    chrome(layer, { line: '#97b09c', sun: '#d9a85c', panel: '#e4ebe2', plain: true });
    const step = 880 / names.length, wide = Math.min(94, step - 7), k0 = Math.min(0.9, wide / 102), pitch = Math.min(210, 1000 / (names.length / 2));
    const tallTray = (i) => [i % 2 ? 701 : 43, 176 + pitch * Math.floor(i / 2)];
    either(layer, '<rect x="118" y="632" width="898" height="102" rx="26" fill="#54442f"/><rect x="118" y="624" width="898" height="102" rx="26" fill="#7a6249"/>', '');
    // 찾을 물건은 밝은 카드에 진한 테두리로 보여 주고, 찾으면 카드째 사라진다
    const card = (w, h, edge) => `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="16" fill="#fffaf0" stroke="${edge}" stroke-width="3.5"/>`;
    let left = names.length, last = Date.now();
    const todo = new Map();
    names.forEach((name, i) => {
      const [sx, y, k, rot] = slots[i], x = flip ? W - sx : sx;
      const tx = 127 + step * (i + 0.5);
      const icon = seat(el('g', {}, layer), (t) => (t ? tallTray(i) : [tx, 675]));
      icon.dataset.find = name;
      either(icon, card(wide, 88, '#54442f') + `<g transform="scale(${k0})">${ART.outlines[name]}${ART.items[name]}</g>`, card(78, 98, '#7a6249') + `<g transform="scale(.7)">${ART.outlines[name]}${ART.items[name]}</g>`);
      onTap(icon, () => { say(ART.itemNames[name]); wiggle(icon, 5); });
      const n = put(things, `<g transform="scale(${k})"><g opacity=".55">${ART.outlines[name]}</g>${ART.items[name]}</g><circle r="32" fill="transparent"/>`);
      seat(n, (t) => [...(t ? tallAt(x, y) : [x, y]), 1, rot]);
      n.dataset.item = name;
      todo.set(name, n);
      onTap(n, () => {
        todo.delete(name); left--; last = Date.now();
        sound.good();
        const c = el('circle', { r: 0, fill: 'none', stroke: '#fbf4e2', 'stroke-width': 5 }, rings);
        adapt(c, (t) => { const [cx, cy] = t ? tallAt(x, y) : [x, y]; c.setAttribute('cx', cx); c.setAttribute('cy', cy); });
        tween(c, 350, (t) => c.setAttribute('r', 30 * t));
        icon.setAttribute('pointer-events', 'none');
        fade(icon, 1, 0, 450).then(() => icon.remove());
        if (!left) done();
      }, () => todo.has(name));
    });
    // 오래 못 찾으면 남은 물건 하나가 살짝 흔들린다
    const timer = setInterval(() => {
      if (!layer.isConnected) { clearInterval(timer); return; }
      if (left && Date.now() - last > 45000) { last = Date.now() - 25000; wiggle([...todo.values()][0], 14); }
    }, 1000);
    if (round === 0) say(SAY.find);
  }), stories.hidden(first));
}
