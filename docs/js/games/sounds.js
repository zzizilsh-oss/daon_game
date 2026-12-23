// 초성 찾기: 그림의 이름을 떠올리고 글자마다 첫소리 친구를 넣는다.
import { ART } from '../art.js';
import { put, el, move, glide, wiggle, wait, touchable, onTap, shuffle, settings, sound, say, line, text, nextTheme } from '../core.js';
import { chrome, playRounds } from '../ui.js';

const INITIALS = [...'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'];
const NAMES = { ㄱ: '기역', ㄴ: '니은', ㄷ: '디귿', ㄹ: '리을', ㅁ: '미음', ㅂ: '비읍', ㅅ: '시옷', ㅇ: '이응', ㅈ: '지읒', ㅊ: '치읓', ㅋ: '키읔', ㅌ: '티읕', ㅍ: '피읖', ㅎ: '히읗' };
export const initial = (syllable) => INITIALS[Math.floor((syllable.charCodeAt(0) - 0xac00) / 588)];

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
  const extra = shuffle(Object.keys(NAMES).filter((ch) => !need.includes(ch))).slice(0, size - need.length);
  return { words: shuffle(chosen), letters: shuffle([...need, ...extra]) };
}

export function start(root) {
  const look = ART.learn.letters[nextTheme('sounds', ART.learn.letters)];
  playRounds(root, 3, (layer, round) => new Promise((done) => {
    const count = settings.sounds, { words, letters } = makeRound(count);
    put(layer, look.bg);
    chrome(layer, { line: look.line });
    const friend = (parent, ch, x, y, k) => {
      const n = put(parent, look.body, x, y, k);
      text(n, ch, 0, 44, 72, '#f6f8f0');
      return n;
    };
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

    put(layer, `<rect x="76" y="630" width="981" height="100" rx="26" fill="${look.tray[0]}"/><rect x="76" y="622" width="981" height="100" rx="26" fill="${look.tray[1]}"/>`);
    const front = el('g', {}, layer);
    const pitch = Math.min(132, 950 / letters.length);
    letters.forEach((ch, i) => {
      const hx = 566.5 + (i - (letters.length - 1) / 2) * pitch, hy = 676, k = 0.62;
      const n = friend(front, ch, hx, hy, k);
      n.insertAdjacentHTML('afterbegin', `<rect x="${-pitch / 2 / k}" y="-74" width="${pitch / k}" height="150" fill="transparent"/>`);
      n.dataset.letter = ch;
      let free = true;
      touchable(n, {
        enabled: () => free,
        tap: () => { sound.soft(); say(NAMES[ch]); wiggle(n, 5); },
        start: () => { front.append(n); sound.soft(); },
        move: (p) => move(n, p.x, p.y - 18, 0.8),
        end: async (p, cancelled) => {
          free = false;
          const near = cancelled ? [] : slots.filter((s) => !s.full && Math.abs(p.x - s.x) < s.step / 2 + 14 && Math.abs(p.y - 18 - s.y) < 105).sort((a, b) => Math.abs(p.x - a.x) - Math.abs(p.x - b.x));
          const s = near[0];
          if (s?.want === ch) {
            s.full = true;
            settle(s, ch, p); // 글자 친구는 다시 쓸 수 있게 쟁반에 새로 나온다
            move(n, hx, hy, k);
          } else await glide(n, hx, hy, k, 450);
          free = true;
        },
      });
    });
    async function settle(s, ch, p) {
      const n = friend(s.card, ch, p.x - (s.x - s.sx), p.y - 18, 0.8);
      s.hole.remove(); s.mark.remove();
      const whole = s.mates.every((q) => q.full), last = slots.every((q) => q.full);
      sound.good(); say(whole ? `${s.syllable}. ${s.word}!` : s.syllable);
      text(s.card, s.syllable, s.sx, 558, 40);
      await glide(n, s.sx, s.y, s.k, 220);
      if (whole) put(s.card, `<circle r="24" fill="#7f9f7f"/>${line('M-11 0l8 8l15 -17', '#fffaf0', 6)}`, wide / 2 - 28, 146);
      if (last) { await wait(layer, 900); done(); }
    }
    if (round === 0) say('그림 이름을 말해 보고, 첫소리 친구를 찾아 주자. 그림을 누르면 이름을 들려줄게.');
  }));
}
