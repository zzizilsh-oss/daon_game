"""숨은그림에 숨기는 물건 24가지. 큰 그림과 같은 그림책 느낌: 갈색 손그림 윤곽선, 수채 물감의 번짐, 종이 결.

모양은 가운데가 0인 140칸 안에 SVG로 그리고(draw), 찍은 뒤 물감과 종이의 결을 입힌다(wash)."""
import cv2
import numpy as np

INK = '#56402f'
LINE = 5.2  # 장면에서 46칸쯤으로 줄어들었을 때 둘레의 그림과 비슷한 굵기
_n = [0]


def mix(a, b, t):
    p, q = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return '#' + ''.join(f'{round(x + (y - x) * t):02x}' for x, y in zip(p, q))


def oval(x, y, a, b=None):
    b = b or a
    return f'M{x - a} {y}a{a} {b} 0 1 0 {2 * a} 0a{a} {b} 0 1 0 {-2 * a} 0Z'


def box(x, y, w, h, r=4): return f'M{x + r} {y}h{w - 2 * r}q{r} 0 {r} {r}v{h - 2 * r}q0 {r} {-r} {r}h{-(w - 2 * r)}q{-r} 0 {-r} {-r}v{-(h - 2 * r)}q0 {-r} {r} {-r}Z'


def part(d, fill, inside='', shade=(6, 7), line=LINE):
    """윤곽선이 있는 조각. 오른쪽 아래에 짙은 물감이 고인다. inside는 조각 안에만 그려진다"""
    _n[0] += 1; i = f'k{_n[0]}'; dark = mix(fill, '#7a4a3c', .36); x, y = shade
    return (f'<clipPath id="{i}"><path d="{d}" clip-rule="evenodd"/></clipPath><g clip-path="url(#{i})"><path d="{d}" fill="{dark}" fill-rule="evenodd"/>'
            f'<g filter="url(#soft)"><path d="{d}" fill="{fill}" stroke="{fill}" stroke-width="2" fill-rule="evenodd" transform="translate({-x} {-y})"/>'
            f'</g>{inside}</g>'
            f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{line}" stroke-linejoin="round" stroke-linecap="round"/>')


def flat(d, fill, o=1): return f'<path d="{d}" fill="{fill}" opacity="{o}" fill-rule="evenodd"/>'
def pen(d, w=3.2, c=INK, o=1): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/>'
def glow(d, w=5, o=.75): return pen(d, w, '#fffaf0', o)
def cord(d, fill, w=8): return pen(d, w + LINE * 1.7, INK) + pen(d, w, fill) + pen(d, w * .3, mix(fill, '#fff8e2', .6), .8)
def turn(a, s): return f'<g transform="rotate({a})">{s}</g>'
def eye(x, y, r=4.2): return flat(oval(x, y, r, r * 1.15), '#3a2c25') + flat(oval(x - r * .3, y - r * .4, r * .32), '#fff')


GOLD, WOOD, CREAM, RED, BLUE, PINK = '#e6bd62', '#c4935f', '#f6ead0', '#d3695a', '#8fb4c9', '#e3a3a4'


def bell():
    return (part(box(-9, -66, 18, 40, 8), WOOD) + part(oval(0, 47, 10), '#c79a48') + part('M-13 -32C-34 -26 -28 6 -42 30H42C28 6 34 -26 13 -32Z', GOLD, pen('M-37 18Q0 26 37 18', 3, '#a9793a')) + part(box(-51, 27, 102, 14, 7), GOLD)
            + glow('M-19 -14Q-22 0 -26 12', 6))


def mushroom():
    spots = ''.join(flat(oval(*v), '#fdf3df') for v in ((-28, -14, 10, 9), (4, -36, 12, 10), (34, -12, 9, 9), (4, -2, 8, 6), (-14, -52, 6, 5), (50, 6, 6, 6), (-52, 6, 6, 6)))
    return part('M-17 4C-14 30 -23 46 -21 56C-8 66 8 66 21 56C23 46 14 30 17 4Z', CREAM, pen('M-6 22V44M6 26V50', 2.4, '#c9a987')) + part('M-60 10C-62 -36 -32 -60 0 -60C32 -60 62 -36 60 10C32 22 -32 22 -60 10Z', RED, spots)


def duck():
    wheels = ''.join(part(oval(x, 52, 12), RED, flat(oval(x, 52, 4), INK)) for x in (-26, 26))
    return (part(box(-48, 34, 96, 13, 5), WOOD) + wheels + part('M44 -40C56 -44 67 -39 67 -33C62 -25 52 -25 42 -27Z', '#e2904f')
            + part('M-53 10C-66 -10 -60 -20 -46 -10C-30 0 -16 -2 -6 -12C-14 -42 6 -62 28 -57C48 -53 52 -32 43 -18C37 -8 49 4 45 18C38 40 -38 40 -53 10Z', '#edc65f', flat(oval(37, -26, 7, 5), '#e59a7a', .6))
            + pen('M-26 10C-14 26 10 24 16 6C2 12 -12 12 -26 10Z', 3.4) + eye(27, -36))


def key():
    return (part('M-7 -20H7V26H27V37H16V44H27V56H-7Z', GOLD) + part(box(-13, -20, 26, 9, 4), GOLD) + part(oval(0, -42, 25) + oval(0, -42, 11), GOLD) + glow('M-17 -48Q-14 -58 -4 -60', 4))


def mitten():
    knit = ''.join(pen(f'M{x} {y}l5 6l5 -6', 2.6, '#a94a40', .8) for y in (-34, -18, -2, 14) for x in (-26, -11, 4))
    return (part('M-31 30C-40 -12 -34 -54 -4 -57C22 -59 32 -32 30 -8C40 -22 59 -18 57 -3C55 12 40 20 30 30Z', RED, knit) + part(box(-39, 26, 76, 26, 10), CREAM, ''.join(pen(f'M{x} 30v18', 2.6, '#cdb08c') for x in (-24, -10, 4, 18))))


def snail():
    return (pen('M46 0C44 -14 40 -22 36 -30M54 0C58 -12 62 -18 66 -24', 4.4) + flat(oval(36, -32, 5), INK) + flat(oval(66, -26, 5), INK)
            + part('M-60 46C-44 30 -20 38 0 38C22 38 34 24 36 6C38 -12 62 -12 64 6C66 30 52 52 30 53H-52C-62 53 -64 50 -60 46Z', '#ecd1a4', flat(oval(50, 18, 6, 4), '#e59a8a', .7))
            + part(oval(-9, 6, 39), PINK) + pen('M-9 45C-42 42 -46 -20 -8 -20C22 -20 24 24 -6 26C-28 26 -28 -6 -8 -6C4 -6 6 12 -6 12', 3.8) + glow('M-34 -12Q-28 -22 -18 -26', 4.5) + eye(53, 6, 3.6) + pen('M46 16q5 4 9 0', 2.6))


def boat():
    return (part('M0 -56L-30 16H30Z', '#fbf6ea', flat('M0 -56L30 16H4Z', '#cfdbe0')) + pen('M0 -52V8', 3)
            + part('M-66 2L0 18L66 2L38 48H-38Z', '#fbf6ea', flat('M-66 2L0 18L-14 48H-38Z', '#dfe6e6') + flat('M66 2L38 48H10L0 18Z', '#f8efdc')) + pen('M0 18L-14 46M0 18L14 46', 2.8))


def spoon():
    return turn(28, part('M0 -66C23 -66 27 -40 20 -26C15 -15 8 -12 8 0L10 56C10 67 -10 67 -10 56L-8 0C-8 -12 -15 -15 -20 -26C-27 -40 -23 -66 0 -66Z', WOOD) + flat(oval(1, -42, 13, 17), '#9d6f48') + flat(oval(-1, -44, 11, 14), '#b58153') + glow('M-3 8L-4 48', 3.4, .6))


def acorn():
    return (part('M-32 -8C-34 30 -14 50 0 62C14 50 34 30 32 -8Z', '#d3a062') + glow('M-18 6Q-18 22 -10 34', 6)
            + part('M-5 -42C-5 -54 2 -60 10 -63L16 -56C10 -53 7 -48 7 -42Z', '#8d6440') + part('M-42 -6C-44 -32 -22 -45 0 -45C22 -45 44 -32 42 -6C22 4 -22 4 -42 -6Z', '#9c7049', ''.join(pen(f'M{x} -46l24 50M{x + 12} -46l-24 50', 2.6, '#6e4c33', .8) for x in range(-54, 50, 15))))


def bird():
    return (pen('M-2 44V60M-10 61H6M14 42V60M8 61H22', 4) + part('M44 -18L65 -9L44 0Z', '#e6a24f')
            + part('M-64 18L-34 6C-34 -24 -14 -46 14 -46C40 -46 54 -24 49 4C44 36 18 50 -6 47C-24 45 -36 36 -42 28Z', '#86add0', flat(oval(18, 30, 30, 24), '#f7ecd4') + flat(oval(33, -2, 7, 5), '#e8a093', .7))
            + part('M-30 6C-14 -8 6 -4 10 8C4 26 -16 28 -30 6Z', '#6791b8') + eye(29, -18))


def glasses():
    lens = ''.join(flat(oval(x, 6, 22), '#cfe4ea', .5) + glow(f'M{x - 12} 2Q{x - 9} -8 {x} -11', 4) for x in (-33, 33))
    return lens + cord('M-10 0Q0 -9 10 0', '#b9764c', 5) + cord('M-58 -2Q-64 -18 -54 -28M58 -2Q64 -18 54 -28', '#b9764c', 5) + ''.join(part(oval(x, 6, 29) + oval(x, 6, 20), '#b9764c', line=4.4) for x in (-33, 33))


def candle():
    return (cord('M36 40C62 26 66 58 38 54', GOLD, 7) + part('M-46 40H46C44 58 24 62 0 62C-24 62 -44 58 -46 40Z', GOLD) + part(box(-15, -20, 30, 62, 5), '#f8edd3', pen('M-13 -10Q-8 6 -4 -8Q2 14 7 -10', 3, '#cdb391'))
            + pen('M0 -20V-30', 4) + part('M0 -66C14 -48 15 -40 12 -34C8 -26 -8 -26 -12 -34C-15 -42 -8 -50 0 -66Z', '#efa850', flat('M0 -50C7 -40 7 -32 0 -30C-7 -32 -7 -40 0 -50Z', '#fdeaa6')))


def harmonica():
    holes = ''.join(flat(box(x, -6, 9, 12, 1.5), '#4b3a30') for x in range(-50, 46, 15))
    return turn(-14, part(box(-62, -26, 124, 52, 12), BLUE, flat('M-62 -9H62V9H-62Z', '#e5c794') + holes + pen('M-62 -10H62M-62 10H62', 3)) + glow('M-46 -18H24', 4))


def top():
    return (part(box(-6, -64, 12, 40, 5), WOOD) + part('M-50 -14C-50 12 -14 36 0 62C14 36 50 12 50 -14C36 -30 -36 -30 -50 -14Z', RED, flat('M-54 -4C-30 10 30 10 54 -4V12C30 26 -30 26 -54 12Z', '#efcb6c') + pen('M-52 -4C-30 10 30 10 52 -4M-46 11C-26 25 26 25 46 11', 3)) + pen('M-49 -14C-30 -3 30 -3 49 -14', 3) + glow('M-33 -17Q-20 -21 -8 -21', 4))


def feather():
    vanes = pen('M-26 -2L-9 0M-12 -24L6 -20M8 -44L20 -38M34 -26L18 -24M10 16L-6 14', 2.6, '#7c93a3', .8)
    return cord('M-56 66C-48 56 -42 46 -34 36', '#f3e6cd', 3) + part('M-34 38C-58 -2 -18 -56 48 -68C54 -46 46 -26 36 -12L20 -14L26 2C16 18 2 28 -10 34L-16 22L-20 38Z', '#fbf6ea', flat('M-60 -6C-20 -22 10 10 40 20L70 -20V-80H-20Z', '#8db2cb', .95) + vanes) + pen('M-34 36C-20 6 4 -26 34 -54', 3.2)


def watch():
    chain = cord('M12 -58C34 -66 48 -50 58 -56', GOLD, 4)
    return (chain + part(oval(0, -53, 13) + oval(0, -53, 5), GOLD) + part(box(-8, -42, 16, 12, 3), GOLD) + part(oval(0, 14, 47), GOLD) + part(oval(0, 14, 34), '#fbf3e0', line=4)
            + ''.join(pen(d, 4) for d in ('M0 -12v5M0 35v5M-26 14h5M21 14h5')) + pen('M0 14V-3M0 14L13 21', 4.4) + flat(oval(0, 14, 4), INK) + glow('M-38 0Q-33 -14 -22 -22', 4))


def yarn():
    d = 'M34 36C48 58 60 46 52 36C46 26 64 20 66 34'
    w = ''.join(pen(p, 3.2, '#a8606a') for p in ('M-46 -18C-20 -34 16 -34 36 -16', 'M-50 0C-22 -18 18 -18 42 0', 'M-46 20C-34 4 -18 -4 0 -6', 'M-30 38C-24 14 -4 0 40 10', 'M-10 46C-8 24 10 14 40 22', 'M-20 -44C-6 -34 8 -34 20 -42'))
    return cord(d, PINK, 5) + part(oval(-4, 0, 48), PINK, w) + glow('M-36 -18Q-30 -30 -18 -36', 4.5)


def can():
    return (cord('M-22 -16C-24 -58 22 -58 24 -16', BLUE, 6) + cord('M32 -6C64 -10 60 34 34 32', BLUE, 6) + part('M-28 24L-58 -14L-48 -22L-26 0Z', BLUE) + part('M-68 -6L-46 -30C-54 -38 -76 -18 -68 -6Z', '#a9c7d6')
            + part('M-32 -14C-14 -20 16 -20 34 -14L38 50C14 58 -14 58 -36 50Z', BLUE, pen('M-40 36C-14 44 14 44 44 36', 3, '#5f879c')) + pen('M-31 -13C-14 -6 16 -6 33 -13', 3) + glow('M-22 2L-23 26', 5))


def pinecone():
    rows = [(-42, 2, 13), (-28, 3, 15), (-12, 4, 16), (5, 4, 16), (22, 3, 16), (38, 2, 15)]  # 아래 줄부터 그려 윗줄이 덮는다
    scales = ''.join(''.join(part(f'M{x - r} {y - 8}C{x - r} {y + 8} {x - 6} {y + 16} {x} {y + 18}C{x + 6} {y + 16} {x + r} {y + 8} {x + r} {y - 8}C{x + 6} {y - 16} {x - 6} {y - 16} {x - r} {y - 8}Z', '#b98458', flat(oval(x - 2, y + 7, 6, 4), '#e0b587', .8), (3, 4), 4)
                     for i in range(n) for x in [(i - (n - 1) / 2) * 19]) for y, n, r in reversed(rows))
    return pen('M0 -56V-68', 7) + scales + part('M-14 -50C-10 -62 10 -62 14 -50C8 -42 -8 -42 -14 -50Z', '#a2724b', line=4)


def lock():
    return (cord('M-22 -4V-28C-22 -60 22 -60 22 -28V-4', '#c3cbc9', 10) + part(box(-41, -10, 82, 66, 12), GOLD, pen('M-42 4H42M-42 43H42', 2.8, '#b58443')) + flat(oval(0, 17, 8), INK) + flat('M-4 18H4L7 36H-7Z', INK) + glow('M-31 12V34', 5))


def ladybird():
    return (pen('M-26 28L-34 44M0 30V47M24 28L32 44', 5) + pen('M50 -4C52 -16 58 -22 64 -24M58 0C64 -8 68 -10 72 -10', 3.4) + part(oval(46, 12, 20), '#6b5148')
            + part('M-54 28C-58 -20 -28 -44 2 -44C32 -44 52 -18 44 28C18 36 -28 36 -54 28Z', RED, ''.join(flat(oval(*v), '#4b3831') for v in ((-28, -6, 9, 10), (4, -26, 9, 8), (20, 6, 9, 10), (-8, 16, 8, 8), (-44, 20, 7, 8)))) + pen('M-8 -43C2 -20 6 6 6 33', 3) + glow('M-38 -16Q-30 -28 -18 -34', 5)
            + flat(oval(53, 8, 5.4), '#fff') + flat(oval(54.5, 8.5, 3), '#33261f') + pen('M49 21q5 4 9 -1', 2.6, '#f2d9c2'))


def comb():
    n, pitch = 6, 20.8; teeth = ''.join(f'V{40 - abs(i - 2.5) * 1.5:.0f}q{-5.5} 7 -11 0V-6' + (f'h{-(pitch - 11):.1f}' if i < n - 1 else '') for i in range(n))
    return turn(-20, part(f'M-58 -8C-62 -28 -34 -40 0 -40C34 -40 62 -28 57.5 -8{teeth}Z', '#c98d58', pen('M-48 -14C-20 -20 20 -20 48 -14', 2.8, '#93623d')) + glow('M-40 -26Q-22 -32 -4 -33', 4))


def scroll():
    return turn(-22, part(box(-58, -21, 112, 42, 9), '#f7e9c8', pen('M-46 -8H-18M20 -8H40M-46 8H-20', 2.8, '#d3b88c')) + part(oval(52, 0, 11, 21), '#fbf2da') + pen('M52 12C44 8 45 -10 53 -10C59 -8 58 4 53 4', 3)
                + part('M-10 -23H8V23H-10Z', RED) + part('M-2 -22C-26 -52 -38 -26 -4 -20C32 -28 18 -54 -2 -22Z', RED))


def shell():
    tone = '#ecb283'; band = lambda w, y: pen(f'M{-w} {y}Q0 {y + 11} {w} {y}', 5, '#d08a5e', .5)
    return turn(-32, part(oval(0, -57, 9, 9), tone) + part(oval(0, -44, 19, 12), tone, band(16, -46)) + part(oval(0, -26, 31, 16), tone, band(28, -28))
                + part('M-45 -2C-48 -24 48 -24 45 -2C48 26 22 48 2 68C-10 50 -47 30 -45 -2Z', tone, band(44, 0) + band(40, 18)) + part('M12 4C38 -8 40 24 6 58C-2 36 -6 14 12 4Z', '#f8d6cb', shade=(-4, 3)) + glow('M-32 0Q-32 14 -24 24', 5))


HIDE = dict(bell=bell, mushroom=mushroom, duck=duck, key=key, mitten=mitten, snail=snail, boat=boat, spoon=spoon, acorn=acorn, bird=bird, glasses=glasses, candle=candle,
            harmonica=harmonica, top=top, feather=feather, watch=watch, yarn=yarn, can=can, pinecone=pinecone, lock=lock, ladybird=ladybird, comb=comb, scroll=scroll, shell=shell)


def draw(name, size=420):
    """물건 하나의 SVG. 선이 자로 그은 듯하지 않게 조금 흔든다"""
    seed = list(HIDE).index(name) + 3
    return (f'<svg width="{size}" height="{size}" viewBox="-80 -80 160 160"><defs><filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.4"/></filter>'
            f'<filter id="hand" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".024" numOctaves="1" seed="{seed}"/><feDisplacementMap in="SourceGraphic" scale="6" xChannelSelector="R" yChannelSelector="G"/></filter></defs>'
            f'<g filter="url(#hand)">{HIDE[name]()}</g></svg>')


def wash(art, seed):
    """물감이 고이고 옅어진 얼룩과 종이 결. 색 있는 곳에만 얹고 윤곽선은 그대로 둔다"""
    rng = np.random.default_rng(seed); h, w = art.shape[:2]; a = art.astype(np.float32); rgb = a[..., :3]
    def cloud(cells): return cv2.resize(rng.normal(0, 1, (cells, cells)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    lum = rgb.mean(2) / 255; wet = np.clip((lum - .28) / .2, 0, 1)
    tone = 1 + wet * (cloud(5) * .035 + cloud(12) * .025 + cloud(w // 5) * .028)
    rgb = rgb * tone[..., None]; warm = np.array([226, 240, 250], np.float32)  # 종이 빛(파랑, 초록, 빨강)
    rgb = rgb * (1 - .1 * wet[..., None]) + warm * .1 * wet[..., None]
    return np.dstack([rgb, a[..., 3]]).clip(0, 255).astype(np.uint8)
