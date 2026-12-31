// 글자 합치기: 자음 친구와 모음 친구가 한집에 들어가면 글자가 된다. 받침 없는 낱말만 쓴다.
import { ART } from '../art.js';
import { put, glide, wiggle, wait, onTap, shuffle, settings, sound, say, line, text, nextTheme, backdrop, seat, local } from '../core.js';
import { chrome, playRounds } from '../ui.js';
import { stories } from '../stories.js';
import { initial, vowel, isVowel, BASIC_CONSONANTS, BASIC_VOWELS, LETTER_NAMES } from '../korean.js';
import { letterFriend, letterHole, letterTray, helpAt } from '../trays.js';
import { letterPack, letterLook, hasLook } from '../letters.js';
import { palSpelling, palsBeside, portrait, nameOf } from '../pals.js';

/** 응원할 글자 둘: 그림이 있는 글자 가운데 낱말에 든 것부터 */
const cheerers = (word) => [...new Set([...[...word].flatMap((s) => [initial(s), vowel(s)]), ...shuffle([...BASIC_CONSONANTS])])].filter(hasLook).slice(0, 2);
/** 1은 모음만, 2는 두 글자 낱말, 3은 세 글자 낱말 */
export function makeWord(level, given) {
  const { blendWords, blendLong } = ART.learn;
  const word = given ?? (level === 3 ? nextTheme('blend-long', blendLong) : nextTheme('blend-word', blendWords));
  const fill = (need, all, size) => shuffle([...need, ...shuffle(all.filter((c) => !need.includes(c))).slice(0, Math.max(0, size - need.length))]);
  const c = [...new Set([...word].map(initial))], v = [...new Set([...word].map(vowel))];
  return { word, letters: [...(level === 1 ? [] : fill(c, BASIC_CONSONANTS, level === 3 ? 5 : 4)), ...fill(v, BASIC_VOWELS, level === 1 ? 6 : level === 3 ? 5 : 4)] };
}

export function start(root) {
  const place = nextTheme('blend', ART.learn.blend), look = ART.learn.blend[place];
  const bodyOf = (ch) => (isVowel(ch) ? look.vowel : look.consonant);
  const looks = Boolean(letterPack()); // 글자 그림을 넣은 기기에서는 이 놀이에 글자 친구들만 나온다. 그림이 없는 글자는 앱의 글자 친구다
  const guest = !looks && settings.blend < 3 ? palSpelling() : null; // 놀러 온 친구 가운데 쉬운 이름이 있으면 둘째 판의 낱말이 된다
  playRounds(root, 4, (layer, round) => new Promise((done) => {
    const pal = round === 1 ? guest : null, level = settings.blend, { word, letters } = makeWord(level, pal?.name), name = pal ? nameOf(pal) : [word];
    backdrop(layer, look.bg, { ky: 1.53 });
    chrome(layer, { line: look.line });
    const card = put(layer, '<rect x="-110.5" y="-72" width="221" height="156" rx="28" fill="#8a7462"/><rect x="-110.5" y="-78" width="221" height="156" rx="28" fill="#fbf7ea"/>');
    seat(card, (t) => (t ? [372, 220, 1.35] : [566.5, 182, 1]));
    // 그림 카드 양옆에서 응원한다. 글자 그림이 있으면 낱말에 든 글자 친구가 선다
    const cheers = looks ? cheerers(word).map((ch) => ({ draw: (n) => letterLook(n, ch, 0, -70, 118, 132), name: [LETTER_NAMES[ch]] })) : palsBeside('blend', 2, 128, 148, pal).map((p) => ({ draw: (n) => put(n, p.art), name: nameOf(p.pal) }));
    cheers.forEach((c, i) => {
      const n = seat(put(layer, ''), (t) => (t ? [i ? 636 : 108, 318, 1.1] : [i ? 756 : 377, 260, 0.96]));
      c.draw(n); n.dataset.role = 'cheer'; onTap(n, () => { sound.soft(); wiggle(n, 4); say(...c.name); });
    });
    const art = pal ? put(card, portrait(pal, 150, 136)) : put(card, ART.learn.blendWords[word] ?? ART.learn.blendLong[word], 0, 0, 1.5);
    card.dataset.word = word;
    onTap(card, () => { wiggle(art, 3); say(...name); });

    const slots = [];
    [...word].forEach((syllable, i) => {
      const x = 566.5 + (i - (word.length - 1) / 2) * (word.length === 3 ? 336 : 473);
      const house = put(layer, `<path d="M-164 372L0 ${word.length === 3 && i === 1 ? 300 : 288}L164 372Z" fill="${look.roofs[i]}"/><rect x="-146" y="366" width="292" height="222" rx="16" fill="#f1eadb"/>`);
      seat(house, (t) => (t ? (word.length === 3 ? [128 + i * 244, 270, 0.72] : [192 + i * 360, 140, 1.08]) : [x, 0, 1]));
      const flat = 'ㅗㅛㅜㅠㅡ'.includes(vowel(syllable)); // 가로 모음은 자음 아래에 앉는다
      const places = flat ? [[-62, 420, 0.7], [-62, 524, 0.7]] : [[-66, 452, 0.94], [64, 452, 0.94]];
      const mine = [initial(syllable), vowel(syllable)].map((want, j) => {
        const [sx, y, k] = places[j], s = { want, syllable, told: [LETTER_NAMES[want]], house, sx, y, k, flat, full: false };
        if (j === 0 && level === 1) { s.full = true; letterFriend(house, bodyOf(want), want, sx, y, k); } else {
          // 그림만 보고 낱말을 떠올리기는 어려워서, 빈칸에 글자를 흐리게 보여 주고 누르면 읽어 준다
          s.hole = letterHole(house, want, look.ink[j], sx, y, k); s.hint = s.hole.lastChild;
          onTap(s.hole, () => { sound.soft(); wiggle(s.hint, 5); say(LETTER_NAMES[want]); });
        }
        return s;
      });
      const dots = put(house, line('M-18 0h36', '#a9b0a0', 6, 'stroke-dasharray="1 11"'), flat ? 72 : 0, flat ? 480 : 556);
      mine.forEach((s) => { s.mates = mine; s.dots = dots; });
      slots.push(...mine);
    });

    // 집만 맞으면 자음은 자음 자리, 모음은 모음 자리로 알아서 들어간다
    const friend = letterTray(layer, letters, bodyOf, look.tray, (ch, p) => {
      const open = slots.filter((q) => { const at = local(q.house, p); return !q.full && Math.abs(at.x) < 160 && at.y > 300 && at.y < 610; });
      const s = open.find((q) => q.want === ch);
      if (s) settle(s, ch, p); else if (open.length) helpAt(open.find((q) => isVowel(q.want) === isVowel(ch)) ?? open[0], friend);
      return Boolean(s);
    });
    async function settle(s, ch, p) {
      s.full = true;
      s.hole.remove();
      const at = local(s.house, p), n = letterFriend(s.house, bodyOf(ch), ch, at.x, at.y, 0.8 / s.house.pos.k);
      const made = s.mates.every((q) => q.full), last = slots.every((q) => q.full);
      sound.good();
      if (made) { s.dots.remove(); say(...(pal ? pal.parts ? [`${pal.own}:${pal.i}:parts:${slots.filter((q, i) => i % 2 === 0).findIndex((q) => q.mates === s.mates)}`] : [] : [s.syllable]), ...(last ? name : [])); }
      await glide(n, s.sx, s.y, s.k, 220);
      if (made) text(s.house, s.syllable, s.flat ? 72 : 0, s.flat ? 508 : 574, s.flat ? 92 : 50);
      if (last) { await wait(layer, 1100); done(); }
    }
    say(...name);
  }), stories.blend(place));
}
