// 게임 화면에 공통으로 나오는 것: 해 길, 집 단추, 자물쇠, 라운드 진행
import { el, put, line, onTap, session, wait, fade, sound } from './core.js';

export const app = { go: null, openAdult: null }; // main.js가 채운다

/** 위쪽의 해. 남은 놀이 시간만큼 천천히 진다. */
export function sunTrack(parent, { line: base = '#94ad92', sun = '#dfb878', panel } = {}) {
  const g = el('g', { 'pointer-events': 'none' }, parent);
  if (panel) el('rect', { x: 416, y: 16, width: 301, height: 78, rx: 34, fill: panel }, g);
  const at = (u) => [436 + 261 * u, 78 - 34 * Math.sin(Math.PI * u)];
  const arc = (to) => 'M' + Array.from({ length: 31 }, (_, i) => at((to * i) / 30).map((v) => v.toFixed(1)).join(' ')).join('L');
  g.insertAdjacentHTML('beforeend', line('M410 82H723', base, 3) + line(arc(1), base, 3, 'stroke-dasharray="1 11"'));
  const done = el('path', { fill: 'none', stroke: sun, 'stroke-width': 4, 'stroke-linecap': 'round' }, g);
  const ball = el('circle', { r: 15, fill: sun }, g);
  const draw = () => { const [x, y] = at(session.progress); done.setAttribute('d', arc(session.progress)); ball.setAttribute('cx', x); ball.setAttribute('cy', y); };
  draw();
  const timer = setInterval(() => (g.isConnected ? draw() : clearInterval(timer)), 1000);
}
export function lockButton(parent, fg = '#5f7a68', bg = '#e4ebe2') {
  const b = put(parent, `<circle r="40" fill="transparent"/><circle r="30" fill="${bg}"/><rect x="-11" y="-4" width="22" height="17" rx="4" fill="${fg}"/>` + line('M-7 -5v-5a7 7 0 0 1 14 0v5', fg, 3.6), 1070, 62);
  b.dataset.role = 'lock';
  onTap(b, () => app.openAdult());
}
function homeButton(parent, fg = '#5f7a68', bg = '#e4ebe2') {
  const b = put(parent, `<circle r="40" fill="transparent"/><circle r="30" fill="${bg}"/>` + line('M-14 0L0 -13L14 0M-9 -3V12H9V-3', fg, 4.5), 62, 62);
  b.dataset.role = 'home';
  onTap(b, () => app.go('home'));
}
export function chrome(parent, opts = {}) {
  sunTrack(parent, opts); homeButton(parent, opts.fg, opts.bg); lockButton(parent, opts.fg, opts.bg);
}
/** 정해진 판 수만 하고 첫 화면으로 돌아간다. '한 판 더' 권유는 없다. */
export async function playRounds(root, total, round) {
  for (let i = 0; i < total; i++) {
    const layer = el('g', { opacity: 0 }, root);
    fade(layer, 0, 1);
    await round(layer, i);
    sound.done();
    await wait(layer, 1500);
    if (session.over) return app.go('sleep');
    await fade(layer, 1, 0);
    layer.remove();
  }
  app.go('home');
}
