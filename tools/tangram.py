"""칠교: 일곱 조각의 자리로 모양을 정하고, 규칙(일곱 조각을 모두, 겹치지 않게)에 맞는지 계산으로 확인한다.
길이 1은 작은 삼각형의 짧은 변이다. 조각 구성은 한국민족문화대백과사전 '칠교놀이'(encykorea.aks.ac.kr/Article/E0058454)를 따른다."""
import math
from parts import *  # noqa: F403
from friends import cat, turtle, boat, recolor
from learning import butterfly
from drawing import house, star5
import dinos

R, H = math.sqrt(2), math.sqrt(2) / 2
KINDS = 'LLMSSQP'
COLORS = ['#c97f5f', '#6f8f93', '#dfb878', '#c48a93', '#8fa878', '#8d82a6', '#7ea3b8']
BASE = dict(L=[(0, 0), (2, 0), (0, 2)], M=[(0, 0), (R, 0), (0, R)], S=[(0, 0), (1, 0), (0, 1)], Q=[(0, 0), (1, 0), (1, 1), (0, 1)], P=[(0, 0), (1, 0), (2, 1), (1, 1)])
AREA = dict(L=2, M=1, S=.5, Q=1, P=1)


def middle(poly): return tuple(sum(v[i] for v in poly) / len(poly) for i in (0, 1))
def centered(poly): x, y = middle(poly); return [(a - x, b - y) for a, b in poly]
def turned(poly, turn, flip):
    a = math.radians(45 * turn); ca, sa = math.cos(a), math.sin(a)
    return [((-x if flip else x) * ca - y * sa, (-x if flip else x) * sa + y * ca) for x, y in poly]
def area(poly): return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))) / 2


BASE = {k: centered(v) for k, v in BASE.items()}


def h(*pts): return [(x * H, y * H) for x, y in pts]  # 45도 기울여 놓은 그림은 이 눈금이 편하다


# 이름: [큰 삼각형 둘, 중간, 작은 삼각형 둘, 정사각형, 평행사변형], 눈(자리, 뜬 눈 하나의 크기), 다 맞춘 뒤의 움직임
SHAPES = {
    '고양이': ([h((0, 2), (0, 6), (2, 4)), h((0, 6), (4, 6), (2, 4)), h((0, 4), (0, 6), (-2, 6)), h((0, 0), (0, 2), (1, 1)), h((2, 0), (2, 2), (1, 1)), h((0, 2), (1, 3), (2, 2), (1, 1)), h((3, 5), (4, 6), (6, 6), (5, 5))], h((.55, 2), (1.45, 2)), 'nod'),
    '백조': ([h((1, 4), (5, 4), (3, 2)), h((3, 2), (7, 2), (5, 4)), h((1, 4), (3, 2), (1, 2)), h((1, 2), (3, 2), (2, 1)), h((0, -1), (1, 0), (-1, 0)), h((1, 0), (2, -1), (1, -2), (0, -1)), h((1, 2), (2, 1), (2, -1), (1, 0))], h((.8, -1.1)), 'swim'),
    '토끼': ([h((4, 0), (4, 4), (2, 2)), h((0, 4), (4, 4), (2, 2)), h((4, 2), (4, 4), (6, 4)), h((3, -1), (4, 0), (4, -2)), h((0, 4), (1, 3), (0, 2)), h((4, 0), (3, 1), (2, 0), (3, -1)), h((2, 0), (3, -1), (3, -3), (2, -2))], h((3.3, -.05)), 'hop'),
    '물고기': ([h((0, 0), (4, 0), (2, -2)), h((0, 0), (4, 0), (2, 2)), h((4, 0), (4 + R, -R), (4 + R, R)), h((4 + R, -R), (4 + R, 0), (4 + 2 * R, -R)), h((4 + R, R), (4 + R, 0), (4 + 2 * R, R)), h((2, 2), (3, 1), (4, 2), (3, 3)), h((2, -2), (3, -1), (5, -1), (4, -2))], h((1.2, -.5)), 'swim'),
    '거북이': ([[(0, -2), (0, 0), (-2, 0)], [(0, -2), (0, 0), (2, 0)], [(-1, 0), (1, 0), (0, 1)], [(-2, 0), (-1, 0), (-2, 1)], [(1, 0), (2, 0), (2, 1)], [(2, 0), (2 - H, -H), (2, -2 * H), (2 + H, -H)], [(-2, 0), (-1, -1), (-2, -1), (-3, 0)]], [(2.2, -.78)], 'walk'),
    '목이 긴 공룡': ([[(0, 0), (2, 0), (0, 2)], [(2, 0), (2, 2), (0, 2)], [(2, 0), (2, 2), (3, 1)], [(0, 2), (1, 2), (0, 3)], [(1, 2), (2, 2), (2, 3)], [(-1.5, -2), (-.5, -2), (-.5, -1), (-1.5, -1)], [(0, 0), (1, 0), (0, -1), (-1, -1)]], [(-1.15, -1.6)], 'walk'),
    '나비': ([[(0, 0), (-2, 0), (-2, -2)], [(0, 0), (2, 0), (2, -2)], [(0, 0), (-2, 0), (-1, 1)], [(0, 0), (1, 0), (1, 1)], [(1, 0), (2, 0), (1, 1)], [(0, 0), (H, -H), (0, -2 * H), (-H, -H)], [(0, 0), (1, 1), (1, 2), (0, 1)]], [(-.24, -.75), (.24, -.75)], 'fly'),
    '집': ([[(0, 0), (0, 2), (-2, 2)], [(0, 0), (0, 2), (2, 2)], [(-1, 2), (1, 2), (0, 3)], [(-1, 3), (-1, 4), (0, 4)], [(0, 3), (1, 2), (1, 3)], [(0, 3), (1, 3), (1, 4), (0, 4)], [(-1, 2), (0, 3), (0, 4), (-1, 3)]], [], 'nod'),
    '돛단배': ([[(2, 0), (2, 2), (0, 2)], [(2, 0), (2, 2), (4, 2)], [(2, 2), (4, 2), (3, 3)], [(0, 2), (1, 2), (1, 3)], [(2, 2), (2, 3), (3, 3)], [(1, 2), (2, 2), (2, 3), (1, 3)], [(3, 3), (4, 2), (5, 2), (4, 3)]], [], 'swim'),
    '로켓': ([[(0, 1), (2, 1), (0, 3)], [(2, 1), (2, 3), (0, 3)], [(0, 1), (2, 1), (1, 0)], [(2, 2), (2, 3), (3, 3)], [(2, 3), (3, 3), (3, 4)], [(.5, 3), (1.5, 3), (1.5, 4), (.5, 4)], [(0, 2), (0, 3), (-1, 4), (-1, 3)]], [], 'rise'),
    '나무': ([[(0, 2), (0, 4), (-2, 4)], [(0, 2), (0, 4), (2, 4)], [(0, 0), (-1, 1), (1, 1)], [(-1.5, 2), (-.5, 2), (-.5, 1)], [(-.5, 1), (-.5, 2), (.5, 2)], [(-.5, 4), (.5, 4), (.5, 5), (-.5, 5)], [(-.5, 1), (.5, 1), (1.5, 2), (.5, 2)]], [], 'nod'),
    '선물 상자': ([h((0, 0), (0, 4), (2, 2)), h((0, 0), (4, 0), (2, 2)), h((4, 4), (2, 4), (4, 2)), h((0, 4), (2, 4), (1, 3)), h((2, 2), (3, 1), (3, 3)), h((2, 2), (3, 3), (2, 4), (1, 3)), h((4, 0), (4, 2), (3, 3), (3, 1))], [], 'nod'),
}

# 조각 두 개에서 네 개로 만드는 작은 모양: {조각 번호: 자리}
FEW = {
    '리본': ({0: h((0, 0), (0, 4), (2, 2)), 1: h((4, 0), (4, 4), (2, 2))}, [], 'nod'),
    '텐트': ({0: [(0, 0), (0, 2), (-2, 2)], 1: [(0, 0), (0, 2), (2, 2)]}, [], 'nod'),
    '산': ({0: [(-R, 0), (R, 0), (0, -R)], 2: [(R, 0), (R + 2, 0), (R + 1, -1)]}, [], 'nod'),
    '버섯': ({0: [(-R, 0), (R, 0), (0, -R)], 5: [(-.5, 0), (.5, 0), (.5, 1), (-.5, 1)]}, [], 'nod'),
    '금붕어': ({2: [(R, H), (R + 1, H - 1), (R + 1, H + 1)], 5: h((0, 1), (1, 0), (2, 1), (1, 2))}, h((.7, .9)), 'swim'),
    '오리': ({0: h((0, 0), (4, 0), (2, 2)), 3: [(0, -1), (0, 0), (-1, 0)], 5: [(0, -1), (1, -1), (1, 0), (0, 0)]}, [(.35, -.65)], 'swim'),
    '여우': ({3: h((0, 0), (0, 2), (1, 1)), 4: h((2, 0), (2, 2), (1, 1)), 5: h((0, 2), (1, 3), (2, 2), (1, 1))}, h((.55, 2), (1.45, 2)), 'hop'),
    '사탕': ({3: h((0, 1), (-1, 0), (-1, 2)), 4: h((2, 1), (3, 0), (3, 2)), 5: h((1, 0), (2, 1), (1, 2), (0, 1))}, [], 'nod'),
    '튤립': ({3: h((0, 0), (0, 2), (1, 1)), 4: h((2, 0), (2, 2), (1, 1)), 5: h((0, 2), (1, 3), (2, 2), (1, 1)), 6: h((1, 3), (1, 5), (2, 4), (2, 2))}, [], 'nod'),
}


# ---------- 다 맞추면 나오는 그림 ----------
def swan():
    b, d = '#f4f0e6', '#d9d3c4'
    return (p('M-66 8Q-60 58 6 58Q70 58 86 4Q92 -12 78 -10Q50 -2 26 -14Q-8 -32 -34 -12Z', b) + ln('M-46 6Q-64 -20 -44 -48Q-30 -72 -50 -82', b, 22) + el(-56, -84, 21, 17, b)
            + p('M-72 -90Q-98 -84 -100 -76Q-84 -72 -70 -76Z', '#d9975f') + c(-60, -88, 4, INK) + p('M-14 14Q20 -12 70 8Q44 42 4 36Q-14 32 -14 14Z', d) + ln('M4 18Q26 10 48 16M10 28Q26 24 38 27', b, 4) + el(-44, -76, 6, 4, '#e8bfae'))
def rocket():
    return (p('M-16 58Q-22 84 0 104Q22 84 16 58Z', '#e3b45f') + p('M-8 58Q-10 74 0 86Q10 74 8 58Z', '#f6e3a6') + p('M-28 12Q-60 26 -56 62Q-42 48 -24 50Z', '#c5705f') + p('M28 12Q60 26 56 62Q42 48 24 50Z', '#c5705f')
            + p('M0 -92Q42 -52 32 24Q30 46 22 60H-22Q-30 46 -32 24Q-42 -52 0 -92Z', '#f1eadb') + p('M0 -92Q24 -70 31 -42Q0 -32 -31 -42Q-24 -70 0 -92Z', '#c5705f') + c(0, -8, 19, '#7f9ba3') + c(0, -8, 13, '#bcd3d8') + ln('M-7 -12Q-4 -17 2 -17', '#f6f8f0', 3.5) + rr(-24, 44, 48, 12, 6, '#d9b05c'))
def brachio(): d = dinos.DIG['dinos']['brachio']['live']; return ''.join(leg[2] for leg in d['far']) + d['body'] + ''.join(leg[2] for leg in d['near']) + d['head']
def bow(a, b): return (p('M-6 0Q-30 -40 -66 -36Q-80 0 -66 36Q-30 40 -6 0Z', a) + p('M6 0Q30 -40 66 -36Q80 0 66 36Q30 40 6 0Z', a) + ln('M-20 -4Q-40 -18 -54 -18M-20 6Q-40 18 -54 18M20 -4Q40 -18 54 -18M20 6Q40 18 54 18', b, 5))
def ribbon(): return p('M-10 6Q-26 44 -46 62L-22 60L-14 78Q4 44 6 8Z', '#b9707a') + p('M10 6Q26 44 46 62L22 60L14 78Q-4 44 -6 8Z', '#b9707a') + bow('#d08c94', '#b9707a') + rr(-15, -17, 30, 34, 13, '#b9707a') + ln('M-5 -8Q-1 -11 5 -9', '#e3b3b6', 4)
def present():
    return (rr(-58, -18, 116, 80, 12, '#8fb0a8') + rr(-66, -36, 132, 28, 10, '#a5c2ba') + rr(-11, -36, 22, 98, 0, '#e3c06c') + rr(-58, 18, 116, 15, 0, '#e3c06c') + g(bow('#e3c06c', '#c39c46'), 0, -52, .62) + c(0, -50, 11, '#c39c46')
            + ''.join(c(x, y, 4.5, '#c6dad3') for x, y in ((-36, 4), (36, 4), (-36, 48), (36, 48))))
def tent():
    return (el(0, 58, 96, 10, '#86a072') + p('M-8 -60Q0 -70 8 -60L84 52Q86 60 76 60H-76Q-86 60 -84 52Z', '#d9975f') + p('M-8 -60Q0 -70 8 -60L48 60H20L0 -44L-20 60H-48Z', '#e6b27f') + p('M0 -44Q14 10 26 60H-26Q-14 10 0 -44Z', '#6b574a')
            + p('M0 -44Q-8 14 -40 60H-22Q-6 18 0 -44Z', '#f1dfc0') + ln('M0 -62V-84', '#8a7462', 5) + p('M2 -84Q14 -90 28 -80Q16 -74 2 -68Z', '#c5705f'))
def mountain():
    return (p('M20 62Q50 4 66 -10Q76 -20 86 -8Q110 24 124 62Z', '#8fae92') + p('M-96 62Q-50 -30 -22 -66Q-8 -84 6 -66Q38 -24 72 62Z', '#7f9c8a') + p('M-42 -36Q-30 -56 -22 -66Q-8 -84 6 -66Q16 -54 26 -36Q14 -24 4 -34Q-8 -20 -18 -34Q-30 -24 -42 -36Z', '#f4f1e8')
            + p('M60 -4Q72 -20 86 -8L94 4Q84 10 76 2Q68 10 58 2Z', '#f4f1e8') + ''.join(g(p('M0 -26Q16 -4 12 0H-12Q-16 -4 0 -26Z', '#5f7f6c') + rr(-2.5, 0, 5, 8, 2, '#8a7462'), x, y, k) for x, y, k in ((-58, 52, 1), (-34, 56, .8), (34, 54, .9), (96, 54, .8))))
def goldfish():
    return (p('M34 0Q58 -40 88 -34Q78 -14 84 0Q78 14 88 34Q58 40 34 0Z', '#e6b27f') + p('M-22 -30Q0 -62 30 -44Q24 -30 26 -20Z', '#e6b27f') + el(-8, 0, 52, 36, '#d9874f') + p('M-10 34Q0 56 22 50Q18 36 12 28Z', '#e6b27f') + p('M-34 28Q-10 40 20 28Q6 6 -34 28Z', '#eec39a')
            + ''.join(ln(f'M{x} {y}q9 7 0 15', '#c0703c', 3.5) for x, y in ((0, -16), (16, -8), (0, 2), (16, 8))) + c(-34, -8, 9, '#fbf7ea') + c(-35, -8, 5, INK) + ln('M-54 8Q-48 13 -42 10', '#a85f33', 3.2) + el(-30, 8, 6, 4, '#e8a08a'))
def candy():
    return (p('M-34 0Q-56 -10 -72 -32Q-86 -12 -80 0Q-86 12 -72 32Q-56 10 -34 0Z', '#dba0a4') + p('M34 0Q56 -10 72 -32Q86 -12 80 0Q86 12 72 32Q56 10 34 0Z', '#dba0a4') + ln('M-46 0H-70M46 0H70', '#c5838a', 4)
            + c(0, 0, 40, '#f1eadb') + ''.join(g(p('M0 0Q22 -10 14 -38Q0 -42 -12 -38Q8 -16 0 0Z', '#c5838a'), 0, 0, 1, a) for a in range(0, 360, 72)) + ln('M-24 -18Q-16 -28 -6 -30', '#fffaf0', 5))
def tulip():
    return (ln('M0 -10V72', '#7c9a6c', 9) + p('M0 70Q-44 58 -46 8Q-10 20 0 70Z', '#8fae7c') + p('M0 70Q44 62 44 20Q10 28 0 70Z', '#7c9a6c') + p('M-34 -74Q-44 -10 0 -4Q44 -10 34 -74Q24 -66 16 -52Q8 -76 0 -82Q-8 -76 -16 -52Q-24 -66 -34 -74Z', '#d0808a')
            + p('M0 -82Q22 -52 14 -18Q8 -6 0 -4Q-8 -6 -14 -18Q-22 -52 0 -82Z', '#e0a0a4'))
def pine():
    tier = lambda y, w, h, col: p(f'M-6 {y}Q0 {y - 8} 6 {y}L{w} {y + h - 10}Q{w + 4} {y + h + 2} {w - 10} {y + h}Q0 {y + h + 12} {10 - w} {y + h}Q{-w - 4} {y + h + 2} {-w} {y + h - 10}Z', col)
    return rr(-9, 60, 18, 32, 5, '#8a7462') + tier(-10, 62, 74, '#5f7f6c') + tier(-46, 50, 62, '#6f907b') + tier(-80, 38, 52, '#82a28c') + ''.join(c(x, y, 5, q) for x, y, q in ((-22, 46, '#d9b05c'), (18, 40, '#c5705f'), (-10, 6, '#c5705f'), (20, 0, '#d9b05c'), (2, -42, '#e6d8b4')))
def mirror(s): return f'<g transform="scale(-1 1)">{s}</g>'
def cottage(): return rr(30, -150, 20, 44, 4, '#a9785a') + house('#f1e3c8', '#c5705f') + rr(18, -74, 30, 28, 5, '#bcd3d8') + ln('M33 -74V-46M18 -60H48', '#a9785a', 3.5)
def sail():
    return (p('M-76 26H76Q66 66 34 66H-34Q-66 66 -76 26Z', '#a9785a') + ln('M-66 40Q0 50 66 40', '#8d6046', 4) + ln('M0 26V-84', '#84705f', 6) + p('M8 -80Q62 -40 60 14H8Z', '#f1eadb') + p('M-8 -66Q-50 -26 -50 14H-8Z', '#d9975f') + p('M2 -88Q14 -96 26 -86Q14 -82 2 -76Z', '#c5705f') + ''.join(c(x, 34, 4.5, '#e6cfae') for x in (-40, 0, 40)))


BLUE = recolor(goldfish(), to={'#d9874f': '#7fa3b8', '#e6b27f': '#a9c4d0', '#eec39a': '#c9dbe2', '#c0703c': '#5f8398', '#a85f33': '#4f6b7a', '#e8a08a': '#dba0a4'})
# 모양: (그림, 뒤에 깔리는 곳)
PICTURES = {
    '고양이': (cat(), 'meadow'), '백조': (swan(), 'water'), '토끼': (rabbit(), 'meadow'), '물고기': (BLUE, 'deep'), '거북이': (mirror(turtle()), 'shore'), '목이 긴 공룡': (brachio(), 'meadow'), '나비': (butterfly(), 'meadow'),
    '집': (cottage(), 'meadow'), '돛단배': (sail(), 'water'), '로켓': (rocket(), 'night'), '나무': (pine(), 'meadow'), '선물 상자': (present(), 'room'),
    '리본': (ribbon(), 'room'), '텐트': (tent(), 'meadow'), '산': (mountain(), 'meadow'), '버섯': (mush(), 'meadow'), '금붕어': (goldfish(), 'deep'), '오리': (mirror(duck()), 'water'), '여우': (fox(), 'meadow'), '사탕': (candy(), 'room'), '튤립': (tulip(), 'meadow')}


def pose(kind, poly):
    """조각을 몇 번(45도씩) 돌리고 뒤집어야 이 자리에 꼭 맞는지"""
    near = lambda a, b: all(min(math.dist(p, q) for q in b) < 1e-6 for p in a)
    for flip in (0, 1) if kind == 'P' else (0,):
        for turn in range({'Q': 2, 'P': 4}.get(kind, 8)):
            if near(turned(BASE[kind], turn, flip), centered(poly)): return turn, flip
    raise ValueError(f'{kind} 조각의 모양이 아님: {poly}')


def overlap(a, b):
    """볼록한 두 조각이 겹치면 참 (가르는 축이 하나라도 있으면 겹치지 않음)"""
    for poly in (a, b):
        for p, q in zip(poly, poly[1:] + poly[:1]):
            n = (p[1] - q[1], q[0] - p[0]); pa, pb = ([v[0] * n[0] + v[1] * n[1] for v in s] for s in (a, b))
            if max(pa) <= min(pb) + 1e-6 or max(pb) <= min(pa) + 1e-6: return False
    return True


def shape(name):
    polys, eyes, act = {**SHAPES, **FEW}[name]
    if name in SHAPES: assert len(polys) == 7; polys = dict(enumerate(polys))
    ids, polys = list(polys), list(polys.values()); kinds = [KINDS[i] for i in ids]
    for i, a in enumerate(polys):
        assert abs(area(a) - AREA[kinds[i]]) < 1e-6, (name, i)
        for j in range(i): assert not overlap(a, polys[j]), (name, '겹침', i, j)
    xs, ys = [x for q in polys for x, _ in q], [y for q in polys for _, y in q]
    x0, y0 = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    n = lambda v: round(v, 4)
    slots = []
    for i, k, q in zip(ids, kinds, polys):
        try: turn, flip = pose(k, q)
        except ValueError as e: raise ValueError(f'{name}: {e}')
        x, y = middle(q); slots.append([i, n(x - x0), n(y - y0), turn, flip])
    return dict(slots=slots, w=n(max(xs) - min(xs)), h=n(max(ys) - min(ys)), eyes=[[n(x - x0), n(y - y0)] for x, y in eyes], act=act)


TANGRAM = dict(kinds=list(KINDS), colors=COLORS, base={k: [[round(x, 4), round(y, 4)] for x, y in v] for k, v in BASE.items()}, shapes={n: shape(n) for n in SHAPES}, few={n: shape(n) for n in FEW},
               pictures={n: list(v) for n, v in PICTURES.items()})

if __name__ == '__main__':  # 모음판: python3 tools/tangram.py > 모양.svg
    out, U = '', 25
    for i, (name, d) in enumerate({**TANGRAM['few'], **TANGRAM['shapes']}.items()):
        cx, cy = 115 + i % 6 * 300, 135 + i // 6 * 262
        out += rr(cx - 105, cy - 115, 286, 246, 24, '#fbf7ea')
        for j, x, y, turn, flip in d['slots']:
            pts = ' '.join(f'{cx - 20 + (a + x) * U:.1f},{cy + (b + y) * U:.1f}' for a, b in turned(BASE[KINDS[j]], turn, flip))
            out += f'<polygon points="{pts}" fill="{COLORS[j]}" stroke="#fbf7ea" stroke-width="2" stroke-linejoin="round"/>'
        out += f'<g data-fit="{cx + 116} {cy} 104">{TANGRAM["pictures"][name][0]}</g>' + t(cx + 38, cy + 118, name, 24, INK)
    print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1800 1060" width="1800" height="1060" font-family="Jua"><rect width="1800" height="1060" fill="#e3d3b0"/>{out}</svg>')
