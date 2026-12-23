// 게임에서 들려주는 말. 음성은 미리 만들어 두므로(tools/voice.py) 말을 바꾸거나 더하면 음성도 다시 만들어야 한다.
// 함수는 이어서 읽을 말의 목록을 돌려준다. 목록의 한 칸이 음성 하나다.
import { ART } from './art.js';
import { COUNT, BEFORE, LETTER_NAMES, josa, sino, isVowel } from './korean.js';
import { stories, CROSSERS } from './stories.js';

export const SAY = {
  who: '누구 집일까? 살짝 보이는 조각이랑 문 옆 그림을 잘 봐.',
  turn: '조각을 톡 누르면 돌아가.',
  plant: '왼쪽 꽃밭이랑 똑같이 만들어 보자.', plantTall: '위쪽 꽃밭이랑 똑같이 만들어 보자.', decorate: '마음대로 꾸며 보자.',
  find: '아래 그림과 똑같은 것을 찾아보자.',
  names: '그림을 누르면 이름을 들려줄게.',
  total: '모두 몇일까?', totalGoods: '모두 몇 개일까?', together: '같이 세어 볼까?',
  thanks: '우와, 고마워!', closed: '손님이 모두 돌아갔어. 이제 가게 문을 닫자.',
  draw: '오늘은 무엇을 그려 볼까?', forks: '시작에서 출발해서 모든 길을 한 번씩만 지나가 봐.', stuck: '어? 막다른 길이네. 되돌아가서 다른 길로 가 볼까?',
  sleep: '해가 졌네. 친구들이 이제 자러 갈 시간이야. 우리도 이제 쉬자. 잘 자.',
};
const range = (n, f) => Array.from({ length: n }, (_, i) => f(i + 1));
/** from 다음부터 n개를 센다. */
export const counting = (n, from = 0) => range(n, (i) => COUNT[from + i]);
/** 4, 3 → 사 더하기 삼은 칠. 셋 이상을 더할 때는 조각을 이어 읽는다. */
export const adding = (...ns) => {
  const words = ns.map(sino), sum = sino(ns.reduce((a, b) => a + b)), last = josa(words.at(-1), '은', '는');
  return ns.length === 2 ? [`${words[0]} 더하기 ${last} ${sum}!`] : [...words.slice(0, -1).map((w) => `${w} 더하기`), last, `${sum}!`];
};
export const order = (wants) => wants.map(([id, n], i) => `${ART.learn.goods[id][0]} ${BEFORE[n]} ${ART.learn.goods[id][1]}${i < wants.length - 1 ? ',' : ' 주세요.'}`);
export const crossing = ({ who, home, tile }) => `${who}부터 깃발이 있는 ${home}까지 ${josa(tile, '을', '를')} 이어 줘.`;
export const dotsStart = (sky) => `${josa(sky.point, '을', '를')} 일부터 차례대로 이어 줘.`;
export const dotsMore = (n) => `${sino(n)}에서 이어 그려 봐.`;
export const dotsDone = (name, sky) => `우와! ${josa(name, '이', '가')} ${sky.woke}`;
export const forksDone = (name) => `우와! ${josa(name, '을', '를')} 한 번에 다 그렸어.`;
export const WAYS = ['왼쪽에서 오른쪽으로!', '위에서 아래로!', '점선을 따라서!'];
export const glyphName = (ch) => LETTER_NAMES[ch] ?? (sino(Number(ch)) || '영');
export const stroke = (ch, i, all) => (all === 1 ? `${josa(glyphName(ch), '은', '는')} 한 번에 써.` : `${glyphName(ch)}의 ${['첫', '두', '세', '네'][i]} 번째 획이야.`);
export const glyphDone = (ch) => {
  const name = glyphName(ch), done = `${josa(name, '을', '를')} 다 썼어!`;
  if (/\d/.test(ch)) return [done, ...(Number(ch) ? counting(Number(ch)) : ['영은 아무것도 없다는 뜻이야.'])];
  const [word] = ART.trace.samples[ch];
  return [done, isVowel(ch) ? `${word}의 첫 글자에 ${josa(name, '이', '가')} 있어.` : `${word}의 ${name}이야.`];
};

/** 음성으로 만들 말 전부. 갈래마다 말투가 다르다: story는 이야기와 반응, clear는 또박또박 읽는 배우는 소리. */
export function everyLine(layer) {
  const { learn, trace, homes, mirror, decks, hidden } = ART, told = [];
  const tell = (story) => { story(layer).forEach(([str]) => told.push(str.replaceAll('\n', ' '))); layer.replaceChildren(); };
  const each = (o, f) => Object.keys(o).forEach(f);
  each(homes, (n) => tell(stories.friends(n)));
  each(CROSSERS, (n) => tell(stories.stones(n)));
  each(mirror, (n) => { tell(stories.mirror(n, false, false)); tell(stories.mirror(n, false, true)); tell(stories.mirror(n, true)); });
  each(decks, (n) => tell(stories.cards(n)));
  each(hidden, (n) => tell(stories.hidden(n)));
  each(learn.numbers.looks, (n) => tell(stories.numbers(n)));
  each(learn.shops, (n) => tell(stories.market(n, [])));
  each(learn.blend, (n) => tell(stories.blend(n)));
  each(learn.letters, (n) => tell(stories.sounds(n)));
  each(trace.skies, (n) => ['picture', 'hangul', 'number'].forEach((m) => { tell(stories.trace(n, m, false)); tell(stories.trace(n, m, true)); }));
  const skies = Object.values(trace.skies), words = [learn.words, learn.longWords, learn.blendWords, learn.blendLong].flatMap(Object.keys);
  const story = [...told, ...Object.values(SAY), ...Object.values(CROSSERS).map(crossing), ...skies.map(dotsStart),
    ...Object.keys(trace.pictures).flatMap((p) => skies.map((s) => dotsDone(p, s))), ...Object.keys(trace.shapes).map(forksDone)];
  const clear = [...COUNT.slice(1), ...range(20, sino), ...range(20, dotsMore), ...Object.values(LETTER_NAMES), ...Object.values(ART.itemNames),
    ...Object.values(learn.goods).map((g) => g[0]), ...words, ...words.flatMap((w) => [...w]), ...WAYS,
    ...Object.entries(trace.strokes).flatMap(([ch, s]) => [...s.map((_, i) => stroke(ch, i, s.length)), ...glyphDone(ch)]),
    ...range(10, (a) => range(10, (b) => adding(a, b))).flat(2), ...range(5, (a) => adding(a, 1, 1).slice(0, 1)).flat(), ...range(5, (a) => adding(1, 1, a)[2]), ...range(20, (n) => `${sino(n)}!`),
    ...Object.keys(learn.goods).flatMap((id) => range(5, (n) => order([[id, n], [id, n]])).flat())];
  return { story: [...new Set(story)], clear: [...new Set(clear)].filter((s) => !story.includes(s)) };
}
