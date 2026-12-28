// 배경음악: 이 게임을 위해 새로 쓴 짧은 가락을 기기에서 바로 연주한다. 음악 파일이 없어 오프라인에서도 나온다.
// 가락은 '음계 자리:박' (0은 쉼표, 8은 한 옥타브 위 첫 음), 화음은 마디마다 바탕음의 음계 자리다.
export const TUNES = {
  dex: { root: 65, bpm: 70, beats: 3, wave: 'sine', strum: [0, 2, 4], chords: '1 6 4 5 1 4 5 1', melody: '5:2 3:1 6:2 5:1 4:1 6:1 8:1 5:3 3:2 5:1 6:2 4:1 2:1 3:1 2:1 1:3' },
  home: { root: 65, bpm: 66, beats: 4, wave: 'sine', strum: [0, 2, 4, 2], chords: '1 4 6 5 1 4 5 1', melody: '3:2 5:2 6:3 0:1 8:2 6:2 5:4 3:2 2:2 1:2 4:2 3:1 2:3 1:4' },
  friends: { root: 67, bpm: 88, beats: 4, wave: 'triangle', strum: [0, 4, 2, 4], chords: '1 1 4 5 1 6 5 1', melody: '1:1 3:1 5:1 3:1 5:2 3:2 6:1 4:1 6:1 8:1 5:4 1:1 3:1 5:1 6:1 8:2 6:2 5:1 4:1 2:2 1:4' },
  maze: { root: 62, bpm: 76, beats: 3, wave: 'sine', strum: [0, 2, 4], chords: '1 5 6 3 4 1 2 5 1 5 4 1', melody: '5:2 3:1 2:3 8:2 6:1 5:3 6:1 5:1 4:1 3:3 4:1 3:1 1:1 2:3 5:2 3:1 7:3 6:2 4:1 1:3' },
  mirror: { root: 72, bpm: 92, beats: 3, wave: 'sine', strum: [0, 4, 4], chords: '1 4 1 5 1 4 5 1', melody: '3:1 4:1 5:1 6:2 4:1 5:1 3:1 1:1 2:3 3:1 4:1 5:1 8:2 6:1 5:1 4:1 2:1 1:3' },
  cards: { root: 60, bpm: 80, beats: 4, wave: 'triangle', strum: [0, 2, 4, 2], chords: '1 6 4 5 3 6 4 1', melody: '5:3 3:1 6:2 5:2 4:1 5:1 6:2 5:4 7:3 5:1 8:2 6:2 4:1 3:1 2:2 1:4' },
  hidden: { root: 69, bpm: 72, beats: 4, wave: 'sine', minor: true, strum: [0, 4, 2, 4], chords: '1 7 6 7 1 4 5 1', melody: '1:1 0:1 3:1 0:1 4:2 2:2 3:1 0:1 1:1 0:1 2:4 5:1 0:1 3:1 0:1 6:2 4:2 5:1 4:1 2:2 1:4' },
  draw: { root: 64, bpm: 78, beats: 4, wave: 'triangle', strum: [0, 4, 2, 4], chords: '1 5 6 4 1 4 5 1', melody: '3:3 5:1 7:2 5:2 6:1 5:1 3:2 4:4 5:3 3:1 6:2 4:2 5:1 4:1 2:2 1:4' },
  blend: { root: 70, bpm: 88, beats: 3, wave: 'sine', strum: [0, 4, 2], chords: '1 3 4 1 2 1 5 1', melody: '1:2 3:1 5:2 3:1 6:1 5:1 4:1 5:3 4:2 2:1 5:2 3:1 2:1 3:1 2:1 1:3' },
  market: { root: 65, bpm: 92, beats: 4, wave: 'triangle', strum: [0, 4, 2, 4], chords: '1 4 1 5 1 4 5 1', melody: '1:1 5:1 3:1 5:1 6:2 5:2 4:1 6:1 5:1 3:1 2:4 3:1 5:1 8:1 5:1 6:2 4:2 3:1 2:1 5:2 1:4' },
  sounds: { root: 67, bpm: 80, beats: 3, wave: 'sine', strum: [0, 2, 4], chords: '1 1 4 5 1 6 5 1', melody: '5:1 6:1 5:1 3:3 4:1 5:1 4:1 2:3 3:1 4:1 5:1 8:2 6:1 5:1 4:1 2:1 1:3' },
  trace: { root: 63, bpm: 74, beats: 4, wave: 'sine', strum: [0, 4, 2, 4], chords: '1 6 4 5 6 1 5 1', melody: '5:2 3:2 6:1 5:1 3:2 4:2 6:2 5:4 8:2 6:2 5:1 3:1 4:2 2:2 3:2 1:4' },
  fishing: { root: 60, bpm: 84, beats: 3, wave: 'triangle', strum: [0, 4, 2], chords: '1 1 4 1 6 4 5 1', melody: '5:2 6:1 5:2 3:1 4:1 6:1 8:1 5:3 6:2 8:1 6:1 5:1 4:1 5:2 2:1 1:3' },
  dig: { root: 62, bpm: 80, beats: 4, wave: 'triangle', strum: [0, 4, 2, 4], chords: '1 1 4 5 1 4 5 1', melody: '1:1 2:1 3:2 5:2 3:2 6:1 5:1 3:2 2:4 1:1 2:1 3:2 6:2 5:2 3:1 2:1 5:2 1:4' },
  tangram: { root: 67, bpm: 72, beats: 4, wave: 'sine', strum: [0, 2, 4, 2], chords: '1 5 6 3 4 1 4 5', melody: '3:2 2:1 1:1 5:4 6:2 5:1 3:1 5:4 4:2 6:2 5:2 3:2 4:1 3:1 2:2 1:4' },
  numbers: { root: 64, bpm: 86, beats: 3, wave: 'triangle', strum: [0, 4, 2], chords: '1 6 4 5 1 6 5 1', melody: '3:1 5:1 8:1 6:2 5:1 6:1 5:1 4:1 2:3 3:1 5:1 8:1 6:2 8:1 5:1 4:1 2:1 1:3' },
  sleep: { root: 65, bpm: 58, beats: 3, wave: 'sine', strum: [0, 2, 4], chords: '1 4 1 5 1', melody: '5:2 3:1 6:2 4:1 5:1 3:1 1:1 2:3 1:3' },
};
const SCALE = { major: [0, 2, 4, 5, 7, 9, 11], minor: [0, 2, 3, 5, 7, 8, 10] };

function pluck(ctx, out, wave, midi, at, len, vol) {
  const o = ctx.createOscillator(), g = ctx.createGain();
  o.type = wave; o.frequency.value = 440 * 2 ** ((midi - 69) / 12);
  g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(vol, at + 0.04); g.gain.exponentialRampToValueAtTime(0.0001, at + len);
  o.connect(g).connect(out); o.start(at); o.stop(at + len + 0.05);
}
/** 한 바퀴를 연주하고 길이(초)를 돌려준다. */
export function perform(ctx, out, name, at) {
  const t = TUNES[name], beat = 60 / t.bpm, scale = SCALE[t.minor ? 'minor' : 'major'];
  const midi = (d) => t.root + scale[(d - 1) % 7] + 12 * Math.floor((d - 1) / 7);
  let b = 0;
  for (const n of t.melody.split(' ')) {
    const [d, len] = n.split(':').map(Number);
    if (d) pluck(ctx, out, t.wave, midi(d), at + b * beat, Math.max(len * beat * 1.3, 0.9), 0.05);
    b += len;
  }
  const bars = t.chords.split(' ').map(Number);
  bars.forEach((c, i) => t.strum.forEach((up, j) => pluck(ctx, out, 'sine', midi(c + up) - 24, at + (i * t.beats + j) * beat, beat * 2.2, j ? 0.028 : 0.042)));
  return bars.length * t.beats * beat;
}

let playing = null;
const REST = 2.5; // 바퀴 사이에 잠깐 조용해진다
export function stopMusic(fade = 0.8) {
  if (!playing) return;
  const { ctx, gain, timer } = playing;
  clearInterval(timer); playing = null;
  gain.gain.cancelScheduledValues(ctx.currentTime); gain.gain.setTargetAtTime(0, ctx.currentTime, fade / 3);
  setTimeout(() => gain.disconnect(), fade * 2000);
}
export function playMusic(ctx, name) {
  if (playing?.name === name && playing.ctx === ctx) return;
  stopMusic();
  if (!ctx || !TUNES[name]) return;
  const gain = ctx.createGain(); gain.connect(ctx.destination);
  let next = ctx.currentTime + 0.4;
  const step = () => { if (ctx.currentTime > next - 1.5) next = Math.max(next, ctx.currentTime + 0.1) + perform(ctx, gain, name, Math.max(next, ctx.currentTime + 0.1)) + REST; };
  playing = { ctx, name, gain, timer: name === 'sleep' ? 0 : setInterval(step, 500) };
  step();
}
/** 말소리가 나오는 동안 음악을 줄인다. */
export const duck = (on) => playing?.gain.gain.setTargetAtTime(on ? 0.25 : 1, playing.ctx.currentTime, 0.15);
export const nowPlaying = () => playing?.name ?? null;
