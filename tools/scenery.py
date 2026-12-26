"""숨은그림의 큰 그림에 놓는 살림살이와 친구들. 다른 게임과 같은 납작한 그림체로, 원점은 바닥 가운데(벽에 거는 것은 가운데, 매다는 것은 위)."""
import random
from parts import *  # noqa: F403
from friends import *  # noqa: F403

CREAM, WHITE, WOOD, DARK, PALE = '#f1e7d3', '#fbf7ee', '#b08a68', '#8f6d50', '#d3b48c'
CORAL, PINK, BLUE, NAVY, GREEN, LEAF, MUST, LAV, MINT = '#cf8b80', '#e3b7aa', '#93afba', '#6d8593', '#93ab82', '#7c9870', '#dcb868', '#aa9fc4', '#b4cdbd'
BRIGHT = [CORAL, BLUE, GREEN, MUST, LAV, PINK, MINT, '#d9a37a', '#e9dcc0', NAVY]


def deep(col, by=.86): return '#' + ''.join(f'{max(0, min(255, round(int(col[i:i + 2], 16) * by))):02x}' for i in (1, 3, 5))
def lite(col, by=.45): return '#' + ''.join(f'{round(int(col[i:i + 2], 16) + (255 - int(col[i:i + 2], 16)) * by):02x}' for i in (1, 3, 5))


# ---------- 친구들 ----------
TOP = {bear: -114, rabbit: -100, fox: -105, squirrel: -103, mouse: -101, frog: -110, pig: -107, sheep: -116, dog: -107, cat: -107, cow: -107, goat: -107, owl: -104, penguin: -112, polarbear: -114, hen: -120}
FUR = {bear: '#a98467', rabbit: '#e6dccd', fox: '#c98a5e', squirrel: '#a9765a', mouse: '#a9a7a2', frog: '#8fa66a', pig: '#e2b3a8', sheep: '#efe9dc', dog: '#e4cfae', cat: '#9b9a96', cow: '#efe8da', goat: '#ddd2bd', owl: '#8f8a7d', penguin: '#5f7280', polarbear: '#eeeae0', hen: '#d9925f'}
def cap(kind, col):
    if kind == 'chef': return rr(-20, -22, 40, 24, 3, WHITE) + c(-17, -28, 14, WHITE) + c(17, -28, 14, WHITE) + c(0, -34, 17, WHITE) + ln('M-19 -3H19', deep(CREAM), 3)
    if kind == 'straw': return el(0, 0, 44, 9, '#e3c98f') + p('M-24 0Q-24 -28 0 -28Q24 -28 24 0Z', '#e3c98f') + p('M-25 -9H25V0H-25Z', col)
    if kind == 'beret': return el(0, -6, 32, 13, col) + ln('M2 -18v-7', deep(col), 5)
    if kind == 'party': return p('M-18 2L0 -42L18 2Z', col) + ln('M-12 -10H12M-7 -22H7', WHITE, 4) + c(0, -43, 6, WHITE)
    if kind == 'night': return p('M-28 4Q-26 -30 6 -34Q38 -32 44 0Q30 -16 26 4Z', col) + rr(-31, -3, 60, 11, 5, WHITE) + c(44, 2, 7, WHITE)
    if kind == 'bow': return p('M0 0L-20 -11V11ZM0 0L20 -11V11Z', col) + c(0, 0, 5, deep(col))
    return p('M-26 2Q-26 -26 0 -26Q26 -26 26 2Z', col) + rr(-29, -4, 58, 11, 5, lite(col)) + c(0, -28, 7, lite(col))


def pal(kind, sl=0, wear='', col=CORAL, hat='', hatcol=None, hold='', hk=.6, up=0):
    """친구 하나. wear는 목도리·앞치마·윗옷, hold는 두 손에 든 것, up은 손을 든 높이"""
    f = FUR[kind]; o = kind(sl)
    if wear == 'apron': o += p('M-17 -44H17L24 -8Q0 -1 -24 -8Z', col) + ln('M-17 -44Q-22 -50 -26 -52M17 -44Q22 -50 26 -52', col, 4) + rr(-9, -28, 18, 12, 4, lite(col))
    if wear == 'scarf': o += rr(-29, -53, 58, 13, 6, col) + rr(9, -48, 13, 28, 5, deep(col, .92)) + ln('M10 -26h11', lite(col), 3)
    if wear == 'shirt': o += p('M-33 -46Q0 -36 33 -46Q42 -26 38 -14Q0 -4 -38 -14Q-42 -26 -33 -46Z', col) + ln('M-37 -28Q0 -18 37 -28', lite(col), 4.5)
    if wear == 'bow': o += g(cap('bow', col), 0, -44, .8)
    if kind not in (owl, penguin, hen): o += ''.join(el(s * 27, -64, 6.5, 4.5, '#dd9c8e', 'fill-opacity=".55"') for s in (-1, 1))
    if hat: o += g(cap(hat, hatcol or col), 0 if hat != 'bow' else 18, TOP[kind] + 10)
    if hold: o += g(hold, 0, -30 - up, hk) + el(-19, -28 - up * .8, 9, 8, deep(f, .94)) + el(19, -28 - up * .8, 9, 8, deep(f, .94))
    return o


# ---------- 선반과 벽 ----------
def books(w, seed, h=54):
    r = random.Random(seed); o = ''; x = 0
    while x < w - 9:
        b = min(r.choice([10, 12, 14, 17, 20]), w - x); hh = h * r.uniform(.68, 1); col = r.choice(BRIGHT)
        o += rr(x, -hh, b - 1.5, hh, 2, col) + rr(x, -hh * r.choice([.82, .75]), b - 1.5, 4.5, 0, lite(col)) + (rr(x, -hh * .25, b - 1.5, 4, 0, lite(col)) if r.random() < .6 else ''); x += b
    return g(o, -w / 2, 0)


def jar(col, k=1, lid=CORAL): return g(rr(-17, -40, 34, 40, 8, '#e3ebe6') + p('M-17 -26H17V-8Q17 0 9 0H-9Q-17 0 -17 -8Z', col) + rr(-11, -22, 22, 13, 3, WHITE) + p('M-19 -38Q-17 -51 0 -51Q17 -51 19 -38Z', lid) + ln('M-17 -39H17', deep(lid), 3), k=k)
def bottle(col): return rr(-5, -56, 10, 18, 3, deep(col)) + p('M-6 -42H6Q13 -34 13 -26V-5Q13 0 8 0H-8Q-13 0 -13 -5V-26Q-13 -34 -6 -42Z', col) + rr(-13, -24, 26, 13, 0, WHITE)
def mug(col): return ln('M12 -22Q25 -22 23 -13Q21 -6 11 -7', col, 5) + p('M-14 -28H14V-6Q14 0 8 0H-8Q-14 0 -14 -6Z', col) + ln('M-14 -19H14', lite(col), 4)
def bowl(col): return p('M-26 -22H26Q24 0 8 0H-8Q-24 0 -26 -22Z', col) + ln('M-23 -13H23', lite(col), 4)
def plates(): return ''.join(el(0, -4 - i * 6, 24, 5, [WHITE, BLUE, WHITE, PINK][i]) for i in range(4))
def teapot(col=CORAL): return ln('M24 -30Q44 -30 40 -14Q36 -4 22 -10', col, 6) + p('M-24 -20Q-40 -22 -42 -42L-34 -42Q-32 -32 -20 -32Z', col) + el(0, -21, 28, 21, col) + el(0, -40, 15, 5, deep(col)) + c(0, -47, 5, deep(col)) + ''.join(c(x, -20, 4, lite(col)) for x in (-12, 0, 12))
def kettle(): return ln('M-18 -42Q0 -68 18 -42', DARK, 6) + p('M20 -18L44 -42L36 -46L16 -34Z', NAVY) + p('M-28 0Q-34 -40 0 -44Q34 -40 28 0Z', NAVY) + el(0, -43, 11, 4, deep(NAVY)) + ln('M-20 -20Q-18 -32 -8 -35', lite(NAVY), 4)
def pan(col=CORAL): return rr(-30, -28, 60, 28, 7, col) + rr(-34, -31, 68, 7, 3, deep(col)) + c(0, -38, 5, deep(col)) + ln('M-41 -18h8M33 -18h8', deep(col), 6)
def loaf(): return p('M-30 0Q-38 -28 -14 -28H14Q38 -28 30 0Z', '#d5a26a') + ln('M-14 -24l6 14M0 -25l6 14M14 -24l6 14', '#eccf9f', 4)
def bun(): return p('M-18 0Q-22 -22 0 -22Q22 -22 18 0Z', '#dcae76') + ''.join(c(x, y, 1.8, WHITE) for x, y in ((-7, -13), (0, -17), (7, -12)))
def cupcake(col=PINK): return p('M-13 -14H13L9 0H-9Z', '#c79a6b') + p('M-17 -14Q-17 -26 -6 -27Q0 -38 6 -27Q17 -26 17 -14Z', col) + c(0, -34, 4.5, '#c4666a')
def cake(col=PINK): return rr(-48, -6, 96, 6, 3, deep(CREAM)) + rr(-42, -38, 84, 32, 5, CREAM) + p('M-42 -38H42V-26Q35 -18 28 -26Q21 -18 14 -26Q7 -18 0 -26Q-7 -18 -14 -26Q-21 -18 -28 -26Q-35 -18 -42 -26Z', col) + rr(-28, -64, 56, 28, 5, CREAM) + p('M-28 -64H28V-54Q21 -46 14 -54Q7 -46 0 -54Q-7 -46 -14 -54Q-21 -46 -28 -54Z', deep(col, .95)) + ''.join(c(x, -68, 6, '#c4666a') for x in (-16, 0, 16))
def pie(): return p('M-34 -12H34L26 0H-26Z', deep(CREAM)) + p('M-36 -11Q-28 -28 0 -28Q28 -28 36 -11Z', '#d8a86e') + ln('M-22 -14L-8 -26M-4 -13L10 -26M14 -14L22 -21', '#b98350', 4)
def fruit(kind, k=.5): return g(kind(), 0, -34 * k, k)
def crate(kind, n=5, col=PALE, k=.5):
    r = ''.join(g(kind(), -44 + i * 88 / (n - 1), -36 + (i % 2) * 5, k) for i in range(n)) + ''.join(g(kind(), -33 + i * 66 / max(n - 2, 1), -45, k) for i in range(n - 1))
    return r + rr(-56, -30, 112, 30, 3, col) + ln('M-56 -15H56', deep(col), 3) + rr(-56, -30, 9, 30, 2, deep(col)) + rr(47, -30, 9, 30, 2, deep(col))
def hamper(fill, col=PALE): return ''.join(g(f, -20 + i * 20, -36 - (i % 2) * 7, .55) for i, f in enumerate(fill)) + p('M-36 -32H36L28 0H-28Z', col) + ln('M-34 -22H34M-31 -11H31', deep(col), 3) + ''.join(ln(f'M{x} -32L{x * .82:.0f} 0', deep(col), 2.4) for x in (-22, -8, 8, 22)) + rr(-39, -37, 78, 8, 4, deep(col, .92))
def sack(col=PALE): return p('M-26 0Q-38 -36 -14 -50L-20 -62H20L14 -50Q38 -36 26 0Z', col) + ln('M-14 -50H14', deep(col, .75), 5) + el(0, -24, 13, 11, lite(col))
def tub_(w=90, col=BLUE): return p(f'M{-w / 2} -34H{w / 2}L{w / 2 - 8} 0H{-w / 2 + 8}Z', col) + ln(f'M{-w / 2 + 3} -24H{w / 2 - 3}', lite(col), 4)


def shelf(w, tops, col=WOOD, gap=70, legs=True):
    """칸마다 물건을 늘어놓은 책장. tops는 위에서부터 칸마다 [(물건, 가로 자리, 크기)]"""
    n = len(tops); h = n * gap + 12
    o = rr(-w / 2, -h, w, h, 5, deep(col, .8)) + rr(-w / 2 + 8, -h + 8, w - 16, h - 14, 3, lite(col, .3))
    for i, row in enumerate(tops):
        y = -h + 10 + (i + 1) * gap - 4
        o += rr(-w / 2 + 4, y, w - 8, 8, 2, col) + ''.join(g(s, x, y, k) for s, x, k in row)
    return o + rr(-w / 2 - 5, -h - 5, w + 10, 11, 4, deep(col, .9))
def plank(w, row, col=WOOD): return ''.join(g(s, x, 0, k) for s, x, k in row) + rr(-w / 2, 0, w, 9, 3, col) + p(f'M{-w / 2 + 16} 9h12v14Z', deep(col)) + p(f'M{w / 2 - 28} 9h12L{w / 2 - 28} 23Z', deep(col))


def picture(w, h, inner, col=WOOD, bg='#dfe8e2'): return rr(-w / 2, -h / 2, w, h, 4, col) + rr(-w / 2 + 7, -h / 2 + 7, w - 14, h - 14, 2, bg) + inner
def window(w, h, sky='#cfe0e2', cur=CORAL, inner='', col=WHITE):
    return (rr(-w / 2 - 8, -h / 2 - 8, w + 16, h + 16, 6, col) + rr(-w / 2, -h / 2, w, h, 3, sky) + p(f'M{-w / 2} {h * .22}Q{-w * .2} {h * .02} 0 {h * .2}T{w / 2} {h * .12}V{h / 2}H{-w / 2}Z', '#a9c09a') + inner
            + rr(-3, -h / 2, 6, h, 0, col) + rr(-w / 2, -4, w, 6, 0, col) + p(f'M{-w / 2 - 6} {-h / 2 - 6}H{-w * .16}Q{-w * .2} {h * .1} {-w / 2 - 6} {h * .3}Z', cur) + p(f'M{w / 2 + 6} {-h / 2 - 6}H{w * .16}Q{w * .2} {h * .1} {w / 2 + 6} {h * .3}Z', cur)
            + ln(f'M{-w * .4} {-h / 2}Q{-w * .4} 0 {-w / 2} {h * .22}M{w * .4} {-h / 2}Q{w * .4} 0 {w / 2} {h * .22}', deep(cur), 3) + rr(-w / 2 - 16, -h / 2 - 14, w + 32, 9, 4, DARK) + rr(-w / 2 - 14, h / 2 + 6, w + 28, 9, 3, deep(col, .92)))
def bunting(w, seed=0, sag=26):
    n = max(3, round(w / 34)); q = lambda t: (t * w, sag * 4 * t * (1 - t))
    o = ln(f'M0 0Q{w / 2} {sag * 2} {w} 0', deep(CREAM, .8), 3)
    for i in range(n):
        x, y = q((i + .5) / n); col = BRIGHT[(i + seed) % 7]; o += p(f'M{x - 12:.0f} {y - 1:.0f}H{x + 12:.0f}L{x:.0f} {y + 25:.0f}Z', col) + (c(x, y + 8, 3, WHITE) if i % 2 else '')
    return o
def lights(w, sag=24):
    n = max(3, round(w / 40)); o = ln(f'M0 0Q{w / 2} {sag * 2} {w} 0', '#7d7a6c', 2.5)
    for i in range(n): t_ = (i + .5) / n; o += rr(t_ * w - 3, sag * 4 * t_ * (1 - t_), 6, 6, 1, '#7d7a6c') + c(t_ * w, sag * 4 * t_ * (1 - t_) + 13, 8, ['#f0d58c', '#efc2a4', '#c9dbb4'][i % 3])
    return o
def pendant(h, col=CORAL): return ln(f'M0 0V{h}', '#8d8573', 3) + el(0, h + 34, 15, 9, '#f5e3a8') + p(f'M-34 {h + 34}Q-30 {h} 0 {h - 4}Q30 {h} 34 {h + 34}Z', col) + ln(f'M-32 {h + 30}H32', lite(col), 4)
def hanging(h, seed=0):
    r = random.Random(seed); o = ln(f'M0 0L-20 {h}M0 0L20 {h}', '#a59a83', 2.5) + p(f'M-26 {h}H26L18 {h + 26}H-18Z', [CORAL, BLUE, MUST][seed % 3])
    for x in (-24, -13, 0, 12, 23):
        l = r.randint(20, 64); o += ln(f'M{x * .8:.0f} {h}Q{x * 1.5:.0f} {h - 6} {x * 1.4:.0f} {h + l}', LEAF, 3) + ''.join(el(x * 1.4 + (6 if j % 2 else -6), h + 10 + j * 12, 7, 5, [GREEN, LEAF][j % 2]) for j in range(l // 13))
    return o + ''.join(c(x, h - 4 - abs(x) % 5, 9, GREEN) for x in (-16, -5, 7, 17))


# ---------- 화분과 살림 ----------
def pot(col=CORAL, k=1): return g(p('M-20 -26H20L14 0H-14Z', col) + rr(-23, -31, 46, 9, 3, deep(col, .92)) + ln('M-16 -13H16', lite(col), 3), k=k)
def plant(kind, col=CORAL):
    if kind == 0: o = ''.join(g(ln('M0 0V-34', LEAF, 4) + el(0, -48, 13, 20, [GREEN, LEAF][i % 2]) + ln('M0 -34V-62', lite(GREEN, .3), 2), 0, -26, 1, a) for i, a in enumerate((-58, 58, -30, 30, 0)))
    elif kind == 1: o = rr(-13, -78, 26, 52, 13, GREEN) + rr(-30, -62, 14, 26, 7, LEAF) + rr(16, -70, 14, 30, 7, LEAF) + ln('M-20 -40H-10M10 -46H20', LEAF, 9) + ln('M-5 -70v36M5 -70v36', lite(GREEN), 2.5) + c(0, -80, 7, PINK)
    elif kind == 2: o = ''.join(g(p('M0 0Q-10 -44 0 -76Q10 -44 0 0Z', [GREEN, MINT][i % 2]), 0, -28, 1, a) for i, a in enumerate((-34, 34, -16, 16, 0)))
    elif kind == 3: o = ''.join(g(flower(i * 2 % 5, 30), -16 + i * 16, -26, .62) for i in range(3))
    elif kind == 4: o = c(0, -52, 27, LEAF) + c(-16, -44, 16, GREEN) + c(15, -46, 17, GREEN) + c(3, -66, 15, GREEN) + ''.join(c(x, y, 4, '#d98f86') for x, y in ((-12, -56), (8, -48), (16, -62), (-4, -70), (-20, -42)))
    else: o = ln('M0 -26V-70', DARK, 6) + ''.join(g(p('M0 0Q26 -22 56 -6Q30 4 0 0Z', [GREEN, LEAF][i % 2]), 0, -70, 1, a) for i, a in enumerate((-10, -62, -118, -170, 24, 160)))
    return o + pot(col)
def lamp(h=150, col=MUST): return rr(-22, -7, 44, 7, 3, DARK) + rr(-3, -h, 6, h - 4, 2, DARK) + p(f'M-20 {-h - 36}H20L34 {-h + 6}H-34Z', col) + ln(f'M-31 {-h - 3}H31', lite(col), 4)
def rug(w, h=26, col=CORAL, k2=CREAM): return el(0, 0, w / 2, h, col) + el(0, 0, w / 2 - 14, h - 7, k2) + el(0, 0, w / 2 - 28, h - 13, lite(col, .25)) + ''.join(ln(f'M{s * (w / 2 - 3)} {y}h{s * 12}', col, 3) for s in (-1, 1) for y in (-7, 0, 7))
def table(w, h=70, col=WOOD, cloth=None):
    o = rr(-w / 2 + 10, -h, 11, h, 3, deep(col)) + rr(w / 2 - 21, -h, 11, h, 3, deep(col)) + rr(-w / 2, -h - 6, w, 13, 4, col)
    if cloth:
        n = max(4, round(w / 26)); s = w / n
        o += p(f'M{-w / 2 - 2} {-h - 7}H{w / 2 + 2}V{-h + 22}' + ''.join(f'q{-s / 2:.1f} 14 {-s:.1f} 0' for _ in range(n)) + 'Z', cloth) + ''.join(c(-w / 2 + s * (i + .5), -h + 9, 4, lite(cloth, .7)) for i in range(n))
    return o
def desk(w, h=70, col=WOOD): return rr(-w / 2 + 6, -h, 9, h, 2, deep(col)) + rr(w / 2 - 62, -h, 56, h, 4, deep(col, .93)) + ''.join(rr(w / 2 - 56, -h + 12 + i * 19, 44, 15, 3, lite(col, .25)) + c(w / 2 - 34, -h + 20 + i * 19, 3, DARK) for i in range(3)) + rr(-w / 2, -h - 6, w, 12, 4, col)
def chair(col=WOOD, s=1): return f'<g transform="scale({s} 1)">' + rr(-26, -96, 8, 96, 3, deep(col)) + rr(18, -44, 8, 44, 3, deep(col)) + ln('M-22 -84H-14M-22 -68H-14', col, 6) + rr(-28, -48, 56, 10, 4, col) + rr(-24, -54, 48, 8, 4, CORAL) + '</g>'
def stool(col=WOOD, h=40): return ln(f'M-12 {-h}L-18 -2M12 {-h}L18 -2M-15 {-h * .4:.0f}H15', deep(col), 6) + rr(-24, -h - 5, 48, 11, 5, col)
def sofa(w, col=BLUE): return rr(-w / 2 + 12, -96, w - 24, 80, 20, deep(col, .92)) + rr(-w / 2 + 20, -50, w - 40, 38, 9, col) + ln(f'M0 -50V-14', deep(col, .85), 3) + rr(-w / 2, -66, 32, 58, 14, col) + rr(w / 2 - 32, -66, 32, 58, 14, col) + rr(-w / 2 + 12, -8, 12, 8, 2, DARK) + rr(w / 2 - 24, -8, 12, 8, 2, DARK) + g(rr(-19, -19, 38, 38, 9, MUST) + ln('M-9 -9L9 9M9 -9L-9 9', WHITE, 3), -w / 2 + 52, -60, 1, 10)
def armchair(col=CORAL): return rr(-46, -112, 92, 104, 26, deep(col, .92)) + rr(-34, -48, 68, 36, 9, col) + rr(-58, -62, 28, 56, 13, col) + rr(30, -62, 28, 56, 13, col) + rr(-46, -8, 12, 8, 2, DARK) + rr(34, -8, 12, 8, 2, DARK) + ''.join(c(x, y, 3.5, lite(col)) for x, y in ((-18, -92), (0, -98), (18, -92), (-9, -78), (9, -78)))
def bed(w, who, quilt=LAV, col=WOOD):
    """머리맡이 왼쪽인 침대에 누워 자는 친구. who는 자는 얼굴이 든 그림"""
    n = int(w - 92) // 26; cols = [quilt, lite(quilt, .4), MUST, lite(CORAL, .3)]
    return rr(-w / 2, -108, 13, 108, 5, deep(col)) + rr(w / 2 - 12, -76, 12, 76, 5, deep(col)) + rr(-w / 2 + 8, -48, w - 18, 26, 6, WHITE) + rr(-w / 2 + 16, -72, 74, 30, 14, lite(BLUE, .6)) + g(who, -w / 2 + 58, -16, .92, -7) + p(f'M{-w / 2 + 82} -64Q{-w / 2 + 96} -74 {-w / 2 + 120} -70H{w / 2 - 18}V-16H{-w / 2 + 70}Q{-w / 2 + 66} -44 {-w / 2 + 82} -64Z', quilt) + ''.join(rr(-w / 2 + 92 + i * 26, -62 + j * 22, 20, 17, 3, cols[(i + j * 2 + 1) % 4]) for i in range(n) for j in range(2)) + rr(-w / 2 + 4, -22, w - 12, 12, 3, col)
def stairs(w, h, n, col=WOOD): return ''.join(rr(i * w / n, -(i + 1) * h / n, w - i * w / n, h / n + .5, 0, [col, deep(col, .95)][i % 2]) + rr(i * w / n - 3, -(i + 1) * h / n, w / n + 5, 5, 2, lite(col, .4)) for i in range(n)) + ''.join(rr((i + .5) * w / n - 2, -(i + 1) * h / n - 48, 5, 48, 2, WHITE) for i in range(n)) + ln(f'M{.5 * w / n} {-h / n - 50}L{(n - .5) * w / n} {-h - 50}', deep(col), 8)
def ladder(h, w=48, col=PALE): return ln(f'M{-w / 2} 0V{-h}M{w / 2} 0V{-h}', deep(col), 7) + ''.join(ln(f'M{-w / 2} {-y}H{w / 2}', col, 6) for y in range(20, int(h), 28))


# ---------- 부엌, 욕실, 놀이 ----------
def stove(): return rr(-52, -92, 104, 92, 7, '#e9e2d2') + rr(-40, -58, 80, 44, 6, NAVY) + rr(-32, -51, 64, 30, 4, '#e8b978') + g(loaf(), 0, -24, .7) + ln('M-34 -64H34', '#a9a18f', 5) + ''.join(c(x, -78, 5, CORAL) for x in (-34, -17, 17, 34)) + rr(-56, -99, 112, 10, 3, NAVY)
def fridge(col=MINT): return rr(-42, -168, 84, 168, 12, col) + ln('M-42 -112H42', deep(col), 4) + rr(26, -146, 7, 24, 3, WHITE) + rr(26, -98, 7, 34, 3, WHITE) + rr(-30, -92, 30, 24, 2, WHITE, 'transform="rotate(-6 -15 -80)"') + c(-15, -80, 7, MUST) + rr(-24, -150, 24, 20, 2, '#f3ddb0') + c(-12, -148, 3, CORAL) + ln('M-20 -60h22M-20 -52h16', deep(col), 3) + rr(-34, -5, 14, 7, 2, DARK) + rr(20, -5, 14, 7, 2, DARK)
def counter(w, col=MINT):
    n = max(1, round(w / 62)); s = (w - 8) / n
    return rr(-w / 2, -86, w, 86, 5, col) + ''.join(rr(-w / 2 + 7 + i * s, -72, s - 6, 60, 5, lite(col, .4)) + c(-w / 2 + 7 + (i + (.78 if i % 2 == 0 else .12)) * s, -46, 4, DARK) for i in range(n)) + rr(-w / 2 - 5, -93, w + 10, 11, 4, PALE)
def sinktap(): return rr(-34, -6, 68, 8, 3, '#c6d0d0') + ln('M0 -6V-30Q0 -42 14 -42Q24 -42 24 -30', '#a7b5b7', 7) + ln('M-14 -8v-10M14 -8v-6', CORAL, 5)
def bath(who=''): return ln('M66 -58V-104Q66 -118 52 -118H46', '#a7b5b7', 7) + p('M32 -118H60L54 -106H38Z', '#a7b5b7') + who + ''.join(c(x, y, r, WHITE) for x, y, r in ((-52, -64, 16), (-30, -70, 14), (-6, -64, 17), (18, -70, 15), (40, -64, 16), (-42, -80, 9), (28, -84, 10), (54, -78, 7))) + p('M-84 -60H84Q82 -14 50 -12H-50Q-82 -14 -84 -60Z', '#f3efe6') + rr(-90, -66, 180, 12, 6, WHITE) + ln('M-60 -34Q-54 -22 -40 -20', deep(CREAM), 4) + c(-46, -6, 8, MUST) + c(46, -6, 8, MUST) + g(ball(), 34, -72, .4)
def mirror(w=64, h=84): return el(0, 0, w / 2 + 7, h / 2 + 7, MUST) + el(0, 0, w / 2, h / 2, '#d6e6e6') + ln(f'M{-w * .2} {-h * .15}L{w * .05} {-h * .32}M{-w * .2} {h * .08}L{w * .2} {-h * .22}', WHITE, 5)
def towels(): return rr(-46, -4, 92, 7, 3, DARK) + p('M-40 0H-8V56H-40Z', PINK) + ln('M-40 42H-8', WHITE, 5) + p('M4 0H40V48H4Z', BLUE) + ln('M4 34H40M4 26H40', WHITE, 4)
def washer(): return rr(-42, -92, 84, 92, 8, '#ebe7dc') + rr(-34, -84, 40, 12, 3, BLUE) + c(20, -78, 6, CORAL) + c(0, -38, 27, '#b7c0bd') + c(0, -38, 20, '#a8cbd2') + p('M-17 -36Q-8 -46 0 -36T17 -36Q14 -20 0 -19Q-14 -20 -17 -36Z', LAV) + c(-6, -44, 4, WHITE) + c(5, -48, 3, WHITE)
def shirt(col): return p('M-12 0L-32 12L-24 28L-17 24V52H17V24L24 28L32 12L12 0Q0 9 -12 0Z', col) + ln('M-17 34H17M-17 43H17', lite(col), 4)
def pants(col): return p('M-17 0H17L21 50H5L0 18L-5 50H-21Z', col) + ln('M-17 5H17', lite(col), 4)
def washing(w, seed=0):
    r = random.Random(seed); n = int(w / 58); o = ln(f'M0 0Q{w / 2} 26 {w} 0', '#a59a83', 3)
    for i in range(n):
        t_ = (i + .5) / n; x, y = t_ * w, 13 * 4 * t_ * (1 - t_); col = r.choice(BRIGHT[:8]); k = r.choice([shirt, pants, lambda q: p('M-20 0H20V44H-20Z', q) + ln('M-20 34H20', lite(q), 5), lambda q: g(sock(q), 0, 34, .8)])
        o += g(k(col), x, y - 2, .92) + rr(x - 13, y - 7, 5, 13, 2, PALE) + rr(x + 8, y - 7, 5, 13, 2, PALE)
    return o
def piano(): return rr(-86, -124, 172, 124, 7, '#a5715c') + rr(-92, -130, 184, 11, 4, '#8a5b49') + rr(-60, -112, 50, 26, 4, '#b98672') + rr(10, -112, 50, 26, 4, '#b98672') + rr(-90, -66, 180, 12, 3, '#8a5b49') + rr(-80, -78, 160, 14, 2, WHITE) + ''.join(rr(-76 + i * 13, -78, 6, 9, 1, '#54504a') for i in range(13) if i % 7 not in (2, 6)) + rr(-32, -116, 64, 32, 2, WHITE) + ln('M-26 -106H-4M-26 -98H-4M6 -106H26M6 -98H26', '#b7ae9c', 3) + rr(-78, -54, 14, 54, 3, '#8a5b49') + rr(64, -54, 14, 54, 3, '#8a5b49') + ln('M-8 -4h6M4 -4h6', MUST, 5)
def guitar(): return rr(-5, -132, 10, 64, 2, DARK) + rr(-9, -146, 18, 18, 4, deep(DARK)) + p('M0 -76Q24 -76 20 -54Q18 -46 27 -36Q38 -2 0 0Q-38 -2 -27 -36Q-18 -46 -20 -54Q-24 -76 0 -76Z', '#d29a5e') + c(0, -42, 10, DARK) + rr(-14, -18, 28, 6, 2, DARK) + ln('M-2 -128V-16M2 -128V-16', CREAM, 1.4)
def drum(col=CORAL): return rr(-36, -44, 72, 44, 6, col) + ln('M-34 -38L-18 -8L0 -38L18 -8L34 -38', WHITE, 4) + el(0, -44, 38, 9, CREAM) + rr(-38, -8, 76, 8, 4, MUST)
def trumpet(): return ln('M-34 0H20M-14 0V12Q-14 18 -6 18H10Q18 18 18 8', MUST, 6) + p('M18 -4Q34 -6 44 -18V18Q34 6 18 4Z', MUST) + ln('M-8 -10v8M0 -10v8M8 -10v8', deep(MUST), 5)
def trumpet_(): return g(trumpet(), 0, -22)
def stand(): return ln('M0 -60V-4M0 -8L-18 0M0 -8L18 0', '#7d7a70', 4) + p('M-26 -100L26 -100L22 -62H-22Z', '#7d7a70') + p('M-20 -96H-1V-66H-18ZM1 -96H20L18 -66H1Z', WHITE) + ln('M-15 -88H-5M-15 -80H-5M6 -88H15M6 -80H15', '#a9a18f', 2.5)
def easel(inner, col=PALE): return ln('M0 -150L-40 0M0 -150L40 0M0 -140V-20', deep(col), 6) + rr(-44, -128, 88, 74, 3, WHITE) + inner + rr(-50, -56, 100, 8, 3, col)
def paints(): return ''.join(rr(-46 + i * 19, -20, 16, 20, 3, WHITE) + rr(-46 + i * 19, -24, 16, 9, 3, BRIGHT[i]) for i in range(5))
def brushes(): return ''.join(ln(f'M{x * .5} -20L{x} -54', PALE, 4) + el(x * 1.05, -58, 4, 8, q) for x, q in ((-14, CORAL), (-4, BLUE), (6, MUST), (16, GREEN))) + rr(-14, -28, 28, 28, 4, BLUE) + ln('M-14 -18H14', WHITE, 4)
def blocks(seed=0): return ''.join(g(rr(-13, -26, 26, 26, 4, BRIGHT[(i + seed) % 8]) + [c(0, -13, 6, WHITE), rr(-6, -19, 12, 12, 2, WHITE), p('M0 -21L8 -7H-8Z', WHITE)][i % 3], x, y, 1, a) for i, (x, y, a) in enumerate(((-28, 0, 0), (0, 0, 0), (28, 0, 0), (-14, -26, 0), (14, -26, 4), (0, -52, -5))))
def toytrain(n=3): return ''.join(ln(f'M{44 * i + 18} -12h14', DARK, 4) for i in range(n - 1)) + rr(-18, -26, 38, 18, 4, CORAL) + rr(-18, -44, 18, 22, 3, CORAL) + rr(-13, -39, 9, 9, 2, '#dfeaec') + rr(8, -38, 7, 14, 2, DARK) + c(12, -46, 6, '#eeeae0') + ''.join(rr(44 * i - 18, -28, 34, 20, 4, BRIGHT[i]) + ''.join(c(44 * i - 10 + j * 10, -30, 6, BRIGHT[(i + j + 3) % 8]) for j in range(3)) for i in range(1, n)) + ''.join(c(44 * i + x, -6, 7, DARK) + c(44 * i + x, -6, 2.5, CREAM) for i in range(n) for x in (-9, 9))
def teddy(col='#c9a37c'): return g(recolor(bear(), to={'#a98467': col, '#8d6b52': deep(col), '#d8c0a6': lite(col, .5)}) + g(cap('bow', CORAL), 0, -46, .8), k=.5)
def rocker(): return ln('M-46 -6Q0 16 46 -6', CORAL, 8) + rr(-26, -34, 8, 32, 3, PALE) + rr(16, -34, 8, 32, 3, PALE) + el(0, -44, 34, 18, CREAM) + p('M18 -50L30 -92L52 -78Q56 -66 44 -66L36 -40Z', CREAM) + p('M26 -90L12 -84L10 -56L22 -54Z', DARK) + c(39, -80, 3, INK) + rr(-14, -64, 26, 12, 5, BLUE) + ln('M-34 -46Q-50 -40 -46 -22', DARK, 8) + ln('M33 -70L6 -56', BLUE, 3)
def dollhouse(): return rr(-44, -72, 88, 72, 3, '#f0dcc4') + p('M-54 -68L0 -112L54 -68Z', CORAL) + ''.join(rr(x, y, 32, 26, 2, q) for x, y, q in ((-38, -64, '#cfe0e2'), (6, -64, '#f3e3b0'), (-38, -32, '#dfe7cf'), (6, -32, '#e7d3dc'))) + g(teddy(), -22, -39, .4) + g(plant(0), 22, -39, .3) + g(table(24, 12), -22, -6, 1) + g(plant(3), 22, -6, .3) + c(0, -86, 8, CREAM)
def globe(): return ln('M-24 -60A34 34 0 1 0 22 -18', MUST, 5) + c(0, -44, 25, '#a4c6cf') + p('M-20 -56Q-6 -70 2 -56Q0 -42 -12 -42Q-22 -44 -20 -56ZM6 -44Q20 -52 22 -38Q16 -24 8 -30Z', GREEN) + rr(-4, -14, 8, 10, 2, DARK) + rr(-20, -6, 40, 6, 3, DARK)
def telescope(): return ln('M0 -58L-28 0M0 -58L28 0M0 -58V0', DARK, 6) + g(rr(-44, -10, 60, 20, 4, NAVY) + rr(14, -13, 34, 26, 5, deep(NAVY)) + rr(-58, -6, 16, 12, 3, MUST) + rr(-12, -10, 6, 20, 0, MUST), 0, -66, 1, -28)
def trunk(col=WOOD): return p('M-48 -40Q-46 -66 -28 -66H28Q46 -66 48 -40Z', col) + rr(-48, -42, 96, 42, 4, deep(col, .92)) + ln('M-48 -40H48', deep(col, .7), 4) + rr(-32, -65, 9, 65, 0, MUST) + rr(23, -65, 9, 65, 0, MUST) + rr(-9, -46, 18, 15, 3, MUST)
def suitcase(col=BLUE): return ln('M-11 -50V-60H11V-50', DARK, 5) + rr(-36, -50, 72, 50, 7, col) + ln('M-20 -50V0M20 -50V0', deep(col), 5) + c(0, -24, 9, WHITE) + p('M0 -30L5 -20H-5Z', CORAL)
def gift(col=CORAL, k2=CREAM): return rr(-24, -38, 48, 38, 4, col) + rr(-28, -44, 56, 13, 3, deep(col, .94)) + rr(-5, -44, 10, 44, 0, k2) + p('M0 -44Q-22 -64 -20 -46ZM0 -44Q22 -64 20 -46Z', k2, f'stroke="{k2}" stroke-width="4"')
def boxes(): return rr(-40, -34, 58, 34, 2, '#cfa87c') + rr(-15, -34, 9, 34, 0, '#e9d3ab') + rr(-26, -64, 46, 30, 2, '#d9b48a') + rr(-7, -64, 8, 30, 0, '#efdcb8') + rr(20, -26, 32, 26, 2, '#c49a6d') + ln('M26 -14h18', '#efdcb8', 4)
def sewing(): return rr(-42, -10, 84, 10, 3, DARK) + p('M-34 -10V-52H30V-26H18V-40H-14V-10Z', CORAL) + ln('M24 -26v14', '#8d8d88', 3) + c(-28, -58, 7, MUST) + rr(8, -60, 10, 10, 2, LAV) + p('M4 -10Q24 -18 44 -10V-4H4Z', BLUE)
def thread(col): return rr(-10, -26, 20, 5, 2, PALE) + rr(-8, -21, 16, 16, 2, col) + ln('M-8 -16H8M-8 -11H8', lite(col), 2) + rr(-10, -5, 20, 5, 2, PALE)
def coats(): return rr(-4, -154, 8, 150, 3, DARK) + ln('M0 -140Q-26 -140 -26 -122M0 -140Q26 -140 26 -122M0 -4L-22 0M0 -4L22 0', DARK, 6) + g(shirt(NAVY), -26, -128, 1) + g(shirt(CORAL), 27, -128, .92) + g(cap('straw', GREEN), 0, -150, .8)
def boots(col=GREEN): return ''.join(p(f'M{x} -32H{x + 15}V-14H{x + 24}Q{x + 28} -14 {x + 28} 0H{x}Z', col) + ln(f'M{x} -26H{x + 15}', lite(col), 4) for x in (-30, 2))
def umbstand(): return ''.join(g(ln('M0 -20V-86Q0 -96 8 -96', DARK, 4) + p('M-8 -24L0 -82L8 -24Z', q), x, 0, 1, a) for x, q, a in ((-7, CORAL, -7), (3, BLUE, 3), (10, MUST, 10))) + p('M-20 -36H20L16 0H-16Z', PALE) + ln('M-19 -24H19M-17 -12H17', deep(PALE), 3)
def fishbowl(): return p('M-17 -52H17Q34 -40 30 -20Q26 0 0 0Q-26 0 -30 -20Q-34 -40 -17 -52Z', '#c8dfe2') + p('M-30 -32Q0 -26 30 -32Q34 0 0 0Q-34 0 -30 -32Z', '#a9cdd4') + g(clown(), 4, -20, .36) + ln('M-14 -3Q-20 -14 -14 -24', LEAF, 4) + rr(-19, -56, 38, 7, 3, WHITE)
def broom(col=MUST): return rr(-3, -120, 6, 84, 2, PALE) + p('M-10 -38H10L20 0H-20Z', col) + ln('M-9 -30H9', CORAL, 5) + ln('M-8 -20L-11 0M0 -20V0M8 -20L11 0', deep(col), 2.5)
def wallclock(col=CORAL): return c(0, 0, 30, col) + c(0, 0, 23, WHITE) + ''.join(c(math.sin(a) * 18, -math.cos(a) * 18, 1.8, NAVY) for a in (i * math.pi / 6 for i in range(12))) + ln('M0 0V-13M0 0L9 5', NAVY, 3.5)
def cradle(): return ln('M-42 -6Q0 14 42 -6', WOOD, 8) + g(mouse(1), -14, -14, .5) + p('M-46 -46H46L36 -8H-36Z', PALE) + ln('M-20 -46L-16 -8M4 -46V-8M26 -46L20 -8', deep(PALE), 4) + p('M-6 -50Q20 -58 46 -48V-34H-10Z', PINK)
def kite(col=CORAL): return ln('M0 34Q14 50 2 62T8 92', deep(CREAM, .8), 3) + p('M0 -36L26 -4L0 36L-26 -4Z', col) + p('M0 -36L26 -4H-26Z', lite(col, .3)) + ln('M0 -36V36M-26 -4H26', WHITE, 2.5) + ''.join(g(cap('bow', MUST), x, y, .42) for x, y in ((8, 50), (3, 66), (7, 84)))
def plane(col=MUST): return el(0, 0, 36, 11, col) + rr(-6, -24, 15, 48, 6, CORAL) + rr(-36, -15, 9, 20, 4, CORAL) + rr(35, -16, 5, 32, 2, DARK) + c(12, -8, 6, '#dfeaec')
def balloons(n=5, seed=0): return ''.join(ln(f'M0 0Q{x * .3:.0f} -50 {x} {y + 24}', '#a59a83', 2) for x, y in ((-34, -96), (0, -120), (34, -98), (-18, -138), (20, -146))[:n]) + ''.join(el(x, y, 20, 24, BRIGHT[(i + seed) % 7]) + el(x - 7, y - 9, 4, 6, lite(BRIGHT[(i + seed) % 7], .6)) + p(f'M{x - 4} {y + 28}h8l-4 -6Z', BRIGHT[(i + seed) % 7]) for i, (x, y) in enumerate(((-34, -96), (0, -120), (34, -98), (-18, -138), (20, -146))[:n]))
def chess(): return rr(-30, -8, 60, 8, 2, DARK) + ''.join(rr(-28 + i * 7, -8, 7, 4, 0, [CREAM, DARK][i % 2]) for i in range(8)) + ''.join(g(rr(-4, -12, 8, 12, 2, q) + c(0, -15, 5, q), x, -8, 1) for x, q in ((-20, CREAM), (-9, CORAL), (3, CREAM), (13, CORAL), (22, CREAM)))
def lunch(): return rr(-28, -14, 56, 14, 4, CORAL) + rr(-24, -20, 48, 9, 2, WHITE) + c(-14, -22, 6, GREEN) + c(0, -23, 7, MUST) + c(14, -22, 6, '#c4666a')
def shoes(col=CORAL): return ''.join(p(f'M{x} -14Q{x + 8} -18 {x + 12} -10Q{x + 24} -10 {x + 25} 0H{x}Z', col) + ln(f'M{x} -2H{x + 25}', WHITE, 3) for x in (-27, 2))


# ---------- 바깥 ----------
def leaves(x, y, r, a, b, n=5, seed=0):
    rnd = random.Random(seed); o = c(x, y, r, a)
    for i in range(n): t_ = i * 2 * math.pi / n + rnd.random(); o += c(x + math.cos(t_) * r * .62, y + math.sin(t_) * r * .55, r * .55, a)
    for _ in range(n * 2): t_, q = rnd.random() * 6.28, r * .95 * rnd.random() ** .5; u, v = x + math.cos(t_) * q, y + math.sin(t_) * q; o += ln(f'M{u - 7:.0f} {v:.0f}q7 -7 14 0', b, 3.5)
    return o
def bigtree(seed=0, a=GREEN, b=LEAF, bits='', col=DARK):
    r = random.Random(seed); o = p('M-15 0Q-10 -50 -14 -96H14Q10 -50 17 0Q28 4 34 6H-32Q-22 2 -15 0Z', col) + ln('M0 -84L-34 -124M2 -90L36 -130M-5 -24q4 -8 2 -16M6 -46q3 -8 1 -14', deep(col), 5)
    o += leaves(0, -190, 60, a, b, 7, seed) + leaves(-46, -146, 38, deep(a, .95), b, 5, seed + 1) + leaves(48, -150, 38, a, b, 5, seed + 2) + leaves(0, -136, 36, deep(a, .97), b, 5, seed + 3)
    if bits: o += ''.join(g(bits, r.randint(-70, 70), r.randint(-226, -122), .3, r.randint(-20, 20)) for _ in range(9))
    return o
def cottage(wall='#efe3cb', roof=CORAL, door=BLUE, seed=0):
    r = random.Random(seed); o = rr(36, -196, 24, 56, 3, '#b59a86') + rr(32, -202, 32, 10, 3, '#9c8270') + rr(-78, -104, 156, 104, 4, wall) + p('M-96 -98L-52 -178H52L96 -98Z', roof)
    o += ''.join(ln('M%d %d' % (-80 + j * 8 + 0, -108 - j * 18) + ''.join('q10 10 20 0' for _ in range(8 - j)), deep(roof), 3) for j in range(4))
    o += p('M-16 0V-46Q-16 -62 0 -62Q16 -62 16 -46V0Z', door) + c(9, -26, 3, MUST) + rr(-6, -50, 12, 12, 3, lite(door, .6)) + rr(-24, -4, 48, 6, 2, '#c9bda6')
    for x in (-50, 50): o += rr(x - 17, -78, 34, 32, 4, WHITE) + rr(x - 13, -74, 26, 24, 2, '#c9dde0') + ln(f'M{x} -74v24M{x - 13} -62h26', WHITE, 3) + rr(x - 19, -44, 38, 9, 2, DARK) + ''.join(c(x - 13 + i * 9, -47, 5, r.choice([PINK, MUST, CORAL, LAV])) for i in range(4))
    return o + c(0, -132, 14, WHITE) + c(0, -132, 10, '#c9dde0') + ln('M0 -142v20M-10 -132h20', WHITE, 2.5)
def booth(col, row, sign=''):
    n = 7; o = rr(-84, -150, 9, 150, 2, DARK) + rr(75, -150, 9, 150, 2, DARK) + rr(-76, -112, 152, 60, 0, deep(CREAM, .93)) + ''.join(g(s, x, -58, k) for s, x, k in row) + rr(-90, -60, 180, 60, 5, WOOD) + ln('M-88 -40H88M-88 -20H88', deep(WOOD), 3) + rr(-94, -65, 188, 10, 3, PALE) + (rr(-34, -44, 68, 30, 5, WHITE) + sign)
    return o + ''.join(p(f'M{-98 + i * 28} -156h28v26a14 13 0 0 1 -28 0Z', [col, WHITE][i % 2]) for i in range(n)) + rr(-100, -166, 200, 12, 4, deep(col))
def tent(col=MUST): return p('M0 -120L-96 0H96Z', col) + p('M0 -120L-48 0H48Z', lite(col, .35)) + p('M0 -96L-27 0H27Z', '#8a7b66') + p('M0 -96L-27 0H-40Q-10 -40 0 -96Z', WHITE) + ln('M0 -120V-140', DARK, 5) + p('M0 -140L24 -132L0 -122Z', CORAL) + ln('M-96 0l-16 6M96 0l16 6', DARK, 3)
def bench(col=WOOD): return rr(-52, -26, 7, 26, 2, DARK) + rr(45, -26, 7, 26, 2, DARK) + rr(-58, -32, 116, 9, 3, col) + rr(-58, -56, 116, 8, 3, col) + rr(-58, -44, 116, 8, 3, col) + rr(-48, -58, 6, 30, 1, DARK) + rr(42, -58, 6, 30, 1, DARK)
def fountain(): return el(0, 0, 96, 24, '#c3beb0') + el(0, -6, 86, 19, '#a9cdd4') + rr(-12, -66, 24, 62, 4, '#c3beb0') + el(0, -66, 46, 12, '#d5d0c3') + el(0, -69, 38, 8, '#a9cdd4') + rr(-6, -100, 12, 34, 3, '#c3beb0') + ln('M0 -102Q-26 -128 -34 -70M0 -102Q26 -128 34 -70M-42 -62Q-60 -50 -62 -12M42 -62Q60 -50 62 -12M0 -102V-120', '#d5e8ea', 5) + ln('M-60 -4h20M30 -2h26M-10 6h20', '#d5e8ea', 3)
def mat(w=220, h=44, col=CORAL):
    o = ''
    for i in range(8):
        a, b = -w / 2 + i * w / 8, -w / 2 + (i + 1) * w / 8; o += p(f'M{a + 14} {-h}H{b + 14 if i < 7 else b - 14}L{b} 0H{a}Z' if False else f'M{a * .88:.0f} {-h}H{b * .88:.0f}L{b:.0f} 0H{a:.0f}Z', [col, lite(col, .5)][i % 2])
    return o + ''.join(p(f'M{-w / 2 * (.88 + .12 * t0):.0f} {-h + h * t0:.0f}H{w / 2 * (.88 + .12 * t0):.0f}V{-h + h * t0 + h / 6:.0f}H{-w / 2 * (.88 + .12 * t0):.0f}Z', WHITE, 'fill-opacity=".45"') for t0 in (.1, .43, .76))
def swing(a, b): return ln('M-90 0L-66 -170M-90 0M-42 0L-66 -170M90 0L66 -170M42 0L66 -170', WOOD, 8) + ln('M-74 -170H74', DARK, 9) + g(ln('M-14 0V112M14 0V112', '#a59a83', 3) + rr(-22, 110, 44, 7, 3, CORAL) + g(a, 0, 114, .78), -32, -168, 1, 5) + g(ln('M-14 0V112M14 0V112', '#a59a83', 3) + rr(-22, 110, 44, 7, 3, BLUE) + g(b, 0, 114, .78), 32, -168, 1, -5)
def slide(who, col=CORAL): return g(ladder(118, 36), -62, 0, 1, 6) + rr(-66, -122, 46, 9, 3, DARK) + ln('M-24 -4V-116', DARK, 7) + p('M-26 -122Q10 -112 34 -56Q50 -16 86 -14V-2Q38 0 20 -44Q2 -92 -26 -104Z', col) + ln('M-24 -122Q12 -112 36 -58Q52 -20 86 -16', lite(col), 5) + g(who, 22, -58, .72, 16)
def seesaw(a, b): return p('M-18 0L0 -34L18 0Z', BLUE) + g(rr(-104, -5, 208, 11, 4, MUST) + ln('M-68 -4v-20M68 -4v-20', DARK, 5) + g(a, -88, -4, .8) + g(b, 88, -4, .8, 0), 0, -36, 1, -9)
def sandbox(): return el(0, 0, 96, 28, WOOD) + el(0, -5, 86, 22, '#ecd9ac') + p('M-14 -10L-8 -44H-2V-52H6V-44H12L18 -10Z', '#dcc48c') + rr(-34, -30, 18, 20, 2, '#dcc48c') + rr(20, -30, 18, 20, 2, '#dcc48c') + p('M1 -52V-66L14 -60L1 -55Z', CORAL) + p('M-66 -20H-46L-49 0H-63Z', CORAL) + ln('M-66 -20Q-56 -36 -46 -20', deep(CORAL), 3) + ln('M52 -6L68 -24', BLUE, 5) + p('M48 -10l10 8l-12 6Z', BLUE)
def signpost(): return rr(-5, -112, 10, 112, 3, DARK) + p('M-44 -106H28L42 -94L28 -82H-44Z', PALE) + p('M44 -74H-26L-40 -62L-26 -50H44Z', PALE) + ln('M-32 -94H16M-14 -62H32', deep(PALE), 4)
def postbox(col=CORAL): return rr(-5, -50, 10, 50, 2, DARK) + p('M-26 -48V-72Q-26 -88 -8 -88H26V-48Z', col) + rr(-20, -72, 24, 5, 2, deep(col)) + rr(12, -106, 4, 24, 1, DARK) + rr(12, -106, 18, 11, 2, MUST)
def hive(): return ''.join(rr(-w / 2, y, w, 17, 8, q) for w, y, q in ((40, -84, MUST), (58, -68, '#d1a951'), (68, -52, MUST), (62, -36, '#d1a951'))) + c(0, -34, 8, DARK) + rr(-42, -20, 84, 8, 3, WOOD) + rr(-34, -12, 8, 12, 2, DARK) + rr(26, -12, 8, 12, 2, DARK)
def bee(): return el(0, 0, 11, 8, MUST) + ln('M-2 -7v14M4 -6v12', INK, 3) + el(-3, -10, 5, 8, '#e8f0f0') + el(5, -10, 5, 8, '#e8f0f0') + c(-8, -1, 1.6, INK)
def moth(col=PINK): return el(-8, -5, 8, 10, col, 'transform="rotate(-24 -8 -5)"') + el(8, -5, 8, 10, col, 'transform="rotate(24 8 -5)"') + el(-6, 7, 5, 6, lite(col)) + el(6, 7, 5, 6, lite(col)) + rr(-1.8, -9, 3.6, 20, 2, INK)
def birdhouse(col=BLUE): return rr(-4, -62, 8, 62, 2, DARK) + rr(-22, -106, 44, 46, 3, col) + p('M-32 -102L0 -132L32 -102Z', DARK) + c(0, -86, 9, '#5d564b') + ln('M0 -72h1', DARK, 6)
def cart(fill, col=WOOD): return ''.join(fill) + rr(-66, -58, 132, 32, 4, col) + ln('M-64 -42H64', deep(col), 3) + ln('M66 -50L104 -62', deep(col), 7) + ''.join(c(x, -16, 17, DARK) + c(x, -16, 11, PALE) + ln(f'M{x} -27v22M{x - 11} -16h22', DARK, 3) for x in (-38, 36))
def barrow(fill, col=GREEN): return ''.join(fill) + p('M-44 -46H40L22 -14H-26Z', col) + ln('M38 -42L74 -50M18 -14L30 0', DARK, 6) + c(-34, -10, 11, DARK) + c(-34, -10, 4, PALE)
def bike(col=CORAL): return ''.join(c(x, -22, 22, 'none', f'stroke="{NAVY}" stroke-width="4"') + ln(f'M{x} -44v44M{x - 22} -22h44', '#c9cec9', 1.6) for x in (-40, 40)) + ln('M-40 -22L-14 -56H26L-2 -22ZM40 -22L24 -66M-2 -22L-18 -64', col, 5) + rr(-32, -69, 26, 7, 3, DARK) + ln('M24 -66Q34 -74 40 -62', DARK, 5) + p('M30 -58H58L53 -36H35Z', PALE) + c(38, -61, 6, PINK) + c(48, -63, 6, MUST)
def well(): return rr(-48, -46, 96, 46, 5, '#bfb8a8') + ''.join(rr(-44 + (i % 4) * 23 + (j % 2) * 5, -42 + j * 14, 18, 10, 3, '#d3cdbf') for j in range(3) for i in range(4)) + rr(-54, -54, 108, 11, 4, '#a9a18f') + rr(-42, -120, 7, 68, 1, DARK) + rr(35, -120, 7, 68, 1, DARK) + p('M-62 -114L0 -156L62 -114Z', CORAL) + ln('M-38 -100H38M0 -100V-76', '#a59a83', 4) + tub_(26, WOOD).replace('<path', '<path transform="translate(0 -44)"')
def picket(w): return ''.join(p(f'M{-w / 2 + i * 22} 0V-36L{-w / 2 + i * 22 + 6} -44L{-w / 2 + i * 22 + 12} -36V0Z', WHITE) for i in range(int(w // 22))) + rr(-w / 2 - 4, -32, w, 5, 1, deep(CREAM)) + rr(-w / 2 - 4, -14, w, 5, 1, deep(CREAM))
def log(): return rr(-52, -28, 96, 28, 13, WOOD) + ln('M-34 -20H18M-20 -10H26', deep(WOOD), 3) + el(44, -14, 11, 14, PALE) + el(44, -14, 5, 7, deep(PALE)) + g(sprout(), -26, -26, .5)
def stump(): return p('M-30 0Q-24 -14 -24 -30H24Q24 -14 32 0Z', WOOD) + el(0, -30, 25, 8, PALE) + el(0, -30, 13, 4, deep(PALE)) + ln('M-10 -20v12M8 -18v10', deep(WOOD), 3)
def logs(): return ''.join(c(x, y, 14, WOOD) + c(x, y, 9.5, PALE) + c(x, y, 4, deep(PALE)) for x, y in ((-42, -14), (-14, -14), (14, -14), (42, -14), (-28, -38), (0, -38), (28, -38), (-14, -62), (14, -62)))
def rock(k2=0): return p('M-34 0Q-42 -22 -20 -30Q-4 -44 16 -32Q40 -26 34 0Z', ['#bdb7a9', '#c9c3b4', '#aeb0a8'][k2 % 3]) + p('M-18 -22Q-6 -34 10 -28Q-4 -24 -18 -22Z', '#dad5c8') + ln('M8 -12h12', '#a19b8d', 3)
def reed(seed=0): r = random.Random(seed); return ''.join(ln(f'M{x} 0Q{x + r.randint(-6, 6)} {-h / 2:.0f} {x + r.randint(-8, 8)} {-h}', LEAF, 4) + (rr(x - 4, -h - 16, 8, 26, 4, '#9a7455') if i % 2 else '') for i, (x, h) in enumerate((x, r.randint(38, 74)) for x in (-20, -10, 0, 11, 21)))
def pad_(fl=0): return el(0, 0, 28, 11, '#86a57f') + p('M0 0L26 -8L28 2Z', '#a9cdd4') + ln('M-18 0H-2M-10 -5L0 0', LEAF, 2) + (g(''.join(el(0, -9, 5, 10, '#e9c1ba', f'transform="rotate({a})"') for a in (-70, -35, 0, 35, 70)) + el(0, -4, 6, 4, MUST), -8, -2) if fl else '')
def rowboat(who, col=CORAL): return g(who, -14, -10, .9) + p('M-78 -36Q-60 -26 0 -26Q60 -26 80 -38Q74 0 44 4H-44Q-72 0 -78 -36Z', col) + ln('M-74 -26Q-40 -16 0 -16Q50 -16 76 -28', WHITE, 5) + ln('M22 -46L62 10', PALE, 6) + el(66, 16, 8, 14, PALE, 'transform="rotate(-34 66 16)"')
def skyballoon(who, col=CORAL):
    return ln('M-34 -84L-20 -34M34 -84L20 -34', '#a59a83', 3) + g(who, 0, -14, .5) + p('M-24 -36H24L19 0H-19Z', PALE) + ln('M-22 -24H22M-21 -12H21', deep(PALE), 3) + p('M-34 -82Q-86 -130 -72 -178Q-52 -228 0 -228Q52 -228 72 -178Q86 -130 34 -82Z', col) + p('M-14 -82Q-44 -140 -30 -200Q-16 -228 0 -228Q16 -228 30 -200Q44 -140 14 -82Z', WHITE) + p('M-5 -82Q-14 -150 0 -228Q14 -150 5 -82Z', col) + ''.join(p(f'M{-72 + i * 24} -166h24q-12 22 -24 0Z', MUST) for i in range(6)) + rr(-36, -88, 72, 8, 3, deep(col))
def cloud(k=1): return g(el(0, 0, 52, 17, WHITE) + c(-20, -12, 18, WHITE) + c(8, -18, 24, WHITE) + c(32, -8, 14, WHITE), k=k)
def bushy(seed=0, a=GREEN, b=LEAF, bits=()):
    r = random.Random(seed); return leaves(-28, -22, 26, a, b, 5, seed) + leaves(26, -20, 24, deep(a, .96), b, 5, seed + 1) + leaves(0, -36, 28, lite(a, .08), b, 5, seed + 2) + rr(-52, -6, 104, 7, 3, deep(a, .9)) + ''.join(g(''.join(c(math.cos(q) * 5, math.sin(q) * 5, 4.4, col) for q in (0, 1.57, 3.14, 4.71)) + c(0, 0, 3, WHITE), r.randint(-44, 44), r.randint(-54, -12)) for col in bits for _ in range(4))
def bed_(w, rows, art, k=.6, step=30): return p(f'M{-w / 2 + 10} {-rows * 30 - 6}H{w / 2 - 10}L{w / 2} 0H{-w / 2}Z', '#a98c70') + ''.join(ln(f'M{-w / 2 + 10} {-8 - j * 30}H{w / 2 - 10}', '#937659', 4) + ''.join(g(art((i + j) % 5), -w / 2 + 24 + i * step, -10 - j * 30, k) for i in range(int((w - 30) / step))) for j in reversed(range(rows)))
def pots3(): return g(plant(3), -34, 0, .9) + g(plant(4, BLUE), 0, 4, .8) + g(plant(2, MUST), 34, 0, .9)
def fire(): return ''.join(c(math.cos(a) * 34, math.sin(a) * 11, 8, '#bdb7a9') for a in (i * .7 for i in range(9))) + ln('M-20 -2L18 -12M20 -2L-18 -12', DARK, 9) + p('M-18 -10Q-22 -34 -4 -52Q0 -38 8 -40Q22 -26 16 -10Q0 -2 -18 -10Z', '#e0a05c') + p('M-8 -10Q-10 -24 2 -32Q12 -20 8 -10Q0 -6 -8 -10Z', '#f2d98c')


# ---------- 숨는 물건 (가운데가 원점) ----------
def woodduck(): return rr(-36, 16, 66, 8, 3, WOOD) + ''.join(c(x, 27, 10, CORAL) + c(x, 27, 4, CREAM) for x in (-22, 16)) + p('M-40 -8Q-22 -2 -8 -8H34Q38 16 8 17H-16Q-38 14 -40 -8Z', '#e6c67f') + c(20, -18, 17, '#e6c67f') + p('M34 -22L50 -15L34 -11Z', '#cf8a56') + c(24, -22, 3, INK) + p('M-22 -2Q-8 14 10 0Z', '#cfa85c')
def snail(): return p('M-40 32Q-44 22 -28 22H18Q26 22 26 4Q26 -12 36 -12Q46 -12 44 4Q42 32 20 32Z', '#d9c3a0') + ln('M34 -10L30 -26M41 -10L46 -26', '#d9c3a0', 4) + c(30, -28, 3.5, INK) + c(46, -28, 3.5, INK) + c(-8, 0, 28, '#c48a6a') + ln('M-8 0Q0 -8 4 2Q4 14 -10 14Q-24 12 -23 -3Q-20 -19 -4 -19Q14 -18 15 2', '#e6c3a3', 4.5)
def paperboat(): return p('M-44 4H44L26 32H-26Z', WHITE) + p('M-24 4L0 -34L24 4Z', '#ebe4d4') + p('M0 -34L24 4H0Z', '#d9d1bf') + p('M-44 4L-18 18L-26 32ZM44 4L18 18L26 32Z', '#e3dccb') + ln('M-44 4L0 18L44 4', '#cfc7b4', 2)
def bluebird(): return p('M-26 8L-52 22L-46 6L-30 -4Z', '#5f86a8') + p('M-32 6Q-30 -26 4 -26Q34 -26 32 2Q30 28 0 28Q-26 28 -32 6Z', '#7fa3c4') + p('M30 -4Q34 28 0 28Q-4 6 30 -4Z', '#e6b98f') + p('M-28 0Q-10 -14 8 2Q-4 20 -28 0Z', '#5f86a8') + c(16, -12, 3.6, INK) + p('M30 -12L44 -6L31 -2Z', '#dca25b') + ln('M-4 28v9M8 28v9', '#dca25b', 3.5)
def specs(): return ''.join(c(x, 0, 18, '#dfeaec', f'stroke="{DARK}" stroke-width="6"') for x in (-23, 23)) + ln('M-5 -3Q0 -9 5 -3M-41 -3L-50 -14M41 -3L50 -14', DARK, 6) + ln('M-30 -4l8 -8M16 -4l8 -8', WHITE, 3.5)
def harp(): return rr(-42, -18, 84, 36, 7, '#7f9ba3') + rr(-42, -5, 84, 14, 0, '#c78b6c') + ''.join(rr(-34 + i * 12, -2, 7, 8, 1, '#6d5a4c') for i in range(6)) + rr(-34, -13, 68, 4, 2, '#c9d6d8') + rr(-46, -16, 9, 32, 3, MUST) + rr(37, -16, 9, 32, 3, MUST)
def spintop(): return rr(-4, -40, 8, 22, 3, DARK) + p('M-36 -12Q-34 -22 0 -22Q34 -22 36 -12Q34 8 4 32H-4Q-34 8 -36 -12Z', CORAL) + p('M-36 -12Q0 0 36 -12L31 0Q0 12 -31 0Z', MUST) + p('M-12 24H12L2 40H-2Z', DARK)
def plume(): return p('M-34 34Q-40 -6 -6 -28Q20 -44 38 -38Q40 -14 22 8Q4 30 -26 28Z', '#a9c3cf') + p('M-26 28Q4 30 22 8Q40 -14 38 -38Q14 -10 -26 28Z', '#8caabc') + ln('M-42 42Q-12 6 34 -34', WHITE, 4) + ln('M-6 -28L-2 -4M12 20L6 0', '#dbe7ea', 3)
def pocketwatch(): return ln('M0 -30Q24 -52 40 -30T34 4', MUST, 4) + c(0, -30, 7, 'none', f'stroke="{MUST}" stroke-width="5"') + c(0, 6, 32, MUST) + c(0, 6, 24, WHITE) + ''.join(c(math.sin(i * math.pi / 2) * 18, 6 - math.cos(i * math.pi / 2) * 18, 2.4, INK) for i in range(4)) + ln('M0 6V-8M0 6L10 12', INK, 4)
def sprinkler(): return ln('M-20 -10Q-48 -14 -40 14Q-36 24 -22 22', '#7fa394', 7) + p('M22 14L46 -18L38 -24L18 -4Z', '#7fa394') + p('M34 -30L54 -14L48 -8L28 -24Z', '#a9c9b9') + p('M-24 -14H22L26 32H-28Z', '#8fb5a4') + ln('M-25 4H23M-27 20H25', '#c9dfd3', 4) + ln('M-18 -14Q0 -38 18 -14', '#7fa394', 6)
def padlock(): return ln('M-17 -4V-18Q-17 -36 0 -36Q17 -36 17 -18V-4', '#9aa9ad', 9) + rr(-29, -8, 58, 44, 9, '#c9a15a') + rr(-24, -3, 48, 7, 3, '#dfc083') + c(0, 12, 6.5, DARK) + p('M-4 13H4L6 27H-6Z', DARK)
def ladybug(): return ln('M-30 -4l-10 -6M-30 10l-12 2M-24 22l-9 8M30 -4l10 -6M30 10l12 2M24 22l9 8M-8 -28l-8 -12M8 -28l8 -12', INK, 3.5) + c(0, -22, 15, INK) + el(0, 6, 31, 30, '#cf6f62') + ln('M0 -24V36', INK, 4) + ''.join(c(x, y, 5.5, INK) for x, y in ((-15, -4), (15, -4), (-17, 15), (17, 15), (-7, 27), (7, 27))) + c(-6, -26, 2.6, WHITE) + c(6, -26, 2.6, WHITE)
def comb(): return p('M-44 -18Q0 -34 44 -18V0H-44Z', '#b98a6a') + ''.join(rr(-43 + i * 9.4, -4, 5.6, 30, 2, '#b98a6a') for i in range(10)) + ln('M-34 -14Q0 -25 34 -14', '#d9b596', 4)
def fircone(): return ''.join(p(f'M{x - 9} {y - 8}Q{x - 11} {y + 8} {x} {y + 9}Q{x + 11} {y + 8} {x + 9} {y - 8}Z', q) for y, xs, q in ((30, (0,), '#7f5e43'), (20, (-9, 9), '#94704f'), (8, (-18, 0, 18), '#a27c59'), (-4, (-22, -7, 8, 22), '#94704f'), (-16, (-16, 0, 16), '#a27c59'), (-27, (-8, 8), '#94704f'), (-36, (0,), '#a27c59')) for x in xs) + ln('M0 -44V-52', '#7f5e43', 5)
def scroll(): return p('M-34 -16H30V18H-34Z', '#ead9b4') + ln('M-22 -6H-8M-22 4H-10M14 -6H22M14 4H22', '#c4ae80', 3) + el(-34, 1, 8, 19, '#d9c08c') + el(-34, 1, 3.5, 10, '#b79d68') + el(32, 1, 8, 19, '#d9c08c') + rr(-5, -18, 11, 38, 2, CORAL) + p('M0 18L-8 36L1 30L10 36L4 18Z', CORAL)
def tallkey(): return g(key('#d3a94f', '#a5803a'), 0, 0, 1)
def lightstick(): return g(candle('#f4ecd9', '#e2a24d') + ln('M-10 -8q5 8 3 14', '#ded3bb', 4), 0, 2, .98) + ln('M22 28Q36 24 30 38', '#8a7462', 5)
def woodspoon(): return g(spoon('#c99a68', '#e2bf94'), 0, 0, 1)
HIDE = dict(bell=bell, mushroom=mush, duck=woodduck, key=tallkey, mitten=lambda: g(mitten('#8fae8a', '#e3c98f'), -6, 0), snail=snail, boat=paperboat, spoon=woodspoon, acorn=acorn, bird=bluebird, glasses=specs, candle=lightstick,
            harmonica=harp, top=spintop, feather=plume, watch=pocketwatch, yarn=yarn, can=sprinkler, pinecone=fircone, lock=padlock, ladybird=ladybug, comb=comb, scroll=scroll, shell=shell)
