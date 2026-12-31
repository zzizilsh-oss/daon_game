// 어른 설정: 두 자리 덧셈을 숫자판으로 맞혀야 열린다.
import { ART } from './art.js';
import { settings, saveSettings, session, rand, setPaused, dropTouch, hush, setMusic, line, view, quest } from './core.js';
import { app } from './ui.js';
import { inside, keepSource, dropSource } from './source.js';
import { hasPals } from './pals.js';
import { ORDER, card } from './boards.js';

const box = document.getElementById('adult');
export function fit() {
  const k = Math.min(innerWidth / view.W, innerHeight / view.H);
  box.classList.toggle('tall', view.tall);
  box.style.transform = `scale(${k}) translate(-50%, -50%)`;
}
const html = (s) => { box.innerHTML = s; };
const $ = (q) => box.querySelector(q);

export function open() {
  dropTouch(); hush(); setMusic(null); setPaused(true);
  box.hidden = false; fit(); quiz(0);
}
function close(to) {
  document.activeElement?.blur?.();
  scrollTo(0, 0); // 화면 키보드가 밀어 올린 화면을 되돌린다
  if (session.ended && !session.over) { session.ended = false; session.save(); to = 'home'; } // 놀이 시간을 늘렸으면 이어서 논다
  box.hidden = true; html(''); setPaused(false);
  if (to) app.go(to); else setMusic(document.getElementById('stage').dataset.scene);
}
/** 받아올림이 있는 두 자리 덧셈. 매번 바뀐다. */
export function makeQuiz() {
  const a1 = 1 + rand(4), b1 = 1 + rand(4), a0 = 3 + rand(7), b0 = 10 - a0 + rand(a0);
  return [a1 * 10 + a0, b1 * 10 + b0];
}
function quiz(misses) {
  const [a, b] = makeQuiz();
  let typed = '';
  html(`<button class="close" aria-label="닫기">✕</button><div class="panel quiz"><p>${misses ? '다른 문제예요. 다시 풀어 주세요.' : '어른만 들어갈 수 있어요. 답을 눌러 주세요.'}</p>
    <div class="sum" data-a="${a}" data-b="${b}">${a} + ${b} = <span class="answer">&nbsp;</span></div>
    <div class="pad">${[1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => `<button data-n="${n}">${n}</button>`).join('')}<button class="del">지우기</button><button data-n="0">0</button><button class="ok">확인</button></div></div>`);
  const show = () => { $('.answer').innerHTML = typed || '&nbsp;'; };
  $('.close').onclick = () => close();
  $('.del').onclick = () => { typed = typed.slice(0, -1); show(); };
  box.querySelectorAll('[data-n]').forEach((n) => { n.onclick = () => { if (typed.length < 3) typed += n.dataset.n; show(); }; });
  $('.ok').onclick = () => {
    if (!typed) return;
    if (Number(typed) === a + b) panel();
    else if (misses >= 2) close(); // 세 번 틀리면 놀이로 돌아간다
    else quiz(misses + 1);
  };
}

const g = (svg, x, y, k) => `<svg viewBox="-60 -60 120 120"><circle r="58" fill="#dfe6d6"/><g transform="translate(${x} ${y}) scale(${k})">${svg}</g></svg>`;
const ROWS = [
  ['puzzle', '퍼즐 맞추기', g('<rect x="-34" y="-34" width="68" height="68" rx="8" fill="#8fb3c6"/><circle cx="38" r="14" fill="#8fb3c6"/><circle cy="-38" r="14" fill="#8fb3c6"/><circle cx="-26" r="13" fill="#dfe6d6"/><circle cy="26" r="13" fill="#dfe6d6"/>', -4, 6, 0.95), [[1, '쉬움'], [2, '보통'], [3, '어려움']]],
  ['maze', '미로 빠져나가기', g(ART.crossing.pond.hero, -4, 28, 0.95), [[1, '쉬움'], [2, '보통'], [3, '어려움']]],
  ['mirror', '쌍둥이 꽃밭', g(ART.mirror.garden.kinds[0], 0, 42, 1.05), [[0, '자유'], [2, '2줄'], [3, '3줄'], [4, '넓게']]],
  ['cards', '짝꿍 카드', g(ART.petals, 0, 0, 1), [[12, '12장'], [16, '16장'], [20, '20장'], [24, '24장']]],
  ['seek', '숨은그림', g(card('herbs', 3, -42, -42, 84), 0, 0, 1), [[15, '15개'], [24, '24개'], [36, '36개'], [48, '48개']], () => `${ORDER.length}판 중 ${ORDER.indexOf(quest.get(ORDER.length).no) + 1}판째`],
  ['draw', '그림 그리기', g(ART.draw.crayons.slice(0, 3).map(([, q], i) => `<path d="M-13 30V-14L-5 -34H5L13 -14V30Z" fill="${q}" transform="translate(${(i - 1) * 32} 0)"/>`).join(''), 0, 4, 1), [[2, '밑선 진함'], [1, '흐림'], [0, '없음']]],
  ['market', '마트 놀이', g(ART.learn.goods.apple[2], 0, 2, 1), [[5, '2가지'], [10, '3가지'], [15, '4가지']]],
  ['blend', '글자 합치기', g(ART.learn.blend.meadow.vowel + '<text y="44" font-size="72" fill="#f6f8f0" text-anchor="middle">ㅏ</text>', 0, 6, 0.62), [[1, '모음만'], [2, '두 글자'], [3, '세 글자']]],
  ['sounds', '초성 찾기', g(ART.learn.letters.sky.body + '<text y="44" font-size="72" fill="#f6f8f0" text-anchor="middle">ㄱ</text>', 0, 2, 0.66), [[2, '2장'], [3, '3장'], [4, '4장']]],
  ['trace', '한붓그리기', g(line('M-30 26L-30 -6L0 -34L30 -6L30 26Z', '#c97f5f', 7) + [[-30, 26], [-30, -6], [0, -34], [30, -6], [30, 26]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="8" fill="#fbf7ea" stroke="#8a7462" stroke-width="3"/>`).join(''), 0, 2, 1), [[10, '점 10개'], [20, '점 20개'], [30, '갈림길']]],
  ['fishing', '바다 낚시', g(ART.fishing.cast.tang.art, -4, 0, 0.95), [[1, '아무나'], [2, '7마리'], [3, '9마리']]],
  ['dig', '공룡 발굴', g(ART.dig.dinos.trike.baby, -4, 34, 0.7), [[1, '뼈 5개'], [2, '7개'], [3, '9개']]],
  ['numbers', '숫자 친구', g(ART.learn.numbers.friends[2], 0, 48, 0.8), [[5, '5까지'], [9, '9까지']]],
  ['tangram', '칠교 놀이', g(ART.tangram.few['하트'].slots.map(([i, x, y, turn]) => `<polygon transform="translate(${x * 100} ${y * 100}) rotate(${turn * 45})" points="${ART.tangram.base[ART.tangram.kinds[i]].map((v) => v.map((n) => n * 100).join(' ')).join(' ')}" fill="${ART.tangram.colors[i]}"/>`).join(''), 0, 4, 74 / 100 / Math.max(ART.tangram.few['하트'].w, ART.tangram.few['하트'].h)), [[1, '쉬움'], [2, '보통'], [3, '어려움']]],
];
function panel() {
  let changed = false;
  html(`<h1>어른 설정</h1><button class="close" aria-label="닫기">✕</button>
    <div class="panel opt o1"><span>하루 놀이 시간</span><span class="step"><button class="less" aria-label="줄이기">−</button><span class="min"></span><button class="more" aria-label="늘리기">＋</button></span></div>
    <div class="panel opt o2"><span class="used"></span><button class="solid again">새로 시작</button></div>
    <div class="panel opt o3"><span>이름 부르기</span><input maxlength="10" placeholder="아이 이름" aria-label="아이 이름" autocomplete="off"><button class="switch" role="switch" data-sw="callName" aria-label="이름 부르기"></button></div>
    <div class="panel opt o4"><span>말소리</span><button class="switch" role="switch" data-sw="voice" aria-label="말소리"></button><span>배경음악</span><button class="switch" role="switch" data-sw="music" aria-label="배경음악"></button></div>
    <div class="panel rows">${ROWS.map(([id, label, icon, opts, more]) => `<div class="row">${icon}<b>${label}${more ? `<small>${more()}</small>` : ''}</b><div class="seg" role="group" aria-label="${label}">${opts.map(([v, t]) => `<button data-set="${id}" data-v="${v}">${t}</button>`).join('')}</div></div>`).join('')}</div>
    <div class="panel dexbar"><span></span><label class="join">놀이에도 <button class="switch" role="switch" data-sw="pals" aria-label="도감 친구들이 놀이에도 나오기"></button></label><button class="put"></button><button class="drop">빼기</button><input type="file" hidden></div>
    <p class="note"><span class="off">오프라인 준비를 확인하고 있어요.</span> 이름과 그림은 이 기기에만 저장돼요. 말소리와 숨은그림의 그림은 AI로 만들었어요.</p>`);
  const paint = () => {
    box.querySelectorAll('[data-set]').forEach((b) => b.setAttribute('aria-pressed', settings[b.dataset.set] === Number(b.dataset.v)));
    box.querySelectorAll('[data-sw]').forEach((b) => b.setAttribute('aria-checked', settings[b.dataset.sw]));
    $('.min').textContent = `${settings.minutes}분`;
    $('.used').textContent = `오늘 ${Math.floor(session.used / 60)}분 놀았어요`;
  };
  const save = () => { saveSettings(); paint(); };
  box.querySelectorAll('[data-set]').forEach((b) => { b.onclick = () => { settings[b.dataset.set] = Number(b.dataset.v); changed = true; save(); }; });
  box.querySelectorAll('[data-sw]').forEach((b) => { b.onclick = () => { settings[b.dataset.sw] = !settings[b.dataset.sw]; if (b.dataset.sw === 'callName') changed = true; save(); }; });
  $('.less').onclick = () => { settings.minutes = Math.max(5, settings.minutes - 5); save(); };
  $('.more').onclick = () => { settings.minutes = Math.min(60, settings.minutes + 5); save(); };
  // 따로 넣는 자료는 소스파일 하나에 모두 들어 있다. 무엇이 몇 개 들었는지 보여 준다
  const many = (all) => all.reduce((m, p) => { const name = p.title.replace(/ 도감$/, ''); return m.set(name, (m.get(name) ?? 0) + p.items.length); }, new Map()); // 이름이 같은 자료는 더해서 보여 준다
  const bar = (str) => {
    const all = inside();
    $('.dexbar span').textContent = str ?? ([...many(all)].map(([name, n]) => `${name} ${n}`).join(', ') || '소스파일');
    $('.put').textContent = all.length ? '바꾸기' : '소스파일 넣기';
    $('.drop').hidden = !all.length; $('.drop').textContent = '빼기'; $('.join').hidden = !hasPals();
  };
  const file = $('[type=file]');
  $('.put').onclick = () => file.click();
  file.onchange = async () => {
    const f = file.files[0];
    file.value = '';
    if (!f) return;
    bar('넣는 중이에요');
    const before = inside();
    let says;
    try { if (await keepSource(f)) says = '앱을 새로 고친 뒤 다시 넣어 주세요'; } catch (e) { says = e.message; } // 더 새로운 앱에서 쓰는 자료가 들어 있다
    const after = inside();
    if (after.length !== before.length || after.some((p, i) => p !== before[i])) changed = true;
    if ($('.dexbar')) bar(says);
  };
  $('.drop').onclick = async () => {
    if ($('.drop').textContent === '빼기') { $('.drop').textContent = '정말 빼기'; return; } // 두 번 눌러야 빠진다
    changed = true;
    try { await dropSource(); bar(); } catch { bar('빼지 못했어요'); }
  };
  bar();
  const name = $('input');
  name.value = settings.name;
  name.oninput = () => { settings.name = name.value.trim(); changed = true; saveSettings(); };
  $('.again').onclick = () => { session.reset(); close('home'); };
  $('.close').onclick = () => close(session.ended ? 'end' : changed ? 'home' : null);
  paint();
  offlineReady().then((ok) => { const n = $('.off'); if (n) n.textContent = ok ? '비행기 모드에서도 할 수 있어요.' : '오프라인 준비가 아직 안 됐어요. 인터넷에 연결한 채 한 번 더 열어 주세요.'; });
}
async function offlineReady() {
  try { return Boolean(navigator.serviceWorker?.controller) && Boolean(await caches.match('./js/art.js')); } catch { return false; }
}
