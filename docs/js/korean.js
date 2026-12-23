// 우리말로 세고 읽기, 글자 나누기
export const COUNT = ['', '하나', '둘', '셋', '넷', '다섯', '여섯', '일곱', '여덟', '아홉', '열', '열하나', '열둘', '열셋', '열넷', '열다섯', '열여섯', '열일곱', '열여덟', '열아홉', '스물'];
export const BEFORE = ['', '한', '두', '세', '네', '다섯', '여섯', '일곱', '여덟', '아홉', '열'];
const DIGIT = ['', '일', '이', '삼', '사', '오', '육', '칠', '팔', '구'];
export const sino = (n) => (n >= 10 ? (n >= 20 ? DIGIT[Math.floor(n / 10)] : '') + '십' : '') + DIGIT[n % 10];
const batchim = (s) => (s.charCodeAt(s.length - 1) - 0xac00) % 28 > 0;
/** 오리, 이/가 → "오리가" */
export const josa = (word, withBatchim, without) => word + (batchim(word) ? withBatchim : without);
/** 4, 3 → "사 더하기 삼은 칠" */
export const sentence = (...ns) => `${josa(ns.map(sino).join(' 더하기 '), '은', '는')} ${sino(ns.reduce((a, b) => a + b))}`;

const INITIALS = [...'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'], VOWELS = [...'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'];
export const initial = (s) => INITIALS[Math.floor((s.charCodeAt(0) - 0xac00) / 588)];
export const vowel = (s) => VOWELS[Math.floor(((s.charCodeAt(0) - 0xac00) % 588) / 28)];
export const LETTER_NAMES = {
  ㄱ: '기역', ㄴ: '니은', ㄷ: '디귿', ㄹ: '리을', ㅁ: '미음', ㅂ: '비읍', ㅅ: '시옷', ㅇ: '이응', ㅈ: '지읒', ㅊ: '치읓', ㅋ: '키읔', ㅌ: '티읕', ㅍ: '피읖', ㅎ: '히읗',
  ㅏ: '아', ㅐ: '애', ㅑ: '야', ㅓ: '어', ㅕ: '여', ㅗ: '오', ㅛ: '요', ㅜ: '우', ㅠ: '유', ㅡ: '으', ㅣ: '이',
};
export const isVowel = (ch) => VOWELS.includes(ch);
export const BASIC_CONSONANTS = [...'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'], BASIC_VOWELS = [...'ㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ'];
