"""퍼즐 맞추기의 그림: 그림 퍼즐의 배경 여섯 곳(640x480), 이야기의 박물관, 첫 화면 칸.
배경에는 어느 조각에나 볼 것이 있게 한다. 빈 하늘만 있는 조각이 여럿이면 어느 자리인지 알 수 없다."""
import math, random
from parts import *  # noqa: F403
from friends import *  # noqa: F403
from dinos import ORDER, skeleton

PW, PH = 640, 480
def cloud(x, y, k=1): return g(el(0, 0, 60, 18, '#f8f7f0') + c(-22, -12, 20, '#f8f7f0') + c(10, -18, 26, '#f8f7f0') + c(34, -6, 16, '#f8f7f0'), x, y, k)
def bird(x, y, k=1): return g(ln('M-16 -6Q-8 -14 0 0Q8 -14 16 -6', '#7d8f94', 4), x, y, k)
def kite(x, y, a, b): return g(p('M0 -38L26 0L0 40L-26 0Z', a) + p('M0 -38L26 0L0 0ZM0 40L-26 0L0 0Z', b) + ln('M0 40Q14 56 0 70T0 100', '#8a7462', 3), x, y, 1, 14)
def balloon(x, y, q): return g(ln('M0 0Q8 40 0 90', '#84705f', 3) + el(0, -34, 30, 37, q) + el(-9, -46, 7, 11, '#fff', 'opacity=".35"') + p('M-6 7H6L0 -2Z', q), x, y)
def bow(x, y, r): return ''.join(ln(f'M{x - r + i * 17} {y}A{r - i * 17} {r - i * 17} 0 0 1 {x + r - i * 17} {y}', q, 17.5) for i, q in enumerate(['#d08f7e', '#e3bd78', '#a9c08a', '#8fb3c6', '#a9a0c6']))
def flowers(y, seed, n=11):
    z = random.Random(seed); return ''.join(g(flower(i % 5, z.randint(24, 40)), 22 + i * 60 + z.randint(-12, 12), y + z.randint(-10, 14), round(z.uniform(.62, .85), 2)) for i in range(n))
def sky(q): return rr(0, 0, PW, PH, 0, q)


def castle():
    towers = ''.join(rr(a - 24, -190, 48, 190, 0, '#f3ebf0') + p(f'M{a - 34} -188L{a} -258L{a + 34} -188Z', q) + rr(a - 8, -160, 16, 26, 8, '#8d7f9f') for a, q in ((-96, '#c5838a'), (96, '#8f93b8')))
    house = g(rr(-90, -120, 180, 120, 0, '#e9dfe6') + towers + rr(-30, -240, 60, 160, 0, '#f3ebf0') + p('M-42 -238L0 -318L42 -238Z', '#d79c86') + rr(-10, -205, 20, 32, 10, '#8d7f9f') + p('M-26 0V-46Q-26 -72 0 -72Q26 -72 26 -46V0Z', '#a07a5c'), 118, 292, .72)
    s = sky('#c9dde6') + bow(330, 330, 270) + cloud(66, 60) + cloud(560, 52, .9) + bird(300, 26) + bird(420, 44, .8) + cloud(330, 170, .7) + balloon(400, 210, '#dcb45f') + p('M0 300Q160 220 330 270T640 240V480H0Z', '#b3cba6') + house
    return s + tree(560, 292, .72, '#d9a9ad', '#cb9599') + tree(618, 310, .55, '#8fa67f', '#7c9270') + p('M0 340Q300 290 640 340V480H0Z', '#98b586') + flowers(474, 3)
def yard():
    s = sky('#cfe0e2') + c(566, 62, 34, '#e8c67f') + ''.join(ln(f'M{566 + math.cos(a) * 46:.0f} {62 + math.sin(a) * 46:.0f}L{566 + math.cos(a) * 58:.0f} {62 + math.sin(a) * 58:.0f}', '#e8c67f', 6) for a in [i * math.pi / 5 for i in range(10)]) + cloud(390, 58, .9) + bird(290, 40) + kite(268, 96, '#c5838a', '#dcb45f') + cloud(40, 50, .7)
    s += p('M0 270Q200 210 400 250T640 230V480H0Z', '#b7ccb4') + rr(24, 140, 200, 170, 0, '#efe1c6') + p('M4 146L124 58L244 146Z', '#bd7f6b') + rr(168, 62, 24, 50, 3, '#a56c5a') + rr(100, 210, 52, 100, 6, '#8a6a4c') + rr(42, 186, 42, 42, 5, '#9fc0cc') + rr(168, 186, 42, 42, 5, '#9fc0cc')
    s += tree(590, 330, 1.05, '#8fa67f', '#7c9270') + ln('M230 130Q390 200 545 140', '#a08a6a', 3) + ''.join(p(f'M{250 + i * 42} {y}h26l-13 30Z', q) for i, (y, q) in enumerate(zip([143, 153, 161, 164, 162, 155, 146], ['#c5838a', '#dcb45f', '#7f9ba3', '#a3b98d', '#c98a5e', '#8f93b8', '#c5838a'])))
    return s + p('M0 330Q300 296 640 330V480H0Z', '#9db98a') + g(ball(), 596, 436, .9) + flowers(476, 8, 9)
def hill():
    s = sky('#cfe0e2') + cloud(90, 60) + cloud(540, 84, .9) + bird(210, 50) + bird(440, 40, .8) + balloon(52, 200, '#c5838a') + balloon(596, 196, '#dcb45f') + balloon(330, 90, '#8f93b8') + balloon(196, 170, '#a3b98d') + balloon(462, 176, '#d79c86')
    return s + p('M0 330Q180 250 360 300T640 270V480H0Z', '#b7ccb4') + tree(140, 326, .5, '#8fa67f', '#7c9270') + tree(520, 312, .55, '#d3a56a', '#c4945a') + p('M0 380Q300 340 640 380V480H0Z', '#9db98a') + flowers(478, 5)
def lake():
    s = sky('#d3dfda') + c(90, 74, 34, '#e8c67f') + cloud(460, 56) + cloud(250, 90, .7) + bird(180, 50) + bird(340, 40, .8) + p('M0 240L110 130L200 220L310 110L430 226L540 140L640 230V480H0Z', '#a9bfc0') + p('M110 130L138 158L112 166L84 158ZM310 110L342 142L312 152L282 138ZM540 140L566 162L540 170L514 160Z', '#eef2ec')
    s += p('M0 280Q200 200 400 250T640 230V480H0Z', '#b7ccb4') + tree(70, 330, 1.1, '#8fa67f', '#7c9270') + fir(596, 330, 1.1, '#7a9a86') + tree(500, 290, .7, '#d3a56a', '#c4945a') + fir(200, 276, .6, '#86a590') + tree(300, 268, .5, '#cf9a7a', '#bf8868')
    return s + p('M0 330Q300 290 640 330V480H0Z', '#9db98a') + p('M170 376Q320 330 480 366Q560 390 440 408Q260 420 170 376Z', '#93b8c2') + ln('M250 372h60M370 384h50', '#b5d0d6', 4) + g(boat(), 330, 356, .7) + flowers(478, 2)
def beach():
    s = sky('#cfe2e6') + c(86, 72, 34, '#e8c67f') + cloud(250, 60) + cloud(470, 92, .8) + bird(370, 46) + bird(560, 56, .8) + rr(0, 200, PW, 130, 0, '#8fb9c4') + ln('M30 232h70M180 256h90M330 228h60M430 270h90M560 240h50M80 290h80M280 296h70', '#b9d6da', 5)
    s += g(lighthouse(), 566, 190, 1.7) + p('M500 262Q560 226 640 238V290H490Z', '#a9b09a') + g(boat(), 190, 214, 1.1) + g(boat(), 380, 236, .7) + p('M0 320Q160 296 330 318T640 306V480H0Z', '#ecdcb4') + ln('M0 322Q160 298 330 320T640 308', '#fbf8ee', 7)
    s += g(ln('M0 0L-16 -150', '#8a7462', 7) + p('M-116 -108Q-96 -190 -16 -190Q64 -190 84 -128Q56 -142 34 -124Q8 -138 -14 -120Q-40 -132 -64 -112Q-92 -122 -116 -108Z', '#c97f6f') + p('M-64 -112Q-60 -170 -16 -190Q28 -176 34 -124Q8 -138 -14 -120Q-40 -132 -64 -112Z', '#f1e6d4'), 590, 440, .9)
    return s + ''.join(g(q, x, y, k) for q, x, y, k in ((shell(), 60, 456, .6), (seastar(), 210, 462, .5), (conch(), 420, 458, .6), (ball(), 40, 380, .8), (shell(), 320, 470, .45), (seastar(), 520, 466, .45)))
def snow():
    s = sky('#b9cad6') + cloud(110, 60) + cloud(520, 70, .9) + p('M0 260L120 120L230 230L340 100L470 240L560 150L640 230V480H0Z', '#a7bccb') + p('M120 120L150 154L122 164L90 154ZM340 100L376 140L342 152L306 138ZM560 150L588 180L560 188L532 176Z', '#f4f6f5') + p('M0 300Q180 230 360 280T640 256V480H0Z', '#d9e4e9')
    s += ''.join(fir(x, y, k, '#7f9fa3') + g(p('M0 -170L20 -122L6 -128L-6 -120L-20 -122Z', '#f1f3f1'), x, y, k) for x, y, k in ((50, 320, 1), (590, 310, 1.05), (200, 278, .55), (440, 276, .6))) + g(snowman(), 306, 262, 1.25) + p('M0 340Q300 306 640 340V480H0Z', '#eef3f4')
    return s + ''.join(g(q, x, y, k) for q, x, y, k in ((scarfhat(), 40, 440, .7), (snowflake(), 250, 60, .8), (snowflake(), 410, 40, .6), (mitten('#c5838a', '#f1eadb'), 600, 440, .7), (pinetree(), 330, 446, .6))) + ''.join(c((i * 157) % PW, (i * 91) % PH, 3.4, '#fbfcfa') for i in range(48))


# ---------- 박물관 ----------
def hall(w, h):
    s = rr(0, 0, w, h, 0, '#dcd9c9') + ''.join(rr(x, 0, 74, h, 0, '#d5d1bf') for x in range(0, w, 148))
    return s + rr(0, h - 120, w, 120, 0, '#b79a78') + rr(0, h - 126, w, 12, 0, '#a58863')


def tile():
    """첫 화면: 뼈다귀 머리와 곰이 그려진 네 조각 퍼즐. 한 조각은 막 맞추는 중이다"""
    skull = g(skeleton('trex')['skull'], 0, 0, 1.2)
    lines = 'stroke="#fbf7ea" stroke-width="6" stroke-linejoin="round"'
    knob = lambda x, y, q: c(x, y, 24, q, lines)
    s = rr(0, 0, 400, 400, 0, '#a9bfb3') + ln('M0 90H400M0 210H400M0 330H400', '#9fb6aa', 5)
    s += rr(50, 50, 150, 150, 6, '#8d7354', lines) + rr(200, 50, 150, 150, 6, '#e3bd78', lines) + rr(50, 200, 150, 150, 6, '#8fb3c6', lines) + knob(200, 125, '#8d7354') + knob(125, 200, '#8fb3c6')
    s += rr(190, 125, 9, 0, 0, '#8d7354') + rr(182, 104, 18, 42, 0, '#8d7354') + rr(104, 201, 42, 18, 0, '#8fb3c6')
    s += g(skull, 118, 176, .72) + g(star(), 286, 122, 1.2) + g(ball(), 124, 286, 1.25)
    return s + g(rr(-75, -75, 150, 150, 6, '#d79c86', lines) + knob(0, -75, '#d79c86') + rr(-21, -74, 42, 18, 0, '#d79c86') + g(bear(), 0, 58, .95), 292, 298, 1, 12)


PUZZLE = dict(
    # 동물은 앱의 동물만 나오는 그림에서 누가 서는지
    places=dict(castle=dict(art=castle(), cast='forest'), yard=dict(art=yard(), cast='farm'), hill=dict(art=hill(), cast='farm'), lake=dict(art=lake(), cast='forest'), beach=dict(art=beach(), cast='winter'), snow=dict(art=snow(), cast='winter')),
    hall=[hall(W, H), hall(H, W)], tile=tile())
