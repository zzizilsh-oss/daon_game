// 게임 화면에 공통으로 나오는 것: 해 길, 집 단추, 자물쇠, 라운드 진행
import { ART } from './art.js';
import { el, put, line, text, onTap, session, settings, wait, fade, sound, say, hush, adapt, seat, either, view, backdrop } from './core.js';

export const app = { go: null, openAdult: null }; // main.js가 채운다

/** 위쪽의 해. 남은 놀이 시간만큼 천천히 진다. */
export function sunTrack(parent, { line: base = '#94ad92', sun = '#dfb878', panel, plain = false } = {}) {
  const g = el('g', { 'pointer-events': 'none' }, parent);
  adapt(g, (t) => g.setAttribute('transform', `translate(${t ? -194.5 : 0} 0)`));
  if (panel) { const back = el('rect', { x: 416, y: 16, width: 301, height: 78, rx: 34, fill: panel }, g); adapt(back, (t) => back.setAttribute('display', t && plain ? 'none' : 'inline')); }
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
  const b = put(parent, `<circle r="40" fill="transparent"/><circle r="30" fill="${bg}"/><rect x="-11" y="-4" width="22" height="17" rx="4" fill="${fg}"/>` + line('M-7 -5v-5a7 7 0 0 1 14 0v5', fg, 3.6));
  seat(b, (t) => [t ? 681 : 1070, 62]);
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
/** 세로 화면에서 한 줄에 들어가게 낱말 사이에서 줄을 나눈다. */
/** 글을 max 글자 안쪽으로 나눈다. 줄 수는 늘리지 않으면서 길이를 고르게 해 한 낱말만 남는 줄이 없게 한다. */
const split = (str, max) => str.split(' ').reduce((rows, w) => { if ((rows.at(-1) + ' ' + w).length <= max) rows[rows.length - 1] += ' ' + w; else rows.push(w); return rows; }, ['']).map((q) => q.trim()).filter(Boolean);
const wrap = (str, max) => { const rows = split(str, max).length; let n = max; while (n > 6 && split(str, n - 1).length === rows && split(str, n - 1).every((s) => s.length < n)) n -= 1; return split(str, n); };
/** 시작 이야기를 한 장면씩 들려준다. 초록 단추를 누르면 바로 놀이로 넘어간다. 세로 화면에서는 그림책처럼 위에 그림, 아래에 글이 온다. */
async function tell(root, story) {
  const layer = el('g', { opacity: 0 }, root);
  layer.dataset.story = '';
  const page = el('g', {}, layer), frame = el('g', {}, layer);
  put(layer, '<clipPath id="page"><rect x="26" y="112" width="692" height="452" rx="34"/></clipPath>');
  const back = el('rect', { width: 744, height: 1133, fill: '#e9e0cb' }, page);
  el('rect', { x: 26, y: 120, width: 692, height: 452, rx: 34, fill: '#b9a98b' }, page);
  adapt(page, (t) => { page.setAttribute('display', t ? 'inline' : 'none'); if (t) { frame.setAttribute('clip-path', 'url(#page)'); back.setAttribute('width', view.W); } else frame.removeAttribute('clip-path'); });
  /** 장면은 가로 화면의 자리로 그리고 세로에서는 액자 크기로 줄인다. */
  const open = () => {
    const scene = el('g', {}, frame);
    adapt(scene, (t) => scene.setAttribute('transform', t ? 'translate(-1.9 79) scale(.66)' : 'scale(1)'));
    return scene;
  };
  sunTrack(layer, { panel: '#e4ebe2', plain: true });
  homeButton(layer); lockButton(layer);
  either(layer, '<rect x="150" y="622" width="800" height="108" rx="30" fill="#8a7462"/><rect x="150" y="616" width="800" height="108" rx="30" fill="#fbf7ea"/>', '');
  const words = el('g', {}, layer);
  let skipped = false, str = '';
  const write = () => {
    words.replaceChildren();
    if (view.tall) { const rows = str.split('\n').flatMap((s) => wrap(s, 15)); rows.forEach((s, i) => text(words, s, 372, 766 + (i - (rows.length - 1) / 2) * 68, 46)); return; }
    const lines = str.split('\n');
    lines.forEach((s, i) => text(words, s, 550, (lines.length === 1 ? 682 : 662) + i * 40, 31));
  };
  adapt(words, write);
  const skip = new Promise((go) => {
    const b = put(layer, '<circle r="54" fill="transparent"/><circle cy="5" r="44" fill="#4a6656"/><circle r="44" fill="#5f7f6c"/><path d="M-20 -17L2 0L-20 17ZM4 -17L26 0L4 17Z" fill="#fbf8ee" stroke="#fbf8ee" stroke-width="5" stroke-linejoin="round"/>');
    seat(b, (t) => (t ? [372, 1030, 1.2] : [1030, 670]));
    b.dataset.role = 'skip';
    onTap(b, () => { skipped = true; hush(); sound.soft(); go(); }, () => !skipped);
  });
  fade(layer, 0, 1);
  // 방향에 따라 내용이 다른 이야기(쌍둥이 꽃밭)는 도중에 돌리면 처음부터 다시 들려준다
  for (let again = true; again && !skipped;) {
    again = false;
    const scene = open(), beats = story(scene), was = view.tall;
    let turn;
    const turned = new Promise((go) => { turn = go; });
    if (story.sided) adapt(scene, (t) => { if (t !== was) { again = true; turn(); } });
    for (const [line, act] of beats) {
      str = line; write();
      // 말이 끝나고 움직임도 끝나면 넘어간다. 말소리가 끝났다는 신호를 놓쳐도 멈추지 않는다.
      const told = say(line.split('\n').join(' ')), least = wait(scene, 1000 + line.length * (settings.voice ? 90 : 150));
      const read = Promise.race([Promise.all([told, least]), wait(scene, 3000 + line.length * 330)]);
      await Promise.race([Promise.all([read, act?.()]).then(() => wait(scene, 450)), skip, turned]);
      if (skipped || again) break;
    }
    if (again) scene.remove();
  }
  await fade(layer, 1, 0, 300);
  layer.remove();
}
/** 무대 아래쪽 말풍선. 돌려준 함수로 말을 바꾼다. */
export function caption(layer) {
  const g = put(layer, '');
  either(g, '<rect x="196" y="662" width="740" height="66" rx="26" fill="#8a7462"/><rect x="196" y="656" width="740" height="66" rx="26" fill="#fbf7ea"/>', '<rect x="42" y="1016" width="660" height="86" rx="30" fill="#8a7462"/><rect x="42" y="1010" width="660" height="86" rx="30" fill="#fbf7ea"/>');
  const t = text(g, '', 0, 0, 29);
  const fit = (tall) => { // 세로에서는 크게 쓰되 긴 말은 칸에 맞게 줄인다
    const size = tall ? Math.min(33, 25 * 33 / Math.max(1, t.textContent.length)) : 29;
    for (const [a, v] of Object.entries(tall ? { x: 372, y: 1065, 'font-size': size } : { x: 566, y: 699, 'font-size': size })) t.setAttribute(a, v);
  };
  adapt(g, fit);
  g.setAttribute('pointer-events', 'none');
  return (str) => { t.textContent = str; fit(view.tall); };
}
/** 놀이 방법 고르기. choices는 [이름, 글, 그림], 고른 이름을 돌려준다. */
export function chooser(root, question, choices, size = 42) {
  const layer = el('g', { opacity: 0 }, root);
  backdrop(layer, ART.bg.meadow, { ky: 1.53 }); chrome(layer);
  const title = seat(put(layer, ''), (t) => (t ? [372, 152, 0.95] : [566.5, 166, 1]));
  text(title, question, 0, 0, 40);
  return new Promise((go) => {
    let picked = false;
    choices.forEach(([mode, label, art], i) => {
      const b = put(layer, `<rect x="-150" y="-131" width="300" height="346" rx="40" fill="#93ab90"/><rect x="-150" y="-139" width="300" height="346" rx="40" fill="#f1eadb"/>${art}`);
      seat(b, (t) => (t ? [372, 306 + i * 290, 0.82] : [240 + i * 326.5, 345, 1]));
      text(b, label, 0, 175, size);
      b.dataset.mode = mode;
      onTap(b, async () => { picked = true; sound.soft(); await fade(layer, 1, 0, 300); layer.remove(); go(mode); }, () => !picked);
    });
    fade(layer, 0, 1); say(question);
  });
}
/** 정해진 판 수만 하고 첫 화면으로 돌아간다. '한 판 더' 권유는 없다. */
export async function playRounds(root, total, round, story) {
  if (story) await tell(root, story);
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
