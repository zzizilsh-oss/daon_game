"""숨은그림의 큰 그림(2496x1664)을 짜 맞춘다. 물건을 뒤에서부터 차례로 놓으므로 앞뒤와 얼굴 자리를 정확히 안다."""
import random, re
from scenery import *  # noqa: F403

PW, PH = 2496, 1664


class Page:
    """한 장의 그림. 놓은 물건마다 차례 번호가 있어 무엇이 무엇을 가리는지 알 수 있다"""
    def __init__(self, bg): self.back, self.items, self.faces, self.rooms, self.bg = [], [], [], [], bg
    def under(self, s): self.back.append(s)
    def put(self, s, x, y, k=1, rot=0): self.items.append(g(s, round(x, 1), round(y, 1), round(k, 3), rot))
    def friend(self, s, x, y, k=1.15, at=0, high=-72, wide=34):
        """친구. 얼굴(원점에서 at, high)을 적어 두어 물건이 가리지 않게 한다"""
        self.put(s, x, y, k); self.faces.append((x + at * k - wide * k, y + (high - 32) * k, x + at * k + wide * k, y + (high + 28) * k))
    def svg(self): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}" height="{PH}" viewBox="0 0 {PW} {PH}"><rect width="{PW}" height="{PH}" fill="{self.bg}"/>{"".join(self.back)}{"".join(self.items)}</svg>'
    def marks(self):
        """물건마다 번호를 색으로 칠한 그림(앞뒤를 재는 데만 쓴다)"""
        o = ''.join(re.sub(r'(fill|stroke)="#[0-9a-f]{6}"', f'\\1="#{i:06x}"', re.sub(r'fill-opacity="[^"]*"', '', s)) for i, s in enumerate(self.items, 1))
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}" height="{PH}" shape-rendering="crispEdges"><rect width="{PW}" height="{PH}" fill="#000000"/>{o}</svg>'


def paper(kind, x, y, w, h, col):
    """벽지"""
    a, o = deep(col, .955), rr(x, y, w, h, 0, col)
    if kind == 'stripe': o += ''.join(rr(x + i * 34, y, min(15, x + w - x - i * 34), h, 0, a) for i in range(int(w // 34) + 1) if w - i * 34 > 0)
    if kind == 'dot': o += ''.join(c(x + 16 + i * 32 + (j % 2) * 16, y + 16 + j * 28, 4, a) for j in range(int(h // 28)) for i in range(int((w - 24) // 32)))
    if kind == 'tile': o += ln(''.join(f'M{x} {y + j * 30}h{w}' for j in range(int(h // 30) + 1)) + ''.join(f'M{x + i * 30} {y}v{h}' for i in range(int(w // 30) + 1)), a, 3)
    if kind == 'plank': o += ln(''.join(f'M{x} {y + j * 32}h{w}' for j in range(1, int(h // 32) + 1)), a, 3.5) + ln(''.join(f'M{x + (j * 137 + i * 210) % w:.0f} {y + j * 32}v32' for j in range(int(h // 32)) for i in range(int(w // 210) + 1)), a, 3)
    if kind == 'brick': o += ln(''.join(f'M{x} {y + j * 24}h{w}' for j in range(int(h // 24) + 1)) + ''.join(f'M{x + 22 + i * 46 + (j % 2) * 23} {y + j * 24}v24' for j in range(int(h // 24)) for i in range(int((w - 46) // 46) + 1)), a, 3)
    if kind == 'sprig': o += ''.join(g(ln('M0 8V-4', a, 3) + el(-5, -4, 5, 3, a) + el(5, -7, 5, 3, a) + c(0, -11, 4, a), x + 24 + i * 46 + (j % 2) * 23, y + 26 + j * 40) for j in range(int(h // 40)) for i in range(int((w - 40) // 46) + 1))
    return o


class Room:
    WALL, FLOOR = 314, 76
    def __init__(self, pg, x, y, w, wall, kind, floor=PALE, base=WHITE):
        self.pg, self.x, self.y, self.w = pg, x, y, w; f = y + self.WALL; self.box = (x, y, w, self.WALL + self.FLOOR); pg.rooms.append(self.box)
        pg.under(paper(kind, x, y, w, self.WALL, wall) + rr(x, f - 16, w, 16, 0, base) + rr(x, f, w, self.FLOOR, 0, floor) + ln(''.join(f'M{x} {f + d}h{w}' for d in (20, 44)) + ''.join(f'M{x + (i * 97 + 40) % w:.0f} {f + [0, 20, 44][i % 3]}v{[20, 24, 32][i % 3]}' for i in range(int(w // 34))), deep(floor, .93), 3))
    def wall(self, s, dx, dy, k=1, rot=0): self.pg.put(s, self.x + dx, self.y + dy, k, rot)
    def back(self, s, dx, k=1.2, up=0): self.pg.put(s, self.x + dx, self.y + self.WALL + 14 - up, k)
    def mid(self, s, dx, k=1.2, dy=0): self.pg.put(s, self.x + dx, self.y + self.WALL + 42 + dy, k)
    def front(self, s, dx, k=1.2, rot=0): self.pg.put(s, self.x + dx, self.y + self.WALL + 70, k, rot)
    def who(self, s, dx, dy=42, k=1.15, **o): self.pg.friend(s, self.x + dx, self.y + self.WALL + dy, k, **o)
    def bits(self, seed, n, arts, lo=30, hi=68, k=(.4, .6)):
        r = random.Random(seed)
        for i in range(n): self.pg.put(arts[i % len(arts)], self.x + r.uniform(20, self.w - 20), self.y + self.WALL + r.uniform(lo, hi), r.uniform(*k), r.randint(-25, 25))


def crayon(col): return rr(-22, -10, 36, 10, 2, col) + p('M14 -10L24 -5L14 0Z', lite(col))
def sheet_(col): return rr(-22, -18, 44, 18, 1, WHITE, 'transform="skewX(-20)"') + ln('M-12 -12h22M-8 -6h16', col, 3)


def house():
    """친구들이 모여 사는 큰 집: 네 층, 방 열여섯 칸"""
    pg = Page('#8f6d50'); V, T_ = 416, 14
    def row(j, widths): x = T_; out = []; free = PW - T_ * (len(widths) + 1); s = sum(widths); return [(out.append((x, w * free / s)), x := x + w * free / s + T_) and out[-1] for w in widths]
    jam = lambda *cs: [(jar(q), -45 + i * 30, .72) for i, q in enumerate(cs)]
    line = lambda seed, w=130: [(books(w, seed, 52), 0, 1)]
    # 4층: 별 보는 다락, 짐 다락, 잠자는 방, 비행기 방
    (a, wa), (b, wb), (d, wd), (e, we) = row(0, [600, 560, 760, 530])
    y = 12
    r = Room(pg, a, y, wa, '#aebfca', 'dot', '#c9ab86', '#dfe5e2')
    r.wall(window(170, 150, '#6f86a0', LAV, ''.join(c(x, yy, 3.5, '#f4e6b8') for x, yy in ((-60, -50), (-20, -30), (30, -56), (62, -20), (-44, -4), (18, -12))) + g(moon(), 44, -36, .5)), 300, 118)
    r.wall(lights(wa - 30, 20), 15, 10); r.wall(picture(96, 74, g(star(), 0, 0, .55), NAVY, '#e6e3f0'), 92, 90); r.wall(picture(76, 90, g(moon(), 0, 0, .7), WOOD, '#7d8fa6'), 500, 96); r.wall(plank(130, [(books(60, 11, 44), -30, 1), (globe(), 38, .62)]), 90, 208); r.wall(plank(120, [(jar(LAV), -38, .8), (plant(1), 0, .62), (jar(BLUE), 38, .8)]), 500, 210)
    r.back(desk(170, 74), 96, 1.1); r.back(sheet_(BLUE), 60, 1.1, 88); r.back(brushes(), 130, .8, 88); r.back(shelf(120, [line(3, 100), [(gift(LAV), -24, .8), (fishbowl(), 24, .8)], line(4, 100)], NAVY, 64), wa - 78, 1.05)
    r.mid(telescope(), 330, 1.5); r.who(pal(owl, wear='scarf', col=CORAL, hat='night', hatcol=NAVY), 238, 52); r.who(pal(cat, wear='shirt', col=MUST, hold=sheet_(CORAL), hk=.8), 420, 60); r.front(rug(200, 18, NAVY, '#dfe5ee'), 330, 1); r.front(trunk(), 60, .9); r.front(books(60, 8, 40), 150, 1, 90); r.bits(1, 6, [g(star(), 0, 0, .5), crayon(MUST), crayon(CORAL)])
    r = Room(pg, b, y, wb, '#ddc9ab', 'plank', '#b99672', '#c9ab86')
    r.wall(bunting(wb - 20, 2, 18), 10, 14); r.wall(window(104, 104, cur=MUST), wb / 2, 116); r.wall(kite(LAV), 86, 96, 1.1, 18); r.wall(picture(84, 66, g(boat(), 0, 6, .55)), wb - 90, 92); r.wall(plank(150, [(suitcase(CORAL), -40, .8), (hat_box(), 34, 1)]), wb - 98, 206)
    r.back(boxes(), 80, 1.6); r.back(trunk(BLUE), 226, 1.3); r.back(teddy(), 226, 1, 84); r.back(suitcase(MUST), 330, 1.3); r.back(suitcase(GREEN), 326, 1, 66); r.back(lamp(150, PINK), 396, 1.1); r.back(coats(), wb - 66, 1.2)
    r.who(pal(mouse, wear='scarf', col=GREEN, hold=gift(CORAL), hk=.7), 158, 58); r.who(pal(squirrel, wear='shirt', col=BLUE, hat='straw', hatcol=CORAL), 420, 60); r.front(rocker(), 290, 1); r.front(boxes(), 42, .9); r.front(drum(BLUE), 350, .8); r.front(gift(MINT, CORAL), wb - 40, 1); r.bits(2, 7, [ball(), blocks(3), g(cap('beret', LAV)), shoes(BLUE)])
    r = Room(pg, d, y, wd, '#e6d3da', 'sprig', '#d9bd96')
    r.wall(bunting(260, 5, 16), 10, 12); r.wall(window(130, 112, '#b9cbdc', LAV, g(moon(), 28, -26, .4)), 390, 112); r.wall(picture(80, 64, g(sheep(), 0, 22, .42)), 90, 92); r.wall(picture(62, 78, g(plant(3), 0, 26, .6), CORAL), 176, 100); r.wall(plank(140, [(teddy(), -42, .62), (books(50, 21, 40), 8, 1), (teddy('#b9b4ac'), 52, .55)]), 560, 116); r.wall(wallclock(LAV), 690, 78, 1.1); r.wall(picture(70, 56, g(whale(), 0, 0, .5), BLUE), 288, 96, .9)
    r.back(bed(228, pal(rabbit, 1), LAV), 128, 1.15); r.back(nightstand(), 292, 1.1); r.back(bed(228, pal(bear, 1, hat='night', hatcol=BLUE), BLUE), 470, 1.15); r.back(nightstand(CORAL), 634, 1.1); r.back(wardrobe(), wd - 62, 1.1)
    r.pg.faces += [(r.x + 30, r.y + 150, r.x + 140, r.y + 320), (r.x + 370, r.y + 170, r.x + 490, r.y + 320)]
    r.mid(rug(190, 16, PINK), 300, 1, 14); r.front(cradle(), 90, 1.05); r.who(pal(pig, wear='shirt', col=MINT, hat='night', hatcol=PINK, hold=mug(CORAL), hk=.9), 312, 64); r.front(shoes(PINK), 206, 1); r.front(shoes(NAVY), 420, 1); r.front(toytrain(), 520, .9); r.front(blocks(4), 660, .9); r.bits(3, 6, [g(star(), 0, 0, .5), sock_(CORAL), sock_(BLUE)])
    r = Room(pg, e, y, we, '#cfe0dc', 'stripe', '#cfb08a')
    r.wall(plane(CORAL), 110, 70, 1.4, -8); r.wall(plane(BLUE), 300, 50, 1.1, 10); r.wall(cloud(), 200, 90, .7); r.wall(cloud(), 420, 86, .8); r.wall(plank(170, [(plane(LAV), -46, .8), (toytrain(2), 22, .8)]), 110, 176); r.wall(picture(110, 80, g(skyballoon('', CORAL), 0, 34, .3)), 420, 160)
    r.back(desk(180, 76, PALE), 110, 1.15); r.back(plane(GREEN), 80, 1.1, 108); r.back(paints(), 152, .9, 90); r.back(shelf(150, [[(blocks(1), 0, .62)], line(31, 120), [(toytrain(2), -26, .8)]], BLUE, 66), we - 90, 1.05)
    r.who(pal(dog, wear='shirt', col=CORAL, hold=plane(MUST), hk=.8), 236, 52); r.who(pal(penguin, wear='scarf', col=MUST), 346, 62); r.front(boxes(), 60, 1); r.front(ladder(60, 30), 140, .9, 80); r.front(balloons(5, 1), we - 40, 1.1); r.bits(4, 7, [crayon(BLUE), sheet_(GREEN), crayon(GREEN), thread(CORAL)])
    # 3층: 도서실, 음악실, 그림방, 놀이방
    y += V
    (a, wa), (b, wb), (d, wd), (e, we) = row(1, [700, 600, 540, 660])
    r = Room(pg, a, y, wa, '#d9dcc4', 'stripe', '#b99672', '#c9ab86')
    r.back(shelf(190, [line(i, 168) for i in (41, 42, 43, 44)], WOOD, 66), 106, 1.06); r.back(shelf(190, [line(51, 168), [(books(90, 52, 52), -36, 1), (globe(), 48, .7)], line(53, 168), [(books(70, 54, 52), 42, 1), (plant(2), -44, .75)]], WOOD, 66), 316, 1.06); r.back(ladder(250, 44), 214, 1)
    r.wall(window(120, 120, cur=GREEN), 520, 120); r.wall(picture(64, 80, g(fox(), 0, 28, .5), MUST), 640, 90); r.wall(picture(60, 50, g(plant(0), 0, 18, .45)), 640, 170); r.back(armchair(GREEN), 560, 1.2); r.back(lamp(160, CORAL), 652, 1.12)
    r.who(pal(fox, wear='scarf', col=BLUE, hold=book(CORAL), hk=.72), 560, 14, 1.12); r.who(pal(mouse, wear='shirt', col=CORAL, hold=books(44, 61, 40), hk=.9), 214, -76, .85); r.who(pal(goat, wear='shirt', col=NAVY, hold=book(BLUE), hk=.72), 412, 56)
    r.mid(rug(250, 18, GREEN), 540, 1, 18); r.front(books(110, 62, 46), 90, 1); r.front(stool(), 480, .9); r.front(mug(MUST), 480, .9); r.front(table(90, 40), 640, 1); r.front(teapot(BLUE), 640, .7); r.front(book(MUST), 300, .8, 80); r.bits(5, 6, [book(LAV), sheet_(CORAL), book(GREEN)], k=(.4, .52))
    r = Room(pg, b, y, wb, '#ead6bd', 'dot', '#c69f7a')
    r.wall(bunting(wb - 20, 1, 16), 10, 12); r.wall(notes(), 330, 110, 1.2); r.wall(picture(74, 92, g(guitar(), 0, 36, .5), CORAL), 486, 108); r.wall(trumpet(), 560, 90, .9, -20); r.wall(trumpet(), 556, 150, .8, 160); r.wall(plank(100, [(books(80, 71, 36), 0, 1)]), 266, 176)
    r.back(piano(), 122, 1.3); r.back(plant(3), 70, .8, 166); r.back(jar(LAV), 180, .7, 166); r.back(cello(), 296, 1.2); r.back(stand(), 372, 1.2); r.back(guitar(), wb - 50, 1.15); r.mid(stool(CORAL, 38), 120, 1.1)
    r.who(pal(rabbit, wear='bow', col=CORAL), 216, 54); r.who(pal(bear, wear='bow', col=NAVY, hold=trumpet(), hk=.8, up=14), 414, 56); r.front(drum(), 508, 1.1); r.who(pal(frog, wear='shirt', col=MUST), 508, 40, 1.05); r.front(drum(LAV), 566, .85); r.front(stand(), 300, .95); r.front(xylo(), 60, 1.1); r.bits(6, 6, [note(CORAL), note(BLUE), sheet_(NAVY)], k=(.5, .7))
    r = Room(pg, d, y, wd, '#f0e4cc', 'plank', '#cdb08b')
    r.wall(window(120, 116, cur=BLUE), 270, 112); r.wall(picture(78, 62, g(flower(4, 10), 0, 18, .6), CORAL), 70, 72); r.wall(picture(62, 78, g(cat(), 0, 26, .46), BLUE), 158, 88); r.wall(picture(74, 58, g(fish(BLUE, NAVY), 0, 0, .6)), 74, 146); r.wall(picture(66, 80, g(tree(0, 0, 1, GREEN, LEAF), 0, 34, .4), MUST), 398, 86); r.wall(picture(74, 58, g(apple(), 0, 0, .5), LAV), 480, 72); r.wall(plank(110, [(paints(), 0, 1)]), 480, 168)
    r.back(easel(g(house_mini(), 0, -60, .5)), 80, 1.35); r.back(easel(g(flower(0, 14), 0, -66, .75), WOOD), 370, 1.35); r.back(counter(110, CORAL), wd - 66, 1.05); r.back(brushes(), wd - 96, 1, 96); r.back(plant(5), wd - 36, .9, 96)
    r.who(pal(cat, wear='apron', col=BLUE, hat='beret', hatcol=CORAL, hold=brushes(), hk=.6), 180, 54); r.who(pal(hen, hat='beret', hatcol=BLUE), 460, 58); r.mid(stool(), 274, 1.1); r.mid(brushes(), 274, .8, -50); r.front(easel(g(star(), 0, -90, .55)), 300, .9); r.front(paints(), 60, 1.2); r.front(tub_(60, MUST), 392, .9); r.bits(7, 9, [crayon(CORAL), crayon(BLUE), sheet_(MUST), crayon(GREEN), splat(PINK), splat(BLUE)])
    r = Room(pg, e, y, we, '#cfdcc3', 'sprig', '#d9bd96')
    r.wall(bunting(we - 20, 3, 16), 10, 12); r.wall(window(116, 108, cur=CORAL), 330, 112); r.wall(plank(150, [(teddy(), -48, .7), (ball(), 0, .5), (teddy('#d9c3a5'), 46, .7)]), 120, 120); r.wall(plank(130, [(blocks(5), 0, .7)]), 560, 110); r.wall(kite(BLUE), 448, 80, .8, -14); r.wall(picture(60, 50, g(clown(), 0, 0, .5), CORAL), 222, 92)
    r.back(dollhouse(), 92, 1.5); r.back(tent(LAV), 280, 1.15); r.back(shelf(160, [[(blocks(2), -30, .6), (drum(MUST), 42, .7)], line(81, 138), [(ball(), -44, .6), (toytrain(2), 12, .8)]], CORAL, 66), we - 96, 1.05)
    r.pg.faces.append((r.x + 240, r.y + 210, r.x + 320, r.y + 320)); r.back(pal(mouse), 280, .72)
    r.who(pal(sheep, wear='bow', col=LAV, hold=teddy(), hk=.6), 180, 56); r.who(pal(squirrel, wear='shirt', col=GREEN, hold=blocks(), hk=.5), 430, 54); r.front(toytrain(4), 270, 1.05); r.front(rocker(), 500, 1.1); r.front(blocks(6), 50, 1.1); r.front(ball(), 596, .8); r.front(teddy('#b9b4ac'), 636, .95); r.bits(8, 8, [blocks(1), g(star(), 0, 0, .5), ball(), crayon(LAV)], k=(.35, .5))
    # 2층: 부엌, 잔치 방, 목욕탕
    y += V
    (a, wa), (b, wb), (d, wd) = row(2, [860, 900, 660])
    r = Room(pg, a, y, wa, '#dfe8dc', 'tile', '#d3b48c')
    r.wall(plank(200, [(plates(), -76, .9), (mug(CORAL), -34, .9), (mug(MUST), -2, .9), (mug(BLUE), 30, .9), (teapot(LAV), 76, .72)]), 128, 82); r.wall(plank(200, [(j, x, k) for j, x, k in jam(CORAL, MUST, GREEN, LAV)] + [(bottle(GREEN), 76, .8)]), 128, 164); r.wall(window(130, 112, cur=MUST), 420, 104); r.wall(rail(), 640, 60, 1.1); r.wall(plank(170, [(jar(PINK), -62, .8), (jar(BLUE), -28, .8), (bowl(CORAL), 18, .9), (plates(), 64, .8)]), 762, 156)
    r.back(counter(196), 110, 1.12); r.back(sinktap(), 70, 1.1, 104); r.back(plates(), 150, .9, 104); r.back(stove(), 300, 1.25); r.back(kettle(), 268, .95, 124); r.back(pan(), 334, .9, 124); r.back(counter(170, CORAL), 470, 1.12); r.back(cake(), 440, .9, 104); r.back(hamper([loaf(), bun(), loaf()]), 520, .8, 104); r.back(fridge(), 622, 1.25); r.back(shelf(150, [jam(CORAL, MUST, BLUE, GREEN), [(pan(BLUE), -30, .8), (bowl(MUST), 36, .8)], [(sack(), -38, .8), (crate(apple, 4), 30, .55)]], PALE, 68), wa - 84, 1.0)
    r.who(pal(bear, wear='apron', col=CORAL, hat='chef', hold=bowl(WHITE), hk=.9), 196, 52); r.who(pal(pig, wear='apron', col=BLUE, hat='chef', hold=pie(), hk=.7), 392, 52); r.who(pal(rabbit, wear='apron', col=MUST, hold=cupcake(), hk=.9), 700, 60); r.front(table(210, 56, PALE, lite(CORAL, .3)), 540, 1.05); r.front(loaf(), 480, .9); [pg.put(s, r.x + x, r.y + r.WALL + 6, k) for s, x, k in ((cupcake(), 470, .9), (cupcake(MINT), 500, .9), (cupcake(MUST), 530, .9), (pie(), 582, .9), (bowl(BLUE), 626, .8))]
    r.front(sack(), 40, 1); r.front(crate(strawberry, 5, PALE, .42), 122, 1); r.front(crate(carrot, 5, WOOD, .42), 290, 1); r.front(hamper([g(egg()), g(egg()), g(egg())]), 806, .95); r.bits(9, 6, [g(apple(), 0, 0, .8), egg(), g(strawberry(), 0, 0, .8)], k=(.35, .45))
    r = Room(pg, b, y, wb, '#f0dcc6', 'dot', '#c69f7a')
    r.wall(bunting(wb / 2 - 10, 0, 30), 10, 10); r.wall(bunting(wb / 2 - 10, 4, 30), wb / 2, 10); r.wall(pendant(20, CORAL), 250, 0); r.wall(pendant(20, BLUE), 640, 0); r.wall(window(120, 104, cur=PINK), 110, 116); r.wall(picture(110, 84, g(bear(), -18, 32, .5) + g(rabbit(), 22, 34, .42), MUST), 380, 122); r.wall(window(120, 104, cur=PINK), 800, 116); r.wall(picture(76, 60, g(cake(), 0, 22, .6)), 520, 106); r.wall(balloons(5, 2), 222, 260, 1.1); r.wall(balloons(5, 4), 690, 266, 1.1)
    r.back(gift(CORAL), 60, 1.2); r.back(gift(BLUE, MUST), 110, 1); r.back(plant(5, BLUE), 850, 1.2); r.back(gift(MUST, CORAL), 796, 1.2)
    for i, (k, col, h) in enumerate([(fox, GREEN, 'party'), (polarbear, CORAL, 'party'), (cow, BLUE, 'party'), (dog, MUST, 'party'), (goat, LAV, 'party'), (rabbit, CORAL, 'party')]): r.who(pal(k, wear='shirt', col=col, hat=h, hatcol=BRIGHT[(i + 3) % 8]), 196 + i * 104, 22, 1.12)
    r.mid(table(620, 60, WOOD, lite(MUST, .45)), 456, 1.1, 14)
    for i, (s, k) in enumerate(((mug(CORAL), .8), (plates(), .8), (cupcake(), .9), (bowl(BLUE), .8), (pie(), .85), (cake(), 1), (teapot(MINT), .75), (cupcake(MUST), .9), (plates(), .8), (hamper([bun(), bun(), bun()]), .62), (mug(LAV), .8))): pg.put(s, r.x + 152 + i * 61, r.y + r.WALL - 14, k)
    r.who(pal(mouse, wear='apron', col=CORAL, hold=cake(), hk=.5), 60, 66, 1.05); r.front(chair(), 180, 1); r.front(gift(LAV), 300, .95); r.front(gift(GREEN), 350, .75); r.who(pal(cat, wear='bow', col=MUST, hold=gift(PINK), hk=.6), 846, 66, 1.05); r.front(drum(), 560, .75); r.front(ball(), 640, .7); r.front(chair(s=-1), 740, 1); r.bits(10, 12, [g(star(), 0, 0, .4), c(0, 0, 9, CORAL), c(0, 0, 9, BLUE), rr(-9, -4, 18, 8, 2, MUST), rr(-9, -4, 18, 8, 2, GREEN)], k=(.6, .9))
    r = Room(pg, d, y, wd, '#cfe1e6', 'tile', '#e0dccf')
    r.wall(mirror(70, 90), 92, 110, 1.05); r.wall(window(100, 96, cur=MINT), 300, 100); r.wall(plank(150, [(bottle(LAV), -54, .8), (bottle(MINT), -26, .8), (rolls(), 24, 1)]), 470, 100); r.wall(towels(), 470, 150, 1.05); r.wall(picture(64, 52, g(whale(), 0, 0, .5), CORAL), 194, 84); r.wall(bubbles(), 370, 120)
    r.back(counter(130, BLUE), 92, 1.05); r.back(sinktap(), 92, 1, 98); r.back(mug(CORAL), 44, .8, 98); r.back(washer(), 206, 1.15); r.back(hamper([g(sock()), g(sock(CORAL)), g(sock(MUST))]), 206, .9, 106); r.back(washer(), wd - 62, 1.15); r.back(folded(), wd - 62, 1, 108)
    r.mid(bath(g(pal(pig, hat='bow', hatcol=CORAL), -18, -16, .95)), 400, 1.35, 6); pg.faces.append((r.x + 330, r.y + 170, r.x + 420, r.y + 270))
    r.who(pal(dog, wear='scarf', col=BLUE, hold=folded(), hk=.7), 552, 60); r.who(pal(squirrel, wear='apron', col=CORAL, hold=towel_(MUST), hk=.8), 142, 62); r.front(rug(130, 15, BLUE), 300, 1); r.front(stool(BLUE, 34), 238, 1); r.front(tub_(70, PINK), 60, 1); r.front(boots(MUST), 620, .9); r.bits(11, 9, [bub(16), bub(11), bub(8)], k=(.8, 1.2))
    # 1층: 꽃집, 바느질 방, 창고, 현관
    y += V
    (a, wa), (b, wb), (d, wd), (e, we) = row(3, [660, 610, 640, 540])
    r = Room(pg, a, y, wa, '#e2ead6', 'plank', '#c9bda6')
    for i, x in enumerate((60, 210, 420, 590)): r.wall(hanging(36, i), x, 0, 1.1)
    r.wall(window(150, 120, cur=GREEN), 318, 128); r.back(shelf(180, [[(plant(i), -56 + i * 37, .62) for i in (0, 1, 3, 2)], [(plant(i), -56 + j * 37, .62) for j, i in enumerate((4, 3, 0, 1))], [(pot(CORAL), -50, 1), (pot(BLUE), 0, 1), (pot(MUST), 50, 1)]], PALE, 74), 104, 1.05); r.back(desk(190, 74, GREEN), 330, 1.1); r.back(plant(3, BLUE), 270, 1, 88); r.back(plant(4, MUST), 326, 1, 88); r.back(plant(0), 386, .9, 88); r.back(plant(5, LAV), 474, 1.5); r.back(shelf(150, [[(plant(i), -44 + j * 44, .62) for j, i in enumerate((2, 4, 3))], [(plant(i), -44 + j * 44, .62) for j, i in enumerate((1, 3, 0))], [(sack(), -34, .8), (tub_(60, BLUE), 34, .9)]], WOOD, 74), wa - 90, 1.05)
    r.who(pal(sheep, wear='apron', col=GREEN, hat='straw', hatcol=CORAL, hold=g(flower(0, 24), 0, 10), hk=.8), 208, 60); r.who(pal(bear, wear='apron', col=BLUE, hold=plant(3), hk=.75), 440, 60)
    for i, (k, q, x) in enumerate(((3, CORAL, 40), (4, BLUE, 100), (2, MUST, 152), (3, LAV, 296), (0, CORAL, 350), (4, GREEN, 530), (3, MUST, 582), (1, BLUE, 632))): r.front(plant(k, q), x, .95)
    r.bits(12, 10, [petal(CORAL), petal(LEAF), petal(MUST), petal(GREEN)], k=(.9, 1.2))
    r = Room(pg, b, y, wb, '#e3dcea', 'stripe', '#d3b48c')
    r.wall(plank(230, [(thread(BRIGHT[i]), -98 + i * 28, 1) for i in range(8)]), 134, 70); r.wall(plank(230, [(folded(), -70, .8), (jar(MUST), -10, .75), (folded(), 50, .8), (jar(CORAL), 98, .75)]), 134, 142); r.wall(window(110, 104, cur=LAV), 350, 110); r.wall(washing(180, 3), 418, 40, .9); r.wall(picture(60, 74, g(shirt(CORAL), 0, -22, .8)), 566, 170)
    r.back(desk(210, 74), 130, 1.12); r.back(sewing(), 90, 1.15, 90); r.back(folded(), 190, .8, 90); r.back(mannequin(), 290, 1.25); r.back(shelf(130, [[(folded(), 0, .8)], [(folded(), -4, .8)], [(hamper([thread(CORAL), thread(BLUE), thread(MUST)]), 0, .8)]], CORAL, 62), 384, 1.05); r.back(armchair(LAV), 506, 1.2)
    r.who(pal(rabbit, wear='shirt', col=GREEN, hold=shirt(CORAL), hk=.55, up=6), 506, 16, 1.1); r.who(pal(cat, wear='apron', col=MUST, hold=thread(CORAL), hk=1), 226, 60); r.front(hamper([thread(CORAL), thread(GREEN), thread(LAV)]), 50, 1); r.front(rug(180, 16, MUST), 430, 1); r.front(folded(), 340, 1); r.front(stool(BLUE, 30), 584, 1); r.bits(13, 9, [thread(BLUE), button(CORAL), button(MUST), button(BLUE), thread(GREEN)], k=(.7, .95))
    r = Room(pg, d, y, wd, '#d8cdbb', 'brick', '#bfae94', '#c3b69e')
    r.back(shelf(210, [jam(CORAL, MUST, GREEN, LAV) + [(jar(BLUE), 75, .72), (jar(PINK), -75, .72)], [(bottle(GREEN), -80 + i * 24, .8) for i in range(4)] + [(cheese(), 30, .62), (cheese(), 74, .55)], [(crate(apple, 4), -44, .72), (crate(eggplant, 4), 48, .72)], [(sack(), -60, .85), (g(pumpkin(), 0, -28, .8), 0, 1), (g(pumpkin(), 0, -26, .7), 58, 1)]], WOOD, 68), 116, 1.02); r.wall(garlic(), 260, 30); r.wall(garlic(), 300, 24); r.wall(garlic(), 340, 34); r.wall(plank(150, jam(MUST, CORAL, LAV, MINT)), 400, 130); r.back(barrel_(), 270, 1.4); r.back(barrel_(), 344, 1.4); r.back(barrel_(), 308, 1.2, 74); r.back(stairs(200, 230, 9), wd - 206, 1.06)
    r.who(pal(squirrel, wear='scarf', col=CORAL, hold=jar(MUST), hk=.8), 226, 62); r.who(pal(mouse, wear='shirt', col=BLUE, hold=cheese(), hk=.5), 390, 62); r.who(pal(goat, wear='apron', col=GREEN, hold=crate(carrot, 4), hk=.42), 540, 66, 1.1); r.front(crate(cabbage, 4, PALE, .5), 66, 1.05); r.front(crate(corn, 5, WOOD, .5), 306, .95); r.front(sack(), 460, 1); r.front(g(pumpkin(), 0, -30), 616, 1); r.bits(14, 6, [g(carrot(), 0, 0, .7, 70), apple(), g(corn(), 0, 0, .7, 80)], k=(.4, .5))
    r = Room(pg, e, y, we, '#e9dcb9', 'sprig', '#c9ab86')
    r.wall(picture(70, 86, g(bear(), 0, 30, .5), CORAL), 70, 90); r.wall(picture(64, 52, g(boat(), 0, 6, .5), BLUE), 150, 76); r.wall(wallclock(GREEN), 150, 146, .9); r.back(frontdoor(), 268, 1.12); r.back(coats(), 82, 1.25); r.back(umbstand(), 166, 1.15); r.back(shelf(130, [[(shoes(CORAL), -28, .9), (shoes(BLUE), 30, .9)], [(boots(GREEN), -28, .85), (boots(MUST), 32, .85)], [(shoes(LAV), -28, .9), (boots(CORAL), 32, .85)]], PALE, 52), we - 80, 1.1); r.wall(plank(120, [(g(cap('straw', CORAL)), -28, .9), (g(cap('cap', BLUE)), 32, 1)]), we - 80, 96)
    r.who(pal(frog, wear='scarf', col=CORAL, hat='straw', hatcol=GREEN), 352, 60); r.who(pal(cow, wear='shirt', col=CORAL, hold=hamper([apple(), apple(), apple()]), hk=.62), 204, 62); r.front(rug(150, 15, CORAL), 270, 1); r.front(suitcase(BLUE), 62, 1); r.front(boots(BLUE), 128, 1); r.front(plant(5), 494, 1.2); r.front(shoes(MUST), 420, 1); r.bits(15, 6, [petal(LEAF), petal(MUST), sheet_(BLUE)], k=(.8, 1))
    beams(pg)
    return pg


def beams(pg):
    """방 밖으로 나온 것은 기둥과 마루가 가린다"""
    holes = ''.join(f'M{x:.0f} {y}v{h}h{w:.0f}v-{h}Z' for x, y, w, h in pg.rooms)
    pg.items.append(p(f'M0 0H{PW}V{PH}H0Z{holes}', WOOD, 'fill-rule="evenodd"'))


# ---------- 집 안에만 쓰는 작은 것 ----------
def hat_box(): return rr(-30, -34, 60, 34, 5, PINK) + rr(-34, -42, 68, 12, 4, CORAL) + ''.join(rr(-22 + i * 16, -28, 6, 26, 0, WHITE) for i in range(4))
def nightstand(col=MINT): return rr(-30, -58, 60, 52, 5, col) + rr(-24, -52, 48, 19, 3, lite(col)) + rr(-24, -29, 48, 19, 3, lite(col)) + c(0, -42, 3.5, DARK) + c(0, -19, 3.5, DARK) + rr(-26, -6, 7, 6, 1, DARK) + rr(19, -6, 7, 6, 1, DARK) + rr(-34, -64, 68, 8, 3, deep(col)) + g(p('M-13 -44H13L20 -20H-20Z', MUST) + rr(-3, -20, 6, 14, 1, DARK) + rr(-10, -6, 20, 6, 2, DARK), -10, -64, .9) + g(mug(CORAL), 18, -64, .6)
def wardrobe(): return rr(-52, -204, 104, 198, 7, '#c9a37c') + rr(-44, -194, 41, 150, 4, '#dbbc97') + rr(3, -194, 41, 150, 4, '#dbbc97') + rr(-44, -38, 88, 26, 4, '#dbbc97') + c(-9, -116, 4, DARK) + c(9, -116, 4, DARK) + c(0, -25, 4, DARK) + ''.join(g(flower(0, 8), x, -140, .5) for x in (-24, 24)) + rr(-58, -212, 116, 11, 4, DARK) + rr(-46, -6, 10, 6, 1, DARK) + rr(36, -6, 10, 6, 1, DARK) + g(suitcase(CORAL), 0, -212, .8)
def sock_(col): return g(sock(col), 0, -30)
def notes(): return ''.join(ln(f'M-70 {y}Q-30 {y - 12} 0 {y}T70 {y}', '#cdb79b', 2.5) for y in (-20, -8, 4, 16)) + ''.join(g(note(q), x, y, .9) for x, y, q in ((-50, 6, CORAL), (-14, 12, BLUE), (22, -2, GREEN), (54, 10, LAV)))
def note(col): return el(-5, -5, 8, 6, col, 'transform="rotate(-18 -5 -5)"') + ln('M2 -6V-34Q14 -30 14 -18', col, 4)
def cello(): return rr(-4, -150, 8, 80, 2, DARK) + c(0, -152, 8, DARK) + p('M0 -96Q26 -96 23 -72Q20 -58 30 -46Q40 -8 0 -8Q-40 -8 -30 -46Q-20 -58 -23 -72Q-26 -96 0 -96Z', '#b9764f') + ln('M-13 -58q5 10 0 20M13 -58q-5 10 0 20', '#7d4d35', 3) + ln('M-2 -146V-24M2 -146V-24', CREAM, 1.4) + rr(-8, -26, 16, 6, 2, DARK) + ln('M0 -8V0', DARK, 4) + ln('M36 -4L52 -128', PALE, 4)
def xylo(): return ''.join(rr(-42 + i * 14, -20 - (6 - i) * 2, 11, 16 + (6 - i) * 2, 3, BRIGHT[i]) for i in range(7)) + rr(-46, -9, 104, 5, 2, DARK) + ln('M-20 -40L6 -22', PALE, 3) + c(-22, -42, 5, CORAL)
def house_mini(): return g(cottage(), 0, 0, .7)
def splat(col): return el(0, -6, 22, 8, col) + c(20, -12, 5, col) + c(-22, -1, 4, col)
def rail(): return rr(-86, -4, 172, 6, 3, DARK) + ''.join(ln(f'M{x} 0v12', DARK, 3) for x in (-70, -36, 0, 36, 70)) + g(c(0, 30, 20, NAVY) + ln('M0 12V0', NAVY, 6), -70, 6) + g(c(0, 26, 16, CORAL) + ln('M0 12V0', CORAL, 6), -36, 6) + g(ln('M0 0V26', PALE, 5) + rr(-9, 24, 18, 26, 4, PALE), 0, 8) + g(ln('M0 0V20', '#a7b5b7', 4) + ''.join(el(0, 34, r, 15, 'none', 'stroke="#a7b5b7" stroke-width="3"') for r in (4, 11)), 36, 8) + g(p('M-13 0H13L17 46H-17Z', PINK) + ln('M-16 36H16', WHITE, 4), 70, 8)
def rolls(): return ''.join(c(x, y, 13, WHITE) + c(x, y, 5, deep(CREAM)) for x, y in ((-26, -13), (0, -13), (26, -13), (-13, -35), (13, -35)))
def folded(): return ''.join(rr(-28, -14 - i * 14, 56, 13, 5, q) + ln(f'M-20 {-7 - i * 14}H14', lite(q), 3) for i, q in enumerate((BLUE, CORAL, MUST)))
def towel_(col): return rr(-26, -26, 52, 26, 5, col) + ln('M-26 -8H26M-26 -16H26', lite(col), 4)
def bub(r): return c(0, -r, r, '#e6f1f2') + ln(f'M{-r * .5:.0f} {-r * 1.2:.0f}q2 -5 6 -6', '#ffffff', 3)
def bubbles(): return ''.join(g(bub(r), x, y) for x, y, r in ((-50, 30, 12), (-20, 0, 9), (10, 26, 14), (30, -20, 8), (-36, -30, 7), (54, 6, 10)))
def petal(col): return p('M-13 0Q0 -14 13 0Q0 8 -13 0Z', col) + ln('M-8 0H8', deep(col), 1.8)
def mannequin(): return ln('M0 -30V-6M-20 0L0 -10L20 0', DARK, 5) + p('M-24 -118Q0 -128 24 -118Q32 -96 20 -78Q26 -50 30 -28H-30Q-26 -50 -20 -78Q-32 -96 -24 -118Z', LAV) + p('M-20 -78H20Q30 -46 38 -22H-38Q-30 -46 -20 -78Z', CORAL) + rr(-21, -82, 42, 8, 3, MUST) + c(0, -128, 7, DARK) + ''.join(c(x, -38, 4, WHITE) for x in (-22, -8, 8, 22))
def button(col): return c(0, -8, 10, col) + ''.join(c(x, y, 2, deep(col, .7)) for x, y in ((-3, -11), (3, -11), (-3, -5), (3, -5)))
def garlic(): return ln('M0 0V84', PALE, 4) + ''.join(p(f'M{s * 9} {y - 9}Q{s * 9 - 14} {y + 2} {s * 9 - 4} {y + 10}H{s * 9 + 4}Q{s * 9 + 14} {y + 2} {s * 9} {y - 9}Z', q) for y, s, q in ((26, -1, WHITE), (38, 1, '#efe4ee'), (52, -1, WHITE), (64, 1, WHITE), (80, 0, '#efe4ee')))
def barrel_(): return p('M-24 -56Q-34 -28 -24 0H24Q34 -28 24 -56Z', WOOD) + ln('M-28 -42H28M-28 -14H28', '#8d8573', 5) + ln('M-9 -54Q-13 -28 -9 -2M9 -54Q13 -28 9 -2', deep(WOOD), 2.5) + el(0, -56, 24, 5, PALE)
def frontdoor(): return rr(-58, -190, 116, 190, 5, WHITE) + p('M-46 0V-134Q-46 -180 0 -180Q46 -180 46 -134V0Z', CORAL) + p('M-32 -116V-134Q-32 -166 0 -166Q32 -166 32 -134V-116Z', '#cfe0e2') + ln('M0 -166V-116M-32 -138H32', CORAL, 5) + rr(-32, -98, 27, 38, 3, lite(CORAL, .25)) + rr(5, -98, 27, 38, 3, lite(CORAL, .25)) + rr(-32, -50, 64, 38, 3, lite(CORAL, .25)) + c(34, -84, 5, MUST) + g(''.join(c(math.cos(a) * 15, math.sin(a) * 15, 7, [GREEN, LEAF][i % 2]) for i, a in enumerate(i * .7 for i in range(9))) + g(cap('bow', MUST), 0, 16, .6), 0, -130)


# ---------- 도서관 ----------
def arch(w, h, sky='#cfe0e2', inner=''): return p(f'M{-w / 2 - 10} 0V{-h + w / 2}A{w / 2 + 10} {w / 2 + 10} 0 0 1 {w / 2 + 10} {-h + w / 2}V0Z', WHITE) + p(f'M{-w / 2} -8V{-h + w / 2}A{w / 2} {w / 2} 0 0 1 {w / 2} {-h + w / 2}V-8Z', sky) + p(f'M{-w / 2} -8V{-h * .3:.0f}Q{-w * .2:.0f} {-h * .42:.0f} 0 {-h * .3:.0f}T{w / 2} {-h * .34:.0f}V-8Z', '#a9c09a') + inner + ln(f'M0 -8V{-h}M{-w / 2} {-h * .5:.0f}H{w / 2}M{-w / 2} {-h * .28:.0f}H{w / 2}', WHITE, 5) + rr(-w / 2 - 18, -8, w + 36, 11, 3, deep(WHITE, .92))
def railing(w, col=WOOD): return rr(-w / 2, -88, w, 12, 5, deep(col)) + ''.join(p(f'M{-w / 2 + 12 + i * 26} -78h10l3 24l-5 10v18l4 10v10h-14v-10l4 -10v-18l-5 -10Z', lite(col, .35)) for i in range(int((w - 14) // 26))) + rr(-w / 2, -12, w, 14, 3, deep(col))
def bookcart(seed): return ''.join(g(books(100, seed + i, 40), 0, -12 - i * 52) for i in range(2)) + rr(-60, -14, 120, 7, 2, CORAL) + rr(-60, -66, 120, 7, 2, CORAL) + rr(-62, -112, 7, 106, 2, deep(CORAL)) + rr(55, -112, 7, 106, 2, deep(CORAL)) + c(-48, -4, 7, DARK) + c(48, -4, 7, DARK)
def stack(seed, n=5):
    r = random.Random(seed); o = ''
    for i in range(n): w = r.randint(40, 56); x = r.randint(-5, 5); col = r.choice(BRIGHT); o += rr(x - w / 2, -12 - i * 12, w, 11, 2, col) + rr(x + w / 2 - 12, -10 - i * 12, 12, 7, 0, CREAM)
    return o
def openbook(col=CORAL): return p('M-30 -3Q-14 -14 0 -5Q14 -14 30 -3V2H-30Z', col) + p('M-26 -7Q-13 -17 0 -8Q13 -17 26 -7V-1Q13 -10 0 -2Q-13 -10 -26 -1Z', WHITE) + ln('M-19 -9l12 -1M8 -10l12 1', '#a9a18f', 2)
def fireplace(): return rr(-92, -168, 184, 168, 5, '#d9c7b0') + ''.join(rr(-88 + (i % 6) * 30 + (j % 2) * 8, -132 + j * 20, 25, 15, 3, '#cdb79b') for j in range(6) for i in range(6) if -88 + (i % 6) * 30 + (j % 2) * 8 < 64) + p('M-52 0V-66Q-52 -104 0 -104Q52 -104 52 -66V0Z', '#7d6a5a') + g(fire(), 0, -8, 1.1) + rr(-104, -180, 208, 16, 5, WOOD) + rr(-104, -6, 208, 8, 3, '#bfae94')
def bigtable(w, cloth=None): return table(w, 74, WOOD, cloth)
def readlamp(col=GREEN): return rr(-14, -6, 28, 6, 3, MUST) + rr(-2, -34, 4, 30, 1, MUST) + p('M-26 -32Q-22 -50 0 -50Q22 -50 26 -32Z', col) + ln('M-23 -35H23', lite(col), 3)
def cards(): return rr(-60, -122, 120, 122, 5, WOOD) + ''.join(rr(-54 + i * 28, -114 + j * 27, 24, 22, 3, PALE) + rr(-48 + i * 28, -108 + j * 27, 12, 6, 1, WHITE) + c(-42 + i * 28, -98 + j * 27, 2.6, DARK) for i in range(4) for j in range(4)) + rr(-66, -128, 132, 9, 3, DARK)
def cushion(col): return p('M-34 -4Q-42 -26 -26 -26H26Q42 -26 34 -4Q0 4 -34 -4Z', col) + ln('M-20 -20L20 -8M20 -20L-20 -8', lite(col), 3)


def fill(pg, seed, n, arts, box, k=(.5, .7), gap=44, off=None, turn=20):
    """빈 바닥에 자잘한 것을 골고루 흩뿌린다. 이미 있는 것 위에는 놓지 않는다"""
    r = random.Random(seed); done = []; x0, y0, x1, y1 = box; i = 0
    for _ in range(n * 30):
        if i == n: break
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if any((x - a) ** 2 + ((y - b) * 1.4) ** 2 < gap ** 2 for a, b in done) or (off and off(x, y)): continue
        done.append((x, y)); pg.floor.append(g(arts[i % len(arts)], round(x), round(y), round(r.uniform(*k), 2), r.randint(-turn, turn))); i += 1


class Yard:
    """앞뒤가 깊은 바닥: 아래에 있는 것일수록 앞에 온다"""
    def __init__(self, pg): self.pg, self.all = pg, []; pg.floor = []
    def put(self, s, x, y, k=1.2, rot=0): self.all.append((y, len(self.all), lambda: self.pg.put(s, x, y, k, rot), (x, y)))
    def on(self, s, x, y, up, k=1): self.all.append((y + .5, len(self.all), lambda: self.pg.put(s, x, y - up, k), None))
    def who(self, s, x, y, k=1.2, up=0, **o): self.all.append((y, len(self.all), lambda: self.pg.friend(s, x, y - up, k, **o), (x, y)))
    def more(self, seed, n, arts, box, gap=92, k=(.9, 1.15), off=None):
        """비어 있는 곳을 찾아 작은 살림살이를 더 놓는다. 뒤에 있는 친구의 얼굴은 피한다"""
        r = random.Random(seed); at = [v[3] for v in self.all if v[3]]; x0, y0, x1, y1 = box; i = 0
        for _ in range(n * 60):
            if i == n: break
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            if (off and off(x, y)) or any(((x - a) / 1.15) ** 2 + ((y - b) * (1 if y < b else .82)) ** 2 < gap ** 2 for a, b in at): continue
            at.append((x, y)); self.put(arts[i % len(arts)], x, y, r.uniform(*k)); i += 1
    def done(self):
        self.pg.items += self.pg.floor
        for _, _, f, _ in sorted(self.all, key=lambda v: v[:2]): f()


def library():
    """이층 도서관: 위층 난간, 벽을 채운 책장, 넓은 책 읽는 마루"""
    pg = Page(WOOD); line = lambda seed, w: [(books(w, seed, 52), 0, 1)]
    F1, F2 = 470, 1010  # 위층 바닥, 아래층 벽 끝
    pg.under(paper('sprig', 0, 0, PW, F1, '#dbe3cb') + rr(0, F1 - 50, PW, 60, 0, '#d3b48c') + paper('stripe', 0, F1 + 34, PW, F2 - F1 - 34, '#eee1c8') + rr(0, F2 - 22, PW, 22, 0, WHITE) + rr(0, F2, PW, PH - F2, 0, '#d9bd96'))
    pg.under(ln(''.join(f'M0 {y}H{PW}' for y in range(F2 + 36, PH, 44)) + ''.join(f'M{(j * 331 + i * 260) % PW} {F2 + 36 + j * 44}v44' for j in range(-1, 15) for i in range(10)), '#cbab81', 3.5))
    # 위층
    up = lambda s, x, k=1.2, y=F1 - 30: pg.put(s, x, y, k)
    for x, sd in ((150, 1), (402, 2), (1010, 3), (1500, 4), (2094, 5), (2346, 6)):
        rows = [line(sd * 10 + i, 178) for i in range(5)]
        if sd in (2, 4, 5): rows[1] = [(books(80, sd * 7, 52), -48, 1), (plant(sd % 5), 14, .62), (jar([CORAL, BLUE, LAV][sd % 3]), 60, .9)]
        if sd in (1, 3, 6): rows[2] = [(globe(), -56, .7), (books(100, sd * 9, 52), 34, 1)]
        up(shelf(200, rows, [WOOD, '#a5715c', WOOD][sd % 3], 68), x, 1.15)
    for x, q in ((706, ''), (1255, g(skyballoon('', CORAL), 34, -120, .32)), (1800, g(cloud(.7), -20, -200))): up(arch(190, 330, inner=q), x, 1, F1 - 50)
    for i, x in enumerate((560, 852, 1140, 1370, 1640, 1955)): up(hanging(44, i), x, 1.15, 0)
    for i, x in enumerate((276, 1880, 2220)): up(pendant(24, [CORAL, MUST, BLUE][i]), x, 1.1, 0)
    up(sofa(170, CORAL), 706, 1.05, F1 - 22); up(plant(5, BLUE), 850, 1.2); up(readdesk(), 1255, 1.1); up(armchair(MUST), 1800, 1.1, F1 - 22); up(ladder(300, 44), 1010, 1); up(ladder(300, 44), 2220, 1); up(cards(), 580, 1.05); up(plant(0), 1372, 1.1); up(bookcart(91), 1645, 1.1); up(lamp(170, GREEN), 1925, 1.05)
    F = lambda s, x, y=F1 - 8, k=1.12, **o: pg.friend(s, x, y, k, **o)
    F(pal(rabbit, wear='shirt', col=BLUE, hold=book(CORAL), hk=.7), 672, F1 - 26); F(pal(sheep, wear='bow', col=LAV, hold=book(GREEN), hk=.7), 752, F1 - 26); F(pal(squirrel, wear='shirt', col=MUST, hold=books(40, 3, 40), hk=.8), 1010, F1 - 150, .95); F(pal(owl, wear='scarf', col=CORAL, hold=openbook(), hk=.9), 1255); F(pal(mouse, 1, wear='shirt', col=GREEN), 1800, F1 - 28); F(pal(cat, wear='scarf', col=BLUE, hold=stack(5, 3), hk=.8), 300); F(pal(dog, wear='shirt', col=CORAL, hold=book(BLUE), hk=.7), 2222, F1 - 120, .95); F(pal(hen, wear=''), 1560); F(pal(frog, wear='scarf', col=MUST), 60); F(pal(penguin, wear='scarf', col=LAV), 2420)
    for x in (208, 624, 1040, 1456, 1872, 2288): pg.put(railing(416), x, F1 + 6, 1)
    pg.put(rr(-PW / 2, -8, PW, 44, 0, WOOD) + ln(f'M{-PW / 2} 4H{PW / 2}', PALE, 5), PW / 2, F1 + 8)
    pg.put(bunting(620, 1, 22), 30, F1 + 40); pg.put(bunting(620, 4, 22), 1840, F1 + 40); pg.put(lights(560, 20), 960, F1 + 42)
    # 아래층 벽
    lo = lambda s, x, k=1.2, y=F2 + 4: pg.put(s, x, y, k)
    for x, sd in ((130, 11), (372, 12), (614, 13), (1530, 14), (1772, 15)):
        rows = [line(sd * 10 + i, 178) for i in range(5)]
        if sd % 2: rows[2] = [(teddy(), -62, .72), (books(76, sd, 52), 0, 1), (plant(sd % 4), 62, .62)]
        else: rows[3] = [(books(90, sd, 52), -42, 1), (gift(LAV), 26, .8), (fishbowl(), 68, .75)]
        lo(shelf(200, rows, ['#a5715c', WOOD][sd % 2], 70), x, 1.17)
    lo(fireplace(), 890, 1.35); lo(wallclock(CORAL), 890, 1.3, F2 - 330); lo(plant(4, BLUE), 800, .8, F2 - 238); lo(jar(MUST), 850, .9, F2 - 238); lo(teddy(), 920, .9, F2 - 238); lo(plant(2), 984, .8, F2 - 238); lo(picture(90, 70, g(fox(), 0, 26, .5), MUST), 760, 1, F2 - 350); lo(picture(70, 90, g(owl(), 0, 32, .55), CORAL), 1014, 1, F2 - 350)
    lo(window(150, 170, cur=LAV), 1250, 1.2, F2 - 270); lo(picture(70, 56, g(boat(), 0, 6, .5), BLUE), 1100, 1.05, F2 - 230); lo(picture(64, 80, g(flower(4, 10), 0, 24, .6), CORAL), 1402, 1.05, F2 - 280); lo(ladder(330, 46), 492, 1); lo(ladder(330, 46), 1650, 1); lo(cards(), 1120, 1.25); lo(plant(3), 1090, .8, F2 - 156); lo(readlamp(CORAL), 1160, 1, F2 - 156)
    lo(stairs(420, 500, 14), 2046, 1.05); lo(shelf(150, [[(boots(GREEN), -30, .8), (boots(CORAL), 34, .8)], [(shoes(BLUE), 0, 1)]], PALE, 56), 2020, 1); lo(coats(), 1938, 1.35)
    F(pal(mouse, wear='shirt', col=CORAL, hold=stack(9, 3), hk=.8), 492, F2 - 150, 1); F(pal(squirrel, wear='apron', col=GREEN, hold=book(MUST), hk=.7), 1650, F2 - 110, 1); F(pal(goat, wear='shirt', col=BLUE, hold=stack(12, 4), hk=.7), 2300, F2 - 262, 1.1)
    # 마루
    Y = Yard(pg); rugs = [(560, 1240, 760, 76, GREEN), (1420, 1330, 560, 70, CORAL), (2060, 1500, 560, 66, BLUE), (420, 1560, 520, 56, MUST)]
    for x, y, w, h, q in rugs: pg.under(g(rug(w, h, q), x, y))
    crumbs = [openbook(CORAL), openbook(BLUE), crayon(CORAL), sheet_(BLUE), book(GREEN), crayon(BLUE), petal(MUST), stack(31, 2), sheet_(CORAL), book(LAV), crayon(GREEN), openbook(GREEN), petal(CORAL), blocks(2), g(star(), 0, 0, .7), stack(32, 3), petal(LEAF), button(CORAL)]
    fill(pg, 3, 130, crumbs, (40, F2 + 40, PW - 40, PH - 16), (.55, .75), 66)
    # 큰 책상과 친구들
    for i, (kd, q, h) in enumerate(((bear, CORAL, ''), (fox, GREEN, ''), (polarbear, BLUE, ''), (pig, MUST, ''))): Y.who(pal(kd, wear='shirt', col=q, hold=openbook(BRIGHT[i + 2]), hk=.9, up=16), 330 + i * 152, 1206, 1.25)
    Y.put(table(690, 74, WOOD, lite(GREEN, .35)), 558, 1262, 1.12)
    for i, (s_, k) in enumerate(((readlamp(CORAL), 1), (stack(41, 3), .9), (openbook(BLUE), 1), (mug(MUST), .85), (stack(42, 4), .85), (readlamp(GREEN), 1), (openbook(MUST), 1), (globe(), .8), (stack(43, 3), .9), (brushes(), .8), (mug(CORAL), .85))): Y.on(s_, 212 + i * 69, 1262, 88, k)
    Y.put(chair(), 190, 1300, 1.25); Y.put(chair(s=-1), 930, 1300, 1.25); Y.put(stool(), 420, 1312, 1.1); Y.put(stool(CORAL), 690, 1312, 1.1)
    Y.put(bookcart(61), 84, 1150, 1.25)
    for i, x in enumerate((222, 400, 548, 700, 860)): Y.put(pots3() if i % 2 else hamper([book(CORAL), book(BLUE), book(MUST)]), x, 1070 + (i % 2) * 6, .8)
    # 안내 책상
    Y.who(pal(goat, wear='bow', col=CORAL, hold=stack(51, 2), hk=.8, up=22), 1190, 1118, 1.25); Y.put(counter(300, PALE), 1190, 1168, 1.0); [Y.on(s_, x, 1168, 92, k) for s_, x, k in ((stack(52, 4), 1070, .9), (readlamp(LAV), 1130, .95), (plant(3), 1306, .75), (jar(CORAL), 1256, .8))]; Y.put(postbox(BLUE), 1006, 1140, 1.1)
    # 이야기 듣는 자리
    Y.put(armchair(CORAL), 1420, 1270, 1.45); Y.who(pal(bear, wear='scarf', col=BLUE, hold=openbook(MUST), hk=1.1), 1420, 1271, 1.35, up=30)
    for i, (kd, q) in enumerate(((rabbit, GREEN), (mouse, LAV), (frog, MUST), (cat, CORAL), (hen, BLUE))): x = 1220 + i * 100; Y.put(cushion(BRIGHT[i + 1]), x, 1396 + (i % 2) * 22, 1.05); Y.who(pal(kd, wear='scarf' if kd is not hen else '', col=q), x, 1390 + (i % 2) * 22, .98)
    Y.put(lamp(170, MUST), 1540, 1262, 1.2); Y.put(plant(5), 1640, 1290, 1.4); Y.put(stack(71, 7), 1330, 1262, 1.1); Y.put(stack(72, 5), 1712, 1390, 1.1)
    # 차 마시는 자리
    Y.who(pal(cow, wear='shirt', col=GREEN, hold=mug(CORAL), hk=.9, up=14), 1870, 1200, 1.22); Y.who(pal(dog, wear='shirt', col=MUST, hold=cupcake(), hk=.9, up=14), 2020, 1200, 1.22); Y.put(table(270, 62, WOOD, lite(CORAL, .4)), 1946, 1246, 1.1); [Y.on(s_, x, 1246, 76, k) for s_, x, k in ((teapot(BLUE), 1880, .85), (cake(), 1960, .8), (mug(LAV), 2030, .8), (plates(), 2076, .7))]; Y.put(chair(), 1786, 1262, 1.2); Y.put(chair(s=-1), 2108, 1262, 1.2)
    # 놀이 자리
    Y.put(tent(LAV), 2060, 1470, 1.65); Y.put(cushion(MUST), 2060, 1474, 1); Y.who(pal(mouse, wear='shirt', col=CORAL, hold=openbook(BLUE), hk=.8), 2060, 1470, .95); Y.who(pal(squirrel, wear='shirt', col=BLUE, hold=blocks(), hk=.5), 1860, 1530, 1.2); Y.who(pal(sheep, wear='bow', col=CORAL, hold=teddy(), hk=.6), 2250, 1520, 1.2); Y.put(blocks(3), 1946, 1556, 1.25); Y.put(toytrain(4), 2090, 1590, 1.25); Y.put(dollhouse(), 2404, 1490, 1.6); Y.put(rocker(), 2400, 1610, 1.25); Y.put(ball(), 2300, 1590, .9); Y.put(shelf(170, [line(81, 148), [(teddy(), -44, .8), (blocks(1), 30, .65)]], CORAL, 66), 2370, 1290, 1.25); Y.put(balloons(5, 1), 2250, 1290, 1.2)
    # 앞줄
    Y.put(sofa(230, GREEN), 420, 1560, 1.3); Y.who(pal(fox, 1, wear='scarf', col=CORAL), 350, 1561, 1.15, up=38); Y.who(pal(rabbit, wear='shirt', col=MUST, hold=openbook(CORAL), hk=.9), 480, 1561, 1.15, up=38); Y.put(table(120, 34, WOOD), 420, 1622, 1.2); Y.on(teapot(MUST), 390, 1622, 48, .75); Y.on(cupcake(), 450, 1622, 48, .9); Y.put(plant(4, BLUE), 220, 1570, 1.5); Y.put(stack(81, 8), 136, 1600, 1.2); Y.put(lamp(170, PINK), 610, 1540, 1.25)
    Y.put(desk(230, 74, '#a5715c'), 830, 1540, 1.25); Y.on(sewless(), 780, 1540, 100, 1); Y.who(pal(penguin, wear='scarf', col=CORAL, hold=stack(83, 3), hk=.8), 1030, 1560, 1.25); Y.put(chess(), 1180, 1590, 1.5); Y.put(bookcart(95), 1430, 1590, 1.3); Y.who(pal(goat, wear='apron', col=MUST, hold=book(CORAL), hk=.7), 1570, 1580, 1.25); Y.put(ladder(90, 40), 1690, 1610, 1.2); Y.put(stack(85, 6), 1300, 1612, 1.2); Y.put(hamper([book(CORAL), book(BLUE), book(MUST)]), 700, 1610, 1.15); Y.put(cat_nap(), 960, 1420, 1.2); Y.put(plant(0), 1090, 1440, 1.3); Y.put(suitcase(MUST), 60, 1440, 1.2); Y.put(umbstand(), 2460, 1140, 1.2); Y.put(plant(2, MUST), 60, 1640, 1.2); Y.put(stack(88, 4), 940, 1640, 1.1); Y.put(easel(g(star(), 0, -90, .55)), 1766, 1640, 1.0)
    small = [stack(101, 6), plant(3, BLUE), hamper([book(CORAL), book(GREEN), book(LAV)]), stool(CORAL), blocks(5), teddy(), plant(0, MUST), stack(102, 4), gift(LAV), cushion(CORAL), suitcase(GREEN), stack(103, 7), plant(1, BLUE), brushes(), drum(MUST), plant(4, LAV), chess(), boxes(), globe(), stack(104, 5), xylo(), cushion(MUST), fishbowl(), shoes(BLUE), plant(2, CORAL), lunch(), stack(105, 3), paints(), trunk(BLUE), umbstand()]
    Y.more(4, 46, small, (40, F2 + 60, PW - 40, PH - 20), 104)
    Y.done(); return pg


def readdesk(): return desk(170, 74, '#a5715c') + g(readlamp(GREEN), -58, -80) + g(stack(17, 4), 54, -80, .9)
def sewless(): return g(readlamp(MUST), -40, 0) + g(stack(82, 5), 30, 0, .9) + g(brushes(), 88, 0, .8)
def cat_nap(): return cushion(BLUE) + p('M-30 -12Q-34 -40 0 -42Q36 -42 34 -12Z', '#9b9a96') + ln('M32 -14Q10 -4 -14 -12', '#7f7e7a', 9) + p('M-44 -34L-40 -56L-26 -46ZM-14 -46L-4 -56L0 -34Z', '#9b9a96') + el(-22, -30, 22, 18, '#9b9a96') + ln('M-34 -30q5 4 10 0M-20 -30q5 4 10 0', INK, 2.6) + el(-22, -24, 3, 2.4, '#c98f86')


# ---------- 항구 ----------
def sailboat(who='', hull=CORAL, sail=WHITE, stripe=BLUE): return rr(-4, -230, 8, 190, 2, DARK) + p('M8 -222Q92 -140 96 -62H8Z', sail) + ''.join(ln(f'M9 {y}H{x}', stripe, 9) for y, x in ((-92, 88), (-116, 80), (-140, 69))) + p('M-10 -206Q-66 -130 -70 -62H-10Z', lite(stripe, .4)) + p('M0 -230L30 -240L0 -250Z', MUST) + who + p('M-104 -44H110Q98 2 66 6H-62Q-94 2 -104 -44Z', hull) + ln('M-96 -30H102', WHITE, 6) + ''.join(c(x, -14, 6, WHITE) + c(x, -14, 3.6, BLUE) for x in (-44, -12, 20, 52))
def trawler(who=''): return rr(18, -132, 74, 88, 5, WHITE) + rr(10, -142, 90, 13, 4, CORAL) + ''.join(rr(x, -118, 24, 26, 4, '#c9dde0') for x in (28, 60)) + rr(34, -180, 18, 40, 3, NAVY) + rr(34, -170, 18, 9, 0, CORAL) + rr(-70, -170, 6, 126, 1, DARK) + ln('M-67 -166L20 -132M-67 -166L-110 -52', '#a59a83', 2.5) + g(bunting(86, 3, 8), -66, -164, 1, 20) + who + p('M-124 -56Q-40 -40 108 -52Q104 -4 84 8H-84Q-112 -10 -124 -56Z', NAVY) + ln('M-116 -40Q-40 -26 104 -36', WHITE, 6) + ''.join(c(x, -10, 9, '#4f646f') + c(x, -10, 5, MUST) for x in (-62, -20, 22))
def gull(fly=1): return (p('M0 0Q-20 -22 -44 -14Q-26 -6 0 8Q26 -6 44 -14Q20 -22 0 0Z', WHITE) + ln('M-44 -14l8 2M44 -14l-8 2', NAVY, 4) + c(0, 2, 6, WHITE)) if fly else (el(0, -20, 24, 14, WHITE) + p('M14 -24L38 -18L16 -12Z', '#b9c3c6') + c(-18, -36, 11, WHITE) + p('M-28 -38L-42 -33L-28 -31Z', '#dca25b') + c(-20, -38, 2.2, INK) + ln('M-4 -6V0M6 -6V0', '#dca25b', 3.5))
def tower(): return p('M-44 0L-28 -210H28L44 0Z', WHITE) + ''.join(p(f'M{-44 + 16 * (y0 / 210):.1f} {-y0}H{44 - 16 * (y0 / 210):.1f}L{44 - 16 * ((y0 + 36) / 210):.1f} {-y0 - 36}H{-44 + 16 * ((y0 + 36) / 210):.1f}Z', CORAL) for y0 in (30, 100, 170)) + rr(-40, -220, 80, 12, 3, DARK) + rr(-22, -262, 44, 42, 3, '#f5e3a8') + ln('M-8 -262v42M8 -262v42', DARK, 3) + p('M-30 -260Q0 -302 30 -260Z', CORAL) + p('M-11 0V-26Q-11 -36 0 -36Q11 -36 11 -26V0Z', BLUE) + ''.join(rr(-6, y, 12, 16, 5, '#c9dde0') for y in (-90, -156))
def buoy(col=CORAL): return p('M-22 0L-12 -40H12L22 0Z', col) + rr(-17, -26, 34, 10, 0, WHITE) + rr(-3, -58, 6, 20, 1, DARK) + c(0, -60, 7, MUST) + el(0, 1, 32, 6, '#cfe3e6')
def anchor(): return c(0, -88, 9, 'none', f'stroke="{NAVY}" stroke-width="7"') + ln('M0 -78V-6M-20 -64H20M-38 -30Q-34 -4 0 -4Q34 -4 38 -30', NAVY, 9) + p('M-48 -24L-38 -44L-26 -26ZM48 -24L38 -44L26 -26Z', NAVY)
def ring(): return c(0, -30, 23, 'none', 'stroke="#fbf7ee" stroke-width="14"') + ''.join(g(ln('M-5 -23Q0 -25 5 -23', CORAL, 14, ), 0, -30, 1, a) for a in (0, 90, 180, 270))
def netrack(): return ln('M-70 0V-104M70 0V-104M-78 -100H78', DARK, 7) + p('M-66 -98H66Q58 -34 30 -40Q6 -10 -20 -38Q-54 -26 -66 -98Z', '#c9c0a4', 'fill-opacity=".5"') + ln(''.join(f'M{x} -98L{x * .7 - 8:.0f} -42M{x} -98L{x * .7 + 10:.0f} -42' for x in range(-56, 60, 16)) + 'M-62 -80H62M-56 -62H56', '#a79c7e', 2) + ''.join(c(x, -98, 7, q) for x, q in ((-48, CORAL), (-16, MUST), (16, CORAL), (48, MUST)))
def trap(): return p('M-44 0V-24Q-44 -48 0 -48Q44 -48 44 -24V0Z', PALE) + ln('M-30 0V-42M-10 0V-47M10 0V-47M30 0V-42M-44 -14H44M-42 -30H42', DARK, 3.5)
def parasol(col=CORAL): return rr(-3, -150, 6, 150, 2, DARK) + p('M-84 -112Q-70 -170 0 -172Q70 -170 84 -112Q70 -122 56 -112Q42 -122 28 -112Q14 -122 0 -112Q-14 -122 -28 -112Q-42 -122 -56 -112Q-70 -122 -84 -112Z', col) + p('M-28 -112Q-26 -158 0 -172Q26 -158 28 -112Q14 -122 0 -112Q-14 -122 -28 -112Z', WHITE) + p('M-84 -112Q-70 -170 0 -172Q-52 -156 -56 -112Q-70 -122 -84 -112ZM84 -112Q70 -170 0 -172Q52 -156 56 -112Q70 -122 84 -112Z', lite(col, .35))
def cafe(col=CORAL): return rr(-3, -52, 6, 50, 1, DARK) + rr(-22, -5, 44, 6, 3, DARK) + el(0, -54, 48, 11, WHITE) + el(0, -56, 48, 10, lite(col, .4))
def fishes(): return crate(lambda: g(fish(BLUE, NAVY), 0, 0, 1, -60), 5, PALE, .62)
def bucket(fill='', col=BLUE): return fill + p('M-22 -36H22L17 0H-17Z', col) + ln('M-22 -36Q0 -62 22 -36', '#8d9a9c', 3) + ln('M-20 -26H20', lite(col), 4)
def bollard(): return rr(-12, -34, 24, 34, 4, NAVY) + rr(-17, -40, 34, 12, 6, NAVY) + ln('M-14 -16Q0 -8 14 -16M-14 -9Q0 -1 14 -9', PALE, 5)
def coil(): return el(0, -5, 32, 10, PALE) + el(0, -12, 28, 9, deep(PALE)) + el(0, -18, 24, 8, PALE) + el(0, -19, 11, 4, deep(PALE, .7)) + ln('M28 -4Q44 -8 50 0', PALE, 6)
def sandy(): return p('M-40 0L-34 -30H34L40 0Z', '#e3c98f') + ''.join(rr(x - 10, -54, 20, 30, 2, '#ecd9ac') + p(f'M{x - 13} -54L{x} -72L{x + 13} -54Z', '#dcc48c') for x in (-28, 28)) + rr(-12, -66, 24, 40, 2, '#ecd9ac') + p('M-16 -66L0 -86L16 -66Z', '#dcc48c') + p('M0 -86V-104L18 -97L0 -90Z', CORAL) + p('M-8 0V-12Q0 -22 8 -12V0Z', '#c9a96e')
def angler(who): return who + ln('M22 -34L70 -104Q78 -60 76 -6', DARK, 3.5)
def flowercart(): return g(''.join(g(flower(i % 5, 34), -54 + i * 18, -54 - (i % 2) * 8, .72) for i in range(7))) + cart([], GREEN) + rr(-70, -128, 5, 74, 1, DARK) + rr(65, -128, 5, 74, 1, DARK) + ''.join(p(f'M{-78 + i * 26} -134h26v18a13 11 0 0 1 -26 0Z', [PINK, WHITE][i % 2]) for i in range(6))
def steps_(w): return ''.join(rr(-w / 2, -14 * (i + 1), w, 14, 1, ['#d3cdbf', '#c5bfb0'][i % 2]) for i in range(4))


def harbor():
    """바닷가 항구: 등대와 돛단배, 나무 다리, 줄무늬 가게들, 모래밭"""
    pg = Page('#d5e6e6'); r = random.Random(2)
    SEA = 330
    pg.under(''.join(g(cloud(k), x, y) for x, y, k in ((240, 80, 1.5), (640, 140, 1), (980, 70, 1.4), (1500, 120, 1.2), (1890, 60, 1.6), (2300, 130, 1.1))))
    pg.under(p(f'M0 {SEA + 10}V250Q180 170 420 238Q560 280 640 {SEA + 10}Z', '#b5cba9') + p(f'M900 {SEA + 10}Q1000 250 1180 270Q1500 150 1800 210Q2200 110 2496 190V{SEA + 10}Z', '#bdd0b0') + p(f'M0 {SEA + 10}V290Q200 230 480 {SEA + 10}Z', '#a3bd97') + rr(0, SEA, PW, 760, 0, '#a5cad1') + p(f'M0 520Q400 490 900 530T1800 510V1000H0Z', '#97c0c9') + p('M0 760Q500 720 1000 770T1700 760V1100H0Z', '#8cb7c2'))
    pg.under(''.join(ln(f'M{x} {y}q{w / 4} -9 {w / 2} 0t{w / 2} 0', '#c5dfe3', 4) for x, y, w in ((r.randint(0, 1560), r.randint(SEA + 14, 1010), r.randint(40, 90)) for _ in range(110))))
    # 뭍: 오른쪽 마을 길, 앞쪽 돌바닥, 왼쪽 아래 모래밭
    pg.under(p(f'M1330 {SEA + 40}Q1290 560 1330 700Q1340 900 1230 1010Q900 1050 620 1060Q500 1070 470 1130V{PH}H{PW}V300Q1800 330 1330 {SEA + 40}Z', '#b9ad97') + p(f'M1352 {SEA + 26}Q1312 560 1352 690Q1362 884 1246 986Q900 1026 640 1036Q520 1046 492 1110V{PH}H{PW}V290Q1800 310 1352 {SEA + 26}Z', '#e0d3b9'))
    pg.under(p(f'M0 1130Q160 1060 330 1090Q520 1130 640 1290Q720 1480 660 {PH}H0Z', '#ecdcb4') + p('M0 1130Q160 1060 330 1090Q520 1130 640 1290', 'none', 'stroke="#d5e8ea" stroke-width="12"') + p('M0 1130Q160 1060 330 1090L492 1110L470 1130Q300 1060 0 1096Z', '#cfe3e6'))
    def stony(x, y): return not (x > 1370 + max(0, (y - 700)) * -.1 and y > 380 or y > 1070 and x > 760)
    for _ in range(420):
        x, y = r.uniform(520, PW), r.uniform(360, PH)
        if not stony(x, y): pg.under(rr(round(x), round(y), r.randint(26, 52), r.randint(13, 20), 8, r.choice(['#d6c8ab', '#d9ccb1', '#e8dcc5'])))
    B = lambda s, x, y, k=1.2, rot=0: pg.put(s, x, y, k, rot)
    B(tower(), 190, 268, .84); B(cottage('#efe3cb', BLUE, CORAL), 330, 262, .62); B(tree(0, 0, 1, GREEN, LEAF), 90, 270, .55); B(tree(0, 0, 1, GREEN, LEAF), 420, 280, .5); B(fir(0, 0, 1, '#8fae92'), 52, 276, .5)
    for i, x in enumerate(range(1200, 2480, 118)): B(cottage(['#efe3cb', '#f0dcc6', '#e6dcc6', '#e4e4d3'][i % 4], [CORAL, BLUE, '#b98f72', LAV, '#a9b58c'][i % 5], [BLUE, CORAL, MUST, GREEN][i % 4], i), x, 300 - (i * 37) % 38, .74 + (i % 3) * .06)
    for i, x in enumerate(range(1140, 2490, 104)): B(tree(0, 0, 1, *[(GREEN, LEAF), ('#a3b98d', GREEN)][i % 2]) if i % 3 else fir(0, 0, 1, '#8fae92'), x, 318 + (i * 23) % 16, .5 + (i % 2) * .1)
    B(skyballoon(g(rabbit(), 0, 0), CORAL), 760, 262, .95); B(skyballoon(g(bear(), 0, 0), BLUE), 1080, 200, .7); B(kite(MUST), 1330, 90, 1, 14); B(kite(LAV), 560, 120, .8, -10)
    for x, y, k in ((420, 90, .8), (520, 190, .6), (900, 120, .7), (1210, 170, .6), (1680, 60, .8), (2120, 110, .7), (80, 60, .7)): B(gull(), x, y, k)
    # 바다: 먼 것부터
    for s_, x, y, k in ((sailboat(hull=BLUE, stripe=CORAL), 560, 410, .5), (sailboat(hull=GREEN, stripe=MUST), 980, 400, .46), (buoy(), 760, 430, .6), (trawler(), 270, 450, .62), (sailboat(hull=CORAL, stripe=GREEN), 1180, 480, .62)): B(s_, x, y, k)
    B(whale(), 730, 520, 1.3); B(buoy(BLUE), 430, 540, .8)
    def boatman(s_, x, y, k, fx, fy, fk): B(s_, x, y, k); pg.faces.append((x + (fx - 34 * fk) * k, y + (fy - 104 * fk) * k, x + (fx + 34 * fk) * k, y + (fy - 42 * fk) * k))
    boatman(sailboat(g(pal(penguin, wear='scarf', col=CORAL), 40, -32, .72), BLUE, WHITE, CORAL), 960, 690, 1.05, 40, -32, .72)
    boatman(rowboat(pal(bear, wear='shirt', col=BLUE, hat='straw', hatcol=CORAL)), 500, 650, 1.05, -14, -10, .9); boatman(rowboat(pal(cat, wear='scarf', col=MUST), GREEN), 1190, 640, .95, -14, -10, .9)
    boatman(trawler(g(pal(dog, wear='shirt', col=CORAL, hat='cap', hatcol=NAVY), -24, -40, .8)), 220, 740, 1.2, -24, -40, .8)
    B(seal(), 690, 800, .85); pg.faces.append((655, 700, 725, 770)); B(buoy(MUST), 760, 640, .9); B(turtle(), 400, 800, 1); B(jelly(), 1120, 820, .7); B(octopus(), 90, 900, 1)
    for x, y, q in ((610, 720, CORAL), (840, 860, BLUE), (330, 900, MUST), (1090, 900, LAV)): B(fish(q, deep(q, .7)), x, y, .7, -8)
    # 나무 다리
    pier = ''.join(rr(x, 6, 13, 66, 2, DARK) for x in range(-300, 300, 74)) + rr(-316, -70, 632, 80, 3, WOOD) + ln(''.join(f'M{x} -68V8' for x in range(-296, 310, 22)), deep(WOOD), 3) + rr(-320, 6, 640, 9, 2, DARK)
    B(pier, 610, 1000, 1.05); B(rr(-46, -10, 92, 160, 0, WOOD) + ln(''.join(f'M-46 {y}H46' for y in range(8, 150, 20)), deep(WOOD), 3), 690, 990, 1.05)
    P = lambda s_, x, y=968, k=1.15: pg.friend(s_, x, y, k)
    B(barrel_(), 330, 950, 1.2); B(barrel_(), 392, 962, 1.1); B(bollard(), 300, 1000, 1.05); P(angler(pal(fox, wear='shirt', col=BLUE, hat='straw', hatcol=CORAL)), 470); P(angler(pal(frog, wear='scarf', col=CORAL)), 596); B(bucket(g(fish(CORAL, DARK), 0, -40, .6, -60)), 540, 996, .95); B(netrack(), 790, 950, 1.05); B(coil(), 720, 1000, .9); P(pal(mouse, wear='shirt', col=MUST, hold=fish(BLUE, NAVY), hk=.7), 880, 988); B(gull(0), 790, 1000, .9); B(ring(), 660, 952, .9); B(gull(0), 392, 886, .8)
    # 마을 길
    Y = Yard(pg); a = apple
    goods = [([(crate(apple, 5), -34, .6), (crate(carrot, 5), 36, .6)], g(apple(), 0, -29, .4)), ([(fishes(), -34, .62), (fishes(), 36, .62)], g(fish(BLUE, NAVY), 0, -29, .5)), ([(hamper([loaf(), bun(), loaf()]), -46, .62), (cake(), 4, .5), (loaf(), 48, .75)], g(loaf(), 0, -18, .7)), ([(plant(3), -52, .55), (plant(4), -18, .55), (plant(0), 18, .5), (plant(3, BLUE), 52, .55)], g(flower(0, 6), 0, -26, .5)), ([(crate(cheese, 4), -34, .6), (jar(MUST), 14, .8), (jar(CORAL), 44, .8)], g(cheese(), 0, -30, .5)), ([(crate(strawberry, 5), -34, .6), (crate(corn, 5), 36, .6)], g(strawberry(), 0, -29, .4))]
    stalls = [(1490, 610, CORAL, 0, bear), (1740, 590, BLUE, 1, cat), (1990, 610, MUST, 2, pig), (2250, 590, GREEN, 3, rabbit), (1560, 900, LAV, 4, mouse), (2330, 890, CORAL, 5, cow)]
    for i, (x, y, q, gd, kd) in enumerate(stalls):
        row, sign = goods[gd]; Y.put(booth(q, [], sign), x, y, 1.25); Y.who(pal(kd, wear='apron', col=BRIGHT[(i + 3) % 8]), x, y + .2, 1.02, up=62); [Y.on(s_, x + dx * 1.25, y, 76, k * 1.25) for s_, dx, k in row]
        front = rr(-90, -60, 180, 60, 5, WOOD) + ln('M-88 -40H88M-88 -20H88', deep(WOOD), 3) + rr(-94, -65, 188, 10, 3, PALE) + rr(-34, -44, 68, 30, 5, WHITE) + sign; Y.all.append((y + .3, len(Y.all), lambda f=front, x=x, y=y: pg.put(f, x, y, 1.25), None))
    for i, (x, y, k, q) in enumerate(((1360, 560, 1.1, 5), (1620, 640, 1.1, 3), (1866, 640, 1.2, 4), (2120, 650, 1.2, 0), (2420, 640, 1.3, 5), (2440, 940, 1.2, 4))): Y.put(plant(q, BRIGHT[i]), x, y, k)
    Y.who(pal(sheep, wear='scarf', col=BLUE, hold=hamper([a(), a(), a()]), hk=.6), 1560, 742, 1.1); Y.who(pal(squirrel, wear='shirt', col=GREEN, hold=loaf(), hk=.7), 1860, 740, 1.15); Y.who(pal(goat, wear='shirt', col=CORAL, hat='straw', hatcol=BLUE, hold=g(flower(1, 24), 0, 8), hk=.8), 2060, 760, 1.15); Y.who(pal(polarbear, wear='scarf', col=CORAL, hold=cupcake(), hk=.9), 2400, 742, 1.15); Y.put(crate(apple), 1420, 660, 1.05); Y.put(sack(), 1500, 690, 1); Y.put(fishes(), 1746, 668, 1.05); Y.put(hamper([loaf(), loaf(), loaf()]), 1990, 676, 1.05); Y.put(bucket(g(flower(0, 30), -8, -34, .7) + g(flower(1, 30), 8, -34, .7)), 2216, 668, 1.05); Y.put(bucket(g(flower(2, 30), -8, -34, .7) + g(flower(3, 30), 8, -34, .7), CORAL), 2286, 674, 1.05)
    Y.put(fountain(), 1950, 912, 1.5); Y.put(gull(0), 1890, 936, .9); Y.put(bench(), 1790, 830, 1.15); Y.who(pal(owl, wear='scarf', col=MUST, hold=openbook(CORAL), hk=.8), 1790, 831, 1.02, up=24); Y.put(bench(GREEN), 2150, 830, 1.15); Y.who(pal(hen), 2140, 836, 1, up=24); Y.put(lampost(), 1690, 812, 1.15); Y.put(lampost(), 2206, 780, 1.0)
    Y.put(flowercart(), 1400, 1040, 1.3); Y.who(pal(rabbit, wear='apron', col=CORAL, hat='straw', hatcol=GREEN), 1530, 1050, 1.2); Y.put(bike(), 1720, 1040, 1.3); Y.put(crate(corn), 1450, 930, 1); Y.put(jugs(), 1660, 930, 1); Y.put(crate(pumpkin, 4, WOOD, .5), 2420, 980, 1.1); Y.put(sack(), 2300, 976, 1.05)
    # 앞쪽 부두
    Y.put(anchor(), 1130, 1110, 1.25); Y.put(bollard(), 830, 1090, 1.3); Y.put(coil(), 910, 1110, 1.2); Y.put(bollard(), 1250, 1080, 1.3); Y.put(trap(), 1010, 1100, 1.15); Y.put(trap(), 1050, 1130, 1.15); Y.put(ring(), 760, 1130, 1.1); Y.put(fishes(), 1190, 1200, 1.15); Y.who(pal(penguin, wear='scarf', col=MUST, hold=fish(CORAL, DARK), hk=.8), 1100, 1220, 1.25); Y.who(pal(dog, wear='apron', col=BLUE, hold=coil(), hk=.7), 860, 1210, 1.25); Y.put(netrack(), 980, 1176, 1.1); Y.put(barrel_(), 1260, 1190, 1.4); Y.put(barrel_(), 1320, 1210, 1.3)
    for x, y, q, (k1, c1), (k2_, c2) in ((1580, 1290, CORAL, (fox, GREEN), (bear, MUST)), (1960, 1230, BLUE, (cat, CORAL), (frog, LAV)), (2310, 1270, MUST, (pig, BLUE), (mouse, CORAL))):
        Y.put(parasol(q), x, y - 8, 1.6); Y.put(chair(), x - 112, y - 2, 1.05); Y.put(chair(s=-1), x + 112, y - 2, 1.05); Y.who(pal(k1, wear='shirt', col=c1, hold=mug(CORAL), hk=.8, up=8), x - 92, y, 1.15); Y.who(pal(k2_, wear='shirt', col=c2, hold=cupcake(), hk=.9, up=8), x + 92, y, 1.15); Y.put(cafe(q), x, y + 20, 1.25); [Y.on(s_, x + dx, y + 20, 70, k) for s_, dx, k in ((teapot(BRIGHT[(x // 7) % 8]), -22, .6), (cupcake(MUST), 24, .75))]
    Y.put(cart([g(crate(apple), 0, -54, .95), g(crate(cabbage), 0, -92, .8)]), 1420, 1440, 1.35); Y.who(pal(goat, wear='shirt', col=NAVY, hat='cap', hatcol=CORAL), 1600, 1450, 1.25); Y.put(easel(g(sailboat(), 0, -62, .28)), 1800, 1450, 1.25); Y.who(pal(squirrel, wear='apron', col=LAV, hat='beret', hatcol=CORAL, hold=brushes(), hk=.6), 1920, 1460, 1.25); Y.put(paints(), 1850, 1500, 1); Y.put(balloons(5, 2), 2130, 1440, 1.5); Y.who(pal(bear, wear='bow', col=CORAL), 2090, 1470, 1.3); Y.who(pal(rabbit, wear='shirt', col=MUST), 2210, 1480, 1.1); Y.put(pots3(), 2400, 1440, 1.3); Y.put(suitcase(CORAL), 2290, 1530, 1.2); Y.put(suitcase(BLUE), 2360, 1550, 1.1); Y.who(pal(sheep, wear='shirt', col=BLUE, hat='straw', hatcol=CORAL), 2420, 1610, 1.25)
    Y.put(signpost(), 1220, 1400, 1.3); Y.put(crate(strawberry), 1100, 1400, 1.2); Y.put(sack(), 1010, 1410, 1.2); Y.put(sack(MUST), 950, 1430, 1.1); Y.who(pal(cow, wear='apron', col=GREEN, hold=crate(carrot, 4), hk=.5), 1090, 1520, 1.3); Y.put(trunk(), 860, 1420, 1.2); Y.put(guitarist(), 1290, 1580, 1.25); pg.faces.append((1250, 1450, 1330, 1540)); Y.put(trunk(BLUE), 1440, 1590, 1.05); Y.put(barrow([g(flower(i % 5, 20), -26 + i * 14, -44, .7) for i in range(5)]), 1690, 1600, 1.35); Y.put(drum(), 1190, 1600, 1.1); Y.put(rowboat('', MUST), 890, 1560, 1.2); Y.put(paints(), 790, 1610, 1.1); Y.put(bucket('', CORAL), 990, 1610, 1.1); Y.put(plant(5, BLUE), 1980, 1630, 1.3); Y.put(crate(pumpkin, 4, PALE, .5), 2130, 1620, 1.15); Y.put(kegs(), 1830, 1630, 1.1)
    # 모래밭
    Y.put(parasol(CORAL), 170, 1330, 1.55); Y.put(mat(190, 50, BLUE), 180, 1370, 1.2); Y.who(pal(pig, 1, wear='shirt', col=CORAL, hat='straw', hatcol=BLUE), 150, 1356, 1.1); Y.who(pal(polarbear, wear='scarf', col=GREEN, hold=mug(MUST), hk=.8), 250, 1352, 1.05); Y.put(sandy(), 420, 1330, 1.35); Y.who(pal(rabbit, wear='shirt', col=BLUE, hold=bucket(), hk=.7), 520, 1340, 1.15); Y.who(pal(mouse, wear='shirt', col=CORAL), 330, 1290, 1.05); Y.put(crab(), 90, 1200, .7); Y.put(ball(), 300, 1450, .9); Y.put(seastar(), 400, 1200, .5); Y.put(rowboat('', GREEN), 420, 1520, 1.25); Y.put(ring(), 100, 1500, 1.1); Y.put(lunchmat(), 220, 1620, 1.25); Y.who(pal(frog, wear='scarf', col=BLUE, hold=lunch(), hk=.8), 120, 1600, 1.15); Y.who(pal(cat, wear='shirt', col=MUST, hat='straw', hatcol=GREEN), 330, 1600, 1.15); Y.put(crab(), 520, 1420, .65); Y.put(rock(0), 560, 1230, 1.1); Y.put(rock(1), 620, 1420, 1.2); Y.put(rock(2), 40, 1170, 1); Y.put(kegs(), 600, 1610, 1)
    small = [crate(apple), plant(3, BLUE), sack(), bucket(g(flower(0, 30), -8, -34, .7) + g(flower(4, 30), 8, -34, .7)), coil(), hamper([apple(), loaf(), apple()]), trap(), plant(4, MUST), jugs(), fishes(), suitcase(GREEN), gift(CORAL), crate(cabbage, 4, PALE, .5), ring(), plant(0, LAV), kegs(), bollard(), boxes(), crate(corn), plant(2, CORAL), bucket(g(fish(CORAL, DARK), 0, -40, .6, -60), CORAL), gull(0), stool(), crate(grapes, 5), plant(1, BLUE), hamper([bun(), loaf(), bun()]), trunk(BLUE)]
    Y.more(8, 34, small, (790, 1190, PW - 40, PH - 16), 100, off=lambda x, y: x < 760 + (y - 1190) * .02); Y.more(9, 12, small[1::2], (1400, 500, PW - 40, 1120), 96, (.8, 1))
    Y.more(10, 12, [bucket('', MUST), ball(), rock(1), sandy(), ring(), crab(), bucket('', BLUE), boots(CORAL), lunch(), gull(0)], (40, 1230, 600, PH - 16), 92, (.75, 1))
    fill(pg, 5, 44, [seastar(), g(rock(1), 0, 0, .6), petal(MUST), c(0, 0, 9, WHITE), tuft(0, 0, '#b9b27f'), g(rock(0), 0, 0, .5), seastar(), c(0, 0, 7, PINK)], (10, 1180, 600, PH - 10), (.3, .42), 62)
    fill(pg, 6, 110, [petal(LEAF), petal(CORAL), g(gull(0), 0, 0, 1), petal(MUST), c(0, 0, 8, WHITE), sheet_(BLUE), petal(GREEN), g(rock(1), 0, 0, .6), petal(PINK)], (760, 1140, PW - 30, PH - 10), (.7, .9), 70, turn=14)
    fill(pg, 7, 40, [petal(LEAF), petal(CORAL), petal(MUST), c(0, 0, 8, WHITE), petal(PINK)], (1400, 640, PW - 30, 1080), (.8, 1), 80)
    Y.done()
    for x, y, w, q in ((1380, 372, 380, 0), (1770, 372, 360, 3), (2140, 372, 340, 5)): pg.put(bunting(w, q, 24), x, y)
    return pg


def lampost(): return rr(-5, -170, 10, 170, 2, NAVY) + rr(-14, -8, 28, 9, 3, NAVY) + p('M-14 -204H14L10 -172H-10Z', '#f5e3a8') + p('M-20 -203L0 -224L20 -203Z', NAVY) + g(plant(3), -24, -96, .5) + g(plant(3), 24, -96, .5) + ln('M-24 -112Q-24 -130 -4 -132M24 -112Q24 -130 4 -132', NAVY, 4)
def jugs(): return ''.join(g(p('M-14 -44H14Q24 -28 20 0H-20Q-24 -28 -14 -44Z', q) + rr(-11, -54, 22, 12, 3, deep(q)) + ln('M-20 -18H20', lite(q), 4), x, y) for x, y, q in ((-26, 0, CORAL), (24, 0, BLUE), (0, 10, MUST)))
def kegs(): return g(barrel_(), -30, 0) + g(barrel_(), 30, 0) + g(barrel_(), 0, -56, .95)
def guitarist(): return pal(fox, wear='shirt', col=MUST, hat='straw', hatcol=CORAL) + g(guitar(), 26, -8, .62, 52) + el(-14, -30, 9, 8, '#c98a5e') + el(38, -52, 9, 8, '#c98a5e')
def lunchmat(): return mat(170, 40, MUST) + g(lunch(), -30, -10, .8) + g(hamper([loaf(), apple(), loaf()]), 36, -10, .7)


PLACES = dict(house=house, library=library, harbor=harbor)
