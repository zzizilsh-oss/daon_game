"""칠교: 일곱 조각의 자리로 모양을 정하고, 규칙(일곱 조각을 모두, 겹치지 않게)에 맞는지 계산으로 확인한다.
길이 1은 작은 삼각형의 짧은 변이다. 조각 구성은 한국민족문화대백과사전 '칠교놀이'(encykorea.aks.ac.kr/Article/E0058454)를 따른다."""
import math
from parts import c, ln, INK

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
    polys, eyes, act = SHAPES[name]
    assert len(polys) == 7
    for i, a in enumerate(polys):
        assert abs(area(a) - AREA[KINDS[i]]) < 1e-6, (name, i)
        for j in range(i): assert not overlap(a, polys[j]), (name, '겹침', i, j)
    xs, ys = [x for q in polys for x, _ in q], [y for q in polys for _, y in q]
    x0, y0 = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    n = lambda v: round(v, 4)
    slots = []
    for k, q in zip(KINDS, polys):
        try: turn, flip = pose(k, q)
        except ValueError as e: raise ValueError(f'{name}: {e}')
        x, y = middle(q); slots.append([n(x - x0), n(y - y0), turn, flip])
    return dict(slots=slots, w=n(max(xs) - min(xs)), h=n(max(ys) - min(ys)), eyes=[[n(x - x0), n(y - y0)] for x, y in eyes], act=act)


TANGRAM = dict(kinds=list(KINDS), colors=COLORS, base={k: [[round(x, 4), round(y, 4)] for x, y in v] for k, v in BASE.items()}, shapes={n: shape(n) for n in SHAPES})

if __name__ == '__main__':  # 모음판: python3 tools/tangram.py > 모양.svg
    out, U = '', 46
    for i, (name, d) in enumerate(TANGRAM['shapes'].items()):
        cx, cy = 180 + i % 5 * 360, 170 + i // 5 * 350
        for k, q, (x, y, turn, flip) in zip(KINDS, COLORS, d['slots']):
            pts = ' '.join(f'{cx + (a + x) * U:.1f},{cy + (b + y) * U:.1f}' for a, b in turned(BASE[k], turn, flip))
            out += f'<polygon points="{pts}" fill="{q}" stroke="#fbf7ea" stroke-width="2.5" stroke-linejoin="round"/>'
        out += ''.join(c(cx + x * U, cy + y * U, 4.5, INK) for x, y in d['eyes']) + f'<text x="{cx}" y="{cy + 165}" font-size="26" text-anchor="middle" fill="{INK}" font-family="Jua">{name}</text>'
    print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1800 1060" width="1800" height="1060"><rect width="1800" height="1060" fill="#e9e0cb"/>{out}</svg>')
