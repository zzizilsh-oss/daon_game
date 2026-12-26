"""공룡 발굴: 땅에 살던 공룡, 바다와 하늘에 살던 친구들의 뼈 조각, 살아 있는 모습, 아기 공룡, 알, 발굴터. 모두 왼쪽을 보고, 발밑 가운데가 원점이며 길이는 약 400이다.
생김새의 근거: 영국 자연사박물관 Dino Directory(트리케라톱스 뿔 셋과 프릴, 스테고사우루스 작은 머리와 등판과 꼬리 가시, 브라키오사우루스 긴 앞다리,
안킬로사우루스 갑옷과 꼬리 곤봉, 파라사우롤로푸스 긴 볏, 스피노사우루스 돛과 악어 같은 주둥이),
같은 박물관의 플레시오사우루스류(지느러미발 넷), 모사사우루스류, 어룡(돌고래 같은 몸), 익룡(넷째 손가락이 날개를 받친다) 설명, 미국 자연사박물관(티라노사우루스 두 손가락).
바다의 파충류와 익룡은 공룡이 아니라 그 시대의 다른 무리여서 게임에서도 공룡이라고 부르지 않는다. 바다 친구들은 새끼를 낳았으므로 알에서 나오지 않는다."""
import random
from parts import *  # noqa: F403 (그림 부품)

BONE, EDGE, FAR, HOLE = '#f0e6cd', '#a8946c', '#d3c4a0', '#6d5a45'


# ---------- 선을 따라가는 도형 ----------
def smooth(pts, n=8):
    """점들을 부드럽게 잇는다(Catmull-Rom). 점은 숫자 몇 개든 된다."""
    q = [pts[0], *pts, pts[-1]]; out = []
    for i in range(1, len(q) - 2):
        a, b, c1, d = q[i - 1:i + 3]
        for k in range(n):
            u = k / n
            out.append(tuple(.5 * (2 * B + (C - A) * u + (2 * A - 5 * B + 4 * C - D) * u * u + (3 * B - A - 3 * C + D) * u ** 3) for A, B, C, D in zip(a, b, c1, d)))
    return out + [tuple(pts[-1])]


def limb(pts, fill, extra=''):
    """(x, y, 반지름) 점들을 두께 있는 몸으로 만든다"""
    s = smooth(pts, 7); up, down = [], []
    for i, (x, y, r) in enumerate(s):
        a, b = s[max(0, i - 1)], s[min(len(s) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; k = math.hypot(dx, dy) or 1
        up.append((x + dy / k * r, y - dx / k * r)); down.append((x - dy / k * r, y + dx / k * r))
    d = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in up + down[::-1]) + 'Z'
    return p(d, fill, extra) + c(round(s[0][0], 1), round(s[0][1], 1), round(s[0][2], 1), fill) + c(round(s[-1][0], 1), round(s[-1][1], 1), round(s[-1][2], 1), fill)


def rim(d, fill=BONE, w=3): return p(d, fill, f'stroke="{EDGE}" stroke-width="{w}" stroke-linejoin="round"')
def stick(a, b, w, fill=BONE, knob=1.0):
    """양 끝이 둥근 뼈 하나"""
    (x, y), (u, v) = a, b; k = math.hypot(u - x, v - y) or 1; nx, ny = (v - y) / k * w * .42, -(u - x) / k * w * .42; r = w * .56 * knob
    balls = [(x + nx, y + ny), (x - nx, y - ny), (u + nx, v + ny), (u - nx, v - ny)]
    line = f'M{x:.1f} {y:.1f}L{u:.1f} {v:.1f}'
    return ''.join(c(round(X, 1), round(Y, 1), round(r + 2.4, 1), EDGE) for X, Y in balls) + ln(line, EDGE, w * .8 + 4.8) + ln(line, fill, w * .8) + ''.join(c(round(X, 1), round(Y, 1), round(r, 1), fill) for X, Y in balls)
def rib(d, w, fill=BONE): return ln(d, EDGE, w + 4) + ln(d, fill, w)
def beads(pts, a, b, step, fill=BONE, spine=1.0):
    """등뼈 마디. a에서 b까지(0~1) 굵기에 맞춰 놓는다"""
    s = smooth(pts, 24); run = [0]
    for i in range(1, len(s)): run.append(run[-1] + math.dist(s[i][:2], s[i - 1][:2]))
    at, end, out = run[-1] * a, run[-1] * b, []
    while at <= end:
        i = min(range(len(run)), key=lambda j: abs(run[j] - at)); x, y, r = s[i]; m, n = s[max(0, i - 2)], s[min(len(s) - 1, i + 2)]
        t = math.degrees(math.atan2(n[1] - m[1], n[0] - m[0])); size = max(3.4, r)
        out.append(g(rim(f'M{-size * .32:.1f} {-size * .6:.1f}L{size * .1:.1f} {-size * (.8 + spine):.1f}L{size * .5:.1f} {-size * .6:.1f}Z', fill, 2.4) + rr(round(-size * .72, 1), round(-size * .72, 1), round(size * 1.44, 1), round(size * 1.44, 1), round(size * .5, 1), fill, f'stroke="{EDGE}" stroke-width="2.4"'), round(x, 1), round(y, 1), 1, round(t, 1)))
        at += max(5.5, size * step)
    return ''.join(out)


# ---------- 머리뼈와 머리 (목이 이어지는 곳이 원점) ----------
def sk_trike():
    return (rim('M-18 14Q-10 -10 -26 -34Q-14 -84 30 -88Q58 -70 56 -30Q50 6 14 22Z') + el(20, -48, 13, 17, '#d8caa6') + el(28, -14, 9, 11, '#d8caa6')
            + rim('M-34 -34Q-66 -66 -92 -70Q-76 -44 -54 -20Z') + rim('M-20 -38Q-44 -78 -66 -92Q-58 -60 -40 -28Z')
            + rim('M8 6Q-6 -34 -40 -34Q-76 -28 -104 0Q-116 14 -110 30Q-98 22 -88 24Q-44 34 -4 26Q10 20 8 6Z') + rim('M-86 -14Q-96 -34 -108 -38Q-106 -18 -98 -4Z')
            + rim('M-2 32Q-46 40 -88 32Q-92 46 -78 48Q-34 56 2 46Z') + el(-36, -8, 10, 11, HOLE) + el(-82, 5, 7, 5, HOLE) + ln('M-66 28v5M-56 29v5M-46 30v5M-36 30v5M-26 30v5', EDGE, 3))
def sk_trex():
    teeth = ''.join(p(f'M{x} {y}l5 13l5 -13Z', '#fbf6e6', f'stroke="{EDGE}" stroke-width="1.6"') for x, y in ((-106, 14), (-94, 16), (-82, 17), (-70, 17), (-58, 16), (-46, 14)))
    low = ''.join(p(f'M{x} 38l5 -11l5 11Z', '#fbf6e6', f'stroke="{EDGE}" stroke-width="1.6"') for x in (-98, -86, -74, -62, -50))
    return (teeth + low + rim('M2 26Q-40 40 -104 36Q-110 50 -98 56Q-40 62 6 40Z') + rim('M8 -22Q-6 -46 -40 -44Q-58 -36 -88 -32Q-116 -22 -114 6Q-112 18 -98 17Q-60 20 -40 14Q-20 18 -8 32L12 22Q18 2 8 -22Z')
            + el(-30, -24, 9, 11, HOLE) + p('M-50 -20Q-78 -16 -76 0Q-62 6 -46 0Z', HOLE) + el(-100, -10, 6, 5, HOLE) + p('M-16 -14Q-2 -18 0 -4Q-4 10 -14 6Z', HOLE))
def sk_brachio():
    return rim('M4 10Q-30 24 -58 18Q-62 26 -50 30Q-16 32 8 20Z') + rim('M8 -8Q0 -22 -12 -22Q-18 -40 -32 -34Q-42 -28 -42 -12Q-62 -6 -64 8Q-62 18 -50 17Q-20 16 6 12Z') + el(-12, -6, 6.5, 7.5, HOLE) + el(-31, -20, 5, 6, HOLE) + ln('M-56 17v5M-48 18v5M-40 18v5M-32 17v5', EDGE, 2.6)
def sk_stego(): return rim('M4 8Q-26 20 -58 16Q-58 24 -46 25Q-14 26 6 16Z') + rim('M8 -8Q-6 -20 -26 -14Q-52 -8 -68 8Q-72 16 -60 16Q-26 16 6 8Z') + el(-20, -3, 6, 6, HOLE) + el(-54, 6, 4, 3, HOLE)
def sk_anky(): return rim('M6 14Q-24 28 -60 24Q-60 34 -46 35Q-10 36 10 24Z') + rim('M12 -22Q24 -34 28 -26Q24 -8 14 -2L12 14Q-26 26 -58 22Q-74 20 -72 6Q-60 -18 -30 -24Q-8 -30 12 -22Z') + rim('M8 6Q26 12 26 22Q14 24 0 16Z') + el(-26, -6, 7.5, 7, HOLE) + el(-62, 8, 4.5, 3.6, HOLE) + ln('M-44 -14l6 5M-14 -18l3 7M-2 -14l-3 7', EDGE, 2.6)
def sk_para():
    return (rim('M-24 -26Q10 -54 64 -58Q78 -56 76 -46Q70 -38 56 -38Q20 -32 -2 -8Z') + rim('M4 16Q-26 26 -64 20Q-82 20 -84 28Q-60 36 -20 34Q0 32 10 24Z') + rim('M10 -4Q0 -30 -24 -28Q-48 -14 -72 2Q-94 8 -92 16Q-82 22 -62 18Q-26 22 8 14Z')
            + el(-17, -9, 8, 9, HOLE) + p('M-62 4Q-48 -8 -40 -6Q-44 4 -60 8Z', HOLE) + ln('M-6 -22Q22 -44 58 -47', '#d8caa6', 4))


def look(x, y, r=6): return c(x, y, r, INK) + c(x - 1.8, y - 2, r * .34, '#fff')
def grin(x, y, w=16): return ln(f'M{x - w} {y}Q{x - w * .3:.1f} {y + w * .5:.1f} {x + w * .4:.1f} {y - w * .25:.1f}', INK, 3)
def blush(x, y): return el(x, y, 7, 4.5, '#d98f7c', 'opacity=".55"')
def hd_trike(a, d, m):
    horn = '#f1e8d2'
    return (p('M-14 24Q-14 -10 -30 -34Q-16 -92 32 -96Q66 -76 62 -30Q56 12 14 32Z', d) + p('M-8 16Q-10 -10 -20 -34Q-8 -78 30 -82Q52 -66 50 -30Q44 2 12 20Z', m) + ''.join(c(x, y, 6, horn) for x, y in ((-18, -72), (6, -92), (36, -94), (58, -70), (63, -40), (54, -8)))
            + p('M-40 -36Q-68 -74 -94 -78Q-78 -46 -56 -20Z', horn) + p('M12 6Q0 -40 -40 -42Q-80 -34 -106 -2Q-122 18 -112 38Q-98 50 -76 52Q-34 60 4 46Q18 26 12 6Z', a) + p('M-100 -8Q-122 14 -113 38Q-104 46 -92 40Q-84 14 -100 -8Z', m)
            + p('M-20 -38Q-44 -82 -68 -98Q-60 -60 -40 -24Z', horn) + p('M-84 -18Q-94 -40 -108 -44Q-108 -20 -98 -4Z', horn) + look(-38, -6, 7) + grin(-62, 34, 24) + blush(-28, 16))
def hd_trex(a, d, m):
    return (p('M14 -26Q-4 -54 -42 -50Q-60 -42 -90 -38Q-124 -28 -122 8Q-122 22 -110 26Q-112 48 -96 56Q-40 70 14 48Q28 12 14 -26Z', a) + p('M-110 26Q-60 32 -26 20Q-6 26 8 46Q-40 70 -96 56Q-112 48 -110 26Z', m) + ln('M-114 24Q-62 32 -26 17', INK, 3.2)
            + ''.join(p(f'M{x} {y}l5 10l5 -10Z', '#fbf6e6') for x, y in ((-104, 25), (-84, 28), (-64, 28))) + look(-34, -22, 7) + ln('M-48 -36Q-34 -44 -22 -34', d, 5) + c(-106, -12, 3.6, d) + blush(-22, 2))
def hd_brachio(a, d, m): return p('M14 -10Q4 -30 -12 -30Q-20 -48 -36 -42Q-48 -34 -48 -16Q-72 -8 -73 10Q-70 34 -48 36Q-10 40 14 24Z', a) + p('M-72 12Q-68 34 -48 36Q-26 38 -8 34Q-34 28 -72 12Z', m) + look(-14, -6, 5.6) + grin(-42, 18, 18) + c(-38, -24, 3, d) + blush(-14, 13)
def hd_stego(a, d, m): return p('M14 -14Q-4 -32 -30 -24Q-60 -16 -76 4Q-82 24 -60 28Q-20 34 14 24Z', a) + p('M-77 8Q-80 24 -60 28L-58 8Z', m) + look(-22, -4, 5.6) + grin(-46, 15, 16) + c(-66, 6, 2.6, d) + blush(-16, 13)
def hd_anky(a, d, m): return p('M12 -26Q28 -44 36 -32Q32 -10 18 0Z', d) + p('M18 -14Q4 -36 -30 -32Q-66 -26 -80 4Q-84 34 -54 38Q-10 42 20 28Z', a) + p('M8 14Q32 14 36 28Q18 34 0 24Z', d) + p('M-80 8Q-82 34 -54 38L-54 10Z', m) + look(-28, -6, 6) + grin(-42, 20, 17) + c(-68, 6, 3, d) + ''.join(c(x, y, 5, d) for x, y in ((-44, -24), (-26, -28), (-6, -27))) + blush(-18, 12)
def hd_para(a, d, m): return p('M-26 -32Q12 -64 68 -70Q90 -66 86 -48Q78 -34 58 -32Q26 -26 6 -2Z', d) + p('M18 -6Q4 -38 -26 -36Q-52 -20 -76 -4Q-104 4 -102 18Q-98 32 -70 34Q-20 42 18 30Z', a) + p('M-76 -4Q-104 4 -102 18Q-98 32 -74 33Q-64 14 -76 -4Z', m) + look(-20, -10, 6.4) + grin(-46, 18, 18) + ln('M-4 -26Q26 -50 66 -56', m, 5) + blush(-14, 11)


TOOTH = lambda xs, y, down=1, h=11: ''.join(p(f'M{x} {y}l4 {h * down}l4 {-h * down}Z', '#fbf6e6', f'stroke="{EDGE}" stroke-width="1.6"') for x in xs)
def sk_spino(): return TOOTH(range(-116, -30, 13), 11) + TOOTH(range(-108, -34, 14), 30, -1, 10) + rim('M4 20Q-40 34 -104 26Q-118 28 -110 38Q-50 46 10 34Z') + rim('M8 -18Q-4 -36 -30 -34Q-40 -46 -50 -32Q-80 -20 -112 -14Q-126 -4 -120 12Q-108 18 -96 11Q-80 8 -66 13Q-36 18 -10 24L14 18Q18 0 8 -18Z') + el(-26, -14, 8, 9, HOLE) + p('M-46 -14Q-62 -10 -66 -2Q-54 2 -42 -2Z', HOLE) + el(-82, -8, 6, 3.6, HOLE)
def sk_raptor(): return TOOTH(range(-70, -20, 10), 8, 1, 9) + rim('M4 16Q-36 28 -72 18Q-80 24 -70 31Q-30 36 8 28Z') + rim('M8 -16Q-4 -34 -28 -31Q-54 -20 -80 -8Q-90 4 -78 10Q-40 12 -12 20L12 14Q14 -2 8 -16Z') + el(-24, -13, 8, 8.5, HOLE) + p('M-40 -12Q-54 -6 -58 0Q-48 4 -36 0Z', HOLE) + el(-74, -1, 4, 3, HOLE)
def sk_elasmo(): return TOOTH(range(-50, -14, 8), 9, 1, 10) + TOOTH(range(-46, -14, 8), 20, -1, 9) + rim('M6 12Q-22 24 -50 17Q-58 22 -48 27Q-14 30 8 22Z') + rim('M10 -10Q-4 -24 -24 -20Q-48 -10 -58 3Q-56 12 -42 11Q-18 12 8 14Z') + el(-20, -5, 6.5, 6.5, HOLE) + el(-42, 1, 3.4, 2.6, HOLE)
def sk_lio(): return TOOTH(range(-128, -30, 14), 12, 1, 14) + TOOTH(range(-120, -36, 14), 34, -1, 13) + rim('M10 18Q-50 38 -124 28Q-138 32 -126 42Q-50 50 14 38Z') + rim('M16 -24Q-6 -42 -40 -34Q-92 -16 -134 -4Q-146 8 -132 16Q-60 18 14 22Z') + el(-40, -14, 9, 8.5, HOLE) + p('M-10 -22Q6 -20 4 -4Q-8 4 -18 -6Z', HOLE) + el(-66, -8, 5, 3.4, HOLE)
def sk_mosa(): return TOOTH(range(-104, -24, 12), 10, 1, 12) + TOOTH(range(-98, -30, 12), 30, -1, 11) + rim('M8 16Q-40 34 -102 24Q-114 28 -104 36Q-40 44 12 32Z') + rim('M12 -18Q-8 -34 -34 -28Q-76 -14 -110 -4Q-120 6 -108 13Q-50 16 12 20Z') + el(-32, -10, 8, 8, HOLE) + p('M-8 -18Q6 -16 4 -3Q-6 4 -14 -5Z', HOLE) + el(-60, -4, 6, 3, HOLE)
def sk_ich(): return TOOTH(range(-136, -50, 10), 9, 1, 7) + rim('M8 16Q-24 28 -66 18L-140 14Q-146 18 -138 21L-66 30Q-20 38 12 28Z') + rim('M14 -24Q-8 -42 -36 -34Q-56 -18 -78 -8L-148 3Q-154 8 -146 11L-60 11Q-20 20 14 18Z') + el(-32, -9, 17, 17, EDGE) + el(-32, -9, 14.5, 14.5, '#d8caa6') + el(-32, -9, 8, 8, HOLE) + el(-66, -2, 6, 2.8, HOLE)
def sk_ptera(): return rim('M4 12Q-50 24 -128 18Q-60 34 8 24Z') + rim('M-8 -20Q24 -50 84 -72Q68 -36 10 -2Z') + rim('M12 -6Q-4 -28 -28 -24Q-56 -10 -146 12Q-60 18 8 16Z') + el(-20, -8, 7.5, 7.5, HOLE) + p('M-38 -10Q-60 -2 -70 6Q-50 8 -34 2Z', HOLE)
def sk_quetz(): return rim('M4 12Q-60 22 -146 22Q-60 34 8 24Z') + rim('M-22 -20Q-14 -48 14 -46Q18 -24 8 -6Z') + rim('M12 -6Q-4 -28 -28 -24Q-60 -12 -166 16Q-60 20 8 16Z') + el(-20, -7, 7, 7, HOLE) + p('M-38 -10Q-68 0 -80 7Q-54 9 -34 2Z', HOLE)
def sk_rham(): return ''.join(p(f'M{x} {y}l-12 {h}l{10} {-h + 5}Z', '#fbf6e6', f'stroke="{EDGE}" stroke-width="1.6"') for x, y, h in ((-92, 9, 10), (-76, 10, 11), (-60, 11, 11), (-84, 22, -8), (-68, 24, -9))) + rim('M4 12Q-40 28 -98 20Q-40 38 8 24Z') + rim('M12 -8Q-6 -28 -30 -23Q-56 -12 -106 10Q-50 16 8 16Z') + el(-24, -7, 8, 8, HOLE) + p('M-42 -9Q-56 -2 -62 5Q-50 7 -40 2Z', HOLE)


def hd_spino(a, d, m): return p('M14 -22Q-2 -44 -34 -42Q-44 -54 -56 -40Q-86 -28 -118 -22Q-136 -8 -128 14Q-126 34 -108 40Q-44 54 16 40Q24 8 14 -22Z', a) + p('M-122 16Q-60 26 -18 18Q4 24 12 40Q-44 54 -108 40Q-124 34 -122 16Z', m) + ln('M-126 14Q-62 26 -20 15', INK, 3) + ''.join(p(f'M{x} {y}l4 9l5 -9Z', '#fbf6e6') for x, y in ((-114, 16), (-96, 19), (-78, 21), (-60, 21))) + look(-30, -18, 6.6) + c(-106, -8, 3.2, d) + blush(-16, 2)
def hd_raptor(a, d, m): return p('M10 -26Q20 -44 34 -42Q26 -30 30 -26Q22 -20 24 -12Z', d) + p('M18 -18Q-2 -42 -32 -39Q-62 -28 -88 -12Q-98 6 -86 22Q-60 36 -20 34L18 26Z', a) + p('M-88 12Q-46 20 -16 14Q4 20 6 32Q-50 38 -80 26Q-92 20 -88 12Z', m) + ln('M-90 11Q-46 20 -18 12', INK, 3) + look(-26, -14, 6.6) + ln('M-40 -28Q-28 -34 -16 -26', d, 4) + c(-78, -4, 2.8, d) + blush(-12, 4)
def hd_elasmo(a, d, m): return p('M14 -16Q-2 -32 -26 -28Q-54 -16 -66 2Q-70 22 -50 30Q-14 36 14 24Z', a) + p('M-66 8Q-68 24 -50 30Q-22 34 0 29Q-34 22 -66 8Z', m) + look(-20, -7, 6) + grin(-42, 13, 17) + c(-54, 0, 2.6, d) + blush(-14, 9)
def hd_lio(a, d, m): return p('M20 -32Q-4 -52 -42 -43Q-96 -24 -140 -12Q-156 6 -142 32Q-60 58 20 44Z', a) + p('M-144 18Q-80 32 -26 22Q0 28 14 44Q-60 58 -142 34Z', m) + ln('M-146 16Q-80 32 -26 19', INK, 3.2) + ''.join(p(f'M{x} {y}l5 11l6 -11Z', '#fbf6e6') for x, y in ((-132, 19), (-110, 23), (-88, 26), (-66, 26))) + look(-42, -17, 7) + c(-112, -8, 3.4, d) + blush(-26, 2)
def hd_mosa(a, d, m): return p('M18 -26Q-6 -42 -36 -37Q-80 -22 -116 -12Q-130 6 -116 30Q-50 48 18 38Z', a) + p('M-120 16Q-66 28 -22 18Q2 24 12 38Q-50 48 -116 32Z', m) + ln('M-122 14Q-66 28 -22 15', INK, 3) + ''.join(p(f'M{x} {y}l4 9l5 -9Z', '#fbf6e6') for x, y in ((-106, 17), (-88, 21), (-70, 23))) + look(-34, -14, 6.6) + c(-94, -7, 3, d) + blush(-18, 3)
def hd_ich(a, d, m): return p('M20 -32Q-8 -50 -40 -42Q-60 -24 -82 -14L-152 -2Q-164 8 -152 18L-70 32Q-20 46 20 40Z', a) + p('M-158 10L-66 16Q-20 20 14 40Q-20 46 -70 32L-152 18Q-160 14 -158 10Z', m) + ln('M-154 9L-70 15Q-52 18 -38 10', INK, 3) + look(-34, -13, 9) + blush(-14, 6)
def hd_ptera(a, d, m): return p('M-10 -26Q26 -58 92 -80Q76 -38 14 0Z', d) + p('M16 -8Q0 -36 -30 -32Q-60 -16 -152 12Q-156 18 -146 19Q-60 32 -6 32L16 24Z', '#e2c27a') + p('M16 -10Q0 -36 -30 -32Q-46 -24 -56 -14Q-48 14 -20 30L16 26Z', a) + ln('M-144 16L-60 17Q-46 18 -38 10', INK, 3) + look(-22, -11, 6.4) + blush(-16, 6)
def hd_quetz(a, d, m): return p('M-26 -26Q-18 -58 18 -56Q24 -28 12 -6Z', d) + p('M16 -8Q0 -36 -30 -32Q-64 -18 -172 17Q-176 23 -166 23Q-60 34 -6 32L16 24Z', '#dcb574') + p('M16 -10Q0 -36 -30 -32Q-46 -24 -56 -14Q-48 14 -20 30L16 26Z', a) + ln('M-162 20L-60 18Q-46 18 -38 10', INK, 3) + look(-22, -11, 6.2) + blush(-16, 6)
def hd_rham(a, d, m): return p('M16 -12Q-2 -38 -34 -33Q-62 -20 -110 8Q-114 18 -102 22Q-44 38 -6 34L16 26Z', a) + p('M-110 12Q-60 18 -30 14Q-4 20 2 33Q-44 38 -102 22Q-112 18 -110 12Z', m) + ln('M-110 11Q-60 19 -34 9', INK, 3) + ''.join(p(f'M{x} {y}l-3 9l9 -8Z', '#fbf6e6') for x, y in ((-100, 13), (-84, 15), (-68, 16))) + look(-26, -11, 7.4) + blush(-14, 5)


# ---------- 땅에 살던 공룡 ----------
# spine: (x, y, 살의 반지름), 앞의 neck개 구간이 목, hip까지가 몸통. fore/hind: 다리가 시작하는 (x, y), 굵기
D = dict(
    trike=dict(name='트리케라톱스', col=['#8fa58a', '#6f8a70', '#dfd9b4'], skull=sk_trike, head=hd_trike, at=(-104, -118, 1.0), spine=[(-104, -116, 30), (-62, -130, 44), (0, -140, 56), (62, -130, 47), (122, -92, 21), (186, -44, 4)], cut=(.15, .53, .77), rib=74, fore=(-56, -104, 15), hind=(62, -112, 18)),
    stego=dict(name='스테고사우루스', col=['#b59a6d', '#c9785b', '#e6d8b2'], skull=sk_stego, head=hd_stego, at=(-158, -66, .86), spine=[(-156, -64, 19), (-112, -92, 27), (-72, -118, 40), (-6, -152, 54), (58, -144, 48), (120, -112, 24), (204, -84, 5)], cut=(.23, .58, .79), rib=72, fore=(-74, -96, 13), hind=(56, -126, 17)),
    trex=dict(name='티라노사우루스', biped=1, arm=(-58, -130, 1, 2), col=['#9d8a63', '#7b6b4d', '#e4d6ae'], skull=sk_trex, head=hd_trex, at=(-104, -204, 1.0), spine=[(-104, -198, 27), (-64, -168, 36), (0, -158, 45), (48, -154, 40), (118, -152, 21), (206, -160, 4)], cut=(.17, .47, .73), rib=62, fore=None, hind=(42, -140, 21)),
    brachio=dict(name='브라키오사우루스', col=['#8ba3ad', '#6b8794', '#dbe0d2'], skull=sk_brachio, head=hd_brachio, at=(-146, -296, .84), spine=[(-140, -292, 12), (-122, -232, 15), (-92, -178, 24), (-50, -148, 43), (6, -134, 50), (58, -116, 40), (120, -76, 17), (196, -36, 4)], cut=(.33, .61, .8), rib=66, fore=(-56, -128, 15), hind=(58, -100, 16)),
    anky=dict(name='안킬로사우루스', col=['#a98770', '#7e6353', '#e2cdb0'], skull=sk_anky, head=hd_anky, at=(-118, -72, .94), spine=[(-114, -70, 24), (-72, -84, 40), (0, -98, 52), (66, -88, 43), (126, -66, 16), (188, -52, 8)], cut=(.16, .56, .79), rib=50, fore=(-66, -64, 14), hind=(66, -72, 16)),
    spino=dict(name='스피노사우루스', biped=1, arm=(-60, -118, 1.25, 3), col=['#7f97a0', '#c07a58', '#dcd8bd'], skull=sk_spino, head=hd_spino, at=(-118, -196, .96), spine=[(-116, -190, 20), (-72, -160, 32), (-4, -146, 45), (52, -144, 38), (120, -146, 21), (212, -154, 5)], cut=(.18, .5, .74), rib=62, fore=None, hind=(48, -126, 19)),
    raptor=dict(name='벨로키랍토르', biped=1, arm=(-58, -112, 1.15, 3), col=['#c08a5a', '#7c5a48', '#ecdcb8'], skull=sk_raptor, head=hd_raptor, at=(-112, -196, 1.0), spine=[(-108, -188, 16), (-72, -150, 24), (-8, -134, 34), (42, -132, 29), (110, -142, 13), (214, -164, 5)], cut=(.2, .5, .7), rib=48, fore=None, hind=(38, -122, 15)),
    para=dict(name='파라사우롤로푸스', col=['#7fa39a', '#c98663', '#e3dfbd'], skull=sk_para, head=hd_para, at=(-134, -196, .86), spine=[(-130, -194, 14), (-104, -164, 21), (-62, -146, 38), (0, -152, 47), (54, -144, 42), (120, -122, 25), (208, -96, 5)], cut=(.21, .54, .77), rib=66, fore=(-62, -122, 11), hind=(52, -124, 18)),
)


def leg_joints(kind, x, y):
    h = -y
    if kind == 'fore': return [(x, y), (x + h * .13, y + h * .44), (x - h * .03, y + h * .82), (x - h * .07, -7)]
    return [(x, y), (x - h * .17, y + h * .4), (x + h * .08, y + h * .77), (x - h * .02, -7)]


def leg_bones(kind, x, y, w, fill=BONE):
    a, b, d, e = leg_joints(kind, x, y)
    girdle = rim(f'M{x + 26} {y - 40}Q{x + 12} {y - 40} {x - 8} {y + 2}Q{x} {y + 10} {x + 8} {y + 4}Q{x + 20} {y - 14} {x + 34} {y - 32}Z', fill) if kind == 'fore' else ''
    toes = ''.join(stick((e[0] - i * 7 + 7, -9), (e[0] - i * 9 - 6, -4), w * .42, fill) for i in (0, 1, 2))
    return girdle + stick(d, (e[0], e[1] - 6), w * .74, fill) + toes + stick(b, d, w * .82, fill) + stick(a, b, w, fill)


def leg_flesh(kind, x, y, w, fill, nail):
    a, b, d, e = leg_joints(kind, x, y)
    return limb([(*a, w * 2.0), (*b, w * 1.5), (*d, w * 1.0), (e[0], -w * .85, w * .95)], fill) + el(round(e[0] - 5, 1), -7, w * 1.45, 8, fill) + ''.join(c(round(e[0] - 5 - w * (.95 - i * .7), 1), -4, 3.8, nail) for i in range(3))


def plates(k, fill, edge, tip):
    """스테고사우루스의 등판과 꼬리 가시"""
    body = [(-128, -100, 15, -28), (-100, -124, 22, -22), (-66, -156, 30, -16), (-26, -186, 40, -8), (20, -196, 44, 2), (62, -184, 40, 12), (100, -154, 30, 22), (130, -130, 20, 26)]
    kite = lambda s: f'M0 {s * .25:.1f}L{-s * .62:.1f} {-s * .5:.1f}Q{-s * .3:.1f} {-s * 1.15:.1f} 0 {-s * 1.35:.1f}Q{s * .36:.1f} {-s * 1.05:.1f} {s * .62:.1f} {-s * .45:.1f}Z'
    if k == 'spikes': return ''.join(g(edge('M-6 4L0 -44L7 4Z'), x, y, 1, r) for x, y, r in ((172, -92, 6), (190, -89, 16), (180, -88, 48), (198, -86, 58)))
    return ''.join(g(edge(kite(s)) + (p(kite(s * .55), tip) if tip else ''), x, y, 1, r) for x, y, s, r in body)


def arm_bones(n, f):
    """두 발 공룡의 앞발. 티라노사우루스는 손가락이 둘"""
    return rim('M26 -38Q12 -36 -6 0Q2 8 10 2Z', f) + stick((0, 0), (14, 26), 10, f) + stick((14, 26), (-8, 38), 8, f) + ''.join(stick((-10, 38 + i), (-26 + i * 2, 33 + i * 9), 4.6, f) for i in range(n))
def arm_flesh(n, f, nail): return limb([(0, 0, 13), (12, 24, 9), (-12, 36, 7)], f) + ''.join(ln(f'M-13 {34 + i * 4}l{-13 + i * 2} {-3 + i * 7}', nail, 4.6) for i in range(n))
def sail(edge):
    """스피노사우루스의 돛"""
    pts = [(-62, -186, 16), (-40, -192, 44), (-14, -194, 66), (14, -190, 76), (42, -184, 68), (68, -176, 46), (92, -168, 20)]
    return pts if edge else 'M-84 -176Q-62 -236 -14 -262Q20 -276 48 -254Q88 -222 112 -156Z'


def skeleton(k):
    """조각 이름 -> 그림. 완성된 뼈대의 제자리에 그려져 있다"""
    q = D[k]; s = [(x, y - 8 if not q.get('biped') else y - 6, max(4, r * .2 + 3)) for x, y, r in q['spine']]; a, b, d = q['cut']; o = {}
    line = smooth(q['spine'], 24); run = [0]
    for i in range(1, len(line)): run.append(run[-1] + math.dist(line[i][:2], line[i - 1][:2]))
    ribs = ''; n = 7
    for i in range(n):
        t = a + (b - a) * (.08 + .8 * i / (n - 1)); j = min(range(len(run)), key=lambda z: abs(run[z] - t * run[-1])); x, y, _ = line[j]; deep = q['rib'] * (.62 + .5 * math.sin(math.pi * (i + .7) / n))
        ribs += rib(f'M{x:.1f} {y - 4:.1f}q{16 + i * .6:.1f} {deep * .45:.1f} {-8:.1f} {deep:.1f}', 6.4)
    hx, hy, hw = q['hind']
    pelvis = rim(f'M{hx - 34} {hy - 22}Q{hx} {hy - 44} {hx + 38} {hy - 18}Q{hx + 20} {hy - 2} {hx + 16} {hy + 6}L{hx + 34} {hy + 40}Q{hx + 24} {hy + 46} {hx + 16} {hy + 38}L{hx} {hy + 14}L{hx - 24} {hy + 38}Q{hx - 34} {hy + 36} {hx - 30} {hy + 26}L{hx - 12} {hy + 2}Z')
    o['skull'] = g(q['skull'](), *q['at'])
    o['neck'] = beads(s, .02, a - .01, 1.7, spine=.35)
    o['ribs'] = beads(s, a, b, 1.55) + ribs
    o['hips'] = pelvis
    if q['fore']:
        x, y, w = q['fore']; o['armF'] = leg_bones('fore', x, y, w); o['armB'] = leg_bones('fore', x + 30, y, w, FAR)
    else: x, y, z, n = q['arm']; o['armF'] = g(arm_bones(n, BONE), x, y, z); o['armB'] = g(arm_bones(n, FAR), x + 20 * z, y - 4, z)
    o['legF'] = leg_bones('hind', hx, hy, hw); o['legB'] = leg_bones('hind', hx + 34, hy, hw, FAR)
    o['tail'] = beads(s, b + .02, d, 1.5); o['tip'] = beads(s, d + .02, 1, 1.5, spine=.6)
    if k == 'spino': o['plates'] = ''.join(stick((x, y + 22), (x + h * .12, y - h), 7, BONE) for x, y, h in sail(1))
    if k == 'stego': o['plates'] = plates('back', BONE, lambda z: rim(z), '#dccfab'); o['tip'] += plates('spikes', BONE, lambda z: rim(z), None)
    if k == 'anky':
        o['tip'] += rim('M178 -66Q196 -86 218 -72Q230 -54 218 -38Q198 -24 180 -42Z') + ln('M196 -72Q190 -54 198 -38', '#d8caa6', 4)
        o['plates'] = ''.join(rim(f'M{x - 13} {y + 8}Q{x - 6} {y - 14} {x + 5} {y - 15}Q{x + 12} {y - 4} {x + 13} {y + 8}Z') for x, y in ((-92, -104), (-62, -118), (-30, -128), (4, -132), (38, -128), (70, -116), (100, -96)))
    return o


ORDER = ['armB', 'legB', 'plates', 'tail', 'tip', 'hips', 'ribs', 'neck', 'legF', 'armF', 'skull']
# 난이도마다 뼈를 몇 덩이로 묶는지 (5, 7, 9조각)
GROUPS = {1: [['skull', 'neck'], ['plates', 'ribs', 'hips'], ['armB', 'armF'], ['legB', 'legF'], ['tail', 'tip']],
          2: [['skull'], ['neck'], ['plates', 'ribs', 'hips'], ['armB', 'armF'], ['legB'], ['legF'], ['tail', 'tip']],
          3: [['skull'], ['neck'], ['plates', 'ribs', 'hips'], ['armB'], ['armF'], ['legB'], ['legF'], ['tail'], ['tip']]}


DARKER = dict(stego='#937c56', para='#648a81', spino='#647c86', raptor='#9c6d45', quetz='#9a7f63')
def flesh(k):
    """살아 있는 모습. 다리는 따로 움직이게 나눈다: [뒤쪽 다리들], 몸, [앞쪽 다리들], 머리"""
    q = D[k]; a, d, m = q['col']; dark = DARKER.get(k, d); nail = '#f1e8d2'; hx, hy, hw = q['hind']; body = q['spine']
    legs_far, legs_near = [(hx + 34, hy, leg_flesh('hind', hx + 34, hy, hw, dark, nail))], [(hx, hy, leg_flesh('hind', hx, hy, hw, a, nail))]
    if q['fore']:
        x, y, w = q['fore']; legs_far.append((x + 30, y, leg_flesh('fore', x + 30, y, w * 1.05, dark, nail))); legs_near.append((x, y, leg_flesh('fore', x, y, w * 1.05, a, nail)))
    else:
        x, y, z, n = q['arm']; plume = p('M4 -8Q34 14 26 54Q8 50 -6 34Z', d) if k == 'raptor' else ''
        legs_far.append((x + 20 * z, y - 4, g(plume + arm_flesh(n, dark, nail), x + 20 * z, y - 4, z))); legs_near.append((x, y, g(plume + arm_flesh(n, a, nail), x, y, z)))
    s = ''
    if k == 'stego': s += plates('back', d, lambda z: p(z, d), '#dc9a78') + plates('spikes', '', lambda z: p(z, nail), None)
    if k == 'anky': s += p('M178 -68Q196 -90 220 -74Q234 -54 220 -36Q198 -20 178 -42Z', dark)
    if k == 'spino': s += p(sail(0), d) + ''.join(ln(f'M{x} {y + 10}L{x + h * .12:.0f} {y - h + 14}', '#d99a78', 5) for x, y, h in sail(1))
    if k == 'raptor': s += ''.join(p(f'M{x} {y - 6}Q{x + 26} {y - 22} {x + 44} {y - 6}Q{x + 24} {y + 14} {x - 4} {y + 8}Z', d) for x, y in ((150, -152), (170, -156), (190, -160)))
    s += limb(body, a)
    i, j = (1, 5) if k in ('brachio', 'para', 'stego') else (0, 4)
    s += limb([(x, y + r * .52, r * (.1 if z in (0, j - i) else .44)) for z, (x, y, r) in enumerate(body[i:j + 1])], m)
    if k == 'anky': s += ''.join(p(f'M{x - 14} {y + 9}Q{x - 6} {y - 15} {x + 5} {y - 16}Q{x + 13} {y - 4} {x + 14} {y + 9}Z', dark) for x, y in ((-92, -120), (-62, -132), (-30, -144), (4, -148), (38, -142), (70, -130), (100, -108))) + ''.join(el(x, y, 9, 6, dark, 'opacity=".7"') for x, y in ((-60, -100), (-28, -112), (6, -116), (40, -108), (72, -98)))
    elif k == 'trex': s += ''.join(ln(f'M{x} {y}q7 14 2 26', d, 7) for x, y in ((-36, -200), (-10, -201), (18, -199), (46, -193), (76, -184), (106, -174), (134, -170)))
    elif k == 'raptor': s += ''.join(ln(f'M{x} {y}q12 4 20 -3', d, 6) for x, y in ((-60, -166), (-34, -162), (-6, -161), (22, -156), (50, -153), (80, -149), (108, -147)))
    elif k == 'para': s += ''.join(el(x, y, 11, 7, d, 'opacity=".75"') for x, y in ((-50, -170), (-22, -184), (8, -186), (40, -178), (72, -165), (104, -148), (136, -132)))
    elif k not in ('stego', 'spino'): s += ''.join(el(x, y, r, r * .75, d, 'opacity=".45"') for x, y, r in ((-34, -166, 11), (0, -172, 14), (34, -164, 11), (66, -146, 9), (-14, -146, 7), (22, -142, 8)))
    return dict(far=legs_far, body=s, near=legs_near, head=g(q['head'](a, d, m), *q['at']), neck=q['at'][:2])


def baby(k):
    """알에서 나온 아기. 머리가 크고 다리가 짧다. 높이 약 110"""
    q = D[k]; a, d, m = q['col']; dark = DARKER.get(k, d); nail = '#f1e8d2'; s = ''
    foot = lambda x, f: rr(x - 9, -24, 18, 24, 8, f) + el(x - 2, -4, 12, 5, f)
    if q.get('biped'):
        if k == 'spino': s += p('M-14 -52Q0 -92 26 -84Q44 -70 48 -36Z', d)
        if k == 'raptor': s += p('M48 -34Q70 -52 86 -40Q72 -22 50 -24Z', d)
        s += limb([(4, -34, 24), (34, -28, 14), (60, -34, 3)], a) + foot(18, dark) + foot(2, a) + el(-4, -30, 15, 17, m) + ln('M-16 -40l-10 6', a, 7); neck = (-2, -66, {'raptor': .68}.get(k, .56))
    else:
        s += foot(26, dark) + foot(-10, dark)
        if k == 'stego': s += ''.join(g(p('M0 6L-9 -8L0 -22L9 -8Z', d), x, y, 1, r) for x, y, r in ((-14, -50, -16), (4, -56, 0), (22, -52, 14), (38, -42, 26)))
        if k == 'anky': s += c(62, -26, 9, dark)
        s += limb([(-22, -34, 17), (4, -34, 23), (28, -28, 15), (58, -26, 3)], a) + limb([(-20, -26, 8), (4, -20, 10), (24, -20, 6)], m) + foot(14, a) + foot(-22, a); neck = (-22, -50, .56)
        if k == 'anky': s += ''.join(p(f'M{x - 7} {y + 4}Q{x} {y - 12} {x + 7} {y + 4}Z', dark) for x, y in ((-10, -52), (6, -56), (22, -50)))
        if k == 'brachio': s += limb([(-20, -40, 14), (-28, -62, 10), (-26, -84, 9)], a); neck = (-24, -88, .66)
        if k == 'stego': neck = (-28, -44, .7)
        if k == 'anky': neck = (-24, -44, .66)
        if k == 'para': neck = (-22, -56, .62)
        if k == 'trike': neck = (-14, -48, .52)
    return s + g(q['head'](a, d, m), *neck)


# ---------- 바다에 살던 친구 ----------
# fins: 앞과 뒤 지느러미발 (x, y, 기울기, 길이). tail: 꼬리지느러미
SEA = dict(
    elasmo=dict(name='엘라스모사우루스', col=['#7d9cab', '#5f7f90', '#dde3d2'], skull=sk_elasmo, head=hd_elasmo, at=(-182, -240, .9), spine=[(-178, -236, 10), (-158, -196, 12), (-120, -156, 15), (-74, -134, 28), (-18, -128, 46), (44, -122, 42), (102, -112, 20), (172, -98, 5)], cut=(.41, .74, .87), rib=56, fins=[(-52, -100, 118, 92, 17), (62, -96, 62, 82, 15)]),
    lio=dict(name='리오플레우로돈', col=['#6f8794', '#566c79', '#e2ded0'], skull=sk_lio, head=hd_lio, at=(-76, -138, .94), spine=[(-78, -132, 33), (-46, -132, 44), (6, -128, 54), (64, -120, 42), (120, -110, 20), (186, -100, 5)], cut=(.12, .62, .8), rib=66, fins=[(-34, -90, 118, 88, 19), (74, -90, 60, 92, 19)]),
    mosa=dict(name='모사사우루스', col=['#7f9c8c', '#5d7c70', '#e4e0c0'], skull=sk_mosa, head=hd_mosa, at=(-106, -126, .96), spine=[(-106, -122, 25), (-66, -124, 33), (-10, -126, 40), (46, -120, 32), (104, -110, 20), (158, -102, 12), (206, -62, 5)], cut=(.13, .5, .72), rib=52, fins=[(-48, -98, 116, 62, 14), (58, -98, 66, 50, 12)]),
    ich=dict(name='이크티오사우루스', col=['#7a90b0', '#5c7296', '#e3e2dc'], skull=sk_ich, head=hd_ich, at=(-66, -130, .9), spine=[(-70, -128, 33), (-30, -132, 48), (24, -128, 42), (82, -118, 24), (134, -106, 12), (178, -58, 5)], cut=(.12, .56, .78), rib=60, fins=[(-34, -92, 114, 66, 16), (62, -94, 66, 42, 11)]),
)
def fin_bones(x, y, deg, n, w, f=BONE):
    """지느러미발: 짧은 팔뼈 하나와 조약돌 같은 손가락뼈"""
    rows = ''.join(rr(round(n * .34 + i * n * .135, 1), round(j * w * .52 * (1 - i * .1) - 4, 1), round(n * .11, 1), 8, 3.6, f, f'stroke="{EDGE}" stroke-width="2.2"') for i in range(5) for j in (-1, 0, 1) if not (i == 4 and j))
    return g(rows + stick((0, 0), (n * .28, 0), w * .72, f), x, y, 1, deg)
def fin_flesh(x, y, deg, n, w, f): return g(p(f'M{-w * .7:.1f} {-w * .9:.1f}Q{n * .5:.1f} {-w * 1.5:.1f} {n} {w * .1:.1f}Q{n * .62:.1f} {w * 1.5:.1f} {-w * .7:.1f} {w * .9:.1f}Z', f), x, y, 1, deg)
FLUKE = dict(mosa='M176 -106Q214 -132 238 -126Q222 -104 226 -84Q236 -62 222 -44Q206 -70 176 -92Z', ich='M126 -122Q162 -128 186 -170Q200 -140 182 -104Q190 -66 172 -36Q156 -76 124 -102Z')  # 등뼈는 아래 갈래로만 이어진다


def spine_ribs(s, a, b, deep, n=8, lean=16, w=6):
    line = smooth(s, 24); run = [0]; out = ''
    for i in range(1, len(line)): run.append(run[-1] + math.dist(line[i][:2], line[i - 1][:2]))
    for i in range(n):
        t = a + (b - a) * (.06 + .86 * i / (n - 1)); j = min(range(len(run)), key=lambda z: abs(run[z] - t * run[-1])); x, y, _ = line[j]; h = deep * (.55 + .5 * math.sin(math.pi * (i + .7) / n))
        out += rib(f'M{x:.1f} {y - 3:.1f}q{lean} {h * .45:.1f} -6 {h:.1f}', w)
    return out


def sea_bones(k):
    q = SEA[k]; s = [(x, y - 10, max(4, r * .18 + 3)) for x, y, r in q['spine']]; a, b, d = q['cut']; o = {}; (x1, y1, r1, n1, w1), (x2, y2, r2, n2, w2) = q['fins']
    o['skull'] = g(q['skull'](), *q['at']); o['neck'] = beads(s, .0, a, 1.6, spine=.5); o['ribs'] = beads(s, a, b, 1.5) + spine_ribs(s, a, b, q['rib'])
    o['hips'] = rim(f'M{x2 - 18} {y2 - 28}Q{x2 + 4} {y2 - 36} {x2 + 20} {y2 - 24}L{x2 + 10} {y2 + 6}Q{x2} {y2 + 12} {x2 - 8} {y2 + 4}Z')
    girdle = rim(f'M{x1 + 18} {y1 - 32}Q{x1 + 2} {y1 - 30} {x1 - 10} {y1 + 2}Q{x1} {y1 + 12} {x1 + 10} {y1 + 4}Z')
    o['armF'] = girdle + fin_bones(x1, y1, r1, n1, w1); o['armB'] = fin_bones(x1 + 34, y1 - 4, r1 - 16, n1 * .9, w1, FAR); o['legF'] = fin_bones(x2, y2, r2, n2, w2); o['legB'] = fin_bones(x2 + 26, y2 - 6, r2 - 18, n2 * .9, w2, FAR)
    o['tail'] = beads(s, b + .02, d, 1.5); o['tip'] = beads(s, d + .02, 1, 1.5, spine=.6)
    return o


def sea_flesh(k):
    q = SEA[k]; a, d, m = q['col']; body = q['spine']; (x1, y1, r1, n1, w1), (x2, y2, r2, n2, w2) = q['fins']; s = ''
    if k in FLUKE: s += p(FLUKE[k], d)
    if k == 'ich': s += p('M-6 -170Q24 -214 50 -216Q42 -184 56 -158Z', d)
    s += limb(body, a); i, j = dict(elasmo=(2, 6)).get(k, (0, 4)); s += limb([(x, y + r * .5, r * (.12 if z == j - i or (z == 0 and k == 'elasmo') else .46)) for z, (x, y, r) in enumerate(body[i:j + 1])], m)
    spots = dict(elasmo=[(-40, -158, 10), (-10, -162, 13), (22, -157, 11), (52, -148, 9), (80, -136, 7)], lio=[(-30, -164, 12), (4, -170, 14), (38, -162, 12), (70, -148, 9)], ich=[(-6, -166, 9), (68, -134, 8), (92, -128, 6)])
    if k == 'mosa': s += ''.join(ln(f'M{x} {y}q7 12 3 24', d, 7) for x, y in ((-50, -154), (-24, -161), (2, -162), (28, -157), (54, -149), (80, -140), (106, -129), (132, -120)))
    else: s += ''.join(el(x, y, r, r * .7, d, 'opacity=".55"') for x, y, r in spots[k])
    return dict(far=[(x1 + 34, y1 - 4, fin_flesh(x1 + 34, y1 - 4, r1 - 16, n1 * .9, w1, d)), (x2 + 26, y2 - 6, fin_flesh(x2 + 26, y2 - 6, r2 - 18, n2 * .9, w2, d))], body=s,
                near=[(x1, y1, fin_flesh(x1, y1, r1, n1, w1, DARKER.get(k, a)) + ln(f'M{x1 - 14} {y1 + 8}Q{x1 - 4} {y1 - 14} {x1 + 14} {y1 - 6}', d, 3)), (x2, y2, fin_flesh(x2, y2, r2, n2, w2, a) + ln(f'M{x2 - 12} {y2 - 4}Q{x2 + 4} {y2 - 14} {x2 + 14} {y2 + 4}', d, 3))], head=g(q['head'](a, d, m), *q['at']), neck=q['at'][:2])


# ---------- 하늘을 날던 친구 (익룡) ----------
# near와 far: 어깨, 팔꿈치, 손목, 그리고 날개를 받치는 넷째 손가락의 마디들
SKY = dict(
    ptera=dict(name='프테라노돈', col=['#b98d74', '#c96f55', '#ead8bd'], web=['#d8ab8b', '#c2937a'], skull=sk_ptera, head=hd_ptera, at=(-88, -182, .84), spine=[(-86, -176, 12), (-48, -154, 24), (2, -138, 28), (42, -124, 17), (68, -114, 6)], cut=(.3, .78, .9), rib=36, near=[(-14, -156), (20, -192), (0, -240), (66, -292), (134, -308), (196, -294)], far=[(-34, -158), (-64, -188), (-48, -238), (-104, -288), (-162, -300), (-218, -284)]),
    quetz=dict(name='케찰코아틀루스', col=['#b9a083', '#8d5f52', '#ece0c6'], web=['#cdb899', '#b39c7e'], skull=sk_quetz, head=hd_quetz, at=(-126, -214, .84), spine=[(-122, -208, 11), (-92, -182, 13), (-52, -156, 22), (0, -138, 28), (42, -122, 17), (66, -112, 6)], cut=(.43, .82, .92), rib=36, near=[(-14, -156), (22, -196), (2, -250), (64, -296), (128, -306), (184, -290)], far=[(-34, -158), (-62, -192), (-44, -248), (-96, -302), (-150, -316), (-204, -302)]),
    rham=dict(name='람포린쿠스', col=['#a98a5c', '#7a6242', '#eadcb4'], web=['#cdb083', '#b3966a'], skull=sk_rham, head=hd_rham, at=(-86, -168, .88), spine=[(-84, -162, 13), (-46, -148, 22), (0, -136, 25), (40, -124, 15), (110, -104, 7), (182, -82, 4)], cut=(.18, .46, .7), rib=32, near=[(-14, -150), (18, -186), (0, -230), (64, -282), (132, -300), (198, -290)], far=[(-34, -152), (-62, -182), (-46, -230), (-100, -280), (-160, -294), (-218, -280)]),
)
WING = dict(groups={'1': [['skull', 'neck'], ['ribs', 'hips', 'tail'], ['armF', 'handF'], ['armB', 'handB'], ['legF', 'legB']],
                    '2': [['skull'], ['neck'], ['ribs', 'hips', 'tail'], ['armF', 'handF'], ['armB', 'handB'], ['legF'], ['legB']],
                    '3': [['skull'], ['neck'], ['ribs', 'hips', 'tail'], ['armF'], ['handF'], ['armB'], ['handB'], ['legF'], ['legB']]})


def sky_bones(k):
    q = SKY[k]; s = [(x, y - 5, max(3.6, r * .2 + 2.6)) for x, y, r in q['spine']]; a, b, d = q['cut']; o = {}
    def wing(pts, f):
        S, E, R, A, B, C = pts; claws = ''.join(stick(R, (R[0] + (-14 if pts is q['near'] else 14) * z, R[1] - 12 + i * 9), 4, f) for i, z in ((0, .7), (1, 1)))
        return stick(S, E, 12, f) + stick(E, R, 10, f) + claws, stick(R, A, 8, f) + stick(A, B, 6.4, f) + stick(B, C, 5, f)
    o['armF'], o['handF'] = wing(q['near'], BONE); o['armB'], o['handB'] = wing(q['far'], FAR)
    o['skull'] = g(q['skull'](), *q['at']); o['neck'] = beads(s, 0, a, 1.5, spine=.3); o['ribs'] = beads(s, a, b, 1.5, spine=.5) + spine_ribs(s, a, b, q['rib'], 6, 11, 5) + rim('M-44 -136Q-30 -112 8 -106Q-10 -98 -30 -108Q-46 -120 -44 -136Z')
    leg = lambda x, y, f: stick((x, y), (x + 26, y + 26), 9, f) + stick((x + 26, y + 26), (x + 60, y + 34), 7, f) + ''.join(stick((x + 62, y + 34), (x + 78, y + 30 + i * 7), 4, f) for i in range(3))
    o['hips'] = rim('M22 -140Q42 -148 60 -130Q54 -116 40 -112Q28 -120 22 -140Z'); o['legF'] = leg(38, -116, BONE); o['legB'] = leg(54, -122, FAR); o['tail'] = beads(s, b + .02, 1, 1.4, spine=.3)
    return o


def sky_flesh(k):
    q = SKY[k]; a, d, m = q['col']; w1, w2 = q['web']; line = lambda pts: 'M' + 'L'.join(f'{x} {y}' for x, y in pts)
    def wing(pts, web, skin, back):
        S, E, R, A, B, C = pts; X, Y = back; mid = ((C[0] + X) / 2, (C[1] + Y) / 2 - 6); n = -1 if C[0] < 0 else 1
        s = p(line(pts) + f'Q{C[0] - 26 * n:.0f} {C[1] + 34} {mid[0]:.0f} {mid[1]:.0f}T{X} {Y}Z', web, f'stroke="{web}" stroke-width="5" stroke-linejoin="round"')
        s += ''.join(ln(f'M{A[0] + (B[0] - A[0]) * t:.0f} {A[1] + (B[1] - A[1]) * t:.0f}Q{(A[0] + X) / 2 + 16 * n * t:.0f} {(A[1] + Y) / 2:.0f} {X + 14 * n:.0f} {Y - 22}', skin, 3, 'opacity=".35"') for t in (0, .55))
        return s + ln(line(pts[2:]), skin, 9) + ln(line(pts[:3]), skin, 17) + ''.join(ln(f'M{R[0]} {R[1]}l{-13 * n} {-9 + i * 9}', '#f1e8d2', 5) for i in (0, 1))
    leg = lambda x, y, f: limb([(x, y, 11), (x + 26, y + 24, 8), (x + 58, y + 33, 5)], f) + ''.join(ln(f'M{x + 60} {y + 33}l13 {-5 + i * 6}', '#f1e8d2', 4) for i in range(3))
    s = limb(q['spine'], a) + limb([(x, y + r * .5, r * (.12 if i in (0, 3) else .45)) for i, (x, y, r) in enumerate(q['spine'][-5 if k != 'rham' else 0:][:4])], m)
    if k == 'rham': s += p('M176 -86Q198 -110 228 -88Q208 -60 180 -72Z', d)
    dark = DARKER.get(k, {'ptera': '#9a7560', 'rham': '#8b7049'}.get(k, d))
    return dict(far=[(*q['far'][0], wing(q['far'], w2, dark, (0, -128))), (54, -122, leg(54, -122, dark))], body=s, near=[(*q['near'][0], wing(q['near'], w1, a, (52, -118))), (38, -116, leg(38, -116, a))], head=g(q['head'](a, d, m), *q['at']), neck=q['at'][:2])


def sky_baby(k):
    """날개를 접고 선 아기 익룡"""
    q = SKY[k]; a, d, m = q['col']; w1, w2 = q['web']
    feet = ''.join(ln(f'M{x} -10V-3M{x - 7} -2H{x + 6}', '#e2c27a', 6) for x in (-6, 16))
    tail = p('M26 -22Q48 -26 58 -16Q44 -4 24 -12Z', d) if k == 'rham' else ''
    return p('M20 -58Q58 -52 60 -14Q38 -20 18 -20Z', w2) + tail + feet + limb([(-10, -58, 15), (2, -36, 25), (10, -24, 18)], a) + el(-8, -32, 14, 19, m) + p('M8 -62Q44 -52 44 -10Q22 -14 4 -30Q-4 -52 8 -62Z', w1) + ln('M8 -60Q40 -50 43 -12', a, 7) + g(q['head'](a, d, m), -6, -70, .56)


# ---------- 알 ----------
SHELLS = {'mint': ['#d5e0cd', '#a9bfa3'], 'cream': ['#efe2c6', '#cfae80'], 'blue': ['#cddbe0', '#93adb9'], 'rose': ['#ecd2c6', '#c79a88']}
EGG = 'M0 -62C30 -62 46 -20 46 6C46 36 26 52 0 52C-26 52 -46 36 -46 6C-46 -20 -30 -62 0 -62Z'
ZIG = 'L-28 -14L-14 2L2 -14L18 4L32 -10L46 2'
CRACK = ['', 'M-10 -30l10 14l-8 12l14 12', 'M-10 -30l10 14l-8 12l14 12M20 -34l-8 14l12 10M-34 -6l14 6l2 14', 'M-46 0L-28 -14L-14 2L2 -14L18 4L32 -10L46 2M-10 -36l10 14M20 -40l-8 14']
def egg(n):
    a, b = SHELLS[n]; spots = ''.join(el(x, y, r, r * .8, b, 'opacity=".75"') for x, y, r in ((-18, -26, 8), (12, -38, 5), (22, -8, 9), (-26, 12, 6), (0, 22, 9), (26, 26, 5), (-8, -4, 4)))
    whole = p(EGG, a) + spots + p('M-30 -14Q-26 -44 -8 -52', 'none', 'stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".55"')
    cup = p('M-46 0L-28 -14L-14 2L2 -14L18 4L32 -10L46 2Q48 52 0 52Q-48 52 -46 0Z', a) + ''.join(el(x, y, r, r * .8, b, 'opacity=".75"') for x, y, r in ((-26, 16, 6), (0, 26, 9), (26, 26, 5)))
    lid = p('M-46 0L-28 -14L-14 2L2 -14L18 4L32 -10L46 2Q42 -62 0 -62Q-42 -62 -46 0Z', a) + ''.join(el(x, y, r, r * .8, b, 'opacity=".75"') for x, y, r in ((-18, -26, 8), (12, -38, 5), (24, -18, 6)))
    return dict(whole=whole, cup=cup, lid=lid, crack=[ln(d, '#7d6a55', 4) if d else '' for d in CRACK])


# ---------- 땅속의 다른 것들과 연장 ----------
def clam(): return p('M0 34Q-50 10 -42 -14Q-28 -42 0 -42Q28 -42 42 -14Q50 10 0 34Z', '#c9b99a', 'stroke="#8f7e60" stroke-width="3"') + ln('M0 28V-36M-4 26Q-20 0 -22 -30M4 26Q20 0 22 -30M-6 28Q-34 4 -37 -12M6 28Q34 4 37 -12', '#9c8a6a', 3)
def leaf(): return el(0, 0, 50, 38, '#b7a78a') + ln('M-34 16Q0 2 34 -18', '#6f6049', 4) + ''.join(ln(f'M{x} {12 - (x + 26) * .5:.0f}l{-4} {-15}M{x + 5} {11 - (x + 26) * .5:.0f}l{8} {11}', '#6f6049', 4) for x in (-22, -9, 4, 17))
def cone(): return p('M0 -44Q34 -20 30 14Q22 42 0 44Q-22 42 -30 14Q-34 -20 0 -44Z', '#a08a6b', 'stroke="#75614a" stroke-width="3"') + ''.join(ln(f'M{x - 9} {y - 5}Q{x} {y + 9} {x + 9} {y - 5}', '#75614a', 3.5) for x, y in ((0, -26), (-10, -12), (10, -12), (-18, 3), (0, 3), (18, 3), (-11, 18), (11, 18), (0, 32)))
def worm(): return ln('M-26 12Q-16 -14 -2 6T26 -6', '#c98c7e', 13) + ln('M-14 -1l6 8M4 8l7 -8', '#b0705f', 3) + c(24, -9, 2.4, INK) + c(30, -6, 2.4, INK)


# 곡괭이는 자루 끝이 원점, 솔은 털 끝의 가운데가 원점
PICK = ln('M0 0L62 -78', '#6f543b', 15) + ln('M0 0L62 -78', '#a17d57', 9) + p('M12 -94Q50 -112 86 -78Q112 -50 100 -8Q92 -42 68 -62Q44 -84 12 -94Z', '#7f8d95', 'stroke="#55646c" stroke-width="4" stroke-linejoin="round"') + ln('M36 -94Q62 -92 82 -68', '#b9c5ca', 5)
BRUSH = g(rr(-9, -112, 18, 70, 9, '#c2795c') + rr(-7, -108, 6, 58, 3, '#d99a80') + rr(-24, -50, 48, 22, 6, '#8d9aa0') + p('M-25 -30H25Q32 -8 27 2L17 -3L9 4L0 -2L-9 4L-18 -3L-27 2Q-32 -8 -25 -30Z', '#e8d6ac') + ln('M-14 -24V-8M0 -24V-8M14 -24V-8', '#cbb482', 3), 0, 0, 1, 28)


# ---------- 발굴터 ----------
SITES = {
    # 하늘, 먼 절벽, 가까운 절벽, 땅 겉(셋), 겉의 금, 속흙, 속흙의 어두운 곳, 고운 흙, 판(뼈가 모이는 곳)
    'desert': dict(sky='#dfe3d6', far='#dcb795', near='#cb9877', crust=['#d9ae83', '#d2a478', '#deb78f'], line='#b98a61', soil='#8a6248', deep='#765139', dust='#b58560', plant='#93a072'),
    'valley': dict(sky='#d3e0da', far='#a9bfa4', near='#8ca685', crust=['#b9b184', '#b1a87a', '#c2bb90'], line='#93895f', soil='#7a644a', deep='#66523b', dust='#a58d66', plant='#6f8f62'),
    'coast': dict(sky='#cfe0e4', far='#9fc0c8', near='#a9a79c', crust=['#bcb6a8', '#b3ad9e', '#c7c2b5'], line='#918a7b', soil='#6f675d', deep='#5c554c', dust='#9b9080', plant='#7f9c86'),
}
def site(k, w, h):
    q = SITES[k]; random.seed(k); s = rr(0, 0, w, h, 0, q['sky'])
    x, top = -20, 'M-20 170'
    while x < w:  # 층이 보이는 납작한 절벽
        a, b = random.randint(70, 130), random.randint(52, 92); top += f'L{x + 10} {b}Q{x + 14} {b - 6} {x + 22} {b - 6}H{x + a - 12}Q{x + a - 4} {b - 6} {x + a} {b + 4}L{x + a + 12} 128'; x += a + random.randint(20, 70)
    s += p(top + f'V{h}H-20Z', q['far']) + p(f'M0 118Q{w * .2:.0f} 96 {w * .42:.0f} 114T{w * .8:.0f} 108T{w} 116V{h}H0Z', q['near'])
    return s + ''.join(tuft(random.randint(8, w - 8), y, q['plant'], 1.1) for y in range(150, h, 74)) + ''.join(el(random.randint(0, w), random.randint(130, h), 9, 5, q['line'], 'opacity=".35"') for _ in range(26))


def stage(k, w, h, y):
    """뼈대가 일어서는 들판. y는 땅이 시작하는 높이"""
    q = SITES[k]; random.seed(k + 'stage'); s = rr(0, 0, w, h, 0, q['sky']); x, top = -30, f'M-30 {y}'
    while x < w:
        a, b = random.randint(110, 200), y - random.randint(110, 230); top += f'L{x + 14} {b}Q{x + 18} {b - 8} {x + 30} {b - 8}H{x + a - 16}Q{x + a - 4} {b - 8} {x + a} {b + 6}L{x + a + 22} {y - 40}'; x += a + random.randint(40, 110)
    s += p(top + f'V{h}H-30Z', q['far']) + p(f'M0 {y - 70}Q{w * .2:.0f} {y - 116} {w * .42:.0f} {y - 80}T{w * .8:.0f} {y - 92}T{w} {y - 66}V{h}H0Z', q['near'])
    s += ''.join(fir(round(w * u), y + 14, z, q['plant']) for u, z in ((.04, 1.25), (.13, .9), (.9, 1.0), (.98, 1.4)))  # 공룡 시대에도 있던 바늘잎나무
    return s + p(f'M0 {y}Q{w * .27:.0f} {y - 26} {w * .55:.0f} {y - 6}T{w} {y - 14}V{h}H0Z', q['crust'][2]) + ''.join(tuft(random.randint(10, w - 10), random.randint(y + 30, h - 12), q['plant'], 1.2) for _ in range(9))


def scene(kind, w, h, y):
    """바다와 하늘. 맨 아래에는 아기들이 서서 배웅하는 땅이 있다"""
    random.seed(kind); i = f'dig-{kind}{w}'
    if kind == 'sea':
        s = f'<linearGradient id="{i}" x2="0" y2="1"><stop stop-color="#a5d2d4"/><stop offset=".5" stop-color="#74b0bd"/><stop offset="1" stop-color="#4f8fa4"/></linearGradient>' + rr(0, 0, w, 140, 0, '#d3e4e2') + p(f'M-10 118' + 'q22 -9 44 0t44 0' * (w // 88 + 2) + f'V{h}H-10Z', f'url(#{i})')
        s += ''.join(p(f'M{x} 128h56L{x + 250} {y}h-130Z', '#fff', 'opacity=".12"') for x in range(60, w, 300)) + p(f'M0 {y - 50}Q{w * .16:.0f} {y - 130} {w * .32:.0f} {y - 66}T{w * .68:.0f} {y - 56}T{w} {y - 90}V{h}H0Z', '#5b9aa8', 'opacity=".7"')
        s += ''.join(ln(f'M{x} {y + 10}q-16 -34 0 -62t0 -62', '#5f8a62', 12) + ln(f'M{x + 22} {y + 10}q14 -26 0 -46t2 -44', '#7fa878', 10) for x in (40, w - 70)) + ''.join(c(random.randint(30, w - 30), random.randint(170, y - 40), random.randint(4, 9), '#fff', 'opacity=".35"') for _ in range(12))
        return s + p(f'M0 {y}Q{w * .27:.0f} {y - 22} {w * .55:.0f} {y - 4}T{w} {y - 10}V{h}H0Z', '#dccaa0') + ''.join(el(random.randint(10, w - 10), random.randint(y + 18, h - 8), 7, 4, '#c6b184') for _ in range(16))
    cloud = lambda x, y, k: g(el(0, 0, 70, 20, '#f6f7f1') + c(-26, -12, 22, '#f6f7f1') + c(8, -20, 28, '#f6f7f1') + c(38, -8, 18, '#f6f7f1'), x, y, k)
    s = f'<linearGradient id="{i}" x2="0" y2="1"><stop stop-color="#a9cad8"/><stop offset="1" stop-color="#e3e8da"/></linearGradient>' + rr(0, 0, w, h, 0, f'url(#{i})') + cloud(w * .14, 200, 1) + cloud(w * .84, 170, 1.15) + cloud(w * .7, y * .74, .8) + cloud(w * .1, y * .66, .9)
    return s + p(f'M0 {y - 40}L{w * .12:.0f} {y - 120}L{w * .22:.0f} {y - 64}L{w * .36:.0f} {y - 150}L{w * .5:.0f} {y - 60}L{w * .66:.0f} {y - 128}L{w * .8:.0f} {y - 66}L{w * .92:.0f} {y - 112}L{w} {y - 70}V{h}H0Z', '#a9bfb4', 'stroke="#a9bfb4" stroke-width="14" stroke-linejoin="round"') + ''.join(fir(x, y + 12, z, '#7f9d80') for x, z in ((26, .8), (w - 34, .9), (w - 92, .6))) + p(f'M0 {y}Q{w * .27:.0f} {y - 22} {w * .55:.0f} {y - 4}T{w} {y - 10}V{h}H0Z', '#b9c28f') + ''.join(tuft(random.randint(10, w - 10), random.randint(y + 26, h - 8), '#7f9d60', 1.1) for _ in range(8))


def pose(k):
    if k in SEA: bones, live, young, home, q = sea_bones(k), sea_flesh(k), '', 'sea', SEA[k]  # 바다 친구들은 알을 낳지 않았다
    elif k in SKY: bones, live, young, home, q = sky_bones(k), sky_flesh(k), sky_baby(k), 'sky', SKY[k]
    else: bones, live, young, home, q = skeleton(k), flesh(k), baby(k), 'land', D[k]
    return dict(name=q['name'], home=home, bones={n: bones[n] for n in ORDER if n in bones}, live=live, baby=young, **(WING if home == 'sky' else {}))
ORDER[1:1] = ['handB']; ORDER.insert(ORDER.index('armF') + 1, 'handF')
DIG = dict(dinos={k: pose(k) for k in [*D, *SEA, *SKY]}, order=ORDER, groups=GROUPS, eggs={n: egg(n) for n in SHELLS}, finds=dict(clam=clam(), leaf=leaf(), cone=cone()), worm=worm(), pick=PICK, brush=BRUSH,
           scenes={k: [scene(k, W, H, 672), scene(k, H, W, 960)] for k in ('sea', 'sky')},
           sites={k: dict(wide=site(k, W, H), tall=site(k, H, W), stage=[stage(k, W, H, 520), stage(k, H, W, 760)], **{n: v for n, v in q.items()}) for k, q in SITES.items()})
