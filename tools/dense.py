#!/usr/bin/env python3
"""숨은그림의 판을 만든다. 그림은 docs/scenes, docs/things에, 물건 자리는 그림마다 docs/boards에, 목록은 docs/js/boards.js에 넣는다.

준비: pip install opencv-python-headless numpy playwright (CHROME 환경 변수로 크롬을 고를 수 있다)
사용법: python3 tools/dense.py --art 원본폴더 [--redo shop toys ... | all] [--sheet 점검그림폴더]
물건은 아무 데나 두지 않는다. 풍경마다 눈으로 보고 고른 자리(tools/nooks/풍경.txt)에만 놓고, 판마다 그 가운데 마흔여덟 곳을 다르게 골라 쓴다.
숨는 물건의 목록은 tools/hides.py, 그림은 tools/trinkets/풍경.py에 있다. 원본폴더에는 큰 그림(이름.png)과 앞 물건의 윤곽(이름.pkl, tools/dense_masks.py)이 있어야 한다.
--sheet를 주면 자리마다 물건을 하나씩 놓아 본 그림(이름.jpg)과 첫 판(이름-0.jpg)을 게임과 같은 코드로 그려 준다.
이미 나간 판을 다시 만들면 물건 자리가 달라진다. 그때는 EDITION을 하나 올려, 하던 판에서 찾은 것을 잊고 처음부터 하게 한다."""
import argparse, collections, json, math, os, pathlib, pickle, random, sys
import cv2
import numpy as np
import keepsakes, nooks, trinkets
from hides import HIDES
from painted import PAINTED, STAR
from scenes import SCENES, ROUND

SITE = pathlib.Path(__file__).resolve().parent.parent / 'docs'
W, H, PER, KINDS, EACH = 2496, 1664, 25, 16, 3  # 장면 크기, 장면마다 판 수, 한 판의 물건 종류, 종류마다 개수
DEEP = 1.5  # 게임에서는 이만큼 더 촘촘한 칸에 그린다. 크게 벌려 볼 때 또렷하게 보인다
EDITION = 3  # 판의 판본. 물건 자리가 달라지면 올린다
SPRITE, COLS, CELL, CARD = 150, 5, 156, 190  # 풍경마다 물건 스무 가지를 한 장에 모아 둔다: 긴 쪽, 한 줄의 수, 장면에 놓을 그림과 카드 그림의 칸 크기
NAMES = {n: [k for k, _ in v] for n, v in HIDES.items()}  # 풍경마다 숨는 물건 스무 가지의 이름. 판에는 이 차례의 번호로 적는다
SIZES = 44, 58  # 물건 크기. 먼 위쪽은 작고 가까운 아래쪽은 크다. 가늘고 긴 것은 더 크게 한다
FLAT = .8  # 눕힌 물건의 납작한 정도 (hide.js와 같다)
SEEN, GAP = .55, 74  # 적어도 이만큼은 보여야 알아볼 수 있다. 한 판의 물건 사이


def shoot(*svgs):
    """SVG를 크롬으로 찍는다. (그림, 배율)마다 배열 하나"""
    from playwright.sync_api import sync_playwright
    out = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME'))
        for svg, k in svgs:
            pg = b.new_page(viewport=dict(width=400, height=400), device_scale_factor=k); pg.set_content(f'<body style="margin:0">{svg}')
            out.append(cv2.imdecode(np.frombuffer(pg.screenshot(omit_background=True), np.uint8), cv2.IMREAD_UNCHANGED)); pg.close()
        b.close()
    return out


def things(name):
    """그 풍경에 숨는 물건을 하나씩 투명한 바탕에 그려 딱 맞게 자른다"""
    svgs = trinkets.load(name); assert list(svgs) == NAMES[name], (name, set(svgs) ^ set(NAMES[name])); out = {}
    for k, (n, a) in enumerate(zip(svgs, shoot(*[(trinkets.draw(v, i + 3), 1) for i, v in enumerate(svgs.values())]))):
        a = keepsakes.wash(a, k); ys, xs = np.where(a[..., 3] > 0); out[n] = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return out


def sprite(art):
    """장면에 놓을 물건: 왼쪽 위에서 오는 빛에 맞춰 오른쪽 아래를 갈색으로 그늘지게 하고, 빛깔을 종이 그림처럼 조금 가라앉힌다"""
    h, w = art.shape[:2]; k = SPRITE / max(h, w); d = max(h, w) + 8; a = cv2.copyMakeBorder(art, (d - h) // 2, d - h - (d - h) // 2, (d - w) // 2, d - w - (d - w) // 2, cv2.BORDER_CONSTANT).astype(np.float32)
    al = a[..., 3] / 255; soft = cv2.warpAffine(cv2.GaussianBlur(al, (0, 0), d * .13), np.float32([[1, 0, -d * .1], [0, 1, -d * .12]]), (d, d)); shade = np.clip((1 - soft) * .5, 0, .3)[..., None] * np.float32([.62, .5, .36])
    c = a[..., :3]; g = c.mean(2, keepdims=True); c = (g + (c - g) * .95) * np.float32([.97, 1, 1.02]) * (1 - shade)
    pre = cv2.resize(np.dstack([c * al[..., None], a[..., 3]]), None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    return np.dstack([pre[..., :3] / np.maximum(pre[..., 3:] / 255, 1e-3), pre[..., 3]]).clip(0, 255).astype(np.uint8)


class Kind:
    """물건 하나의 생김새: 세울 때와 걸 때의 기울기, 크기, 빛깔"""
    def __init__(self, art, ways):
        self.art, self.ways = art, ways; al = art[..., 3] > 128; ys, xs = np.where(al); m = np.cov(np.stack([xs, ys])); v, e = np.linalg.eigh(m)
        self.long = v[1] / max(v[0], 1) > 3.2  # 가늘고 긴 것
        self.size = float(np.clip((.6 / (al.sum() / SPRITE ** 2)) ** .45, .92, 1.5))
        a = math.degrees(math.atan2(e[1, 1], e[0, 1])); up = (90 - a + 90) % 180 - 90  # 긴 쪽을 곧추세우는 기울기
        r = math.radians(up); t = (xs - xs.mean()) * math.sin(r) + (ys - ys.mean()) * math.cos(r); fat = np.abs(t.max()) < np.abs(t.min())  # 굵은 쪽이 아래로 가게
        self.up = up if fat else up + 180
        self.look = cv2.cvtColor(art[..., :3].astype(np.float32) / 255, cv2.COLOR_BGR2LAB)[al].mean(0)

    def stamp(self, size, rot, flip, way):
        """놓은 모양의 조각. 가운데가 물건 칸의 가운데다. 게임의 hide.js와 같은 셈"""
        a = self.art[:, ::-1] if flip else self.art; h, w = a.shape[:2]; k = size / SPRITE; d = int(math.hypot(h, w) * k) + 5; m = cv2.getRotationMatrix2D((w / 2, h / 2), -rot, k)
        m[:, 2] += (d / 2 - w / 2, d / 2 - h / 2)
        if way == 'l': m = np.float32([[1, 0, 0], [0, FLAT, d / 2 * (1 - FLAT)]]) @ np.vstack([m, [0, 0, 1]])
        pre = a.astype(np.float32); pre[..., :3] *= pre[..., 3:] / 255
        return cv2.warpAffine(pre, m, (d, d), flags=cv2.INTER_AREA)


class Scene:
    def __init__(self, name, sprites, art):
        self.name, self.names = name, NAMES[name]; self.img = cv2.imread(str(art / f'{name}.png')); self.kinds = [Kind(sprites[n], w) for n, w in zip(self.names, nooks.POSES[name], strict=True)]
        self.lab = cv2.cvtColor(self.img.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); self.mean = cv2.blur(self.lab, (90, 90)); self.hue = cv2.blur(self.img, (120, 120)).astype(np.float32)
        self.masks = pickle.load(open(art / f'{name}.pkl', 'rb')); keep = np.ones((H, W), np.uint8); k = W / 1996
        for x, y, q in PAINTED[name]['heads'] + [STAR]: cv2.circle(keep, (round(x * k), round(y * k)), round(q * k * .92), 0, -1)
        self.body = self.bodies([(x * k, y * k, q * k) for x, y, q in PAINTED[name]['heads']]); self.free = keep > 0; self.spots = nooks.load(name); self.fits = collections.defaultdict(dict); self.why = [collections.Counter() for _ in self.spots]
        for i, s in enumerate(self.spots):
            for j, kind in enumerate(self.kinds):
                got = self.place(i, s, j, kind)
                if isinstance(got, str): self.why[i][got] += 1
                else: self.fits[j][i] = got

    def bodies(self, heads):
        """친구들의 몸. 얼굴이 든 윤곽을 쓰고, 윤곽이 얼굴뿐이면 그 아래 몸통을 어림한다"""
        out = np.zeros((H, W), np.uint8)
        for x, y, q in heads:
            hit = [m for m in self.masks if 0 <= int(y - m[1]) < m[2].shape[0] and 0 <= int(x - m[0]) < m[2].shape[1] and m[2][int(y - m[1]), int(x - m[0])] and m[2].sum() < 40 * q * q]
            if hit: a, b, m, *_ = min(hit, key=lambda m: m[2].sum()); h, w = m.shape; out[b:b + h, a:a + w] |= m.astype(np.uint8)
            if not hit or m.sum() < 5 * q * q: cv2.ellipse(out, (round(x), round(y + q * 1.5)), (round(q * .8), round(q)), 0, 0, 360, 1, -1)
        return out > 0

    def front(self, s, x0, y0, d):
        """그 자리에서 앞 물건에 가려지는 곳"""
        hole = np.zeros((d, d), np.uint8)
        if s['rim']: xs, ys = zip(*s['rim']); hole[np.arange(y0, y0 + d)[:, None] > np.interp(np.arange(x0, x0 + d), xs, ys)[None]] = 1
        for px, py in s['front']:
            hit = [m for m in self.masks if 0 <= py - m[1] < m[2].shape[0] and 0 <= px - m[0] < m[2].shape[1] and m[2][py - m[1], px - m[0]]]
            if not hit: return None
            a, b, m, *_ = min(hit, key=lambda m: m[2].sum()); h, w = m.shape; X0, Y0, X1, Y1 = max(a, x0), max(b, y0), min(a + w, x0 + d), min(b + h, y0 + d)
            if X0 < X1 and Y0 < Y1: hole[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] |= m[Y0 - b:Y1 - b, X0 - a:X1 - a].astype(np.uint8)
        return cv2.dilate(hole, np.ones((3, 3))) if s['front'] else hole

    def place(self, i, s, j, kind):
        """자리 i에 물건 j를 놓은 판의 한 줄. 놓을 수 없으면 까닭"""
        way = dict(b='s', n='h').get(s['way'], s['way']); draw = dict(a='w').get(way, 'n' if s['way'] == 'n' else way)
        if way not in kind.ways and not (s['way'] == 'b' and 'p' in kind.ways): return '모습'
        rng = random.Random(f'{self.name}{i}-{j}'); size = round((SIZES[0] + (SIZES[1] - SIZES[0]) * s['y'] / H) * kind.size * s['k'] * rng.uniform(.96, 1.04)); flip = rng.random() < .5
        up = -kind.up if flip else kind.up
        if way == 's': rot = rng.uniform(-3, 3)
        elif way == 'h': rot = up + rng.uniform(-4, 4) if kind.long else rng.uniform(-6, 6)
        elif way == 'p': rot = (up + 180 if kind.long and rng.random() < .3 else up if kind.long else 0) + rng.uniform(-22, 22)
        elif way == 'l': rot = rng.uniform(-50, 50)
        else: rot = rng.uniform(-14, 14)
        rot = round((rot + 180) % 360 - 180); p = kind.stamp(size, rot, flip, way); al = p[..., 3] / 255; ys, xs = np.where(al > .5); d = len(al); c = d / 2
        X = round(s['x'] - ((xs.min() + xs.max()) / 2 - c)); Y = round(s['y'] - ({'s': ys.max(), 'h': ys.min()}.get(way, (ys.min() + ys.max()) / 2) - c)); x0, y0 = X - d // 2, Y - d // 2
        if not (size / 2 + 2 < X < W - size / 2 - 2 and size / 2 + 2 < Y < H - size / 2 - 2): return '밖'
        hole = self.front(s, x0, y0, d)
        if hole is None: return '윤곽 없음'
        y1, y2, x1, x2 = max(0, -y0), min(d, H - y0), max(0, -x0), min(d, W - x0); q = np.s_[y1:y2, x1:x2]; r = np.s_[y0 + y1:y0 + y2, x0 + x1:x0 + x2]; solid = al[q] > .6; seen = solid & (hole[q] == 0); part = seen.sum() / max((al > .6).sum(), 1)
        if part < SEEN: return '가려짐'
        if (seen & ~self.free[r]).sum() > .04 * solid.sum(): return '얼굴'
        low = np.arange(d)[q[0], None] > ys.max() - (ys.max() - ys.min()) * .35; on = lambda part: (part & self.body[r]).sum() / max(part.sum(), 1)
        if way != 'p' and (on(seen) > (.45 if way == 's' else .25) or way == 's' and on(seen & low) > .3): return '몸'
        light = self.light(s, X, Y, way); new = cv2.cvtColor((p[q][..., :3] / np.maximum(al[q], 1e-3)[..., None] * light / 255).clip(0, 1).astype(np.float32), cv2.COLOR_BGR2LAB)
        if np.linalg.norm(new - self.lab[r], axis=2)[seen].mean() < 15: return '안 보임'
        foot = []
        if way == 's': low = np.where((al > .5) & (np.arange(d)[:, None] > ys.max() - size * .16))[1]; foot = [round((low.min() + low.max()) / 2 - c, 1), round(ys.max() - c, 1), round((low.max() - low.min()) / 2 + size * .05, 1)]
        elif draw == 'n': foot = [round((xs.min() + xs.max()) / 2 - c, 1), round(ys.min() - c, 1)]
        near = math.exp(-(np.linalg.norm((self.mean[min(max(Y, 0), H - 1), min(max(X, 0), W - 1)] - kind.look) * (.5, 1, 1)) / 40) ** 2)
        return dict(near=near, x=X, y=Y, item=[j, X, Y, size, rot, int(flip), self.outline(hole, d), ''.join(f'{round(255 * v):02x}' for v in light[::-1]), draw, foot])

    def light(self, s, x, y, way):
        """그 자리의 빛(BGR, 1이 가장 밝다). 그늘진 곳은 어둡게, 둘레의 빛깔을 조금 섞는다"""
        L = self.mean[y, x, 0]; v = s['light'] or float(np.clip(.8 + (L - 38) / 90, .74, 1)); c = self.hue[y, x]; c = c / c.max(); t = .22 if way == 'w' else .12
        return (v * (1 - t + t * c)).clip(0, 1)

    def outline(self, hole, d):
        """가려지는 곳을 가운데에서 잰 반 칸 단위의 다각형들로"""
        if not hole.any(): return []
        big = cv2.resize(cv2.copyMakeBorder(hole, 1, 1, 1, 1, cv2.BORDER_CONSTANT), None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST); big = (cv2.GaussianBlur(big * 255, (0, 0), 1.2) > 127).astype(np.uint8)
        cs, _ = cv2.findContours(big, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); off = d // 2 * 2 + 2
        return [p for p in ((cv2.approxPolyDP(c, 1, True)[:, 0] - off).ravel().tolist() for c in cs if cv2.contourArea(c) > 30) if len(p) > 5]

    def boards(self):
        """판 PER개. 자리와 물건을 고루 돌려 쓰고, 빛깔이 어울리는 자리를 조금 더 좋아한다"""
        rng = random.Random(self.name); used, often, pair, last, out = collections.Counter(), collections.Counter(), collections.Counter(), set(), []
        for no in range(PER):
            for turn in range(400):
                kinds = sorted(range(20), key=lambda j: often[j] + rng.random() * (1.5 + turn / 60) + (99 if len(self.fits[j]) < EACH else 0))[:KINDS]; taken = {}; items = {}
                for j in sorted(kinds, key=lambda j: len(self.fits[j])):
                    mine = []
                    for _ in range(EACH):
                        best = [(g['near'] * .5 + rng.random() * .9 - used[i] * .16 - pair[i, j] * .7, i) for i, g in self.fits[j].items() if i not in taken and (i, j) not in last
                                and all(math.dist((g['x'], g['y']), q) > GAP for q in taken.values()) and all(math.dist((g['x'], g['y']), q) > 260 for q in mine)]
                        if not best: break
                        i = max(best)[1]; g = self.fits[j][i]; taken[i] = (g['x'], g['y']); mine.append(taken[i]); items.setdefault(j, []).append(i)
                    if len(mine) < EACH: break
                else: break
            else: raise SystemExit(f'{self.name} {no}: 자리가 모자란다')
            last = {(i, j) for j, v in items.items() for i in v}; used.update(i for i, _ in last); pair.update(last); often.update(list(items)); order = list(items); rng.shuffle(order)
            out.append([self.fits[j][i]['item'] for j in order for i in items[j]])
        self.used = used; return out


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
    arts = things(name); sprites = {n: sprite(a) for n, a in arts.items()}; s = Scene(name, sprites, art); boards = s.boards()
    (SITE / f'boards/{name}.json').write_text('[\n' + ',\n'.join(map(dump, boards)) + '\n]\n')
    save = lambda path, img, q: cv2.imwrite(str(SITE / path), img, [cv2.IMWRITE_WEBP_QUALITY, q])
    save(f'scenes/{name}.webp', s.img, 84); save(f'scenes/{name}-small.webp', cv2.resize(s.img, (1133, 755), interpolation=cv2.INTER_AREA), 80)
    save(f'things/{name}.webp', gather(list(sprites.values()), CELL), 90); save(f'things/{name}-card.webp', gather([card(a) for a in arts.values()], CARD), 88)
    if sheet: draw_sheet(s, boards, sheet)
    bad = [f"{i}({p['way']} {p['x']},{p['y']}) {dict(w)}" for i, (p, w) in enumerate(zip(s.spots, s.why)) if sum(i in f for f in s.fits.values()) == 0]
    return name, f'자리 {len(s.spots)}, 쓴 자리 {len(s.used)}, 가장 자주 쓴 자리 {max(s.used.values())}판' + ''.join(f'\n  못 쓰는 자리 {b}' for b in bad)


def draw_sheet(s, boards, folder):
    """자리마다 물건 하나씩 놓아 본 그림과 첫 판. 게임의 hide.js로 그린다"""
    from playwright.sync_api import sync_playwright
    sys.path.insert(0, str(SITE.parent / 'tests')); from conftest import Server
    rng = random.Random(5); one = []
    for i in range(len(s.spots)): c = [f[i]['item'] for f in s.fits.values() if i in f]; one.append(rng.choice(c) if c else None)
    web = Server()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME')); pg = b.new_page(viewport=dict(width=400, height=300)); pg.goto(web.url)
        for path, js in ((f'{s.name}.jpg', """async ([name, items, , pad]) => { const { paint } = await import('./js/games/hide.js'), load = async (u) => { const i = new Image(); i.src = u; await i.decode(); return i; };
            const scene = await load(`./scenes/${name}.webp?${Math.random()}`), art = await load(`./things/${name}.webp?${Math.random()}`), c = document.createElement('canvas'), n = 18, d = 110, k = d / 170; c.width = n * d; c.height = Math.ceil(items.length / n) * d; const x = c.getContext('2d'); x.font = '13px sans-serif';
            items.forEach((it, i) => { const X = i % n * d, Y = Math.floor(i / n) * d; x.save(); x.beginPath(); x.rect(X, Y, d - 2, d - 2); x.clip(); if (it) { x.save(); x.translate(X + d / 2, Y + d / 2); x.scale(k, k); x.translate(-it[1], -it[2]); x.drawImage(scene, 0, 0); paint(x, art, it); x.restore(); }
              x.strokeStyle = '#fff'; x.lineWidth = 3; x.fillStyle = '#a0a'; x.strokeText(i, X + 3, Y + 13); x.fillText(i, X + 3, Y + 13); x.restore(); }); return c.toDataURL('image/jpeg', .9); }"""),
                         (f'{s.name}-0.jpg', """async ([name, , board]) => { const { paint } = await import('./js/games/hide.js'), load = async (u) => { const i = new Image(); i.src = u; await i.decode(); return i; };
            const scene = await load(`./scenes/${name}.webp?${Math.random()}`), art = await load(`./things/${name}.webp?${Math.random()}`), c = document.createElement('canvas'); c.width = 2496; c.height = 1664; const x = c.getContext('2d'); x.drawImage(scene, 0, 0); board.forEach((it) => paint(x, art, it)); return c.toDataURL('image/jpeg', .92); }""")):
            import base64
            (folder / path).write_bytes(base64.b64decode(pg.evaluate(js, [s.name, one, boards[0], 0]).split(',')[1]))
        b.close()
    web.stop()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('--sheet', type=pathlib.Path); ap.add_argument('--redo', nargs='*', default=[]); ap.add_argument('--art', type=pathlib.Path)
    o = ap.parse_args()
    if o.sheet: o.sheet.mkdir(parents=True, exist_ok=True)
    for d in ('boards', 'scenes', 'things'): (SITE / d).mkdir(exist_ok=True)
    todo = [n for n in SCENES if n in o.redo or 'all' in o.redo or not (SITE / f'boards/{n}.json').exists() or not (SITE / f'scenes/{n}.webp').exists()]
    if todo: assert o.art, '--art로 원본폴더를 알려 주어야 한다'
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        for name, told in ex.map(build, [(n, o.sheet, o.art) for n in todo]): print(name, '|', told, flush=True)
    (SITE / 'js/boards.js').write_text(f'''// tools/dense.py가 만든 파일입니다. 직접 고치지 마세요.
// 물건 자리는 그림마다 boards/이름.json에 {PER}판씩 있다: [번호, x, y, 크기, 기울기, 뒤집기, 앞 물건에 가려지는 곳(가운데에서 잰 반 칸 단위의 다각형들), 곱할 빛(#을 뺀 여섯 자리), 놓인 모습(s 세움, l 눕힘, p 담김, h 걸림, n 못에 걸림, w 떠 있음), 바닥 그늘이나 못의 자리(가운데에서 잰 x, y, 반지름)]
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
