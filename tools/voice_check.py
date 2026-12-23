#!/usr/bin/env python3
"""만든 음성을 받아쓰게 해서 원래 말과 견준다. 다르게 들린 말만 보여 준다.
준비: pip install faster-whisper soundfile, ffmpeg / 사용법: python3 tools/voice_check.py [말에 들어간 글자 ...]"""
import difflib, random, re, subprocess, sys, time, unicodedata
import numpy as np
from voice import load, sounding

RATE = 16000
BEFORE = dict(zip('12345', '한 두 세 네 다섯'.split()))
DIGITS = dict(zip('0123456789', '영일이삼사오육칠팔구'))


def sound(mp3):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'], input=mp3, capture_output=True, check=True).stdout
    return np.frombuffer(raw, 'float32')


def number(m):
    n = int(m[0])
    return DIGITS[m[0]] if n < 10 else ('' if n < 20 else DIGITS[m[0][0]]) + '십' + (DIGITS[m[0][1]] if n % 10 else '') if n < 100 else m[0]


def plain(s):
    s = re.sub(r'(\d+)(?= ?(?:개|마리|병|송이|권|자루|번째))', lambda m: BEFORE.get(m[1], m[1]), s.replace('+', '더하기'))
    return re.sub('[^가-힣]', '', re.sub(r'\d+', number, s))


def groups(items, limit=24):
    """받아쓰기는 30초씩 하므로 짧은 말은 여러 개를 이어 붙인다"""
    now, size = [], 0
    for line, w in items:
        n = len(w) / RATE + 0.6
        if now and size + n > limit: yield now; now, size = [], 0
        now.append((line, w)); size += n
    if now: yield now


def ear(s):
    """소리가 같은 말은 같게 본다: 낱자로 풀고 ㅐ와 ㅔ, 어떡해와 어떻게를 하나로"""
    s = plain(sounding(s))
    for a, b in (('어떡해', '어떠케'), ('어떻게', '어떠케'), ('돼', '되'), ('왠', '웬')): s = s.replace(a, b)
    s = unicodedata.normalize('NFD', s)
    for a, b in (('\u1162', '\u1166'), ('\u1164', '\u1168'), ('\u116b', '\u1170')): s = s.replace(a, b)
    return s


def main():
    from faster_whisper import WhisperModel
    model = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', cpu_threads=4)
    def write(waves):
        x = np.concatenate([np.r_[w, np.zeros(int(RATE * 0.6), 'float32')] for w in waves])
        return ''.join(s.text for s in model.transcribe(x, language='ko', beam_size=1, condition_on_previous_text=False, temperature=0)[0])
    def doubtful(items, limit):
        bad = []
        for g in groups(items, limit):
            want, got = ear(' '.join(k for k, _ in g)), ear(write([w for _, w in g]))
            hit = [False] * len(want)  # 어느 말에서 어긋났는지 찾는다
            for a, _, n in difflib.SequenceMatcher(None, want, got, autojunk=False).get_matching_blocks(): hit[a:a + n] = [True] * n
            at = 0
            for k, w in g:
                n = len(ear(k))
                if sum(hit[at:at + n]) < 0.9 * n: bad.append((k, w))
                at += n
        return bad
    left = [(k, sound(v)) for k, v in load().items() if not sys.argv[1:] or any(a in k for a in sys.argv[1:])]
    total = len(left)
    for limit in (24, 12):  # 옆 말에 끌려 잘못 받아쓰기도 하므로, 어긋난 말만 다르게 묶어 한 번 더 듣는다
        t = time.time(); left = doubtful(left, limit)
        print(f'{total}개 가운데 다시 들어 볼 말 {len(left)}개 ({time.time() - t:.0f}초)', flush=True)
        print(' / '.join(k for k, _ in left), flush=True)
        random.Random(1).shuffle(left)
    for k, w in left:
        got = write([w])
        if ear(got) != ear(k): print(f'{k}\t→ {got.strip()}', flush=True)
    print('끝', flush=True)


if __name__ == '__main__': main()
