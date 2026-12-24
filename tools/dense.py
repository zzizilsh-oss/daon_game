#!/usr/bin/env python3
"""숨은그림의 100판을 만든다. 장면과 물건 그림은 docs/scenes, docs/things에, 판의 자리는 docs/js/boards.js에 넣는다.

준비: pip install opencv-python-headless numpy
사용법: python3 tools/dense.py 그림폴더 [--sheet 점검그림폴더]
그림폴더에는 장면 원본(shop.png 등), 물건 모음판(things1.png, things2.png: 흰 바탕 4x3칸), 장면마다 앞 물건의 윤곽(shop.pkl: tools/dense_masks.py가 만듦)이 있어야 한다.
원본은 커서 저장소에 넣지 않았다. 장면을 더할 때는 SCENES에 한 칸을 더하고 판 수(PER)를 정하면 된다."""
import argparse, json, pathlib, pickle, random
import cv2
import numpy as np

SITE = pathlib.Path(__file__).resolve().parent.parent / 'docs'
W, H, PER, KINDS, EACH = 2496, 1664, 25, 16, 3  # 장면 크기, 장면마다 판 수, 한 판의 물건 종류, 종류마다 개수
SPRITE, PAD = 132, 14
LIGHT = np.array([.80, .90, .95])  # 장면의 따뜻한 빛에 맞춘다 (파랑, 초록, 빨강)
INK = np.array([22, 34, 48], np.float32)
SHEETS = [['bell', 'mushroom', 'duck', 'key', 'mitten', 'snail', 'boat', 'spoon', 'acorn', 'bird', 'glasses', 'candle'],
          ['harmonica', 'top', 'feather', 'watch', 'yarn', 'can', 'pinecone', 'lock', 'ladybird', 'comb', 'scroll', 'shell']]
HOLES = {'can', 'watch', 'lock', 'comb', 'key', 'candle', 'yarn'}  # 안쪽 구멍도 뚫어야 하는 물건
NAMES = dict(bell='종', mushroom='버섯', duck='나무 오리', key='열쇠', mitten='장갑', snail='달팽이', boat='종이배', spoon='숟가락', acorn='도토리', bird='파랑새', glasses='안경', candle='촛불',
             harmonica='하모니카', top='팽이', feather='깃털', watch='시계', yarn='털실', can='물뿌리개', pinecone='솔방울', lock='자물쇠', ladybird='무당벌레', comb='머리빗', scroll='두루마리', shell='소라')
SIZES = {'ladybird': (32, 38), 'acorn': (36, 44), 'key': (54, 62)}  # 나머지는 46~60
WHOLE = {'key'}  # 가늘어서 일부를 가리면 알아볼 수 없는 물건
CLEAR = 4.5  # 보이는 정도의 아래 끝: 둘레와의 빛깔 차이를 보이는 넓이만큼 더해 크기로 나눈 값
UPRIGHT = {'bird', 'candle', 'duck', 'can', 'mushroom'}  # 거꾸로 두면 어색한 물건
# skip: 장면에 이미 비슷한 것이 그려져 있어 아이가 헷갈릴 물건. faces: 가리면 안 되는 얼굴 [왼쪽, 위, 오른쪽, 아래] (너비 2000 기준)
SCENES = dict(
    shop=dict(skip=['glasses', 'spoon', 'scroll'], faces=[(305, 345, 400, 480), (1175, 165, 1260, 230), (715, 400, 780, 460), (1600, 395, 1705, 505), (1800, 440, 1880, 545), (1450, 555, 1545, 640), (660, 665, 750, 790), (815, 655, 905, 765), (575, 960, 660, 1045), (662, 960, 745, 1045), (1300, 845, 1385, 965)]),
    toys=dict(skip=['top', 'boat', 'candle', 'yarn', 'scroll', 'glasses'], faces=[(180, 590, 285, 710), (375, 355, 480, 460), (455, 255, 720, 315), (725, 665, 835, 765), (855, 685, 965, 775), (980, 645, 1075, 745), (1190, 655, 1315, 765), (1360, 645, 1465, 775), (1600, 295, 1705, 400), (1565, 900, 1665, 990), (1775, 915, 1870, 1005), (1675, 1075, 1775, 1165), (270, 260, 440, 315), (455, 65, 545, 170), (0, 220, 245, 275), (1280, 260, 1415, 320)]),
    green=dict(skip=['can', 'glasses', 'snail', 'yarn', 'mitten'], faces=[(180, 150, 295, 260), (485, 485, 595, 595), (995, 475, 1100, 595), (1510, 200, 1590, 280), (1675, 635, 1775, 715), (1650, 795, 1765, 905), (655, 950, 750, 1025), (940, 1020, 1035, 1090), (1900, 1260, 1970, 1333)]),
    harbor=dict(skip=['bell', 'shell', 'boat', 'spoon', 'scroll'], faces=[(180, 315, 280, 410), (460, 330, 605, 465), (830, 405, 920, 505), (1030, 425, 1125, 515), (1720, 270, 1895, 360), (225, 665, 365, 865), (795, 760, 875, 840), (935, 750, 1030, 840), (1055, 850, 1120, 915), (1112, 905, 1175, 970), (1560, 610, 1660, 715)]))


def cut(sheet, names):
    """흰 바탕 모음판에서 물건을 하나씩 투명하게 오려 낸다"""
    out, h, w = {}, sheet.shape[0] // 3, sheet.shape[1] // 4
    for i, name in enumerate(names):
        r, c = divmod(i, 4)
        t = sheet[h * r:h * (r + 1), w * c:w * (c + 1)]
        n, lab, st, _ = cv2.connectedComponentsWithStats((t.min(2) > 246).astype(np.uint8), connectivity=4)
        edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
        back = np.isin(lab, edge[edge > 0])
        if name in HOLES: back |= np.isin(lab, [j for j in range(1, n) if st[j, 4] > 120])
        n, lab, st, _ = cv2.connectedComponentsWithStats((~back).astype(np.uint8))
        a = cv2.GaussianBlur(cv2.erode((lab == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((3, 3))) * 255, (0, 0), .9)
        ys, xs = np.where(a > 8)
        out[name] = np.dstack([t, a])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return out


def brass(art):
    """검은 쇠붙이를 놋쇠 빛으로 밝힌다. 어두운 구석에서도 알아볼 수 있어야 한다"""
    g = cv2.cvtColor(art[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32); lo, hi = np.percentile(g[art[..., 3] > 250], (3, 97))
    t = np.clip((g - lo) / (hi - lo), 0, 1)[..., None] ** .7
    dark, mid, light = (np.array(v, np.float32) for v in ((28, 52, 78), (72, 150, 196), (168, 222, 246)))
    rgb = np.where(t < .6, dark + (mid - dark) * t / .6, mid + (light - mid) * (t - .6) / .4)
    return np.dstack([rgb, art[..., 3]]).clip(0, 255).astype(np.uint8)


def sprite(art):
    """장면에 놓을 물건: 빛을 맞추고 가는 테두리와 옅은 그림자를 함께 굽는다. 색은 알파가 곱해지지 않은 값"""
    k = SPRITE / max(art.shape[:2]); pre = art.astype(np.float32); pre[..., :3] *= pre[..., 3:] / 255
    pre = cv2.resize(pre, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    pre = cv2.copyMakeBorder(pre, PAD, PAD, PAD, PAD, cv2.BORDER_CONSTANT); a = pre[..., 3] / 255
    rim = np.clip(cv2.dilate(a, np.ones((5, 5))) - a, 0, 1) * .6
    under = 1 - (1 - rim) * (1 - cv2.GaussianBlur(a, (0, 0), 6) * .42)
    alpha = a + under * (1 - a)
    rgb = (pre[..., :3] * LIGHT + INK * .8 * (under * (1 - a))[..., None]) / np.maximum(alpha, 1e-3)[..., None]
    return np.dstack([rgb, alpha * 255]).clip(0, 255).astype(np.uint8)


def stamp(art, size, rot, flip):
    """물건을 알맞은 크기와 기울기로 돌린 조각과 물건만의 모양"""
    if flip: art = art[:, ::-1]
    h, w = art.shape[:2]; k = size / SPRITE; d = int(np.hypot(h, w) * k) + 3
    m = cv2.getRotationMatrix2D((w / 2, h / 2), -rot, k); m[:, 2] += (d / 2 - w / 2, d / 2 - h / 2)
    pre = art.astype(np.float32); pre[..., :3] *= pre[..., 3:] / 255
    return cv2.warpAffine(pre, m, (d, d), flags=cv2.INTER_AREA)


class Scene:
    def __init__(self, name, art, sprites):
        self.name, self.sprites = name, sprites
        self.img = cv2.imread(str(art / f'{name}.png'))
        lab = cv2.cvtColor(self.img.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); self.lab = lab
        self.mean = cv2.blur(lab, (56, 56)); sq = cv2.blur(lab[..., 0] ** 2, (56, 56))
        self.busy = np.sqrt(np.maximum(sq - self.mean[..., 0] ** 2, 0))
        self.free = np.ones((H, W), bool)
        for a, b, c, d in SCENES[name]['faces']: self.free[int(b * 1.248):int(d * 1.248), int(a * 1.248):int(c * 1.248)] = False
        self.masks = pickle.load(open(art / f'{name}.pkl', 'rb'))
        self.spots = {n: [] for n in NAMES}  # 물건마다 지금까지 쓴 자리. 판이 달라지면 자리도 달라야 한다

    def look(self, name):
        """물건의 평균 빛깔"""
        s = self.sprites[name]; on = s[..., 3] > 250
        return cv2.cvtColor(s[..., :3].astype(np.float32) / 255, cv2.COLOR_BGR2LAB)[on].mean(0)

    def liking(self, name, x, y):
        """그 자리에 얼마나 잘 섞이는지. 빛깔이 비슷하고 둘레가 복잡할수록 높다"""
        d = np.linalg.norm((self.mean[y, x] - self.look(name)) * (.7, 1.2, 1.2), axis=-1)
        return np.exp(-((d - 11) / 11) ** 2) * np.clip((self.busy[y, x] - 6) / 12, 0, 1)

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
    def size(self, name, rng): return rng.randint(*SIZES.get(name, (46, 60)))

    def open_spot(self, name, taken, rng, nrng):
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
        kinds = [n for n in NAMES if n not in SCENES[self.name]['skip']]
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


def build(job):
    name, art, sheet, sprites = job
    s = Scene(name, art, sprites); boards = [s.board(i) for i in range(PER)]
    if sheet:
        for i in (0, 12, 24):
            img = s.paint(boards[i]); cv2.imwrite(str(sheet / f'{name}{i}.png'), img)
            t = [cv2.resize(cv2.copyMakeBorder(img, 80, 80, 80, 80, cv2.BORDER_CONSTANT)[y:y + 160, x:x + 160], (240, 240), interpolation=cv2.INTER_CUBIC) for _, x, y, *_ in boards[i]['items']]
            cv2.imwrite(str(sheet / f'{name}{i}_spots.jpg'), np.vstack([np.hstack(t[r:r + 8]) for r in range(0, 48, 8)]))
    return boards


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('art', type=pathlib.Path); ap.add_argument('--sheet', type=pathlib.Path)
    o = ap.parse_args()
    if o.sheet: o.sheet.mkdir(parents=True, exist_ok=True)
    arts = {}
    for i, names in enumerate(SHEETS): arts.update(cut(cv2.imread(str(o.art / f'things{i + 1}.png')), names))
    arts['key'] = brass(arts['key'])
    sprites = {n: sprite(arts[n]) for n in NAMES}
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: sets = list(ex.map(build, [(n, o.art, o.sheet, sprites) for n in SCENES]))
    boards = [s[i] for i in range(PER) for s in sets]  # 장면이 번갈아 나온다
    (SITE / 'scenes').mkdir(exist_ok=True); (SITE / 'things').mkdir(exist_ok=True)
    for n in SCENES:
        img = cv2.imread(str(o.art / f'{n}.png')); cv2.imwrite(str(SITE / f'scenes/{n}.webp'), img, [cv2.IMWRITE_WEBP_QUALITY, 88])
        cv2.imwrite(str(SITE / f'scenes/{n}-small.webp'), cv2.resize(img, (1133, 755), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 82])
    for n in NAMES:
        cv2.imwrite(str(SITE / f'things/{n}.webp'), sprites[n], [cv2.IMWRITE_WEBP_QUALITY, 92])
        a = arts[n]; k = 190 / max(a.shape[:2]); cv2.imwrite(str(SITE / f'things/{n}-card.webp'), cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 90])
    dump = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
    (SITE / 'js/boards.js').write_text('// tools/dense.py가 만든 파일입니다. 직접 고치지 마세요.\n'
        '// THINGS: [파일 이름, 부르는 이름]. BOARDS: 물건은 [번호, x, y, 크기, 기울기, 뒤집기, 앞 물건에 가려지는 곳(가운데에서 잰 반 칸 단위의 다각형들)]\n'
        f'export const SCENES = {dump(list(SCENES))};\nexport const THINGS = {dump([[n, NAMES[n]] for n in NAMES])};\nexport const BOARDS = [\n' + ',\n'.join(dump([b['scene'], b['items']]) for b in boards) + '\n];\n')
    print('판', len(boards), '| 가려진 물건', sum(len(i) > 6 for b in boards for i in b['items']), '/', sum(len(b['items']) for b in boards))


if __name__ == '__main__': main()
