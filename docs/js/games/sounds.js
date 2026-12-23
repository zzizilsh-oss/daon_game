// 초성 찾기: 그림의 이름을 떠올리고 글자마다 첫소리 친구를 넣는다.
import { ART } from '../art.js';
import { put, glide, wiggle, wait, onTap, shuffle, settings, sound, say, line, text, nextTheme } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { SAY } from '../lines.js';
import { stories } from '../stories.js';
import { initial, BASIC_CONSONANTS } from '../korean.js';
import { letterFriend, letterTray } from '../trays.js';

/** 카드에 쓸 낱말과 글자 친구. 최근에 나온 낱말은 한 바퀴 돌 때까지 다시 나오지 않는다. */
export function makeRound(count) {
  const { words, longWords } = ART.learn, chosen = [];
  while (chosen.length < count) {
    const long = count === 4 && chosen.length >= 2;
    const w = long ? nextTheme('sounds-long', longWords) : nextTheme('sounds-word', words);
    if (!chosen.includes(w)) chosen.push(w);
  }
  const need = [...new Set(chosen.flatMap((w) => [...w].map(initial)))];
  const size = Math.max({ 2: 6, 3: 8, 4: 10 }[count], need.length + 2);
  const extra = shuffle(BASIC_CONSONANTS.filter((ch) => !need.includes(ch))).slice(0, size - need.length);
  return { words: shuffle(chosen), letters: shuffle([...need, ...extra]) };
}

export function start(root) {
  const name = nextTheme('sounds', ART.learn.letters), look = ART.learn.letters[name];
  playRounds(root, 3, (layer, round) => new Promise((done) => {
    const count = settings.sounds, { words, letters } = makeRound(count);
    put(layer, look.bg);
    chrome(layer, { line: look.line });
    const wide = count === 4 ? 244 : 300, gap = count === 4 ? 266 : 354;
    const slots = [];
    words.forEach((word, i) => {
      const x = 566.5 + (i - (count - 1) / 2) * gap, half = wide / 2;
      const card = put(layer, `<rect x="${-half}" y="126" width="${wide}" height="456" rx="34" fill="${look.edge}"/><rect x="${-half}" y="118" width="${wide}" height="456" rx="34" fill="#fbf7ea"/><rect x="${24 - half}" y="142" width="${wide - 48}" height="232" rx="24" fill="#e6ebe0"/>`, x, 0);
      const art = put(card, (ART.learn.words[word] ?? ART.learn.longWords[word]), 0, 258, count === 4 ? 1.75 : 2.1);
      card.dataset.word = word;
      onTap(card, () => { wiggle(art, 3); say(word); });
      const step = word.length === 3 ? 74 : count === 4 ? 100 : 122, k = word.length === 3 ? 0.62 : count === 4 ? 0.78 : 0.86;
      const mine = [...word].map((syllable, j) => {
        const sx = (j - (word.length - 1) / 2) * step;
        const hole = put(card, `<rect x="-52" y="-58" width="104" height="116" rx="28" fill="none" stroke="${look.slot}" stroke-width="5" stroke-dasharray="2 12" stroke-linecap="round"/>`, sx, 456, k);
        const mark = put(card, '<circle r="7" fill="none" stroke="#b9c0b4" stroke-width="3"/>', sx, 544);
        return { syllable, want: initial(syllable), card, hole, mark, sx, x: x + sx, y: 456, k, full: false, step };
      });
      mine.forEach((s) => { s.word = word; s.mates = mine; });
      slots.push(...mine);
    });

    letterTray(layer, letters, () => look.body, look.tray, (ch, p) => {
      const s = slots.filter((q) => !q.full && Math.abs(p.x - q.x) < q.step / 2 + 14 && Math.abs(p.y - q.y) < 105).sort((a, b) => Math.abs(p.x - a.x) - Math.abs(p.x - b.x))[0];
      if (s?.want !== ch) return false;
      s.full = true;
      settle(s, ch, p);
      return true;
    });
    async function settle(s, ch, p) {
      const n = letterFriend(s.card, look.body, ch, p.x - (s.x - s.sx), p.y, 0.8);
      s.hole.remove(); s.mark.remove();
      const whole = s.mates.every((q) => q.full), last = slots.every((q) => q.full);
      sound.good(); say(s.syllable, ...(whole ? [s.word] : []));
      text(s.card, s.syllable, s.sx, 558, 40);
      await glide(n, s.sx, s.y, s.k, 220);
      if (whole) put(s.card, `<circle r="24" fill="#7f9f7f"/>${line('M-11 0l8 8l15 -17', '#fffaf0', 6)}`, wide / 2 - 28, 146);
      if (last) { await wait(layer, 900); done(); }
    }
    if (round === 0) say(SAY.names);
  }), stories.sounds(name));
}
