// 숨은그림: 빽빽한 장면에서 아래 쟁반의 물건을 찾는다.
import { ART } from '../art.js';
import { put, el, onTap, shuffle, rand, settings, sound, say, line, nextTheme, tween, wiggle, W } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { SAY } from '../lines.js';
import { stories } from '../stories.js';

export function start(root) {
  const first = nextTheme('hidden', ART.hidden);
  playRounds(root, 2, (layer, round) => new Promise((done) => {
    const scene = ART.hidden[round ? nextTheme('hidden', ART.hidden) : first];
    const flip = rand(2) === 1; // 같은 장면도 좌우가 바뀌면 새로 살펴보게 된다
    const bg = put(layer, scene.bg);
    if (flip) bg.setAttribute('transform', `translate(${W} 0) scale(-1 1)`);
    bg.setAttribute('pointer-events', 'none');
    const names = shuffle(Object.keys(ART.items).filter((n) => !scene.skip.includes(n))).slice(0, settings.hidden);
    // 단추나 해와 겹치는 자리는 쓰지 않는다
    const clear = ([x, y]) => { const q = flip ? W - x : x; return y < 612 && !(y < 118 && (q < 124 || q > 1010 || (q > 390 && q < 745))); };
    const slots = shuffle(scene.slots.filter(clear));
    const things = el('g', {}, layer), rings = el('g', { 'pointer-events': 'none' }, layer);
    chrome(layer, { line: '#97b09c', sun: '#d9a85c', panel: '#e4ebe2' });
    el('rect', { x: 118, y: 632, width: 898, height: 102, rx: 26, fill: '#9d8a6e' }, layer);
    el('rect', { x: 118, y: 624, width: 898, height: 102, rx: 26, fill: '#e4d9c0' }, layer);
    const step = 880 / names.length;
    let left = names.length, last = Date.now();
    const todo = new Map();
    names.forEach((name, i) => {
      const [sx, y, k, rot] = slots[i], x = flip ? W - sx : sx;
      const tx = 127 + step * (i + 0.5);
      const icon = put(layer, `<rect x="-40" y="-60" width="80" height="120" fill="transparent"/>` + ART.items[name], tx, 676, Math.min(0.72, step / 92));
      onTap(icon, () => { say(ART.itemNames[name]); wiggle(icon, 5); });
      const n = put(things, `<g transform="scale(${k})"><g opacity=".55">${ART.outlines[name]}</g>${ART.items[name]}</g><circle r="32" fill="transparent"/>`, x, y, 1, rot);
      n.dataset.item = name;
      todo.set(name, n);
      onTap(n, () => {
        todo.delete(name); left--; last = Date.now();
        sound.good();
        const c = el('circle', { cx: x, cy: y, r: 0, fill: 'none', stroke: '#fbf4e2', 'stroke-width': 5 }, rings);
        tween(c, 350, (t) => c.setAttribute('r', 30 * t));
        icon.setAttribute('opacity', 0.38);
        put(layer, `<circle r="12" fill="#6f927a"/>` + line('M-5 0l4 4.5l7 -8', '#fffaf0', 3.6), tx + Math.min(24, step / 2 - 10), 646);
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
