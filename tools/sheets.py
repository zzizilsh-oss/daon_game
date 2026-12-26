#!/usr/bin/env python3
"""제미나이로 그린 숨길 물건 모음 한 장(6칸 x 4줄, 한 빛깔의 풀빛 바탕)에서 물건을 하나씩 오려 낸다.

사용법: python3 tools/sheets.py 모음.png 점검그림.jpg   (오려 낸 물건을 분홍 바탕에 늘어놓아 보여 준다)"""
import sys
import cv2
import numpy as np

COLS, ROWS = 6, 4


def lab(img): return cv2.cvtColor(np.float32(img) / 255, cv2.COLOR_BGR2LAB)


def cut(sheet):
    """물건마다 투명한 바탕의 그림 하나(BGRA). 칸을 조금 넘은 것도 덩어리로 찾아 온전히 오린다. 비었으면 None"""
    H, W = sheet.shape[:2]; edge = np.concatenate([sheet[:12].reshape(-1, 3), sheet[-12:].reshape(-1, 3), sheet[:, :12].reshape(-1, 3), sheet[:, -12:].reshape(-1, 3)])
    back = np.median(edge, 0); far = np.linalg.norm(lab(cv2.GaussianBlur(sheet, (0, 0), .8)) - lab(back[None, None]), axis=2)
    solid = cv2.morphologyEx((far > 17).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, ids, st, mid = cv2.connectedComponentsWithStats(cv2.dilate(solid, np.ones((9, 9), np.uint8))); own = {}
    for i in range(1, n):
        if st[i, 4] > 700: own.setdefault((min(int(mid[i][1] * ROWS / H), ROWS - 1), min(int(mid[i][0] * COLS / W), COLS - 1)), []).append(i)
    out = []
    for r in range(ROWS):
        for c in range(COLS):
            m = np.isin(ids, own.get((r, c), [])) & (solid > 0)
            if m.sum() < 1500: out.append(None); continue
            ys, xs = np.where(m); y0, y1, x0, x1 = max(ys.min() - 6, 0), ys.max() + 7, max(xs.min() - 6, 0), xs.max() + 7
            m, img = m[y0:y1, x0:x1].astype(np.uint8), sheet[y0:y1, x0:x1].astype(np.float32)
            # 가장자리는 물건 안쪽 빛깔로 채워 바탕의 풀빛이 배지 않게 한다
            core = cv2.erode(m, np.ones((5, 5), np.uint8)); w = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 2.2)[..., None]
            near = cv2.GaussianBlur(img * core[..., None], (0, 0), 2.2) / np.maximum(w, 1e-3); rim = (core == 0) & (w[..., 0] > 1e-3); img[rim] = near[rim]
            a = np.clip((cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.3) - .35) / .5, 0, 1); a[cv2.dilate(m, np.ones((3, 3), np.uint8)) == 0] = 0
            out.append(np.dstack([img, a * 255]).clip(0, 255).astype(np.uint8))
    return out


def show(things, size=200):
    s = np.full((ROWS * size, COLS * size, 3), (200, 170, 235), np.uint8)
    for i, a in enumerate(things):
        if a is None: continue
        k = (size - 16) / max(a.shape[:2]); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); h, w = a.shape[:2]; y, x = i // COLS * size + (size - h) // 2, i % COLS * size + (size - w) // 2; al = a[..., 3:] / 255
        s[y:y + h, x:x + w] = s[y:y + h, x:x + w] * (1 - al) + a[..., :3] * al
    return s


if __name__ == '__main__':
    things = cut(cv2.imread(sys.argv[1])); print('오린 물건', sum(t is not None for t in things), '| 빈 칸', [i for i, t in enumerate(things) if t is None]); cv2.imwrite(sys.argv[2], show(things))
