// 게임에서 들려주는 말. 음성은 미리 만들어 두므로(tools/voice.py) 말을 바꾸거나 더하면 음성도 다시 만들어야 한다.
// 함수는 이어서 읽을 말의 목록을 돌려준다. 목록의 한 칸이 음성 하나다.
import { ART } from './art.js';
import { SCENES, THINGS } from './boards.js';
import { COUNT, BEFORE, LETTER_NAMES, josa, sino, isVowel } from './korean.js';
import { stories, CROSSERS, VISIT, SAILORS, DIGGERS, TALES } from './stories.js';

export const SAY = {
  puzzle: '무엇을 맞춰 볼까?', bones: '흩어진 뼈를 끌어다 제자리에 맞춰 보자.', bonesTwo: '두 친구의 뼈가 섞였어! 누구 뼈인지 잘 보고 맞춰 보자.', picture: '조각을 끌어다 그림을 완성해 보자.', pictureDone: '우와, 그림이 완성됐어!',
  shine: '반짝이는 쪽으로 가 볼까?',
  plant: '왼쪽 꽃밭이랑 똑같이 만들어 보자.', plantTall: '위쪽 꽃밭이랑 똑같이 만들어 보자.', decorate: '마음대로 꾸며 보자.',
  find: '아래 그림과 똑같은 것을 찾아보자.', resume: '아까 찾던 그림이야. 이어서 찾아보자!',
  names: '그림을 누르면 이름을 들려줄게.',
  thanks: '우와, 고마워!', closed: '손님이 모두 돌아갔어. 이제 가게 문을 닫자.',
  draw: '오늘은 무엇을 그려 볼까?', forks: '시작에서 출발해서 모든 길을 한 번씩만 지나가 봐.', stuck: '어? 막다른 길이네. 되돌아가서 다른 길로 가 볼까?',
  how: '오늘은 어떻게 그려 볼까?', which: '누구를 만나 볼까?', page: '어떤 그림을 칠할까?', free: '무엇이든 마음대로 그려 봐.', paper: '어떤 종이에 그려 볼까?', beside: '친구들이 놀러 왔네! 옆에 무엇을 그려 줄까?', first: '크레용으로 먼저 그려 볼까?', wake: '이제 그림을 깨워 보자!', again: '아까 그리던 그림이야. 이어서 그려 보자.', awake: '우와! 네가 그린 그림이 모두 살아났어!',
  train: '빈칸에는 어떤 숫자가 탈까?', leave: '숫자가 모두 탔어. 기차가 출발한다!',
  fish: '그림에 있는 친구들을 찾아서 데려오자.', fishAny: '바다 친구들을 데려오자. 누구든지 좋아!', fishBack: '이 친구는 바다로 돌아가고 싶대.', fishDone: '우와, 다 모였다! 신나게 놀았으니까 이제 바다로 돌아가자. 안녕!',
  dig: '땅을 톡톡 두드려서 뼈를 찾아보자.', digEgg: '어, 알이다! 톡톡 두드려 볼까?', digEggs: '뼈를 다 찾았어! 이제 알도 찾아보자.', digLive: '아주 먼 옛날 땅에 살던 공룡이야.', digSea: '아주 먼 옛날 바다를 헤엄치던 친구야.', digSky: '아주 먼 옛날 하늘을 날던 친구야.', digBye: '만나서 반가웠어. 안녕!',
  tangramTurn: '톡 눌러서 돌려 볼까?',
  countUp: '블록을 하나씩 눌러서 세어 볼까?',
  last: '이번 판이 마지막이야.',
  sleep: '해가 졌네. 친구들이 이제 자러 갈 시간이야. 우리도 이제 쉬자. 잘 자.',
};
export const tangramStart = (name) => `${josa(name, '을', '를')} 만들어 보자.`;
export const tangramDone = (name) => `우와, ${name}!`;
/** 공룡과 함께 묻혀 있던 다른 화석 */
export const FOSSILS = { clam: '조개 화석이야.', leaf: '나뭇잎 화석이야.', cone: '솔방울 화석이야.' };
export const dinoFound = (name) => `우와, ${name}!`;
export const babyBorn = (name) => `아기 ${name}!`;
const range = (n, f) => Array.from({ length: n }, (_, i) => f(i + 1));
/** from 다음부터 n개를 센다. */
export const counting = (n, from = 0) => range(n, (i) => COUNT[from + i]);
export const order = (wants) => wants.map(([id, n], i) => `${ART.learn.goods[id][0]} ${BEFORE[n]} ${ART.learn.goods[id][1]}${i < wants.length - 1 ? ',' : ' 주세요.'}`);
export const mazeStart = ({ who, home }) => `${who}부터 깃발이 있는 ${home}까지 선을 그어 줘.`;
export const mazeDone = ({ who, home }) => `우와! ${josa(who, '이', '가')} ${home}에 도착했어!`;
export const dotsStart = (sky) => `${josa(sky.point, '을', '를')} 일부터 차례대로 이어 줘.`;
export const dotsMore = (n) => `${sino(n)}에서 이어 그려 봐.`;
/** 숫자 친구의 더하기와 빼기. 조각마다 음성을 만들어 이어 읽는다 */
export const plusAsk = (a, b) => [`${COUNT[a]}하고`, `${josa(COUNT[b], '이', '가')} 만나면`, '모두 몇 개일까?'];
export const minusAsk = (a, b) => [`${COUNT[a]}에서`, `${josa(COUNT[b], '이', '가')} 가면`, '몇 개 남을까?'];
export const plusDone = (n) => [`모두 ${BEFORE[n]} 개야!`];
export const minusDone = (n) => [n ? `${BEFORE[n]} 개 남았어!` : '하나도 안 남았어. 영이야!'];
/** 두 자리 숫자 쓰기: 십삼은 1부터, 이십은 2부터 */
export const TEENS = range(10, (i) => String(10 + i));
export const teenStart = (ch) => [`${josa(sino(Number(ch)), '을', '를')} 써 보자.`, `${sino(Number(ch[0]))}부터 먼저!`];
export const dotsDone = (name, sky) => `우와! ${josa(name, '이', '가')} ${sky.woke}`;
export const forksDone = (name) => `우와! ${josa(name, '을', '를')} 한 번에 다 그렸어.`;
export const copyStart = (name) => `${josa(name, '을', '를')} 잘 보고 똑같이 그려 봐.`;
export const copyDone = (name, place) => `우와! ${josa(name, '이', '가')} ${{ forest: '숲으로 놀러 나왔어!', farm: '농장으로 놀러 나왔어!', winter: '눈밭으로 놀러 나왔어!', sea: '바다에서 헤엄치네!' }[place]}`;
export const paintStart = (scene) => `${scene} 그림이야. 빈 곳을 모두 칠해 보자.`;
export const paintDone = (scene) => `우와! 네가 칠한 ${josa(scene, '이', '가')} 움직여!`;
export const WAYS = ['왼쪽에서 오른쪽으로!', '위에서 아래로!', '점선을 따라서!'];
export const glyphName = (ch) => LETTER_NAMES[ch] ?? (sino(Number(ch)) || '영');
export const stroke = (ch, i, all) => (all === 1 ? `${josa(glyphName(ch), '은', '는')} 한 번에 써.` : `${glyphName(ch)}의 ${['첫', '두', '세', '네'][i]} 번째 획이야.`);
export const glyphDone = (ch) => {
  const name = glyphName(ch), done = `${josa(name, '을', '를')} 다 썼어!`;
  if (ch.length > 1) return [done, `${josa(COUNT[Number(ch)], '이야', '야')}.`];
  if (/\d/.test(ch)) return [done, ...(Number(ch) ? counting(Number(ch)) : ['영은 아무것도 없다는 뜻이야.'])];
  const [word] = ART.trace.samples[ch];
  return [done, isVowel(ch) ? `${word}의 첫 글자에 ${josa(name, '이', '가')} 있어.` : `${word}의 ${name}이야.`];
};

/** 음성으로 만들 말 전부. 갈래마다 말투가 다르다: story는 이야기와 반응, clear는 또박또박 읽는 배우는 소리. */
/** 캐릭터 도감에서 숫자를 읽고 블록 수를 말한다 */
export const readNumber = (n) => (n ? [sino(n), COUNT[n]] : ['영']);
export const blocksIn = (n) => (n ? `블록이 ${n === 20 ? '스무' : `${n > 10 ? '열' : ''}${n === 10 ? '열' : BEFORE[n % 10]}`} 개야.` : '블록이 하나도 없어.');
/** 모양이 여럿인 숫자에서, 모양이 바뀌어도 수는 그대로라고 말한다 */
export const stillN = (n) => `변신! 모양이 달라져도 ${josa(COUNT[n], '이야', '야')}.`;
export function everyLine(layer) {
  const { learn, trace, draw, mirror, decks } = ART, told = [];
  const tell = (story) => { story(layer).forEach(([str]) => told.push(str.replaceAll('\n', ' '))); layer.replaceChildren(); };
  const each = (o, f) => Object.keys(o).forEach(f);
  ['bones', 'picture'].forEach((m) => tell(stories.puzzle(m)));
  each(CROSSERS, (n) => tell(stories.maze(n))); tell(stories.maze('pond', { hero: '', goal: '' }));
  each(mirror, (n) => { tell(stories.mirror(n, false, false)); tell(stories.mirror(n, false, true)); tell(stories.mirror(n, true)); [false, true].forEach((tall) => tell(stories.mirror(n, false, tall, {}))); });
  each(decks, (n) => tell(stories.cards(n)));
  SCENES.forEach((n) => tell(stories.hidden(n)));
  ['free', 'copy', 'paint'].forEach((m) => tell(stories.draw(m)));
  each(learn.shops, (n) => tell(stories.market(n, [])));
  each(learn.blend, (n) => tell(stories.blend(n)));
  each(learn.letters, (n) => tell(stories.sounds(n)));
  each(trace.skies, (n) => ['picture', 'hangul', 'number'].forEach((m) => { tell(stories.trace(n, m, false)); tell(stories.trace(n, m, true)); }));
  each(SAILORS, (n) => tell(stories.fishing(n)));
  each(DIGGERS, (n) => tell(stories.dig(n)));
  each(TALES, (n) => tell(stories.tangram(n)));
  each(learn.numbers.looks, (n) => tell(stories.numbers(n)));
  const skies = Object.values(trace.skies), words = [learn.words, learn.longWords, learn.blendWords, learn.blendLong].flatMap(Object.keys);
  const dinos = Object.values(ART.dig.dinos).map((d) => d.name);
  const tangrams = Object.keys({ ...ART.tangram.few, ...ART.tangram.shapes });
  const story = [...told, ...Object.values(SAY), ...range(9, plusDone).flat(), ...range(10, (n) => minusDone(n - 1)).flat(), ...tangrams.flatMap((n) => [tangramStart(n), tangramDone(n)]), ...Object.values(FOSSILS), ...dinos.map(dinoFound), ...Object.values(ART.dig.dinos).filter((d) => d.baby).map((d) => babyBorn(d.name)), ...[...Object.values(CROSSERS), VISIT].flatMap((c) => [mazeStart(c), mazeDone(c)]), ...skies.map(dotsStart),
    ...Object.keys(trace.pictures).flatMap((p) => skies.map((s) => dotsDone(p, s))), ...Object.keys(trace.shapes).map(forksDone), // 도감 친구는 이름을 따로 들려주고 '친구'라고 부른다
    ...skies.map((s) => dotsDone('친구', s)), copyStart('친구'), ...['forest', 'farm', 'winter'].map((p) => copyDone('친구', p)), paintStart('친구'), paintDone('친구'),
    ...Object.entries(draw.models).flatMap(([n, m]) => [copyStart(n), copyDone(n, m.place)]), ...Object.keys(draw.scenes).flatMap((n) => [paintStart(n), paintDone(n)])];
  const clear = [...COUNT.slice(1), ...range(21, (n) => [...readNumber(n - 1), blocksIn(n - 1)]).flat(), ...range(20, stillN), ...range(9, (n) => [...plusAsk(n, n), ...minusAsk(n, n)]).flat(), ...range(20, sino), ...range(20, dotsMore), ...Object.values(LETTER_NAMES), ...Object.values(THINGS).flat(),
    ...Object.values(learn.goods).map((g) => g[0]), ...words, ...words.flatMap((w) => [...w]), ...WAYS,
    ...Object.entries(trace.strokes).flatMap(([ch, s]) => [...s.map((_, i) => stroke(ch, i, s.length)), ...glyphDone(ch)]),
    ...TEENS.flatMap((ch) => [...teenStart(ch), ...glyphDone(ch)]), ...draw.crayons.map((q) => q[0]), ...Object.values(ART.fishing.cast).map((f) => f.name), ...dinos,
    ...Object.keys(learn.goods).flatMap((id) => range(5, (n) => order([[id, n], [id, n]])).flat())];
  return { story: [...new Set(story)], clear: [...new Set(clear)].filter((s) => !story.includes(s)) };
}
