"""공룡 발굴: 여섯 공룡의 뼈 조각, 살아 있는 모습, 아기 공룡, 알, 발굴터. 모두 왼쪽을 보고, 발밑 가운데가 원점이며 길이는 약 400이다.
생김새의 근거: 영국 자연사박물관 Dino Directory(트리케라톱스 뿔 셋과 프릴, 스테고사우루스 작은 머리와 등판과 꼬리 가시, 브라키오사우루스 긴 앞다리,
안킬로사우루스 갑옷과 꼬리 곤봉, 파라사우롤로푸스 긴 볏), 미국 자연사박물관(티라노사우루스 두 손가락)."""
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


# ---------- 여섯 공룡 ----------
# spine: (x, y, 살의 반지름), 앞의 neck개 구간이 목, hip까지가 몸통. fore/hind: 다리가 시작하는 (x, y), 굵기
D = dict(
    trike=dict(name='트리케라톱스', col=['#8fa58a', '#6f8a70', '#dfd9b4'], skull=sk_trike, head=hd_trike, at=(-104, -118, 1.0), spine=[(-104, -116, 30), (-62, -130, 44), (0, -140, 56), (62, -130, 47), (122, -92, 21), (186, -44, 4)], cut=(.15, .53, .77), rib=74, fore=(-56, -104, 15), hind=(62, -112, 18)),
    stego=dict(name='스테고사우루스', col=['#b59a6d', '#c9785b', '#e6d8b2'], skull=sk_stego, head=hd_stego, at=(-158, -66, .86), spine=[(-156, -64, 19), (-112, -92, 27), (-72, -118, 40), (-6, -152, 54), (58, -144, 48), (120, -112, 24), (204, -84, 5)], cut=(.23, .58, .79), rib=72, fore=(-74, -96, 13), hind=(56, -126, 17)),
    trex=dict(name='티라노사우루스', col=['#9d8a63', '#7b6b4d', '#e4d6ae'], skull=sk_trex, head=hd_trex, at=(-104, -204, 1.0), spine=[(-104, -198, 27), (-64, -168, 36), (0, -158, 45), (48, -154, 40), (118, -152, 21), (206, -160, 4)], cut=(.17, .47, .73), rib=62, fore=None, hind=(42, -140, 21)),
    brachio=dict(name='브라키오사우루스', col=['#8ba3ad', '#6b8794', '#dbe0d2'], skull=sk_brachio, head=hd_brachio, at=(-146, -296, .84), spine=[(-140, -292, 12), (-122, -232, 15), (-92, -178, 24), (-50, -148, 43), (6, -134, 50), (58, -116, 40), (120, -76, 17), (196, -36, 4)], cut=(.33, .61, .8), rib=66, fore=(-56, -128, 15), hind=(58, -100, 16)),
    anky=dict(name='안킬로사우루스', col=['#a98770', '#7e6353', '#e2cdb0'], skull=sk_anky, head=hd_anky, at=(-118, -72, .94), spine=[(-114, -70, 24), (-72, -84, 40), (0, -98, 52), (66, -88, 43), (126, -66, 16), (188, -52, 8)], cut=(.16, .56, .79), rib=50, fore=(-66, -64, 14), hind=(66, -72, 16)),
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


def skeleton(k):
    """조각 이름 -> 그림. 완성된 뼈대의 제자리에 그려져 있다"""
    q = D[k]; s = [(x, y - 8 if k != 'trex' else y - 6, max(4, r * .2 + 3)) for x, y, r in q['spine']]; a, b, d = q['cut']; o = {}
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
    else:  # 티라노사우루스의 작은 앞발에는 손가락이 둘
        arm = lambda x, y, f: rim(f'M{x + 26} {y - 38}Q{x + 12} {y - 36} {x - 6} {y}Q{x + 2} {y + 8} {x + 10} {y + 2}Z', f) + stick((x, y), (x + 14, y + 26), 10, f) + stick((x + 14, y + 26), (x - 8, y + 38), 8, f) + stick((x - 10, y + 38), (x - 26, y + 34), 5, f) + stick((x - 10, y + 40), (x - 24, y + 48), 5, f)
        o['armF'] = arm(-58, -130, BONE); o['armB'] = arm(-38, -134, FAR)
    o['legF'] = leg_bones('hind', hx, hy, hw); o['legB'] = leg_bones('hind', hx + 34, hy, hw, FAR)
    o['tail'] = beads(s, b + .02, d, 1.5); o['tip'] = beads(s, d + .02, 1, 1.5, spine=.6)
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


def flesh(k):
    """살아 있는 모습. 다리는 따로 움직이게 나눈다: [뒤쪽 다리들], 몸, [앞쪽 다리들], 머리"""
    q = D[k]; a, d, m = q['col']; dark = d if k not in ('stego', 'para') else {'stego': '#937c56', 'para': '#648a81'}[k]; nail = '#f1e8d2'; hx, hy, hw = q['hind']; body = q['spine']
    legs_far, legs_near = [(hx + 34, hy, leg_flesh('hind', hx + 34, hy, hw, dark, nail))], [(hx, hy, leg_flesh('hind', hx, hy, hw, a, nail))]
    if q['fore']:
        x, y, w = q['fore']; legs_far.append((x + 30, y, leg_flesh('fore', x + 30, y, w * 1.05, dark, nail))); legs_near.append((x, y, leg_flesh('fore', x, y, w * 1.05, a, nail)))
    else:
        hand = lambda x, y, f: limb([(x, y, 13), (x + 12, y + 24, 9), (x - 12, y + 36, 7)], f) + ln(f'M{x - 14} {y + 34}l-13 -3M{x - 13} {y + 38}l-11 8', nail, 5)
        legs_far.append((-38, -134, hand(-38, -134, dark))); legs_near.append((-58, -130, hand(-58, -130, a)))
    s = ''
    if k == 'stego': s += plates('back', d, lambda z: p(z, d), '#dc9a78') + plates('spikes', '', lambda z: p(z, nail), None)
    if k == 'anky': s += p('M178 -68Q196 -90 220 -74Q234 -54 220 -36Q198 -20 178 -42Z', dark)
    s += limb(body, a)
    i, j = (1, 5) if k in ('brachio', 'para', 'stego') else (0, 4)
    s += limb([(x, y + r * .52, r * (.1 if z in (0, j - i) else .44)) for z, (x, y, r) in enumerate(body[i:j + 1])], m)
    if k == 'anky': s += ''.join(p(f'M{x - 14} {y + 9}Q{x - 6} {y - 15} {x + 5} {y - 16}Q{x + 13} {y - 4} {x + 14} {y + 9}Z', dark) for x, y in ((-92, -120), (-62, -132), (-30, -144), (4, -148), (38, -142), (70, -130), (100, -108))) + ''.join(el(x, y, 9, 6, dark, 'opacity=".7"') for x, y in ((-60, -100), (-28, -112), (6, -116), (40, -108), (72, -98)))
    elif k == 'trex': s += ''.join(ln(f'M{x} {y}q7 14 2 26', d, 7) for x, y in ((-36, -200), (-10, -201), (18, -199), (46, -193), (76, -184), (106, -174), (134, -170)))
    elif k == 'para': s += ''.join(el(x, y, 11, 7, d, 'opacity=".75"') for x, y in ((-50, -170), (-22, -184), (8, -186), (40, -178), (72, -165), (104, -148), (136, -132)))
    elif k != 'stego': s += ''.join(el(x, y, r, r * .75, d, 'opacity=".45"') for x, y, r in ((-34, -166, 11), (0, -172, 14), (34, -164, 11), (66, -146, 9), (-14, -146, 7), (22, -142, 8)))
    return dict(far=legs_far, body=s, near=legs_near, head=g(q['head'](a, d, m), *q['at']), neck=q['at'][:2])


def baby(k):
    """알에서 나온 아기. 머리가 크고 다리가 짧다. 높이 약 110"""
    q = D[k]; a, d, m = q['col']; dark = {'stego': '#937c56', 'para': '#648a81'}.get(k, d); nail = '#f1e8d2'; s = ''
    foot = lambda x, f: rr(x - 9, -24, 18, 24, 8, f) + el(x - 2, -4, 12, 5, f)
    if k == 'trex':
        s += limb([(4, -34, 24), (34, -28, 14), (60, -34, 3)], a) + foot(18, dark) + foot(2, a) + el(-4, -30, 15, 17, m) + ln('M-16 -40l-10 6', a, 7); neck = (-2, -66, .56)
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


def pose(k):
    bones = skeleton(k)
    return dict(name=D[k]['name'], bones={n: bones[n] for n in ORDER if n in bones}, live=flesh(k), baby=baby(k))
DIG = dict(dinos={k: pose(k) for k in D}, order=ORDER, groups=GROUPS, eggs={n: egg(n) for n in SHELLS}, finds=dict(clam=clam(), leaf=leaf(), cone=cone()), worm=worm(), pick=PICK, brush=BRUSH,
           sites={k: dict(wide=site(k, W, H), tall=site(k, H, W), stage=[stage(k, W, H, 520), stage(k, H, W, 760)], **{n: v for n, v in q.items()}) for k, q in SITES.items()})
