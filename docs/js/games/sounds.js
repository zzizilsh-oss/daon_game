// 초성 찾기: 그림의 이름을 떠올리고 글자마다 첫소리 친구를 넣는다.
import { ART } from '../art.js';
import { el, put, wiggle, wait, onTap, shuffle, settings, sound, say, line, text, nextTheme, backdrop, either, seat, settle as slide, local, view } from '../core.js';
import { chrome, playRounds, fitted } from '../ui.js';
import { SAY } from '../lines.js';
import { stories } from '../stories.js';
import { initial, BASIC_CONSONANTS, LETTER_NAMES } from '../korean.js';
import { palWords, nameOf } from '../pals.js';
import { letterFriend, letterTray, helpAt } from '../trays.js';

/** 카드에 쓸 낱말과 글자 친구. 최근에 나온 낱말은 한 바퀴 돌 때까지 다시 나오지 않는다. */
export function makeRound(count) {
  // 도감 친구들이 있으면 몇 장은 그 친구들의 이름이다. 원래 낱말도 늘 섞는다
  const { words, longWords } = ART.learn, friends = palWords(Math.max(1, Math.floor(count / 2) + (count === 3 ? 1 : 0))) ?? [], chosen = friends.map((f) => f.word);
  while (chosen.length < count) {
    const long = count === 4 && chosen.filter((w) => w.length === 3).length < 2;
    const w = long ? nextTheme('sounds-long', longWords) : nextTheme('sounds-word', words);
    if (!chosen.includes(w)) chosen.push(w);
  }
  const need = [...new Set(chosen.flatMap((w) => [...w].slice(0, friends.find((f) => f.word === w)?.given ? -1 : undefined).map(initial)))];
  const size = Math.max({ 2: 6, 3: 8, 4: 10 }[count], need.length + 2);
  const extra = shuffle(BASIC_CONSONANTS.filter((ch) => !need.includes(ch))).slice(0, size - need.length);
  return { friends, words: shuffle(chosen), letters: shuffle([...need, ...extra]) };
}

export function start(root) {
  const name = nextTheme('sounds', ART.learn.letters), look = ART.learn.letters[name];
  playRounds(root, 3, (layer, round) => new Promise((done) => {
    const count = settings.sounds, { words, letters, friends } = makeRound(count);
    backdrop(layer, look.bg, { ky: 1.53 });
    chrome(layer, { line: look.line });
    const wide = count === 4 ? 244 : 300, gap = count === 4 ? 266 : 354;
    // 세로에서는 카드가 옆으로 길어져 위아래로 놓인다: 왼쪽에 그림, 오른쪽에 글자 자리
    const [tallH, pitch, artK] = { 2: [310, 350, 2.1], 3: [234, 252, 1.7], 4: [180, 194, 1.3] }[count];
    const slots = [];
    words.forEach((word, i) => {
      const x = 566.5 + (i - (count - 1) / 2) * gap, half = wide / 2;
      const card = seat(el('g', {}, layer), (t) => (t ? [372, 500 + (i - (count - 1) / 2) * pitch] : [x, 0]));
      either(card, `<rect x="${-half}" y="126" width="${wide}" height="456" rx="34" fill="${look.edge}"/><rect x="${-half}" y="118" width="${wide}" height="456" rx="34" fill="#fbf7ea"/><rect x="${24 - half}" y="142" width="${wide - 48}" height="232" rx="24" fill="#e6ebe0"/>`,
        `<rect x="-332" y="${8 - tallH / 2}" width="664" height="${tallH}" rx="34" fill="${look.edge}"/><rect x="-332" y="${-tallH / 2}" width="664" height="${tallH}" rx="34" fill="#fbf7ea"/><rect x="-312" y="${20 - tallH / 2}" width="250" height="${tallH - 40}" rx="24" fill="#e6ebe0"/>`);
      const friend = friends.find((f) => f.word === word), name = friend ? nameOf(friend.pal) : [word];
      const art = put(card, friend?.art ?? ART.learn.words[word] ?? ART.learn.longWords[word]), fit = fitted(art);
      seat(art, (t) => (t ? fit([-187, 0, artK], 250, tallH - 40) : fit([0, 258, count === 4 ? 1.75 : 2.1], wide - 48, 232)));
      card.dataset.word = word;
      onTap(card, () => { wiggle(art, 3); say(...name); });
      const step = word.length === 3 ? 74 : count === 4 ? 100 : 122, k = word.length === 3 ? 0.62 : count === 4 ? 0.78 : 0.86;
      const mine = [...word].map((syllable, j) => {
        const mid = j - (word.length - 1) / 2, sx = mid * step, tallStep = word.length === 3 ? 122 : 170;
        const spot = (t) => (t ? [135 + mid * tallStep, -tallH * 0.11, word.length === 3 ? 0.76 : count === 4 ? 0.82 : 1.05] : [sx, 456, k]);
        const under = (t) => (t ? [135 + mid * tallStep, tallH * 0.35] : [sx, 544]);
        const hole = put(card, `<rect x="-58" y="-64" width="116" height="128" fill="transparent"/><rect x="-52" y="-58" width="104" height="116" rx="28" fill="none" stroke="${look.slot}" stroke-width="5" stroke-dasharray="2 12" stroke-linecap="round"/>`);
        seat(hole, spot).dataset.hole = initial(syllable);
        onTap(hole, () => { sound.soft(); wiggle(hole, 5); say(LETTER_NAMES[initial(syllable)]); }); // 빈칸은 그 자리의 자음을, 카드의 나머지는 낱말을 읽는다
        const mark = seat(put(card, '<circle r="7" fill="none" stroke="#b9c0b4" stroke-width="3"/>'), under);
        return { syllable, told: !friend ? [syllable] : friend.pal.parts ? [`${friend.pal.own}:${friend.pal.i}:parts:${j}`] : [], name, want: initial(syllable), card, hole, mark, spot, under, full: false, reach: (t) => (t ? tallStep : step) / 2 + 14 };
      });
      mine.forEach((s) => { s.word = word; s.mates = mine; });
      if (friend?.given) { // 이름마다 똑같은 끝 글자는 미리 채워 둔다
        const s = mine.at(-1);
        s.full = true; s.hole.remove(); s.mark.remove();
        seat(letterFriend(card, look.body, s.want, 0, 0, 1), s.spot);
        text(seat(put(card, ''), s.under), s.syllable, 0, 14, 40);
      }
      slots.push(...mine);
    });

    const friend = letterTray(layer, letters, () => look.body, look.tray, (ch, p) => {
      const t = view.tall, high = t ? Math.min(105, tallH / 2) : 105, off = (q) => { const at = local(q.card, p), [x, y] = q.spot(t); return { x: Math.abs(at.x - x), y: Math.abs(at.y - y) }; };
      const s = slots.filter((q) => !q.full && off(q).x < q.reach(t) && off(q).y < high).sort((a, b) => off(a).x - off(b).x)[0];
      if (s?.want !== ch) { if (s) helpAt(s, friend); return false; }
      s.full = true;
      settle(s, ch, p);
      return true;
    });
    async function settle(s, ch, p) {
      const at = local(s.card, p), n = letterFriend(s.card, look.body, ch, at.x, at.y, 0.8);
      s.hole.remove(); s.mark.remove();
      const whole = s.mates.every((q) => q.full), last = slots.every((q) => q.full);
      sound.good(); say(...s.told, ...(whole ? s.name : []));
      text(seat(put(s.card, ''), s.under), s.syllable, 0, 14, 40);
      await slide(n, 220, s.spot);
      if (whole) seat(put(s.card, `<circle r="24" fill="#7f9f7f"/>${line('M-11 0l8 8l15 -17', '#fffaf0', 6)}`), (t) => (t ? [304, 28 - tallH / 2] : [wide / 2 - 28, 146]));
      if (last) { await wait(layer, 900); done(); }
    }
    if (round === 0) say(SAY.names);
  }), stories.sounds(name));
}
