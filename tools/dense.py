#!/usr/bin/env python3
"""숨은그림의 판을 만든다. 그림은 docs/scenes, docs/things에, 물건 자리는 그림마다 docs/boards에, 목록은 docs/js/boards.js에 넣는다.

준비: pip install opencv-python-headless numpy playwright (CHROME 환경 변수로 크롬을 고를 수 있다)
사용법: python3 tools/dense.py [--sheet 점검그림폴더] [--redo shop toys ... | all] [--art 원본폴더]
숨는 물건은 tools/keepsakes.py가 그린다. 큰 그림은 tools/painted.py에 있으면 원본폴더의 그림(이름.png)과 윤곽(이름.pkl, tools/dense_masks.py)을 쓰고, 없으면 코드(places.py, indoors.py, outdoors.py)로 그린다. 이미 판이 있는 그림은 건너뛴다.
이미 나간 판을 다시 만들면 물건 자리가 달라진다. 그때는 EDITION을 하나 올려, 하던 판에서 찾은 것을 잊고 처음부터 하게 한다."""
import argparse, json, os, pathlib, pickle, random
import cv2
import numpy as np
import indoors, keepsakes, outdoors, places
from painted import PAINTED, STAR
from scenes import SCENES, ROUND

SITE = pathlib.Path(__file__).resolve().parent.parent / 'docs'
W, H, PER, KINDS, EACH = 2496, 1664, 25, 16, 3  # 장면 크기, 장면마다 판 수, 한 판의 물건 종류, 종류마다 개수
DEEP = 1.5  # 그림 파일은 이만큼 더 촘촘하다. 크게 벌려 볼 때 또렷하게 보인다
EDITION = 2  # 판의 판본. 물건 자리가 달라지면 올린다
SPRITE, PAD = 132, 14
INK = np.array([38, 53, 74], np.float32)  # 둘레 그림의 갈색 윤곽선과 같은 빛
DRAW = places.PLACES | indoors.PLACES | outdoors.PLACES
NAMES = dict(bell='종', mushroom='버섯', duck='나무 오리', key='열쇠', mitten='장갑', snail='달팽이', boat='종이배', spoon='숟가락', acorn='도토리', bird='파랑새', glasses='안경', candle='촛불',
             harmonica='하모니카', top='팽이', feather='깃털', watch='시계', yarn='털실', can='물뿌리개', pinecone='솔방울', lock='자물쇠', ladybird='무당벌레', comb='머리빗', scroll='두루마리', shell='소라')
SIZES = {'ladybird': (34, 46), 'acorn': (34, 46), 'key': (46, 58)}  # 나머지는 40~52
WHOLE = {'key'}  # 가늘어서 일부를 가리면 알아볼 수 없는 물건
CLEAR = 4  # 보이는 정도의 아래 끝: 둘레와의 빛깔 차이를 보이는 넓이만큼 더해 크기로 나눈 값
UPRIGHT = {'bird', 'candle', 'duck', 'can', 'mushroom'}  # 거꾸로 두면 어색한 물건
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


def things():
    """숨는 물건을 하나씩 투명한 바탕에 그려 딱 맞게 자른다"""
    out = {}
    for k, (n, a) in enumerate(zip(NAMES, shoot(*[(keepsakes.draw(n, 400), 1) for n in NAMES], clear=True))):
        a = keepsakes.wash(a, k); ys, xs = np.where(a[..., 3] > 0); out[n] = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return out


class Scene:
    def __init__(self, name, sprites, art=None):
        self.name, self.sprites = name, sprites; self.skip = PAINTED[name]['skip'] if name in PAINTED else SCENES[name]
        if name in PAINTED: self.img = self.full = cv2.imread(str(art / f'{name}.png'))
        else: page = DRAW[name](); self.full, marks = shoot((page.svg(), DEEP), (page.marks(), 1)); self.img = cv2.resize(self.full, (W, H), interpolation=cv2.INTER_AREA)
        lab = cv2.cvtColor(self.img.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); self.lab = lab
        self.mean = cv2.blur(lab, (56, 56)); sq = cv2.blur(lab[..., 0] ** 2, (56, 56))
        self.busy = np.sqrt(np.maximum(sq - self.mean[..., 0] ** 2, 0))
        self.free = np.ones((H, W), bool)
        self.spots = {n: [] for n in NAMES}  # 물건마다 지금까지 쓴 자리. 판이 달라지면 자리도 달라야 한다
        self.far, self.looks = 16, {}
        if name in PAINTED:
            keep = self.free.astype(np.uint8); k = W / 1996
            for x, y, q in PAINTED[name]['heads'] + [STAR]: cv2.circle(keep, (round(x * k), round(y * k)), round(q * k), 0, -1)
            self.free = keep > 0; self.masks = [m for m in pickle.load(open(art / f'{name}.pkl', 'rb')) if m[2].shape[1] <= 1500]; return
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

    def check(self, name, x, y, size, rot, flip, hole=None):
        """얼굴을 가리지 않고, 자세히 보면 알아볼 수 있는지"""
        s = stamp(self.sprites[name], size, rot, flip); d = s.shape[0]; x0, y0 = x - d // 2, y - d // 2
        if x0 < 0 or y0 < 0 or x0 + d > W or y0 + d > H: return False
        a = s[..., 3] / 255; solid = a > .97; seen = solid & ~hole[y0:y0 + d, x0:x0 + d] if hole is not None else solid
        part = seen.sum() / solid.sum()
        if (seen & ~self.free[y0:y0 + d, x0:x0 + d]).any(): return False
        if hole is not None:
            if not .56 < part < .78: return False
            n, _, st, _ = cv2.connectedComponentsWithStats(seen.astype(np.uint8))
            if st[1:, 4].max() < .93 * seen.sum(): return False  # 두 동강 나 보이지 않게
        new = cv2.cvtColor((s[..., :3] / np.maximum(a, 1e-3)[..., None] / 255).clip(0, 1).astype(np.float32), cv2.COLOR_BGR2LAB)
        gap = np.linalg.norm(new - self.lab[y0:y0 + d, x0:x0 + d], axis=2)[seen]
        return gap.mean() > 15 and gap.sum() / size ** 2 > CLEAR

    def tilt(self, name, rng): return rng.randint(-22, 22) if name in UPRIGHT else rng.randint(-180, 180)
    def size(self, name, rng): return rng.randint(*SIZES.get(name, (40, 52)))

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
            X, Y, size = int(x[i]), int(y[i]), self.size(name, rng)
            if not self.fits(name, X, Y, size, taken): continue
            rot, flip = self.tilt(name, rng), rng.random() < .5
            if self.check(name, X, Y, size, rot, flip): return [X, Y, size, rot, int(flip)], None
        return None

    def tucked_spot(self, name, taken, rng, nrng):
        """앞 물건 뒤에 일부가 가려진 자리"""
        tries = []
        for _ in range(340):
            i = rng.randrange(len(self.masks)); mx, my, m, _ = self.masks[i]
            if not hasattr(self, 'rims'): self.rims = {}
            if i not in self.rims:
                c, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); self.rims[i] = max(c, key=len)[:, 0]
            c = self.rims[i]; j = rng.randrange(len(c)); t = c[(j + 9) % len(c)] - c[(j - 9) % len(c)]; ln = np.hypot(*t)
            if ln < 6: continue
            n = np.array([t[1], -t[0]]) / ln; q = c[j] + n * 6
            if 0 <= int(q[1]) < m.shape[0] and 0 <= int(q[0]) < m.shape[1] and m[int(q[1]), int(q[0])]: n = -n
            if n[1] > .35: continue  # 아래쪽으로 삐져나오면 붕 떠 보인다
            size = self.size(name, rng); X, Y = (c[j] + n * size * rng.uniform(.04, .2) + (mx, my)).round().astype(int)
            if self.fits(name, X, Y, size, taken): tries.append((float(self.liking(name, X, Y)) * rng.uniform(.6, 1), int(X), int(Y), size, i))
        for _, X, Y, size, i in sorted(tries, reverse=True)[:120]:
            mx, my, m, _ = self.masks[i]; hole = np.zeros((H, W), bool); hole[my:my + m.shape[0], mx:mx + m.shape[1]] = m
            rot, flip = self.tilt(name, rng), rng.random() < .5
            if not self.check(name, X, Y, size, rot, flip, hole): continue
            r = int(size * .75) + 6; win = hole[max(Y - r, 0):Y + r, max(X - r, 0):X + r].astype(np.uint8)
            big = cv2.resize(cv2.copyMakeBorder(win, 1, 1, 1, 1, cv2.BORDER_CONSTANT), None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
            big = (cv2.GaussianBlur(big * 255, (0, 0), 1.6) > 127).astype(np.uint8)
            cs, _ = cv2.findContours(big, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            off = np.array([min(X, r) + 1, min(Y, r) + 1]) * 2
            paths = [(cv2.approxPolyDP(c, 1, True)[:, 0] - off).ravel().tolist() for c in cs if cv2.contourArea(c) > 30]
            return [X, Y, size, rot, int(flip)], [p for p in paths if len(p) > 5]
        return None

    def board(self, no):
        rng, nrng = random.Random(f'{self.name}{no}'), np.random.default_rng(no * 31 + len(self.name) * 7 + ord(self.name[0]))
        kinds = [n for n in NAMES if n not in self.skip]
        kinds.sort(key=lambda n: (len(self.spots[n]) + rng.random() * 14)); kinds = kinds[:KINDS]; rng.shuffle(kinds)
        taken, out, new = [], [], []
        for name in kinds:
            for j in range(EACH):
                got = (self.tucked_spot(name, taken, rng, nrng) if j == 0 and name not in WHOLE else None) or self.open_spot(name, taken, rng, nrng) or self.tucked_spot(name, taken, rng, nrng)
                assert got, (self.name, no, name)
                (spot, path) = got; taken.append(spot[:2]); self.spots[name].append(spot[:2])
                out.append([list(NAMES).index(name), *spot] + ([path] if path else []))
        return dict(scene=self.name, items=out)

    def paint(self, board):
        """판을 앱에서 보이는 것과 같이 그려 본다(점검용)"""
        img = self.img.astype(np.float32)
        for k, x, y, size, rot, flip, *path in board['items']:
            s = stamp(self.sprites[list(NAMES)[k]], size, rot, flip); d = s.shape[0]; x0, y0 = x - d // 2, y - d // 2
            keep = np.ones((d, d), np.uint8)
            for p in (path[0] if path else []): cv2.fillPoly(keep, [(np.array(p).reshape(-1, 2) / 2 + (x - x0, y - y0)).round().astype(np.int32)], 0)
            X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + d, W), min(y0 + d, H); q = np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
            a = (s[..., 3] / 255 * keep)[q][..., None]
            img[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - a) + (s[..., :3] * keep[..., None])[q]
        return img.clip(0, 255).astype(np.uint8)


def dump(v): return json.dumps(v, ensure_ascii=False, separators=(',', ':'))


def build(job):
    name, sheet, sprites, art = job
    s = Scene(name, sprites, art); boards = [s.board(i) for i in range(PER)]
    if sheet:
        for i in (0, 12, 24):
            img = s.paint(boards[i]); cv2.imwrite(str(sheet / f'{name}{i}.png'), img)
            t = [cv2.resize(cv2.copyMakeBorder(img, 80, 80, 80, 80, cv2.BORDER_CONSTANT)[y:y + 160, x:x + 160], (240, 240), interpolation=cv2.INTER_CUBIC) for _, x, y, *_ in boards[i]['items']]
            cv2.imwrite(str(sheet / f'{name}{i}_spots.jpg'), np.vstack([np.hstack(t[r:r + 8]) for r in range(0, 48, 8)]))
    (SITE / f'boards/{name}.json').write_text('[\n' + ',\n'.join(dump(b['items']) for b in boards) + '\n]\n')
    cv2.imwrite(str(SITE / f'scenes/{name}.webp'), s.full, [cv2.IMWRITE_WEBP_QUALITY, 84])
    cv2.imwrite(str(SITE / f'scenes/{name}-small.webp'), cv2.resize(s.img, (1133, 755), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 80])
    return name, sum(len(i) > 6 for b in boards for i in b['items'])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('--sheet', type=pathlib.Path); ap.add_argument('--redo', nargs='*', default=[]); ap.add_argument('--art', type=pathlib.Path)
    o = ap.parse_args()
    if not o.art: assert not [n for n in PAINTED if n in o.redo or 'all' in o.redo], '받은 그림은 --art로 원본폴더를 알려 주어야 한다'
    if o.sheet: o.sheet.mkdir(parents=True, exist_ok=True)
    for d in ('boards', 'scenes', 'things'): (SITE / d).mkdir(exist_ok=True)
    arts = things(); sprites = {n: sprite(arts[n]) for n in NAMES}
    todo = [n for n in SCENES if n in o.redo or 'all' in o.redo or not (SITE / f'boards/{n}.json').exists() or not (SITE / f'scenes/{n}.webp').exists()]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        for name, tucked in ex.map(build, [(n, o.sheet, sprites, o.art) for n in todo]): print(name, '| 가려진 물건', tucked, '/', PER * KINDS * EACH, flush=True)
    for n in NAMES:
        cv2.imwrite(str(SITE / f'things/{n}.webp'), sprites[n], [cv2.IMWRITE_WEBP_QUALITY, 92])
        a = arts[n]; k = 190 / max(a.shape[:2]); cv2.imwrite(str(SITE / f'things/{n}-card.webp'), cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 90])
    (SITE / 'js/boards.js').write_text(f'''// tools/dense.py가 만든 파일입니다. 직접 고치지 마세요.
// 물건 자리는 그림마다 boards/이름.json에 {PER}판씩 있다: [번호, x, y, 크기, 기울기, 뒤집기, 앞 물건에 가려지는 곳(가운데에서 잰 반 칸 단위의 다각형들)]
export const SCENES = {dump(list(SCENES))};
export const DEEP = {DEEP}, EDITION = {EDITION}; // 그림 파일이 칸보다 촘촘한 정도, 판의 판본(자리가 달라지면 오른다)
export const THINGS = {dump([[n, NAMES[n]] for n in NAMES])}; // [파일 이름, 부르는 이름]
const ROUND = {dump(ROUND)}, PER = {PER}, FIRST = 4; // 나오는 차례, 그림마다 판 수, 판 번호를 번갈아 매긴 처음 그림의 수
const number = (s, i) => (s < FIRST ? i * FIRST + s : s * PER + i);
/** 판 번호(진행 기록)가 어느 그림의 몇째 판인지. 그림이 늘어도 먼저 나간 번호는 바뀌지 않는다. */
export const board = (no) => (no < FIRST * PER ? [SCENES[no % FIRST], Math.floor(no / FIRST)] : [SCENES[Math.floor(no / PER)], no % PER]);
/** 나오는 차례대로 늘어놓은 판 번호. 모든 그림이 한 번씩 나온 뒤에 다시 나온다. */
export const ORDER = Array.from({{ length: PER }}, (_, i) => ROUND.map((n) => number(SCENES.indexOf(n), i))).flat();
''')
    print('그림', len(SCENES), '| 판', len(SCENES) * PER)


if __name__ == '__main__': main()
