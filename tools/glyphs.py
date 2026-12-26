#!/usr/bin/env python3
"""숫자와 글자의 획(traces.STROKES)을 통통한 몸으로 부풀려 glyphs.json에 적는다. 획을 바꿨을 때만 다시 실행한다.
준비: pip install shapely / 실행: python3 tools/glyphs.py"""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from shapely.geometry import LineString, box
from shapely.ops import unary_union
import traces

FAT, SIZE = 17, 1.35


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
    fat = unary_union([LineString(points(d)).buffer(FAT, quad_segs=8) for d in traces.STROKES[ch]]).buffer(5).buffer(-5)
    x1, y1, x2, y2 = fat.bounds
    if fat.geom_type != 'Polygon': raise SystemExit(f'{ch}: 몸이 떨어져 있다')
    at = lambda x, y: [round((x - (x1 + x2) / 2) * SIZE, 1), round((y - y2) * SIZE, 1)]
    ring = lambda q: 'M' + 'L'.join(f'{a:g} {b:g}' for a, b in (at(*p) for p in list(q.simplify(.35).coords)[:-1])) + 'Z'
    def cut(y):  # 그 높이에서 몸의 왼쪽 끝과 오른쪽 끝
        b = fat.intersection(box(x1 - 1, y - 1, x2 + 1, y + 1)).bounds; return at(b[0], y), at(b[2], y)
    mid, low, high = cut(y1 + (y2 - y1) * .56), cut(y2 - 7), cut(y1 + 6)
    return dict(d=ring(fat.exterior) + ''.join(ring(q) for q in fat.interiors if q.length > 30), arms=[mid[0], mid[1]], feet=[low[0][0], low[1][0]], top=[round((high[0][0] + high[1][0]) / 2, 1), at(0, y1)[1]], face=at(*FACES[ch]), w=round((x2 - x1) * SIZE, 1), h=round((y2 - y1) * SIZE, 1))


FACES = {'ㄱ': (56, 14), 'ㄴ': (14, 32), 'ㄷ': (50, 14), 'ㄹ': (50, 10), 'ㅁ': (50, 12), 'ㅂ': (50, 48), 'ㅅ': (50, 28), 'ㅇ': (50, 9), 'ㅈ': (50, 14), 'ㅊ': (50, 24), 'ㅋ': (50, 14), 'ㅌ': (50, 10), 'ㅍ': (50, 14), 'ㅎ': (50, 24),
         'ㅏ': (40, 26), 'ㅑ': (40, 14), 'ㅓ': (60, 26), 'ㅕ': (60, 14), 'ㅗ': (50, 71), 'ㅛ': (50, 71), 'ㅜ': (50, 29), 'ㅠ': (50, 29), 'ㅡ': (50, 50), 'ㅣ': (50, 30),
         '0': (50, 8), '1': (50, 28), '2': (50, 9), '3': (50, 8), '4': (48, 64), '5': (52, 10), '6': (48, 47), '7': (50, 12), '8': (50, 48), '9': (50, 53)}
if __name__ == '__main__':
    out = {ch: body(ch) for ch in FACES}
    (pathlib.Path(__file__).parent / 'glyphs.json').write_text(json.dumps(out, ensure_ascii=False)); print(len(out), '글자')
