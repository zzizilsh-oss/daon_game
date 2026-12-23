#!/usr/bin/env python3
"""그림, 아이콘, 오프라인 목록을 만들어 docs/에 넣는다.  사용법: python3 tools/build.py [--icons]"""
import hashlib, json, math, pathlib, random, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from parts import *  # noqa: F403 (그림 부품)
from friends import *  # noqa: F403
from village import *  # noqa: F403
from learning import LEARN, butterfly
import drawing, themes, traces

SITE = pathlib.Path(__file__).resolve().parent.parent / 'docs'
FOOT = '#7b6653'


ANIMALS = dict(rabbit=rabbit, bear=bear, fox=fox, squirrel=squirrel, owl=owl, hedgehog=hedgehog, frog=frog, mouse=mouse)
LIKES = dict(rabbit=carrot, bear=honey, fox=grapes, squirrel=acorn, owl=moon, hedgehog=mush, frog=lily, mouse=cheese)


def dots(points, r): return ''.join(c(x, y, r, FOOT) for x, y in points)
def rays(points, w=4): return ''.join(ln(f'M0 5L{x} {y}', FOOT, w) for x, y in points)


FEET = dict(
    rabbit=el(-9, -6, 5, 13, FOOT) + el(9, -6, 5, 13, FOOT) + dots([(-5, 16), (5, 16)], 4.5),
    bear=el(0, 6, 15, 11, FOOT) + dots([(-15, -8), (-5, -13), (6, -13), (16, -8)], 4.5),
    fox=p('M0 0Q12 6 9 14Q0 18 -9 14Q-12 6 0 0Z', FOOT) + ''.join(el(x, y, 4, 6, FOOT) for x, y in ((-12, -2), (-5, -11), (5, -11), (12, -2))),
    squirrel=el(0, 6, 7, 8, FOOT) + dots([(-9, -5), (-3, -10), (4, -10), (10, -5)], 3),
    owl=ln('M0 16V-13M0 6L-13 -8M0 6L13 -8', FOOT, 5),
    hedgehog=c(0, 6, 6, FOOT) + rays([(-13, -4), (-7, -12), (0, -14), (7, -12), (13, -4)], 3.5),
    frog=rays([(-15, -8), (0, -13), (15, -8)], 5) + dots([(-15, -8), (0, -13), (15, -8), (0, 8)], 5.5),
    mouse=dots([(-9, -8), (0, -13), (9, -8)], 2.6) + c(0, 0, 4.5, FOOT) + ln('M0 6Q6 12 0 18', FOOT, 3))

ITEMS = {  # 숨은그림: 이름과 그림
    'fish': ('물고기', fish('#d79c86', '#a86f5c')), 'cup': ('컵', cup('#86a3b3', '#5f7c8c')), 'umbrella': ('우산', umb('#c5838a', '#9a5d65')),
    'key': ('열쇠', key('#d2aa5c', '#a5803a')), 'mitten': ('장갑', mitten('#8f93b8', '#666a90')), 'spoon': ('숟가락', spoon('#8d9893', '#6f7974')),
    'book': ('책', book()), 'sock': ('양말', sock()), 'candle': ('촛불', candle()), 'hat': ('모자', hat()), 'carrot': ('당근', carrot()),
    'bell': ('종', bell()), 'honey': ('꿀단지', honey()), 'star': ('별', star()), 'ball': ('공', ball()), 'clock': ('시계', clock()),
    'shell': ('조개', shell()), 'pencil': ('연필', pencil()), 'cheese': ('치즈', cheese()), 'crown': ('왕관', crown())}


# ---------- 배경 ----------
def forest():
    s = rr(0, 0, W, H, 0, '#a9bdbb') + p('M0 160Q240 96 560 128T1133 104V744H0Z', '#8fa9a4')
    for x, k in ((40, .6), (104, .78), (700, .6), (760, .76), (1096, .7)): s += fir(x, 176, k, '#7d9a94')
    s += p('M-10 640V330Q60 130 330 150Q520 164 580 150Q880 110 1040 190Q1133 240 1143 340V640Z', '#8a9f79') + ln('M20 330Q90 176 330 176M640 164Q900 140 1030 214', '#99ad87', 5)
    s += p('M0 566Q340 530 700 556T1133 548V744H0Z', '#7f976f')
    return s + ''.join(tuft(x, 712 + x % 3 * 8, '#6b825e') for x in (60, 280, 470, 660, 900, 1010, 1080))


def door(): return (p('M-76 4V-60Q-72 -146 0 -146Q72 -146 76 -60V4Z', '#6f8060') + p('M-62 0V-60Q-58 -132 0 -132Q58 -132 62 -60V0Z', '#4f4a3f') + el(0, 4, 86, 7, '#73875f'))
def quilt(): return p('M-62 0V-34Q0 -14 62 -34V0Z', '#a9826f') + ln('M-58 -26Q0 -6 58 -26', '#c4a18d', 4)
def sign(): return rr(18, -44, 7, 48, 2, '#7b695b') + rr(-2, -130, 46, 90, 9, '#e0d0ae')


def pond():
    s = rr(0, 0, W, H, 0, '#b9c3a0') + p('M0 120Q300 90 560 112T1133 100V0H0Z', '#a9b691')
    s += p('M196 104Q560 82 940 104Q1006 110 1002 190Q1018 350 1000 530Q996 602 926 602Q560 616 206 602Q132 598 134 530Q116 340 134 190Q134 112 196 104Z', '#d8cfb2')
    s += p('M206 116Q560 96 930 116Q988 122 986 196Q1002 350 984 524Q980 588 918 588Q560 602 214 588Q148 584 150 522Q132 340 150 196Q150 122 206 116Z', '#8fb0b0')
    return s + ''.join(tuft(x, y, '#8d9d74', 1.2) for x, y in ((40, 200), (76, 590), (1070, 160), (1092, 600)))


STONE = ['M-34 -3Q-32 -29 -3 -31Q32 -32 35 -3Q36 26 3 29Q-32 31 -34 -3Z', 'M-35 2Q-34 -27 0 -30Q34 -29 34 0Q32 29 -2 30Q-34 29 -35 2Z']
def stone(k): return p(STONE[k], '#789a9b', 'transform="translate(3 6)"') + p(STONE[k], '#b8b2a4') + p('M-23 -9Q-18 -24 4 -23Q16 -22 22 -16Q0 -18 -23 -9Z', '#cbc6b9')
def pad(flowered): return (p('M0 0L36 -10A38 35 0 1 1 26 -26Z', '#7a9a76') + ln('M0 0L-24 -12M0 0L-26 10M0 0L-4 26M0 0L-5 -26', '#8dab87', 2.3)
                           + (g(''.join(el(0, -12, 6, 12, '#e6cfcb', f'transform="rotate({a})"') for a in range(0, 360, 60)) + c(0, 0, 5, '#d9b36a'), -5, 2) if flowered else ''))
def nest(): return (el(0, 8, 54, 22, '#9a7d5d') + el(0, 0, 47, 15, '#6e5843') + ln('M-50 6q24 16 50 16t50 -16', '#b79a75', 4) + el(-14, -3, 11, 14, '#ece4d0') + el(13, -3, 11, 14, '#ece4d0'))


def garden():
    s = rr(0, 0, W, H, 0, '#cfdcd9') + p('M0 200Q220 140 480 184T1133 160V744H0Z', '#b7cbb9') + p('M0 250Q300 206 620 236T1133 220V744H0Z', '#a5bc9f')
    s += tree(66, 262, .8, '#8fab8c', '#83a081') + tree(1072, 256, .84, '#8fab8c', '#83a081')
    s += ''.join(rr(x, 160, 14, 64, 6, '#e9e0cd') for x in range(190, 950, 46)) + rr(178, 174, 778, 9, 4, '#e9e0cd') + rr(178, 202, 778, 9, 4, '#e9e0cd')
    return s + rr(94, 226, 945, 376, 34, '#8f7663') + rr(108, 238, 917, 350, 26, '#a58a74') + rr(230, 622, 674, 112, 26, '#c9b797')


def table():
    s = rr(0, 0, W, H, 0, '#c5b79c') + ''.join(ln(f'M0 {y}H{W}', '#b9aa8d', 4) for y in (150, 300, 450, 600))
    s += ''.join(ln(f'M{x} {y + 4}V{y + 146}', '#b9aa8d', 4) for x, y in ((210, 0), (760, 0), (420, 150), (980, 150), (150, 300), (700, 300), (520, 450), (1040, 450), (260, 600), (840, 600)))
    return s + rr(110, 104, 913, 628, 34, '#a3b098') + rr(123, 117, 887, 602, 26, 'none', 'stroke="#bcc6ae" stroke-width="3" stroke-dasharray="10 10"')


def petals(): return ''.join(g(p('M0 0Q-13 -18 0 -38Q13 -18 0 0Z', '#a9c0c0'), 0, 0, 1, a) for a in range(0, 360, 60)) + c(0, 0, 6, '#e0cf9f')


def pond_tall():
    """세로 징검다리: 위 물가에서 아래 물가로 건넌다"""
    s = rr(0, 0, H, W, 0, '#b9c3a0') + p('M0 120Q200 92 380 110T744 98V0H0Z', '#a9b691') + rr(132, 166, 480, 696, 66, '#d8cfb2') + rr(143, 175, 458, 678, 58, '#8fb0b0')
    return s + ''.join(tuft(x, y, '#8d9d74', 1.2) for x, y in ((60, 260), (90, 620), (686, 330), (664, 760), (50, 840)))


def bed_tall(svg, ground):
    """가로 꽃밭 그림에서 밭과 쟁반만 세로 자리로 바꾼다"""
    rects = re.findall(r'<rect x="(?:94|108|230)" y="(?:226|238|622)"[^>]*>', svg)
    edge, soil, tray = (re.search('fill="(#[0-9a-f]{6})"', r)[1] for r in rects)
    for r in rects: svg = svg.replace(r, '')
    return soil, (rr(0, 0, H, W, 0, ground) + g(svg, -194.5, 0) + rr(42, 214, 660, 746, 34, edge) + rr(54, 226, 636, 722, 26, soil) + rr(24, 984, 696, 126, 26, tray))


def table_tall():
    s = rr(0, 0, H, W, 0, '#c5b79c') + ''.join(ln(f'M0 {y}H744', '#b9aa8d', 4) for y in range(150, 1100, 150))
    s += ''.join(ln(f'M{x} {y + 4}V{y + 146}', '#b9aa8d', 4) for x, y in ((210, 0), (560, 0)))
    return s + rr(22, 104, 700, 1008, 34, '#a3b098') + rr(34, 116, 676, 984, 26, 'none', 'stroke="#bcc6ae" stroke-width="3" stroke-dasharray="10 10"')


def night():
    s = rr(0, 0, W, H, 0, '#41545c'); random.seed(8)
    s += ''.join(c(random.randint(30, 1100), random.randint(24, 260), random.choice([1.6, 2, 2.6]), '#a9b7b4') for _ in range(26))
    s += c(890, 150, 50, '#e6dcc0') + c(912, 138, 43, '#41545c') + p('M0 380Q220 300 480 356T1133 330V744H0Z', '#3b5054')
    for x, k in ((60, .8), (128, 1), (190, .7), (960, .9), (1030, 1.15), (1096, .8)): s += fir(x, 396, k, '#354a4d')
    s += p('M0 470Q300 408 640 452T1133 436V744H0Z', '#3d5650') + p('M220 612Q260 446 566 440Q872 446 914 612Z', '#4a6357') + el(566, 622, 372, 62, '#35493f')
    s += g(bear(1), 500, 612, 1.25) + g(rabbit(1), 622, 616, 1.12) + g(hedgehog(1), 392, 606, 1.0) + g(owl(1), 736, 612, 1.0)
    s += p('M300 612Q430 570 566 588Q700 570 836 612Q850 676 800 688Q566 716 336 688Q286 676 300 612Z', '#a9826f') + ln('M318 630Q436 592 566 608Q700 592 820 630', '#c4a18d', 6)
    s += ''.join(c(x, y, 7, '#c4a18d') for x, y in ((400, 650), (500, 664), (620, 664), (730, 650), (450, 626), (566, 634), (680, 626)))
    return s + p('M0 700Q300 670 566 706T1133 690V744H0Z', '#33473f')


def meadow(): return rr(0, 0, W, H, 0, '#cfdcd6') + p('M0 470Q300 400 640 446T1133 420V744H0Z', '#b7cbb9') + p('M0 610Q340 560 700 596T1133 576V744H0Z', '#a5bc9f') + g(rabbit(), 118, 720, 1.0) + g(hedgehog(), 1022, 716, .95)


def stars():
    random.seed(21)
    return ''.join(c(random.randint(30, 1100), random.randint(24, 250), random.choice([1.8, 2.4, 3]), '#dfe3da') for _ in range(24)) + p('M250 96A46 46 0 1 0 300 160A38 38 0 1 1 250 96Z', '#e6dcc0')


def tones(svg):
    """문 안에 어렴풋이 비치는 모습: 색은 빼고 밝고 어두움만 남긴다"""
    def tone(m):
        r, g_, b = (int(m[0][i:i + 2], 16) for i in (1, 3, 5)); v = (.3 * r + .59 * g_ + .11 * b) / 255
        return '#' + ''.join(f'{round(a + (z - a) * v):02x}' for a, z in ((0x4a, 0xd8), (0x42, 0xcb), (0x36, 0xac)))
    return re.sub('#[0-9a-f]{6}', tone, svg)


def outline(svg, width=3.2, col='#463f35'):
    """물건 뒤에 까는 살짝 굵은 테두리"""
    svg = re.sub(' opacity="[^"]*"', '', svg)
    svg = re.sub('stroke-width="([0-9.]+)"', lambda m: f'stroke-width="{float(m[1]) + width:g}"', re.sub('(fill|stroke)="#[0-9a-f]{6}"', f'\\1="{col}"', svg))
    return f'<g stroke="{col}" stroke-width="{width}" stroke-linejoin="round">{svg}</g>'


ART = dict(
    outlines={n: outline(v[1]) for n, v in ITEMS.items()},
    learn=LEARN, trace=traces.trace(), draw=drawing.DRAW,
    stars=stars(),
    items={n: v[1] for n, v in ITEMS.items()}, itemNames={n: v[0] for n, v in ITEMS.items()},
    sign=sign(), petals=petals(),
    bg=dict(table=table(), night=night(), meadow=meadow()),
    # 주제 묶음: 게임마다 이 가운데 하나를 고른다
    homes=dict(
        forest=dict(bg=forest(), line='#e7e2d0', door=door(), quilt=quilt(), cast={n: [f(0), f(1), LIKES[n](), FEET[n], tones(f(0))] for n, f in ANIMALS.items()}),
        **{t: dict(bg=themes.DOORS[t][0], ground={'farm': '#c2b183', 'winter': '#d3dde0'}[t], line=themes.DOORS[t][2], door=recolor(door(), to=themes.DOORS[t][1]), quilt=quilt(), cast={n: [f(0), f(1), like(), mark, tones(f(0))] for n, (f, like, mark) in cast.items()}) for t, cast in (('farm', themes.FARM), ('winter', themes.WINTER))}),
    crossing=dict(
        pond=dict(bg=pond(), tiles=[stone(0), stone(1)], link='#a39d8f', pads=[pad(0), pad(1)], goal=nest(), hero=duck(), dot='#a8c3c1', ghost='#c3d5d0', line='#8d9d74', done='#e6c98c', mark='#b8643f'),
        **{t: {**{k: v for k, v in d.items() if k != 'water'}, 'bg': recolor(pond(), to=d['water'])} for t, d in themes.STONES.items()}),
    mirror=dict(
        garden=dict(bg=garden(), kinds=[flower(i, 44) for i in range(5)], packets=[seeds(i) for i in range(5)], start=sprout(), hole='#8f7663', guide=butterfly()),
        **{t: {**d, 'packets': [themes.packet(q, a) for q, a in zip(d['colors'], d['kinds'])]} for t, d in themes.MIRROR.items()}),
    decks={t: dict(faces=f, style=themes.DECK_STYLE[t]) for t, f in themes.DECKS.items()},
    hidden=dict(village=dict(bg=village(), slots=VILLAGE_SLOTS, skip=[]), winter=dict(bg=winter_village(), slots=VILLAGE_SLOTS, skip=[]),
                farm=dict(bg=farm(), slots=FARM_SLOTS, skip=['carrot']), reef=dict(bg=reef(), slots=REEF_SLOTS, skip=['fish', 'shell', 'star'])))


for name, ground in dict(garden='#a5bc9f', beach='#e6d8b8', veg='#aebb88').items(): ART['mirror'][name]['soil'], ART['mirror'][name]['tall'] = bed_tall(ART['mirror'][name]['bg'], ground)
ART['bg']['tableTall'] = table_tall()
ART['crossing']['pond']['tall'] = pond_tall()
for name, d in themes.STONES.items(): ART['crossing'][name]['tall'] = recolor(pond_tall(), to=d['water'])


def icon(size, out):
    """홈 화면 아이콘 (크롬으로 렌더링)"""
    svg = (f"<body style='margin:0'><svg xmlns='http://www.w3.org/2000/svg' width='{size}' height='{size}' viewBox='0 0 180 180' style='display:block'>"
           + rr(0, 0, 180, 180, 0, '#a9c0b4') + c(132, 48, 19, '#e8cfa4') + p('M0 118Q80 92 180 112V180H0Z', '#7f976f') + g(fox(), 86, 158, 1.12) + '</svg>')
    with tempfile.NamedTemporaryFile('w', suffix='.html') as f:
        f.write(svg); f.flush()
        # 크롬 창에는 최소 크기가 있어 큰 창으로 찍은 뒤 잘라 낸다
        shot = pathlib.Path(f.name).with_suffix('.png')
        subprocess.run(['google-chrome', '--headless', '--disable-gpu', '--hide-scrollbars', '--window-size=800,800', f'--screenshot={shot}', f'file://{f.name}'], check=True, capture_output=True)
        from PIL import Image
        Image.open(shot).convert('RGB').crop((0, 0, size, size)).save(out); shot.unlink()


def main():
    (SITE / 'js/art.js').write_text('// tools/build.py가 만든 파일입니다. 직접 고치지 마세요.\nexport const ART = ' + json.dumps(ART, ensure_ascii=False, separators=(',', ':')) + ';\n')
    if '--icons' in sys.argv:
        for n in (180, 192, 512): icon(n, SITE / f'icons/icon-{n}.png')
    files = sorted(x for x in SITE.rglob('*') if x.is_file() and x.name not in ('sw.js', '.nojekyll'))
    digest = hashlib.sha256(b''.join(x.read_bytes() for x in files) + (SITE.parent / 'tools/sw.template.js').read_bytes()).hexdigest()[:12]
    urls = ['./'] + ['./' + x.relative_to(SITE).as_posix() for x in files]
    (SITE / 'sw.js').write_text((SITE.parent / 'tools/sw.template.js').read_text().replace('__VERSION__', digest).replace('__FILES__', json.dumps(urls)))
    (SITE / '.nojekyll').touch()
    print('버전', digest, '| 파일', len(files), '| 크기', sum(x.stat().st_size for x in files) // 1024, 'KB')


if __name__ == '__main__': main()
