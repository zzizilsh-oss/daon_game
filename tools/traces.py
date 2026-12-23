"""한붓그리기: 따라 그릴 그림, 글자 획, 갈림길 도형, 바탕"""
import json, pathlib
from parts import *  # noqa: F403
from friends import *  # noqa: F403
from learning import WORDS, LONG_WORDS, BLEND_WORDS, BLEND_LONG, butterfly


# ---------- 그림 모드 ----------
def cup(): return rr(-26, -26, 46, 52, 10, '#86a3b3') + ln('M20 -12q20 0 18 14t-20 12', '#86a3b3', 7) + rr(-26, -12, 46, 6, 0, '#5f7c8c')


PICTURES = {
    '고래': whale(), '토끼': rabbit(), '곰': bear(), '오리': duck(), '개구리': frog(), '고양이': cat(), '펭귄': penguin(), '눈사람': snowman(), '거북이': turtle(), '물고기': clown(), '나비': butterfly(), '문어': octopus(),
    '모자': WORDS['모자'], '우산': WORDS['우산'], '딸기': strawberry(), '호박': pumpkin(), '우유': milk(), '별': star(), '사과': WORDS['사과'], '장갑': WORDS['장갑'], '왕관': crown(), '버섯': WORDS['버섯'], '버스': BLEND_WORDS['버스']}


def night():
    return (rr(0, 0, W, H, 0, '#46586f') + p('M0 0H1133V330Q700 420 0 300Z', '#3f5068') + ''.join(c(round(i * .618 % 1 * W), round(i * .377 % 1 * 560 + 20), 1.6 + i % 3 * .7, '#cfd6d8', 'opacity=".5"') for i in range(60))
            + p('M0 640Q300 590 620 640T1133 620V744H0Z', '#38485a'))


def beach(sea='#9fc0c4', foam='#f4efe0', sand='#e2d3b0', speck='#cfbd94'):
    return (rr(0, 0, W, H, 0, sand) + p('M0 0H1133V96Q960 130 780 104T400 116T0 100Z', sea) + ln('M0 100Q200 130 400 116T780 104T1133 96', foam, 9)
            + ''.join(el(round(i * .618 % 1 * W), round(170 + i * .377 % 1 * 540), 7, 3, speck) for i in range(46)))


def starpoint():
    return p('M' + 'L'.join(f'{math.cos(math.radians(-90 + 36 * i)) * (17 if i % 2 == 0 else 9):.1f} {math.sin(math.radians(-90 + 36 * i)) * (17 if i % 2 == 0 else 9):.1f}' for i in range(10)) + 'Z', 'currentColor', 'stroke="currentColor" stroke-width="4" stroke-linejoin="round"')


# 바탕마다: 그어진 선, 남은 길, 숫자, 점(그은 뒤/남은), 단추와 해 길의 색
SKIES = {
    'night': dict(bg=night(), ink='#f3d58c', dim='#93a3b5', num='#ece4d0', idle='#dfe3e0', dot=starpoint(), point='별', chrome=dict(fg='#dfe6e4', bg='#5b6e84', line='#7f91a5', sun='#f3d58c'), lost='밤하늘 그림들이 깜빡 잠들어서\n반짝이는 빛이 꺼져 버렸어.', woke='반짝반짝 깨어났어!'),
    'beach': dict(bg=beach(), ink='#c97f5f', dim='#b09a6e', num='#6b5842', idle='#fbf7ea', dot=c(0, 0, 14, 'currentColor') + c(0, 0, 14, 'none', 'stroke="#a58d66" stroke-width="3"'), point='조약돌', chrome=dict(fg='#5f7a68', bg='#e4ebe2', line='#8aa9ac', sun='#dfb878'), lost='모래밭에 그림을 그려 놨는데\n파도가 쏴아 지워 버렸어.', woke='모래밭에 돌아왔어!'),
    'snow': dict(bg=beach('#a9bdcb', '#f7f9f8', '#e3eaed', '#cfdade'), ink='#6f8fa8', dim='#9db0ba', num='#4f6675', idle='#ffffff', dot=c(0, 0, 14, 'currentColor') + c(0, 0, 14, 'none', 'stroke="#8ea6b3" stroke-width="3"'), point='눈덩이', chrome=dict(fg='#5f7a88', bg='#f1f5f5', line='#8aa3b2', sun='#dfb878'), lost='눈밭에 그림을 그려 놨는데\n눈이 펑펑 와서 덮어 버렸어.', woke='눈밭에 돌아왔어!'),
}

# ---------- 갈림길: 같은 길을 두 번 지나지 않고 모두 지날 수 있는 도형 ----------
# points: 꼭짓점, edges: 길, start: 시작할 수 있는 꼭짓점, fills: 다 그리면 칠할 면
SHAPES = {
    '집': dict(points=dict(a=(396, 590), b=(736, 590), c=(736, 340), d=(396, 340), e=(566, 170)), edges='ab bc cd da ac bd de ec', start='ab', fills=[('abcd', '#d9b98c'), ('dec', '#c98577')]),
    '편지 봉투': dict(points=dict(a=(346, 540), b=(786, 540), c=(786, 220), d=(346, 220), m=(566, 400)), edges='ab bc cd da dm mc', start='cd', fills=[('abcd', '#e8d9b8'), ('dmc', '#d3b98a')]),
    '물고기': dict(points=dict(a=(306, 370), t=(496, 220), b=(496, 520), x=(660, 370), u=(816, 250), v=(816, 490)), edges='at tx xu uv vx xb ba tb', start='tb', fills=[('atxb', '#d9975f'), ('xuv', '#cf8a56')]),
    '별': dict(points=dict(a=(566, 150), b=(702, 570), c=(346, 310), d=(786, 310), e=(430, 570)), edges='ab bc cd de ea', start='abcde', fills=[('abcde', '#dcb45f')]),
    '연': dict(points=dict(t=(566, 140), l=(396, 320), r=(736, 320), b=(566, 510), z=(666, 610)), edges='tl lb br rt tb bz', start='zt', fills=[('tlb', '#c5838a'), ('trb', '#8fa9b8')]),
    '리본': dict(points=dict(m=(566, 370), a=(346, 200), b=(346, 440), c=(786, 200), d=(786, 440), e=(446, 580), f=(686, 580)), edges='ma ab bm mc cd dm me ef fm', start='m', fills=[('mab', '#d79c86'), ('mcd', '#d79c86'), ('mef', '#c5838a')]),
    '보석': dict(points=dict(a=(406, 200), b=(726, 200), l=(306, 330), r=(826, 330), z=(566, 590)), edges='ab br rz zl la lr', start='lr', fills=[('abrl', '#c9dde3'), ('lrz', '#a9c6d2')]),
    '돛단배': dict(points=dict(t=(566, 140), k=(566, 440), s=(746, 440), l=(326, 440), a=(426, 590), b=(716, 590), r=(816, 440)), edges='tk ts lk ks sr rb ba al', start='ks', fills=[('tks', '#efe7d6'), ('lrba', '#a07a5c')]),
    '모래시계': dict(points=dict(a=(396, 170), b=(736, 170), m=(566, 370), c=(396, 580), d=(736, 580)), edges='ab bm mc cd dm ma', start='abcdm', fills=[('abm', '#e3c27a'), ('mcd', '#dcb45f')]),
}

# ---------- 글자 획: 0~100 상자 안의 길을 쓰는 순서대로 ----------
STROKES = {
    'ㄱ': ['M12 14H86V92'], 'ㄴ': ['M14 10V86H90'], 'ㄷ': ['M12 14H88', 'M14 14V86H90'], 'ㄹ': ['M12 10H86V48', 'M12 48H86', 'M14 48V90H90'], 'ㅁ': ['M14 12V88', 'M14 12H86V88', 'M14 88H86'],
    'ㅂ': ['M16 8V90', 'M84 8V90', 'M16 48H84', 'M16 90H84'], 'ㅅ': ['M52 8Q48 60 10 90', 'M50 44Q62 74 92 90'], 'ㅇ': ['M50 8A42 42 0 1 0 50.1 8'], 'ㅈ': ['M12 14H88Q70 66 10 90', 'M52 52Q66 78 92 90'],
    'ㅊ': ['M36 4H64', 'M12 26H88Q70 72 10 94', 'M52 60Q66 82 92 94'], 'ㅋ': ['M12 14H86V92', 'M12 52H86'], 'ㅌ': ['M12 10H88', 'M12 49H86', 'M14 10V88H90'], 'ㅍ': ['M10 14H90', 'M34 14V86', 'M66 14V86', 'M8 86H92'],
    'ㅎ': ['M36 4H64', 'M10 26H90', 'M50 40A28 28 0 1 0 50.1 40'],
    'ㅏ': ['M40 4V96', 'M40 50H80'], 'ㅑ': ['M40 4V96', 'M40 34H80', 'M40 64H80'], 'ㅓ': ['M20 50H60', 'M60 4V96'], 'ㅕ': ['M20 34H60', 'M20 64H60', 'M60 4V96'], 'ㅗ': ['M50 20V72', 'M6 72H94'], 'ㅛ': ['M32 20V72', 'M68 20V72', 'M6 72H94'],
    'ㅜ': ['M6 28H94', 'M50 28V84'], 'ㅠ': ['M6 28H94', 'M32 28V84', 'M68 28V84'], 'ㅡ': ['M6 50H94'], 'ㅣ': ['M50 4V96'],
    '0': ['M50 6C10 6 10 94 50 94S90 6 50 6'], '1': ['M50 6V94'], '2': ['M18 30C20 -6 84 0 80 34Q76 56 16 92H86'], '3': ['M20 18C40 -8 84 6 76 32Q70 48 44 48Q84 48 82 72C78 102 30 102 16 78'], '4': ['M56 6L12 64H90', 'M66 38V96'],
    '5': ['M26 10L22 46C50 32 84 42 82 68C80 100 34 100 16 80', 'M26 10H80'], '6': ['M68 6Q20 40 20 68C22 102 80 102 80 68C78 40 30 42 21 64'], '7': ['M14 12H84Q50 50 44 96'],
    '8': ['M76 22C64 -4 22 4 24 28C28 52 80 46 80 72C78 102 22 102 22 72C24 46 72 52 76 22'], '9': ['M80 28C74 -4 20 0 20 32C24 62 74 60 80 28L74 96'],
}


def ribbon(): return p('M0 0L-40 -26Q-46 0 -40 26Z', '#c5838a') + p('M0 0L40 -26Q46 0 40 26Z', '#c5838a') + p('M-4 6L-22 44L-8 38L2 10ZM4 6L22 44L8 38L-2 10Z', '#b06f77') + rr(-10, -12, 20, 24, 7, '#a5646c')
def yoyo(): return ln('M0 -46V-14', '#a9a08c', 3) + c(0, -46, 6, 'none', 'stroke="#a9a08c" stroke-width="3"') + c(0, 14, 29, '#8fa9b8') + c(0, 14, 18, '#dfe5e2') + c(0, 14, 7, '#c5838a')
def glass(): return p('M-26 -38H26L19 38Q18 42 12 42H-12Q-18 42 -19 38Z', '#c9dde3') + p('M-23 -8H23L19 36Q18 40 12 40H-12Q-18 40 -19 36Z', '#a5c5d1') + ln('M-14 -28L-10 28', '#eef5f6', 5)
def swing(): return ln('M-38 42L-26 -40H26L38 42', '#a07a5c', 7) + ln('M-13 -38V16M13 -38V16', '#8a8478', 3) + rr(-20, 14, 40, 9, 4, '#c5838a')


# 글자를 다 쓰면 보여 줄 낱말. 자음은 첫소리, 모음은 첫 글자 속 모음이다.
W_ = {**WORDS, **LONG_WORDS, **BLEND_WORDS, **BLEND_LONG, '컵': cup(), '리본': ribbon(), '요요': yoyo(), '유리컵': glass(), '그네': swing()}
SAMPLES = {'ㄱ': '고래', 'ㄴ': '나비', 'ㄷ': '도토리', 'ㄹ': '리본', 'ㅁ': '모자', 'ㅂ': '바나나', 'ㅅ': '사과', 'ㅇ': '오리', 'ㅈ': '조개', 'ㅊ': '치즈', 'ㅋ': '컵', 'ㅌ': '토마토', 'ㅍ': '포도', 'ㅎ': '호박',
           'ㅏ': '바지', 'ㅑ': '양말', 'ㅓ': '버섯', 'ㅕ': '여우', 'ㅗ': '포도', 'ㅛ': '요요', 'ㅜ': '우유', 'ㅠ': '유리컵', 'ㅡ': '그네', 'ㅣ': '치즈'}


def trace():
    lines = json.loads(pathlib.Path(__file__).with_name('outlines.json').read_text())
    return dict(skies=SKIES, shapes={n: {**s, 'edges': s['edges'].split()} for n, s in SHAPES.items()}, strokes=STROKES,
                pictures={n: dict(art=svg, **lines[n]) for n, svg in PICTURES.items()}, samples={ch: [w, W_[w]] for ch, w in SAMPLES.items()})
