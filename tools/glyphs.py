#!/usr/bin/env python3
"""숫자와 글자의 획(traces.STROKES)을 통통한 몸으로 부풀려 glyphs.json에 적는다. 획을 바꿨을 때만 다시 실행한다.
준비: pip install shapely / 실행: python3 tools/glyphs.py"""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from shapely.geometry import LineString, box
from shapely.ops import unary_union
import traces

SIZE = 1.5
SLIM, PLAIN = 11.5, 15  # 획이 많은 글자는 가늘게 해서 획 사이가 메워지지 않게 한다
# 부풀렸을 때 또렷하도록 위의 짧은 획을 세우고, 획이 촘촘한 글자는 늘인다
STROKES = {**traces.STROKES, 'ㅊ': ['M50 0V24', 'M12 26H88Q70 72 10 98', 'M52 62Q66 84 92 98'], 'ㅎ': ['M50 0V24', 'M8 26H92', 'M50 46A30 30 0 1 0 50.1 46']}
STRETCH = {**dict.fromkeys('ㄹㅌㅑㅕ', (1, 1.3)), **dict.fromkeys('ㅂㅋ', (1, 1.15)), **dict.fromkeys('ㅛㅠㅍ', (1.2, 1.1)), **dict.fromkeys('358', (1.05, 1.22)), **dict.fromkeys('469', (1.1, 1.15))}


def points(d):
    """traces의 획 길(M H V L Q C A S)을 점으로 편다"""
    out, cur, last = [], (0, 0), None
    for cmd, rest in re.findall(r'([MHVLQCSAhz])([^MHVLQCSAhz]*)', d):
        v = [float(x) for x in re.findall(r'-?[\d.]+', rest)]
        if cmd in 'ML':
            for i in range(0, len(v), 2): cur = (v[i], v[i + 1]); out.append(cur)
        elif cmd == 'H': cur = (v[0], cur[1]); out.append(cur)
        elif cmd == 'V': cur = (cur[0], v[0]); out.append(cur)
        elif cmd == 'Q':
            a, b, c = cur, v[:2], v[2:4]
            out += [tuple((1 - t) ** 2 * a[k] + 2 * t * (1 - t) * b[k] + t * t * c[k] for k in (0, 1)) for t in (i / 12 for i in range(1, 13))]; cur = tuple(c)
        elif cmd in 'CS':
            n = 6 if cmd == 'C' else 4
            for i in range(0, len(v), n):
                q = v[i:i + n]; a = cur
                if cmd == 'S': q = [2 * a[0] - last[0], 2 * a[1] - last[1], *q]
                b, c, e = q[:2], q[2:4], q[4:6]; last = c
                out += [tuple((1 - t) ** 3 * a[k] + 3 * t * (1 - t) ** 2 * b[k] + 3 * t * t * (1 - t) * c[k] + t ** 3 * e[k] for k in (0, 1)) for t in (i / 14 for i in range(1, 15))]; cur = tuple(e)
        elif cmd == 'A':  # 한 바퀴 도는 동그라미만 쓴다
            import math
            r, (x, y) = v[0], cur
            out += [(x - r * math.sin(a), y + r - r * math.cos(a)) for a in (2 * math.pi * i / 40 for i in range(1, 41))]
    return out


def body(ch):
    sx, sy = STRETCH.get(ch, (1, 1)); fat = SLIM if ch in 'ㄹㅌㅑㅕㅂㅋㅛㅠㅍㅊㅎ345689' else PLAIN
    fat = unary_union([LineString([(x * sx, y * sy) for x, y in points(d)]).buffer(fat, quad_segs=8) for d in STROKES[ch]]).buffer(2.5).buffer(-2.5)
    x1, y1, x2, y2 = fat.bounds
    if fat.geom_type != 'Polygon': raise SystemExit(f'{ch}: 몸이 떨어져 있다')
    at = lambda x, y: [round((x - (x1 + x2) / 2) * SIZE, 1), round((y - y2) * SIZE, 1)]
    ring = lambda q: 'M' + 'L'.join(f'{a:g} {b:g}' for a, b in (at(*p) for p in list(q.simplify(.35).coords)[:-1])) + 'Z'
    def cut(y):  # 그 높이에서 몸의 왼쪽 끝과 오른쪽 끝
        b = fat.intersection(box(x1 - 1, y - 1, x2 + 1, y + 1)).bounds; return at(b[0], y), at(b[2], y)
    low, high = cut(y2 - 7), cut(y1 + 6)
    rows = [cut(y1 + (y2 - y1) * t / 100) for t in range(38, 80, 3)]  # 팔은 몸이 바깥으로 가장 나온 높이에 붙인다
    mid = min((r[0] for r in rows), key=lambda q: (round(q[0] / 6), abs(q[1] - rows[6][0][1]))), max((r[1] for r in rows), key=lambda q: (round(q[0] / 6), -abs(q[1] - rows[6][0][1])))
    return dict(d=ring(fat.exterior) + ''.join(ring(q) for q in fat.interiors if q.length > 30), arms=[mid[0], mid[1]], feet=[low[0][0], low[1][0]], top=[round(high[0][0] + (high[1][0] - high[0][0]) * (.5 if high[1][0] - high[0][0] < 70 else .84), 1), at(0, y1)[1]], face=at(FACES[ch][0] * sx, FACES[ch][1] * sy), k=.62 if ch in 'ㄹㅌㅑㅕㅂㅋㅛㅠㅍㅊㅎ345689' else .8, w=round((x2 - x1) * SIZE, 1), h=round((y2 - y1) * SIZE, 1))


FACES = {'ㄱ': (56, 14), 'ㄴ': (14, 32), 'ㄷ': (50, 14), 'ㄹ': (50, 10), 'ㅁ': (50, 12), 'ㅂ': (50, 48), 'ㅅ': (50, 28), 'ㅇ': (50, 9), 'ㅈ': (50, 14), 'ㅊ': (50, 26), 'ㅋ': (50, 14), 'ㅌ': (50, 10), 'ㅍ': (50, 14), 'ㅎ': (50, 26),
         'ㅏ': (40, 26), 'ㅑ': (40, 12), 'ㅓ': (60, 26), 'ㅕ': (60, 12), 'ㅗ': (50, 71), 'ㅛ': (50, 71), 'ㅜ': (50, 29), 'ㅠ': (50, 29), 'ㅡ': (50, 50), 'ㅣ': (50, 30),
         '0': (50, 8), '1': (50, 28), '2': (50, 9), '3': (50, 5), '4': (46, 64), '5': (52, 10), '6': (50, 46), '7': (50, 12), '8': (50, 47), '9': (48, 52)}
if __name__ == '__main__':
    out = {ch: body(ch) for ch in FACES}
    (pathlib.Path(__file__).parent / 'glyphs.json').write_text(json.dumps(out, ensure_ascii=False)); print(len(out), '글자')
