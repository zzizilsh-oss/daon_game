#!/usr/bin/env python3
"""게임에서 하는 말을 음성으로 만들어 docs/voice.mp3 한 파일과 docs/js/voice.js 차례표에 넣는다.
준비: pip install supertonic soundfile playwright pytest, ffmpeg, 크롬
사용법: python3 tools/voice.py            새로 생긴 말만 만들고, 이제 쓰지 않는 말은 뺀다
        python3 tools/voice.py --redo 나비 우와   이 말이 들어간 음성을 다시 만든다 (다시 만들 때마다 조금씩 다르게 나온다)
끝나면 tools/voice_check.py로 발음을 확인하고 tools/build.py를 실행한다."""
import argparse, concurrent.futures as cf, json, os, pathlib, random, re, subprocess, sys, tempfile, zlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
PACK, INDEX = ROOT / 'docs/voice.mp3', ROOT / 'docs/js/voice.js'
VOICE, RATE, LEVEL, STEPS = 'F1', 44100, 0.1, 10
HEAD = '// tools/voice.py가 만든 파일입니다. 직접 고치지 마세요. 말: [voice.mp3 안의 시작, 크기]\nexport const VOICE = '


def every_line():
    """앱을 열어 들려줄 말을 모두 받는다"""
    sys.path.insert(0, str(ROOT / 'tests'))
    from conftest import Server
    from playwright.sync_api import sync_playwright
    s = Server()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome')); page = b.new_page(); page.goto(s.url)
            return page.evaluate("async () => { const m = await import('./js/lines.js'), c = await import('./js/core.js'); return m.everyLine(c.el('g', {}, c.stage)); }")
    finally: s.stop()


# ---------- 말투 ----------
# 목소리에 감정을 직접 지시할 수 없어서, 말을 마디로 나누고 마디마다 빠르기와 쉼을 다르게 준다.
MOODS = [('어머|빨리빨리|비에 흠뻑|꽁꽁', 1.13), ('앗|이런|어떡해', 1.07), ('우와|짠', 0.98), ('해가 졌네|친구들이 이제 자러', 0.82), ('우리도 이제 쉬자|잘 자', 0.76)]


# 자음 이름은 글자대로 읽히면 틀리기 쉬워 표준 발음법 제16항대로 소리 나는 글자로 바꿔 준다: 치읓이야 → 치으시야
NAMES = dict(디귿=('디귿', '디그', 's'), 지읒=('지읃', '지으', 's'), 치읓=('치읃', '치으', 's'), 키읔=('키윽', '키으', 'k'), 티읕=('티읃', '티으', 's'), 피읖=('피읍', '피으', 'p'), 히읗=('히읃', '히으', 's'))
LINKS = dict(s=dict(이야='시야', 을='슬', 은='슨', 의='세', 이='시'), k=dict(이야='기야', 을='글', 은='근', 의='게', 이='기'), p=dict(이야='비야', 을='블', 은='븐', 의='베', 이='비'))


def sounding(line):
    for name, (alone, stem, end) in NAMES.items():
        for tail, link in LINKS[end].items(): line = line.replace(name + tail, stem + link)
        line = line.replace(name, alone)
    return line


def acting(line, kind):
    """말 하나를 (마디, 빠르기, 뒤의 쉼) 목록으로 나눈다"""
    if kind == 'clear': return [(s, 0.92 if ' ' in line else 0.84, 0.22) for s in re.split(r'(?<=[.?!]) ', line)]
    parts = re.split(r'(?<=[.?]) |(?<=[^,] )(?=어머|앗!|이런,|어떡해,|짠!|어\? )|(?<=휘이익!) |(?<=[가-힣]{4}!) ', line)
    out = []
    for s in filter(None, (x.strip() for x in parts)):
        speed = next((v for k, v in MOODS if re.match(k, s)), 0.95)
        if s == '어?': speed = 0.9
        elif out and out[-1][0] == '어?': speed = 1.05  # 멈칫하고 놀란 다음 말은 조금 빠르게
        out.append((s, speed, 0.45 if speed < 0.85 else 0.22))
    return out


_tts = None
def make(job):
    global _tts
    line, kind, take, folder = job
    import numpy as np, soundfile as sf
    if _tts is None:
        from supertonic import TTS
        _tts = TTS(auto_download=True, intra_op_num_threads=1, inter_op_num_threads=1)
    seed = zlib.crc32(line.encode()) + take
    np.random.seed(seed % 2**32); random.seed(seed)
    style, out = _tts.get_voice_style(VOICE), []
    for text, speed, rest in acting(sounding(line), kind):
        text = text if text[-1] in '.?!,' else text + '.'
        w = _tts.synthesize(text, voice_style=style, lang='ko', speed=speed, total_steps=STEPS)[0][0]
        loud = np.nonzero(np.abs(w) > 0.012)[0]
        w = w[max(0, loud[0] - 900):loud[-1] + 3000]
        w = w * (LEVEL / np.sqrt((w[np.abs(w) > 0.01] ** 2).mean()))
        w[:200] *= np.linspace(0, 1, 200); w[-1500:] *= np.linspace(1, 0, 1500)
        out += [np.clip(w, -0.97, 0.97), np.zeros(int(RATE * rest))]
    wav = pathlib.Path(folder) / f'{zlib.crc32(line.encode()):08x}.wav'
    sf.write(wav, np.concatenate(out[:-1]), RATE)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-ac', '1', '-ar', '24000', '-b:a', '48k', '-write_xing', '0', '-id3v2_version', '0', '-map_metadata', '-1', wav.with_suffix('.mp3')], check=True)
    return line, wav.with_suffix('.mp3').read_bytes()


def load():
    if not PACK.exists(): return {}
    table, data = json.loads(INDEX.read_text().split('VOICE = ')[1].rstrip(';\n')), PACK.read_bytes()
    return {k: data[a:a + n] for k, (a, n) in table.items()}


def save(clips):
    table, at = {}, 0
    for k, v in clips.items(): table[k] = [at, len(v)]; at += len(v)
    PACK.write_bytes(b''.join(clips.values()))
    INDEX.write_text(HEAD + json.dumps(table, ensure_ascii=False, separators=(',', ':')) + ';\n')


def main():
    a = argparse.ArgumentParser(); a.add_argument('--redo', nargs='*', default=[]); a.add_argument('--exact', action='store_true', help='--redo의 말과 똑같은 음성만'); a.add_argument('--take', type=int, default=0)
    a = a.parse_args()
    wanted, had = every_line(), load()
    kinds = {s: k for k, lines in wanted.items() for s in lines}
    again = {s for s in kinds if any(r == s if a.exact else r in s for r in a.redo)}
    todo = [s for s in kinds if s not in had or s in again]
    if todo:  # 모델은 한 번만 내려받는다. 여럿이 함께 받으면 서로 부딪힌다
        from supertonic import TTS
        TTS(auto_download=True)
    with tempfile.TemporaryDirectory() as folder, cf.ProcessPoolExecutor(os.cpu_count()) as pool:
        for i, (line, mp3) in enumerate(pool.map(make, [(s, kinds[s], a.take, folder) for s in todo], chunksize=4), 1):
            had[line] = mp3
            if i % 50 == 0: save({s: had[s] for s in kinds if s in had}); print(i, '/', len(todo), flush=True)
    save({s: had[s] for s in kinds})
    print('말', len(kinds), '| 새로 만든 것', len(todo), '| 크기', PACK.stat().st_size // 1024, 'KB')


if __name__ == '__main__': main()
