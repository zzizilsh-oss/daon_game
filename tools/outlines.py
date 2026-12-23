#!/usr/bin/env python3
"""한붓그리기 그림의 겉 테두리를 뽑아 outlines.json에 적는다. 그림을 바꿨을 때만 다시 실행한다.
준비: pip install playwright numpy pillow / 실행: python3 tools/outlines.py"""
import io, json, pathlib
from collections import deque
import numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
import traces

STEP, SIZE = 4, 800  # 그림 한 단위를 네 점으로, 화면 한 변
THIN = 29  # 이보다 가는 부분은 테두리에서 뺀다 (점)
CX, CY, WIDE, TALL, COUNT = 566.5, 370, 600, 420, 300  # 무대에 놓을 자리와 테두리 점 수


def mask(page, svg):
    page.set_content(f'<body style="margin:0;background:#fff"><svg style="display:block" width="{SIZE}" height="{SIZE}" viewBox="-100 -150 200 200"><g style="filter:brightness(0)">{svg}</g></svg>')
    solid = Image.open(io.BytesIO(page.screenshot())).convert('L').point(lambda v: 255 if v < 128 else 0)
    thick = solid.filter(ImageFilter.MinFilter(THIN)).filter(ImageFilter.MaxFilter(THIN + 6))  # 수염이나 더듬이처럼 가는 것은 뺀다
    left, top, right, bottom = solid.getbbox()  # 손잡이나 물줄기까지 다 들어가게 크기를 맞춘다
    box = np.array([[left / STEP - 100, top / STEP - 150], [right / STEP - 100, bottom / STEP - 150]])
    return np.pad((np.array(thick) > 0) & (np.array(solid) > 0), 2), box


def biggest(m):
    """떨어진 조각(고래의 물줄기 같은 것)은 빼고 가장 큰 덩어리만 남긴다"""
    label, best, k = np.zeros(m.shape, int), (0, 0), 0
    for y, x in zip(*np.nonzero(m)):
        if label[y, x]: continue
        k += 1; n = 0; queue = deque([(y, x)]); label[y, x] = k
        while queue:
            i, j = queue.popleft(); n += 1
            for u, v in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if m[u, v] and not label[u, v]: label[u, v] = k; queue.append((u, v))
        best = max(best, (n, k))
    return label == best[1]


def walk(m):
    """무어 이웃 따라가기: 테두리를 시계 방향으로 한 바퀴 돈다"""
    ys, xs = np.nonzero(m); top = ys.min()
    start = cur = (top, xs[ys == top].min())
    ring, back, out = [(0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1)], 0, [start]
    while True:
        for i in range(8):
            d = (back + i) % 8; q = (cur[0] + ring[d][0], cur[1] + ring[d][1])
            if m[q]: cur, back = q, (d + 5) % 8; break
        if cur == start: return np.array([((x - 2) / STEP - 100, (y - 2) / STEP - 150) for y, x in out])
        out.append(cur)


def even(p, n):
    """같은 간격의 점 n개로 고르게 하고 계단진 테두리를 매끈하게 다듬는다"""
    q = np.r_[p, p[:1]]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = np.linspace(0, d[-1], n, endpoint=False)
    r = np.c_[np.interp(u, d, q[:, 0]), np.interp(u, d, q[:, 1])]
    for _ in range(3): r = (np.roll(r, 1, 0) + 2 * r + np.roll(r, -1, 0)) / 4
    return r


def main():
    out = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome'); page = b.new_page(viewport=dict(width=SIZE, height=SIZE))
        for name, svg in traces.PICTURES.items():
            shape, (lo, hi) = mask(page, svg); r = even(walk(biggest(shape)), COUNT)
            k = min(WIDE / (hi - lo)[0], TALL / (hi - lo)[1]); at = np.array([CX, CY]) - (lo + hi) / 2 * k
            r = np.roll(r, -int(np.argmin(r[:, 0])), 0) * k + at  # 가장 왼쪽에서 시작한다
            out[name] = dict(at=[round(float(v), 1) for v in (*at, k)], path=[round(float(v), 1) for v in r.ravel()])
        b.close()
    pathlib.Path(__file__).with_name('outlines.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')) + '\n')
    print(len(out), '그림')


if __name__ == '__main__': main()
