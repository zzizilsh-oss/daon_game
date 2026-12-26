#!/usr/bin/env python3
"""숨은그림의 판을 만든다. 그림은 docs/scenes, docs/things에, 물건 자리는 그림마다 docs/boards에, 목록은 docs/js/boards.js에 넣는다.

준비: pip install opencv-python-headless numpy playwright (CHROME 환경 변수로 크롬을 고를 수 있다)
사용법: python3 tools/dense.py [--sheet 점검그림폴더] [--redo shop toys ... | all] [--art 원본폴더]
숨는 물건은 풍경마다 다르다. 목록은 tools/hides.py, 그림은 tools/trinkets/풍경.py에 있다. 큰 그림은 tools/painted.py에 있으면 원본폴더의 그림(이름.png)과 윤곽(이름.pkl, tools/dense_masks.py)을 쓰고, 없으면 코드(places.py, indoors.py, outdoors.py)로 그린다. 이미 판이 있는 그림은 건너뛴다.
이미 나간 판을 다시 만들면 물건 자리가 달라진다. 그때는 EDITION을 하나 올려, 하던 판에서 찾은 것을 잊고 처음부터 하게 한다."""
import argparse, json, os, pathlib, pickle, random
import cv2
import numpy as np
import indoors, keepsakes, outdoors, places, trinkets
from hides import HIDES
from painted import PAINTED, STAR
from scenes import SCENES, ROUND

SITE = pathlib.Path(__file__).resolve().parent.parent / 'docs'
W, H, PER, KINDS, EACH = 2496, 1664, 25, 16, 3  # 장면 크기, 장면마다 판 수, 한 판의 물건 종류, 종류마다 개수
DEEP = 1.5  # 그림 파일은 이만큼 더 촘촘하다. 크게 벌려 볼 때 또렷하게 보인다
EDITION = 3  # 판의 판본. 물건 자리가 달라지면 올린다
SPRITE, PAD = 132, 14
COLS, CELL, CARD = 5, 172, 190  # 풍경마다 물건 스무 가지를 한 장에 모아 둔다: 한 줄의 수, 장면에 놓을 그림과 카드 그림의 칸 크기
INK = np.array([38, 53, 74], np.float32)  # 둘레 그림의 갈색 윤곽선과 같은 빛
DRAW = places.PLACES | indoors.PLACES | outdoors.PLACES
NAMES = {n: [k for k, _ in v] for n, v in HIDES.items()}  # 풍경마다 숨는 물건 스무 가지의 이름. 판에는 이 차례의 번호로 적는다
SIZES = 47, 60  # 물건 크기. 먼 위쪽은 작고 가까운 아래쪽은 크다. 작게 해서가 아니라 섞여 들어서 찾기 어렵게 한다
SEEN = .56  # 적어도 이만큼은 보여야 알아볼 수 있다
DUSK = np.array([30, 44, 66], np.float32)  # 그림자의 갈색 (BGR)
CLEAR = 4  # 보이는 정도의 아래 끝: 둘레와의 빛깔 차이를 보이는 넓이만큼 더해 크기로 나눈 값
TILT = 20  # 바로 놓인 물건처럼 보이게 조금만 기울인다
def sprite(art, thick=1.3, strength=.62, size=46):
    """장면에 놓을 물건: 바깥에 가는 테두리(보통 크기에서 thick 칸, 진하기 strength)를 두른다. 색은 알파가 곱해지지 않은 값"""
    k = SPRITE / max(art.shape[:2]); t = thick / size * SPRITE / k; r = int(np.ceil(t)) + 2
    a = cv2.copyMakeBorder(art, r, r, r, r, cv2.BORDER_CONSTANT).astype(np.float32); al = a[..., 3] / 255
    rim = np.clip(t - cv2.distanceTransform((al < .5).astype(np.uint8), cv2.DIST_L2, 5) + .5, 0, 1) * strength * (1 - al)
    pre = np.dstack([a[..., :3] * al[..., None] + INK * rim[..., None], (al + rim) * 255])
    pre = cv2.copyMakeBorder(cv2.resize(pre, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), PAD - 2, PAD - 2, PAD - 2, PAD - 2, cv2.BORDER_CONSTANT)
    return np.dstack([pre[..., :3] / np.maximum(pre[..., 3:] / 255, 1e-3), pre[..., 3]]).clip(0, 255).astype(np.uint8)


def stamp(art, size, rot, flip):
    """물건을 알맞은 크기와 기울기로 돌린 조각과 물건만의 모양"""
    if flip: art = art[:, ::-1]
    h, w = art.shape[:2]; k = size / SPRITE; d = int(np.hypot(h, w) * k) + 3
    m = cv2.getRotationMatrix2D((w / 2, h / 2), -rot, k); m[:, 2] += (d / 2 - w / 2, d / 2 - h / 2)
    pre = art.astype(np.float32); pre[..., :3] *= pre[..., 3:] / 255
    return cv2.warpAffine(pre, m, (d, d), flags=cv2.INTER_AREA)


def melt(s, light, haze, hole=None):
    """조각(알파를 곱한 값)을 그 자리의 빛에 맞춘다. light를 곱해 그늘지게 하고 haze를 조금 섞고, 앞 물건에 닿은 쪽을 어둡게 한다. hidden.js의 paint와 같은 셈"""
    a = s[..., 3:] / 255; c = s[..., :3] * (light / 255) * (1 - HAZE) + haze * a * HAZE
    if hole is not None: g = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 5)[..., None] * TOUCH; c = c * (1 - g) + DUSK * a * g
    return np.dstack([c, s[..., 3]])


HAZE, TOUCH, CAST = .16, .5, .24  # 둘레 빛이 섞이는 정도, 앞 물건 그늘의 진하기, 뒤에 지는 그림자의 진하기


def shoot(*svgs, clear=False):
    """SVG를 크롬으로 찍는다. (그림, 배율)마다 배열 하나"""
    from playwright.sync_api import sync_playwright
    out = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME'))
        for svg, k in svgs:
            pg = b.new_page(viewport=dict(width=400 if clear else W, height=400 if clear else H), device_scale_factor=k); pg.set_content(f'<body style="margin:0">{svg}')
            out.append(cv2.imdecode(np.frombuffer(pg.screenshot(omit_background=clear), np.uint8), cv2.IMREAD_UNCHANGED if clear else cv2.IMREAD_COLOR)); pg.close()
        b.close()
    return out


def things(name):
    """그 풍경에 숨는 물건을 하나씩 투명한 바탕에 그려 딱 맞게 자른다"""
    svgs = trinkets.load(name); assert list(svgs) == NAMES[name], (name, set(svgs) ^ set(NAMES[name])); out = {}
    for k, (n, a) in enumerate(zip(svgs, shoot(*[(trinkets.draw(v, i + 3), 1) for i, v in enumerate(svgs.values())], clear=True))):
        a = keepsakes.wash(a, k); ys, xs = np.where(a[..., 3] > 0); out[n] = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return out


class Scene:
    def __init__(self, name, sprites, art=None):
        self.name, self.sprites, self.names = name, sprites, NAMES[name]
        if name in PAINTED: self.img = self.full = cv2.imread(str(art / f'{name}.png'))
        else: page = DRAW[name](); self.full, marks = shoot((page.svg(), DEEP), (page.marks(), 1)); self.img = cv2.resize(self.full, (W, H), interpolation=cv2.INTER_AREA)
        lab = cv2.cvtColor(self.img.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); self.lab = lab
        self.mean = cv2.blur(lab, (56, 56)); sq = cv2.blur(lab[..., 0] ** 2, (56, 56))
        self.busy = np.sqrt(np.maximum(sq - self.mean[..., 0] ** 2, 0))
        self.free = np.ones((H, W), bool)
        self.spots = {n: [] for n in self.names}  # 물건마다 지금까지 쓴 자리. 판이 달라지면 자리도 달라야 한다
        self.far, self.looks = 16, {}
        if name in PAINTED:
            keep = self.free.astype(np.uint8); k = W / 1996
            for x, y, q in PAINTED[name]['heads'] + [STAR]: cv2.circle(keep, (round(x * k), round(y * k)), round(q * k), 0, -1)
            self.free = keep > 0; self.masks = [m for m in pickle.load(open(art / f'{name}.pkl', 'rb'))]; self.sort(PAINTED[name].get('flat', ())); return
        for a, b, c, d in page.faces: self.free[max(int(b), 0):max(int(d), 0), max(int(a), 0):max(int(c), 0)] = False
        self.masks = []  # 앞 물건의 보이는 모양(가장 큰 덩어리). 뒤에 물건을 숨긴다
        ids = marks[..., 2].astype(int) * 65536 + marks[..., 1].astype(int) * 256 + marks[..., 0]
        order = np.argsort(ids, axis=None, kind='stable'); ends = np.searchsorted(ids.ravel()[order], np.arange(1, len(page.items) + 2))
        for i, (p, q) in enumerate(zip(ends, ends[1:]), 1):
            if q - p < 900: continue
            ys, xs = np.divmod(order[p:q], W)
            y, x = ys.min(), xs.min(); m = (ids[y:ys.max() + 1, x:xs.max() + 1] == i).astype(np.uint8)
            _, part, st, _ = cv2.connectedComponentsWithStats(m); j = 1 + st[1:, 4].argmax(); a, b, w, h, area = st[j]
            if area >= 900 and w <= 1500: self.masks.append((x + a, y + b, part[b:b + h, a:a + w] == j, i))
        self.sort()

    def sort(self, flat=()):
        """물건을 숨길 수 있는 앞 물건만 고른다. 벽, 바닥처럼 뒤에 있는 넓은 것(flat)은 뺀다"""
        self.fronts = {}
        for i, (x, y, m, *_) in enumerate(self.masks):
            if i in flat or max(m.shape) > 620: continue
            c, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(c, key=cv2.contourArea); area = cv2.contourArea(c)
            if area > 1500 and area > .72 * cv2.contourArea(cv2.convexHull(c)): self.fronts[i] = (int(x), int(y), m, int(y) + m.shape[0], c[:, 0])

    def glow(self, x, y):
        """그 자리의 밝기와 빛깔(BGR). 그늘이면 어둡다"""
        L, a, b = self.mean[y, x]; shade = 100 * np.clip((L + self.busy[y, x]) / 90, .62, 1) ** 1.15
        return [(cv2.cvtColor(np.float32([[v]]), cv2.COLOR_LAB2BGR)[0, 0] * 255).clip(0, 255).round() for v in ((shade, a * .4, b * .4), (L, a, b))]

    def look(self, name):
        """물건의 평균 빛깔"""
        if name not in self.looks: s = self.sprites[name]; self.looks[name] = cv2.cvtColor(s[..., :3].astype(np.float32) / 255, cv2.COLOR_BGR2LAB)[s[..., 3] > 250].mean(0)
        return self.looks[name]

    def liking(self, name, x, y):
        """그 자리에 얼마나 잘 섞이는지. 빛깔이 비슷하고 둘레가 복잡할수록 높다"""
        d = np.linalg.norm((self.mean[y, x] - self.look(name)) * (.6, 1.2, 1.2), axis=-1)
        return np.exp(-((d - self.far) / 14) ** 2) * np.clip((self.busy[y, x] - 3) / 10, .02, 1)

    def fits(self, name, x, y, size, taken):
        m = size * .62 + 14
        if not (m < x < W - m and m < y < H - m): return False
        return all((x - a) ** 2 + (y - b) ** 2 > 92 ** 2 for a, b in taken) and all((x - a) ** 2 + (y - b) ** 2 > 64 ** 2 for a, b in self.spots[name])

    def check(self, name, x, y, size, rot, flip, hole=None, least=0):
        """얼굴을 가리지 않고, 자세히 보면 알아볼 수 있는지"""
        s = stamp(self.sprites[name], size, rot, flip); d = s.shape[0]; x0, y0 = x - d // 2, y - d // 2
        if x0 < 0 or y0 < 0 or x0 + d > W or y0 + d > H: return False
        h = hole[y0:y0 + d, x0:x0 + d] if hole is not None else None
        a = s[..., 3] / 255; solid = a > .97; seen = solid & ~h if hole is not None else solid
        part = seen.sum() / solid.sum()
        if (seen & ~self.free[y0:y0 + d, x0:x0 + d]).any(): return False
        if hole is not None:
            if not least < part < least + .26: return False
            n, _, st, _ = cv2.connectedComponentsWithStats(seen.astype(np.uint8))
            if st[1:, 4].max() < .93 * seen.sum(): return False  # 두 동강 나 보이지 않게
        s = melt(s, *self.glow(x, y), h)
        new = cv2.cvtColor((s[..., :3] / np.maximum(a, 1e-3)[..., None] / 255).clip(0, 1).astype(np.float32), cv2.COLOR_BGR2LAB)
        gap = np.linalg.norm(new - self.lab[y0:y0 + d, x0:x0 + d], axis=2)[seen]
        return gap.mean() > 14 and gap.sum() / size ** 2 > CLEAR

    def size(self, y, rng):
        """가까울수록(아래쪽일수록) 조금 크게"""
        return round(SIZES[0] + (SIZES[1] - SIZES[0]) * (.15 + .7 * y / H + rng.uniform(-.15, .15)))

    def open_spot(self, name, taken, rng, nrng):
        """비슷한 빛깔의 자리부터, 없으면 조금씩 더 다른 자리에서 찾는다"""
        for self.far in (16, 16, 26, 40, 55):
            got = self.spot(name, taken, rng, nrng)
            if got: break
        self.far = 16; return got

    def spot(self, name, taken, rng, nrng):
        x = nrng.integers(40, W - 40, 1400); y = nrng.integers(40, H - 40, 1400)
        good = self.liking(name, x, y) * nrng.uniform(.55, 1, 1400)
        for i in np.argsort(-good)[:260]:
            X, Y, size = int(x[i]), int(y[i]), self.size(y[i], rng)
            if not self.fits(name, X, Y, size, taken): continue
            rot, flip = rng.randint(-TILT, TILT), rng.random() < .5
            if not self.cover(X, Y, size) and self.check(name, X, Y, size, rot, flip): return [X, Y, size, rot, int(flip)], None
        return None

    def cover(self, x, y, size):
        """다른 물건 위에 걸쳐 놓이는지. 붙여 놓은 것처럼 보인다"""
        r = size // 2; win = np.zeros((2 * r, 2 * r), bool)
        for i in self.near(x, y, r): self.put(win, i, x - r, y - r)
        return win.mean() > .06

    def near(self, x, y, r): return [i for i, (a, b, m, *_) in self.fronts.items() if a < x + r and b < y + r and a + m.shape[1] > x - r and b + m.shape[0] > y - r]

    def put(self, win, i, x0, y0):
        a, b, m, *_ = self.fronts[i]; h, w = win.shape; X0, Y0, X1, Y1 = max(a, x0), max(b, y0), min(a + m.shape[1], x0 + w), min(b + m.shape[0], y0 + h)
        if X0 < X1 and Y0 < Y1: win[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] |= m[Y0 - b:Y1 - b, X0 - a:X1 - a]

    def outline(self, hole, X, Y, size):
        """가려지는 곳을 가운데에서 잰 반 칸 단위의 다각형들로"""
        r = int(size * .75) + 6; win = hole[max(Y - r, 0):Y + r, max(X - r, 0):X + r].astype(np.uint8)
        big = cv2.resize(cv2.copyMakeBorder(win, 1, 1, 1, 1, cv2.BORDER_CONSTANT), None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
        big = (cv2.GaussianBlur(big * 255, (0, 0), 1.6) > 127).astype(np.uint8)
        cs, _ = cv2.findContours(big, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        off = np.array([min(X, r) + 1, min(Y, r) + 1]) * 2
        paths = [(cv2.approxPolyDP(c, 1, True)[:, 0] - off).ravel().tolist() for c in cs if cv2.contourArea(c) > 30]
        return [p for p in paths if len(p) > 5]

    def tucked_spot(self, name, taken, rng, nrng):
        """앞 물건 뒤에 일부가 가려진 자리. 위로 고개를 내밀거나, 바닥에 나란히 놓여 옆으로 삐져나온다"""
        tries = []; ids = list(self.fronts)
        for _ in range(500):
            i = rng.choice(ids); mx, my, m, low, c = self.fronts[i]; j = rng.randrange(len(c)); t = c[(j + 9) % len(c)] - c[(j - 9) % len(c)]; ln = np.hypot(*t)
            if ln < 6: continue
            n = np.array([t[1], -t[0]]) / ln; q = c[j] + n * 6
            if 0 <= int(q[1]) < m.shape[0] and 0 <= int(q[0]) < m.shape[1] and m[int(q[1]), int(q[0])]: n = -n
            size = self.size(my + c[j][1], rng); X, Y = (c[j] + n * size * rng.uniform(-.04, .2) + (mx, my)).round().astype(int)
            if n[1] > -.4 and not -.12 * size < low - (Y + .45 * size) < .3 * size: continue  # 옆으로 나올 때는 앞 물건과 같은 바닥에 놓인다
            if self.fits(name, X, Y, size, taken): tries.append((float(self.liking(name, X, Y)) * rng.uniform(.6, 1), int(X), int(Y), size, i))
        for _, X, Y, size, i in sorted(tries, reverse=True)[:140]:
            hole = np.zeros((H, W), bool); r = size
            over = np.zeros((2 * (size // 2), 2 * (size // 2)), bool); q = size // 2
            for k in self.near(X, Y, r):  # 고른 것보다 앞(아래)에 있는 것은 모두 물건을 가린다
                if k == i or self.fronts[k][3] >= self.fronts[i][3] - 4: self.put(hole[max(Y - r, 0):Y + r, max(X - r, 0):X + r], k, max(X - r, 0), max(Y - r, 0))
                elif max(self.fronts[k][2].shape) < 170: self.put(over, k, X - q, Y - q)
            if (over & ~hole[Y - q:Y + q, X - q:X + q]).mean() > .22: continue  # 뒤에 있는 작은 물건(병, 상자)을 덮으면 앞에 얹힌 것처럼 보인다
            rot, flip = rng.randint(-TILT, TILT), rng.random() < .5
            if self.check(name, X, Y, size, rot, flip, hole, SEEN): return [X, Y, size, rot, int(flip)], self.outline(hole, X, Y, size)
        return None

    def board(self, no):
        rng, nrng = random.Random(f'{self.name}{no}'), np.random.default_rng(no * 31 + len(self.name) * 7 + ord(self.name[0]))
        kinds = sorted(self.names, key=lambda n: len(self.spots[n]) + rng.random() * 14)[:KINDS]; rng.shuffle(kinds)
        taken, out, new = [], [], []
        for name in kinds:
            for j in range(EACH):
                got = self.tucked_spot(name, taken, rng, nrng) or self.open_spot(name, taken, rng, nrng)
                assert got, (self.name, no, name)
                (spot, path) = got; taken.append(spot[:2]); self.spots[name].append(spot[:2])
                out.append([self.names.index(name), *spot, path or [], *(''.join(f'{int(v):02x}' for v in c[::-1]) for c in self.glow(*spot[:2]))])
        return dict(scene=self.name, items=out)

    def paint(self, board):
        """판을 앱에서 보이는 것과 같이 그려 본다(점검용)"""
        B = 20; img = cv2.copyMakeBorder(self.img, B, B, B, B, cv2.BORDER_REPLICATE).astype(np.float32)
        for k, x, y, size, rot, flip, path, *_ in board['items']:
            s = stamp(self.sprites[self.names[k]], size, rot, flip); d = s.shape[0]; x0, y0 = x - d // 2, y - d // 2
            hole = np.zeros((d, d), np.uint8)
            for p in path: cv2.fillPoly(hole, [(np.array(p).reshape(-1, 2) / 2 + (x - x0, y - y0)).round().astype(np.int32)], 1)
            s = melt(s, *self.glow(x, y), hole); e = 12; s, hole = np.pad(s, ((e, e), (e, e), (0, 0))), np.pad(hole, e, mode='edge')
            q = np.s_[y0 - e + B:y0 + d + e + B, x0 - e + B:x0 + d + e + B]
            cast = cv2.GaussianBlur(cv2.warpAffine(s[..., 3], np.float32([[1, 0, 2], [0, 1, 4]]), s.shape[1::-1]), (0, 0), 3.5)[..., None] / 255 * CAST; see = (1 - hole)[..., None]
            under = img[q] * (1 - cast) + DUSK * cast; img[q] = img[q] * (1 - see) + (under * (1 - s[..., 3:] / 255) + s[..., :3]) * see
        return img[B:-B, B:-B].clip(0, 255).astype(np.uint8)


def dump(v): return json.dumps(v, ensure_ascii=False, separators=(',', ':'))


def gather(pictures, cell):
    """그림들을 한 칸씩 가운데에 놓아 한 장으로 모은다"""
    out = np.zeros((-(-len(pictures) // COLS) * cell, COLS * cell, 4), np.uint8)
    for i, a in enumerate(pictures):
        h, w = a.shape[:2]; assert max(h, w) <= cell, (h, w); y, x = i // COLS * cell + (cell - h) // 2, i % COLS * cell + (cell - w) // 2; out[y:y + h, x:x + w] = a
    return out


def card(a):
    k = CARD / max(a.shape[:2]); return cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)


def build(job):
    name, sheet, art = job
    arts = things(name); sprites = {n: sprite(a) for n, a in arts.items()}
    s = Scene(name, sprites, art); boards = [s.board(i) for i in range(PER)]
    if sheet:
        for i in (0, 12, 24):
            img = s.paint(boards[i]); cv2.imwrite(str(sheet / f'{name}{i}.png'), img)
            t = [cv2.resize(cv2.copyMakeBorder(img, 80, 80, 80, 80, cv2.BORDER_CONSTANT)[y:y + 160, x:x + 160], (240, 240), interpolation=cv2.INTER_CUBIC) for _, x, y, *_ in boards[i]['items']]
            cv2.imwrite(str(sheet / f'{name}{i}_spots.jpg'), np.vstack([np.hstack(t[r:r + 8]) for r in range(0, 48, 8)]))
    (SITE / f'boards/{name}.json').write_text('[\n' + ',\n'.join(dump(b['items']) for b in boards) + '\n]\n')
    cv2.imwrite(str(SITE / f'scenes/{name}.webp'), s.full, [cv2.IMWRITE_WEBP_QUALITY, 84])
    cv2.imwrite(str(SITE / f'scenes/{name}-small.webp'), cv2.resize(s.img, (1133, 755), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 80])
    cv2.imwrite(str(SITE / f'things/{name}.webp'), gather(list(sprites.values()), CELL), [cv2.IMWRITE_WEBP_QUALITY, 90])
    cv2.imwrite(str(SITE / f'things/{name}-card.webp'), gather([card(a) for a in arts.values()], CARD), [cv2.IMWRITE_WEBP_QUALITY, 88])
    return name, sum(len(i[6]) > 0 for b in boards for i in b['items'])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('--sheet', type=pathlib.Path); ap.add_argument('--redo', nargs='*', default=[]); ap.add_argument('--art', type=pathlib.Path)
    o = ap.parse_args()
    if not o.art: assert not [n for n in PAINTED if n in o.redo or 'all' in o.redo], '받은 그림은 --art로 원본폴더를 알려 주어야 한다'
    if o.sheet: o.sheet.mkdir(parents=True, exist_ok=True)
    for d in ('boards', 'scenes', 'things'): (SITE / d).mkdir(exist_ok=True)
    todo = [n for n in SCENES if n in o.redo or 'all' in o.redo or not (SITE / f'boards/{n}.json').exists() or not (SITE / f'scenes/{n}.webp').exists()]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        for name, tucked in ex.map(build, [(n, o.sheet, o.art) for n in todo]): print(name, '| 가려진 물건', tucked, '/', PER * KINDS * EACH, flush=True)
    (SITE / 'js/boards.js').write_text(f'''// tools/dense.py가 만든 파일입니다. 직접 고치지 마세요.
// 물건 자리는 그림마다 boards/이름.json에 {PER}판씩 있다: [번호, x, y, 크기, 기울기, 뒤집기, 앞 물건에 가려지는 곳(가운데에서 잰 반 칸 단위의 다각형들), 곱할 빛, 섞을 둘레 빛깔(#을 뺀 여섯 자리)]
export const SCENES = {dump(list(SCENES))};
export const DEEP = {DEEP}, EDITION = {EDITION}; // 그림 파일이 칸보다 촘촘한 정도, 판의 판본(자리가 달라지면 오른다)
export const THINGS = {dump({n: NAMES[n] for n in SCENES})}; // 그림마다 숨는 물건 스무 가지의 이름. 판의 번호는 이 차례다
export const COLS = {COLS}, CELL = {CELL}; // things/이름.webp에 물건이 한 줄에 놓인 수와 칸 크기
/** 물건 하나의 온전한 모습. things/이름-card.webp에서 그 칸만 보여 준다 */
export const card = (scene, kind, x, y, w, h = w) => {{
  const s = Math.min(w, h), at = (v) => v * {CARD}; // 네모꼴로 잘라야 옆 칸의 물건이 비치지 않는다
  return `<svg x="${{x + (w - s) / 2}}" y="${{y + (h - s) / 2}}" width="${{s}}" height="${{s}}" viewBox="${{at(kind % COLS)}} ${{at(Math.floor(kind / COLS))}} {CARD} {CARD}"><image href="./things/${{scene}}-card.webp" width="{COLS * CARD}" height="{-(-20 // COLS) * CARD}"/></svg>`;
}};
const ROUND = {dump(ROUND)}, PER = {PER}, FIRST = 4; // 나오는 차례, 그림마다 판 수, 판 번호를 번갈아 매긴 처음 그림의 수
const number = (s, i) => (s < FIRST ? i * FIRST + s : s * PER + i);
/** 판 번호(진행 기록)가 어느 그림의 몇째 판인지. 그림이 늘어도 먼저 나간 번호는 바뀌지 않는다. */
export const board = (no) => (no < FIRST * PER ? [SCENES[no % FIRST], Math.floor(no / FIRST)] : [SCENES[Math.floor(no / PER)], no % PER]);
/** 나오는 차례대로 늘어놓은 판 번호. 모든 그림이 한 번씩 나온 뒤에 다시 나온다. */
export const ORDER = Array.from({{ length: PER }}, (_, i) => ROUND.map((n) => number(SCENES.indexOf(n), i))).flat();
''')
    print('그림', len(SCENES), '| 판', len(SCENES) * PER)


if __name__ == '__main__': main()
