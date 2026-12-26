"""숨은그림의 큰 그림: 바깥 열다섯 곳."""
from places import *  # noqa: F403

GRASS, FIELD = '#b4c79f', '#c3d1a8'
flowers = lambda i, col=BLUE: bucket(''.join(g(flower((i + j) % 5, 30), -14 + j * 14, -34, .7) for j in range(3)), col)
MEADOW = [g(flower(0, 0), 0, 0, .45), petal(LEAF), g(clover(), 0, 0, .5), g(flower(3, 0), 0, 0, .45), c(0, 0, 7, WHITE), tuft(0, 0, LEAF), petal(MUST), g(flower(2, 0), 0, 0, .45), g(rock(1), 0, 0, .45)]


def winter():
    """눈 마을 축제: 회전목마와 얼음 연못, 눈 덮인 가게"""
    F = 560; pg = land('#c5d2db', '#eceee9', F, [(300, 120, 1.4), (1200, 80, 1.6), (2100, 130, 1.5)], [(430, 90, '#d5dee0'), (490, 60, '#e0e6e4')]); W = pg.put; C = Cast(21, hats=.3); r = random.Random(21)
    pg.under(''.join(el(r.randint(0, PW), r.randint(F + 20, PH), r.randint(50, 130), r.randint(8, 18), r.choice(['#dfe5e4', '#f7f6f1'])) for _ in range(120)))
    for i in range(14): W(snowtree(i), 60 + i * 184, 500 + (i * 41) % 30, .95 + (i % 3) * .12)
    for i, x in enumerate((110, 330, 545, 760, 1760, 1975, 2190, 2400)): w = 170 + (i % 2) * 24; h = 230 + (i * 47) % 60; W(townhouse(w, h, ['#efe3cb', '#e6d3c0', '#dfe0d2', '#ecdccf'][i % 4], [CORAL, BLUE, LAV, '#b98f72'][i % 4], i, timber=i % 2) + p(f'M{-w / 2 - 16} {-h + 12}L0 {-h - w * .52 - 8:.0f}L{w / 2 + 16} {-h + 12}q-14 12 -24 -8L0 {-h - w * .52 + 26:.0f}L{-w / 2 + 8} {-h + 4}q-10 20 -24 8Z', SNOW), x, F + 14 + (i % 2) * 8, 1.08)
    for x, w in ((0, 640), (640, 610), (1250, 610), (1860, 640)): W(lights(w, 40), x, 250)
    Y = Yard(pg); pg.under(el(1250, 890, 420, 90, '#d8dfe0'))
    Y.put(carousel([(-108, -16, C(kind=rabbit, wear='scarf', hat=''), WHITE), (-36, -4, C(kind=mouse, wear='scarf', hat=''), PINK), (38, -4, C(kind=pig, wear='scarf', hat=''), MINT), (110, -16, C(kind=dog, wear='scarf', hat=''), '#d9b48a')]), 1250, 900, 1.75); [face(pg, 1250 + x * 1.75, 900 + (y - 34) * 1.75, 1.26) for x, y in ((-108, -16), (-36, -4), (38, -4), (110, -16))]
    G = [([(tiers(), -44, .5), (cake(), 14, .5), (cupcake(), 60, .8)], g(cupcake(), 0, -16, .7)), ([(jar(CORAL), -56, .8), (jar(MUST), -22, .8), (teapot(BLUE), 24, .7), (mug(CORAL), 64, .8)], g(mug(CORAL), 0, -16, .8)), ([(teddy(), -50, .6), (drum(BLUE), -4, .55), (teddy('#b9b4ac'), 48, .6)], g(teddy(), 0, -14, .4)), ([(g(scarfhat(), 0, -26), -50, .7), (folded(), 6, .7), (g(scarfhat(), 0, -26), 56, .7)], g(star(), 0, -29, .5)), ([(loaf(), -52, .8), (hamper([bun(), loaf(), bun()]), 6, .6), (loaf(), 60, .8)], g(loaf(), 0, -17, .7))]
    for i, (x, y, q) in enumerate(((180, 800, CORAL), (470, 830, GREEN), (1990, 820, BLUE), (2290, 800, MUST), (2360, 1180, LAV))): stall(Y, C, x, y, q, *G[i], kind=[bear, goat, squirrel, sheep, cow][i], top=g(snowcap(196), 0, -166))
    pg.under(el(620, 1240, 430, 150, '#f8f7f3') + el(620, 1240, 400, 130, '#bcd5dc') + ln('M330 1230q60 -20 130 0M560 1300q80 -24 160 4M640 1180q60 -16 120 6M820 1260q40 -12 80 2M420 1290q30 -10 70 4', '#e3eff1', 6))
    for x, y, k_, h in ((440, 1220, penguin, ''), (640, 1200, fox, ''), (800, 1270, polarbear, ''), (560, 1330, cat, '')): Y.who(C(h, kind=k_, wear='scarf', hat='cap'), x, y, 1.25); Y.put(ln('M-30 4H-6M8 4H32', STEEL, 5), x, y + 1, 1.1)
    Y.put(stovepot(), 1100, 1180, 1.8); Y.who(C('', kind=bear, wear='apron', hat='chef'), 1240, 1180, 1.32); Y.who(C(mug(CORAL), .9, kind=frog, hat='cap'), 980, 1200, 1.22)
    bench_(Y, C, 1720, 1190, 560, [dict(hold=gift(CORAL), hk=.6, kind=rabbit, hat='cap'), dict(hold=g(star(), 0, -26), hk=.8, kind=owl, hat='cap'), dict(hold=cookie(1), hk=1, kind=mouse, hat='cap')], [(gift(BLUE), .8), (tray(cookie(1)), .85), (teapot(CORAL), .8), (cupcake(MINT), 1), (gift(MUST), .8)], WOOD, lite(CORAL, .4))
    for x, y, k in ((1380, 1420, 1.7), (980, 1500, 1.5), (180, 1480, 1.7), (2060, 1430, 1.5)): Y.put(snowpal(), x, y, k)
    for x, y, k_, h, kk in ((1500, 1440, squirrel, snowball(3), .6), (1260, 1460, dog, '', 1), (330, 1500, sheep, snowball(3), .6), (2200, 1450, pig, '', 1), (820, 1540, goat, lantern_(), .9)): Y.who(C(h, kk, kind=k_, wear='scarf', hat='cap'), x, y, 1.27)
    Y.put(sled(), 1700, 1470, 1.9); Y.who(C('', kind=mouse, wear='shirt', hat='cap'), 1690, 1471, 1.15, up=34); Y.put(sled(BLUE), 560, 1560, 1.8); Y.who(C(gift(MUST), .6, kind=rabbit, wear='shirt', hat=''), 545, 1561, 1.15, up=32); [Y.put(snowtree(i), x, y, k) for i, (x, y, k) in enumerate(((60, 1080, 1.5), (1880, 1080, 1.2), (2440, 1500, 1.7), (720, 1010, 1.2), (1560, 1030, 1.1), (60, 1640, 1.4)))]
    small = [snowtree(0), snowball(), gift(CORAL), logs(), crate(apple), sled(), lampost_(), gift(BLUE, MUST), snowtree(1), hamper([apple(), loaf(), apple()]), snowpal(), kegs(), gift(GREEN), bench(), crate(lambda: g(star(), 0, 0, .7), 5), snowball(3), sack(), drum(CORAL), boots(BLUE), gift(MUST, CORAL), stovepot(), jugs(), barrel_(), sled(GREEN)]
    pond = lambda x, y: ((x - 620) / 440) ** 2 + ((y - 1240) / 160) ** 2 < 1 or (y < 930 and 900 < x < 1600)
    Y.stuff(27, small, (40, F + 100, PW - 40, PH - 16), pond); fill(pg, 28, 120, [g(snowflake(), 0, 0, .34), petal('#cfdadb'), c(0, 0, 9, '#ffffff'), g(leafy(), 0, 0, .7), g(star(), 0, 0, .4), c(0, 0, 6, CORAL)], (30, F + 50, PW - 30, PH - 10), (.7, 1), 78, off=pond); Y.done()
    r = random.Random(5); pg.put(''.join(c(r.randint(0, PW), r.randint(0, 520), r.choice([3, 4, 5]), '#ffffff') for _ in range(130)), 0, 0); return pg
def snowpal(): return c(0, -26, 28, SNOW) + c(0, -72, 21, SNOW) + el(0, -8, 26, 7, '#dfe5e4') + c(-7, -76, 3, INK) + c(7, -76, 3, INK) + p('M0 -71L18 -67L0 -64Z', '#d98a55') + c(0, -34, 3.5, INK) + c(0, -20, 3.5, INK) + rr(-21, -57, 42, 10, 5, CORAL) + rr(8, -52, 10, 22, 4, CORAL) + ln('M-26 -36L-46 -54M26 -36L46 -56', DARK, 4) + rr(-16, -112, 32, 24, 3, NAVY) + rr(-24, -92, 48, 7, 3, NAVY)
def lantern_(): return g(lantern(), 0, -60)
def lampost_(): return g(lampost(), 0, 0, .8)


def nighttrees(pg, y, n, cols, k=1.1, seed=0):
    r = random.Random(seed)
    for i in range(n): pg.put(bigtree(seed + i, *cols[i % len(cols)], col='#6f6256'), (i + .5) * PW / n + r.randint(-30, 30), y + r.randint(-16, 16), k + r.random() * .3)


def camp():
    """숲속 야영: 나무 위 집과 모닥불, 별이 뜬 밤"""
    F = 620; pg = land('#5b6f86', '#93a88a', F, (), [(430, 80, '#637a80'), (520, 70, '#6d877c')], 260, '#7f957a'); W = pg.put; C = Cast(22); r = random.Random(3)
    pg.under(''.join(c(r.randint(0, PW), r.randint(0, 420), r.choice([2.5, 3.5, 5]), r.choice(['#f4e6b8', '#dfe5ee'])) for _ in range(150)) + g(moon(), 2180, 150, 2))
    nighttrees(pg, F + 10, 13, [('#76907c', '#667f6e'), ('#839c80', '#6f8a73'), ('#6f8a80', '#5f7a71')], 1.25, 4); S = Stream([(2560, 1010), (2120, 1080), (1880, 1240), (1500, 1300), (1260, 1450), (1080, 1720)], 130, '#8db4c0', '#a99f86')
    pg.under(S.art); Y = Yard(pg); Y.put(treehouse(g(pal(owl, wear='scarf', col=CORAL), 122, -262, .8) + g(pal(squirrel, wear='shirt', col=MUST), -128, -262, .8), '#87a283', '#73906f'), 760, 960, 1.45); [face(pg, 760 + a * 1.45, 960 - 262 * 1.45, 1.16) for a in (122, -128)]
    for x0, y0, w in ((0, 260, 420), (1180, 230, 520), (1700, 250, 480), (2180, 230, 400)): W(lights(w, 40), x0, y0)
    for x, y, q, k in ((230, 1020, MUST, 1.9), (1360, 900, CORAL, 1.8), (2240, 900, BLUE, 1.9), (1780, 860, GREEN, 1.6), (240, 1500, LAV, 1.9)): Y.put(tent(q), x, y, k)
    for x, y, k_ in ((230, 1020, mouse), (1360, 900, rabbit), (2240, 900, cat), (240, 1500, frog)): Y.who(C(lantern_() if k_ is cat else mug(CORAL), .8, kind=k_, hat='night' if k_ is mouse else ''), x, y + .2, 1.1)
    fx, fy = 900, 1290; pg.under(el(fx, fy, 420, 120, '#a5a884') + el(fx, fy, 300, 84, '#c4b182')); Y.put(fire(), fx, fy + 10, 2.4)
    for i, (dx, dy, k_, h, kk) in enumerate(((-300, -30, bear, mug(CORAL), .9), (-170, -74, fox, marsh(), 1), (0, -96, sheep, marsh(), 1), (170, -74, dog, gui(), .5), (300, -30, polarbear, loaf(), .8))): Y.put(log(), fx + dx, fy + dy - 6, 1.05); Y.who(C(h, kk, kind=k_), fx + dx, fy + dy, 1.25, up=10)
    Y.put(hammock(g(pal(pig, 1, wear='scarf', col=GREEN), 0, -16, .85), 300), 1960, 1120, 1.4); face(pg, 1960, 1098, 1.19); [Y.put(rr(-9, -150, 18, 150, 4, '#7a6a58') + g(lantern(MUST, 8), 0, -150), 1960 + s * 214, 1130, 1.2) for s in (-1, 1)]
    Y.put(bridge(300, 60, WOOD), 1390, 1420, 1.15); Y.who(C(angle_(), 1, kind=goat, hat='straw'), 1680, 1400, 1.27); Y.who(C(bucket(g(fish(BLUE, NAVY), 0, -40, .6, -60)), .7, kind=penguin), 1850, 1420, 1.25); Y.flat(mat(240, 60, CORAL), 2200, 1400, 1.4); Y.who(C(openbook(MUST), .9, kind=mouse), 2120, 1370, 1.2); Y.who(C(cupcake(), .9, kind=cow), 2290, 1376, 1.25); Y.put(lunch(), 2200, 1390, 1.1); Y.put(telescope(), 1700, 1000, 2); Y.who(C('', kind=owl), 1570, 1010, 1.25)
    for x, y, k_, h, kk in ((560, 1500, rabbit, logs(), .5), (760, 1560, squirrel, hamper([apple(), loaf(), apple()]), .7), (1500, 1590, bear, lantern_(), .9), (2060, 1590, fox, book(CORAL), .7), (460, 1180, cat, lantern_(), .9)): Y.who(C(h, kk, kind=k_), x, y, 1.27)
    small = [logs(), stump(), g(fir(0, 0, 1, '#7f9c88'), 0, 0, .8), lanternpost(), rock(0), crate(apple), bushy(3, '#87a283', '#73906f', (WHITE, MUST)), log(), kettle(), fern('#7f9a7b'), suitcase(MUST), rock(1), trunk(), bushy(4, '#7f9a7b', '#6d8a6b', (PINK,)), hamper([loaf(), apple(), loaf()]), boots(CORAL), rock(2), stool(), sack(), lanternpost(), bucket(), pan(), stack(8, 4), drum(MUST), fern('#87a283')]
    off = lambda x, y: S.near(x, y) or ((x - fx) / 380) ** 2 + ((y - fy) / 130) ** 2 < 1 or (y < 960 and 560 < x < 960)
    Y.stuff(29, small, (40, F + 90, PW - 40, PH - 16), off, 110); fill(pg, 30, 150, [petal('#c9b27a'), c(0, 0, 6, GLOW), petal('#7f957a'), g(rock(0), 0, 0, .4), c(0, 0, 5, WHITE), petal(CORAL), g(clover(), 0, 0, .5), tuft(0, 0, '#74896f')], (30, F + 40, PW - 30, PH - 10), (.7, 1), 70, off=S.near); Y.done(); return pg
def marsh(): return ln('M0 0L44 -34', DARK, 4) + rr(38, -46, 16, 16, 5, WHITE)
def angle_(): return ln('M0 0L70 -70Q82 -30 80 40', DARK, 4)
def lanternpost(): return ln('M0 0V-110H26', DARK, 7) + g(lantern(MUST, 12), 26, -110)
def gui(): return g(guitar(), -44, 28, 1, 62)


FRUITS = [([(crate(apple, 5), -34, .6), (crate(carrot, 5), 36, .6)], g(apple(), 0, -29, .4)), ([(fishes(), -34, .62), (fishes(), 36, .62)], g(fish(BLUE, NAVY), 0, -29, .5)), ([(hamper([loaf(), bun(), loaf()]), -46, .62), (cake(), 4, .5), (loaf(), 48, .75)], g(loaf(), 0, -18, .7)), ([(plant(3), -52, .55), (plant(4), -18, .55), (plant(0), 18, .5), (plant(3, BLUE), 52, .55)], g(flower(0, 6), 0, -26, .5)), ([(crate(cheese, 4), -34, .6), (jar(MUST), 14, .8), (jar(CORAL), 44, .8)], g(cheese(), 0, -30, .5)), ([(crate(strawberry, 5), -34, .6), (crate(corn, 5), 36, .6)], g(strawberry(), 0, -29, .4)),
          ([(vase(BLUE, 0), -56, .6), (vase(CORAL, 1), -20, .7), (teapot(MUST), 20, .6), (vase(GREEN, 2), 60, .55)], g(vase(BLUE, 1), 0, -14, .5)), ([(folded(), -50, .75), (g(shirt(CORAL), 0, -50), 8, .8), (folded(), 60, .75)], g(shirt(BLUE), 0, -42, .45)), ([(tiers(), -44, .5), (cupcake(MINT), 6, .85), (cupcake(), 36, .85), (cupcake(MUST), 66, .85)], g(cupcake(), 0, -16, .7)), ([(teddy(), -50, .6), (blocks(1), 0, .5), (drum(CORAL), 54, .5)], g(teddy(), 0, -14, .4))]


def market():
    """바닷가 큰 시장: 줄지어 선 가게와 맛있는 먹거리"""
    F = 520; pg = land('#d8e7e6', '#e2d3b6', F, [(260, 90, 1.5), (900, 130, 1.1), (1500, 70, 1.5), (2200, 120, 1.3)]); W = pg.put; C = Cast(23); r = random.Random(23)
    pg.under(rr(0, 300, PW, 240, 0, '#a5cad1') + p('M0 400Q600 380 1200 404T2496 390V540H0Z', '#97c0c9') + ''.join(ln(f'M{r.randint(0, 2400)} {r.randint(316, 500)}q18 -8 36 0t36 0', '#c5dfe3', 4) for _ in range(70)) + p('M0 306V250Q160 190 380 306Z', '#b5cba9') + p('M2000 306Q2200 200 2496 240V306Z', '#bdd0b0') + rr(0, F - 14, PW, 24, 0, '#b9ad97'))
    pg.under(''.join(rr(i * 92 - (j % 2) * 40 + r.randint(-6, 6), F + 16 + j * 44, r.randint(66, 84), 36, 11, r.choice(['#d9caac', '#ded0b4', '#e8dcc5'])) for j in range(27) for i in range(29)))
    W(tower(), 200, 280, .95); W(cottage(), 330, 288, .55); [W(cottage(['#efe3cb', '#f0dcc6'][i % 2], [BLUE, CORAL, LAV][i % 3], CORAL, i), 2120 + i * 110, 268 + i * 4, .6) for i in range(4)]
    for s_, x, y, k in ((sailboat(hull=BLUE), 600, 400, .7), (trawler(), 980, 440, .85), (sailboat(hull=GREEN, stripe=MUST), 1330, 390, .65), (sailboat(hull=CORAL, stripe=GREEN), 1700, 450, .95), (trawler(), 2160, 450, .8), (rowboat(pal(bear, wear='shirt', col=BLUE)), 1480, 480, .85), (rowboat(pal(frog, wear='scarf', col=CORAL), GREEN), 420, 480, .85)): W(s_, x, y, k)
    [face(pg, x - 12, 471, .77) for x in (1480, 420)]; [W(gull(), x, y, k) for x, y, k in ((480, 120, .8), (760, 200, .7), (1140, 110, .8), (1860, 180, .7), (2040, 80, .8))]
    Y = Yard(pg); cols = [CORAL, BLUE, MUST, GREEN, LAV, CORAL, BLUE, GREEN, MUST, LAV]
    for i in range(8): stall(Y, C, 170 + i * 308, 740 + (i % 2) * 14, cols[i], *FRUITS[(i * 3) % 10], 1.3)
    for i, x in enumerate((260, 640, 1860, 2240)): stall(Y, C, x, 1130 + (i % 2) * 12, cols[i + 3], *FRUITS[(i * 3 + 1) % 10], 1.35)
    Y.put(fountain(), 1250, 1130, 1.9); [Y.put(bench([WOOD, GREEN][i]), x, 1160, 1.4) for i, x in enumerate((960, 1540))]; Y.who(C(cupcake(), .9, kind=owl), 960, 1160.2, 1.2, up=34); Y.who(C(openbook(), .9, kind=mouse), 1540, 1160.2, 1.2, up=34)
    for i, (x, y) in enumerate(((330, 900), (640, 910), (950, 890), (1250, 900), (1560, 890), (1870, 900), (2180, 910), (450, 1290), (820, 1290), (1060, 1330), (1440, 1330), (1690, 1290), (2060, 1290), (2400, 1310))): Y.who(C([hamper([apple(), loaf(), carrot()]), '', loaf(), flowers(i), sack(), cupcake(), gift(BLUE)][i % 7], [.7, 1, .8, .7, .6, .9, .6][i % 7]), x, y, 1.25)
    tea(Y, C, 330, 1500, CORAL, CORAL); tea(Y, C, 820, 1530, BLUE, BLUE); tea(Y, C, 1700, 1510, MUST, MUST); tea(Y, C, 2180, 1520, GREEN, GREEN); Y.put(cart([g(crate(pumpkin, 4), 0, -54, .95), g(crate(cabbage), 0, -92, .8)]), 1200, 1500, 1.5); Y.who(C('', kind=dog), 1400, 1510, 1.3)
    small = [crate(apple), flowers(0), sack(), crate(corn), jugs(), hamper([loaf(), bun(), loaf()]), fishes(), plant(4, BLUE), crate(cabbage, 4), kegs(), flowers(2, CORAL), crate(strawberry), g(pumpkin(), 0, -30), gull(0), boxes(), plant(3), crate(eggplant, 4), barrelof(apple), trap(), pots3(), crate(carrot), balloons(5, 2), milkcan(), sack(MUST)]
    Y.stuff(31, small, (40, F + 70, PW - 40, PH - 16), n=110); fill(pg, 32, 130, [petal(LEAF), g(apple(), 0, 0, .8), petal(CORAL), c(0, 0, 8, WHITE), sheet_(BLUE), petal(MUST), g(strawberry(), 0, 0, .8), g(gull(0), 0, 0, 1.2)], (30, F + 40, PW - 30, PH - 10), (.5, .75), 74); Y.done(); [pg.put(bunting(500, i, 34), i * 500, 545) for i in range(5)]; return pg


AUT = [('#d9a066', '#c08650'), ('#cf8b6a', '#b87357'), ('#dcb868', '#c49f52'), ('#b9b07a', '#9f9763')]


def train():
    """가을 기차역: 칙칙폭폭 기차와 짐 든 친구들"""
    F = 700; pg = land('#efe3cc', '#dccbab', F, [(300, 100, 1.4), (1300, 70, 1.4), (2150, 110, 1.6)], [(330, 90, '#e3cfa4'), (420, 70, '#d5bd8f')]); W = pg.put; C = Cast(24); r = random.Random(24)
    for i in range(15): W(bigtree(i, *AUT[i % 4]), 40 + i * 176, 520 + (i * 53) % 50, 1.05 + (i % 3) * .15)
    st = rr(-300, -230, 600, 230, 4, '#efe3cb') + ln(f'M-300 -40H300', DARK, 6) + p('M-350 -222L-270 -330H270L350 -222Z', CORAL) + ''.join(ln(f'M{-334 + j * 18} {-240 - j * 26}H{334 - j * 18}', deep(CORAL), 4) for j in range(4)) + p('M-70 -290V-380L0 -430L70 -380V-290Z', '#efe3cb') + p('M-90 -376L0 -446L90 -376Z', deep(CORAL)) + g(wallclock(MUST), 0, -334, 1.1) + ''.join(g(window(56, 70, cur=[GREEN, BLUE][i % 2]), x, -126) for i, x in enumerate((-240, -140, 140, 240))) + g(frontdoor(), 0, 0, .95)
    W(st, 1240, 640, 1.05); [W(lampost_(), x, 640, 1.1) for x in (820, 1660)]; [W(plant(i % 5, BRIGHT[i]), x, 646, 1.1) for i, x in enumerate((900, 985, 1070, 1410, 1500, 1580))]
    rail = lambda y: rr(0, y - 4, PW, 34, 0, '#b7a88c') + ''.join(rr(x, y, 34, 22, 2, DARK) for x in range(6, PW, 62)) + rr(0, y + 2, PW, 7, 0, '#8f9a9c') + rr(0, y + 14, PW, 5, 0, '#a7b5b7'); pg.under(rail(F + 8) + rr(0, F + 40, PW, 22, 0, '#c3b08c') + ''.join(rr(i * 104 - (j % 2) * 44, F + 66 + j * 48, 96, 40, 6, ['#d5c3a1', '#e2d3b5', '#dac9a8'][(i * 7 + j * 3) % 3]) for j in range(20) for i in range(25)))
    kinds = [bear, rabbit, fox, mouse, pig, sheep, dog, cat, cow, goat, frog, squirrel, polarbear, owl, penguin, rabbit]; look = lambda i: pal(kinds[i], wear='shirt', col=BRIGHT[i % 8])
    W(smoke(), 2230, 395, 1.4); W(engine(g(pal(bear, wear='shirt', col=NAVY, hat='cap', hatcol=CORAL), -88, -106, .62), GREEN), 2110, F + 16, 1.32); face(pg, 2110 - 88 * 1.32, F + 16 - 106 * 1.32, .82)
    for i, q in enumerate((CORAL, BLUE, MUST, LAV)): x = 1660 - i * 500; W(carriage([look((i * 4 + j) % 16) for j in range(4)], q), x, F + 16, 1.3); [face(pg, x + v * 1.3, F + 16 - 76 * 1.3, .94) for v in (-120, -40, 40, 120)]
    Y = Yard(pg)
    for i, (x, h, kk) in enumerate(((160, luggage(), .4), (380, '', 1), (600, suitcase(MUST), .7), (1000, flowers(0), .7), (1230, umbstand(), .5), (1450, '', 1), (1700, suitcase(CORAL), .7), (1960, gift(BLUE), .6), (2200, '', 1), (2400, hamper([apple(), loaf(), apple()]), .7))): Y.who(C(h, kk), x, 920 + (i % 3) * 16, 1.27)
    Y.put(trolley(g(luggage(), 0, -22, .85)), 800, 930, 1.45); Y.put(trolley(g(parcels(4), 0, -22, .9)), 2060, 1130, 1.45); Y.who(C('', kind=bear, wear='shirt', hat='cap'), 2220, 1140, 1.3)
    for x, q, a in ((330, GREEN, 0), (1240, CORAL, 2)): stall(Y, C, x, 1190, q, *FRUITS[[8, 2][a // 2]], 1.45)
    for i, x in enumerate((640, 900, 1560, 1800)): Y.put(bench([WOOD, GREEN][i % 2]), x, 1170 + (i % 2) * 10, 1.55); Y.who(C([book(BLUE), mug(CORAL), openbook(), lunch()][i], .8), x - 6, 1170.2 + (i % 2) * 10, 1.2, up=38)
    Y.put(lampost(), 480, 1130, 1.35); Y.put(lampost(), 1420, 1130, 1.35); Y.put(lampost(), 2400, 1130, 1.35); Y.put(barrow([g(pumpkin(), -22, -58, .8), g(pumpkin(), 18, -58, .8), g(pumpkin(), 0, -84, .7)], CORAL), 180, 1400, 1.6); Y.who(C('', kind=goat), 340, 1410, 1.28); Y.put(bike(BLUE), 1000, 1400, 1.6); Y.put(luggage(), 1240, 1400, 1.4); Y.who(C(map_(), .7), 700, 1420, 1.27); Y.who(C(cat_carry(), .8), 1460, 1410, 1.27); Y.put(signpost(), 1660, 1420, 1.5); Y.who(C(balloons(5, 1), .5), 1900, 1430, 1.27); Y.put(cat_nap(), 2120, 1400, 1.3)
    small = [suitcase(CORAL), g(pumpkin(), 0, -30), luggage(), crate(apple), plant(4), suitcase(BLUE), boxes(), trunk(), umbstand(), flowers(1), barrelof(apple), suitcase(GREEN), kegs(), parcels(2), stack(33, 5), plant(3), crate(pumpkin, 4, WOOD, .5), gift(LAV), hamper([apple(), apple(), apple()]), suitcase(MUST), sack(), trunk(BLUE), postbox(CORAL), pots3()]
    Y.stuff(33, small, (40, F + 120, PW - 40, PH - 16), n=110); fill(pg, 34, 190, [petal('#cf8b6a'), petal('#dcb868'), petal('#d9a066'), sheet_(BLUE), petal('#b87357'), petal(CORAL), petal('#c49f52')], (30, F + 70, PW - 30, PH - 10), (.9, 1.3), 64); Y.done(); return pg
def cat_carry(): return rr(-28, -36, 56, 36, 8, BLUE) + rr(-20, -28, 40, 22, 4, CREAM) + g(cat(), 0, 12, .34) + ln('M-12 -36Q0 -52 12 -36', DARK, 5)


def balloon():
    """열기구 잔치: 노을 진 들판에 떠오르는 열기구"""
    F = 760; pg = land('#f3dcc7', GRASS, F, [(250, 200, 1.3), (1150, 130, 1.3), (1750, 330, 1.1), (2300, 170, 1.4)], [(560, 110, '#d9d3ae'), (640, 90, '#c8cfa4'), (710, 50, '#bdcba2')], 330, '#9db487'); W = pg.put; C = Cast(25); pg.under(c(1880, 560, 90, '#f6e2ae'))
    pg.under(p('M0 560Q312 520 624 570T1248 560T1872 560T2496 560V780H0Z', '#d3d2aa'))
    for i, (x, y, k, kd, q) in enumerate(((180, 380, 1.1, mouse, MUST), (430, 250, .75, cat, LAV), (980, 300, .95, sheep, GREEN), (1390, 260, .7, frog, CORAL), (1650, 460, 1.15, pig, BLUE), (2010, 300, .8, dog, MUST), (2330, 440, 1.2, squirrel, CORAL), (700, 170, .55, owl, BLUE), (1190, 430, .6, rabbit, LAV))): W(skyballoon(g(pal(kd, wear='scarf', col=BRIGHT[(i + 3) % 7]), 0, 0), q), x, y, k); face(pg, x, y - 14 * k, k * .5)
    for i in range(16): W(tree(0, 0, 1, *[(GREEN, LEAF), ('#a3b98d', GREEN)][i % 2]) if i % 3 else fir(0, 0, 1, '#8fae92'), 30 + i * 164, 720 + (i * 31) % 36, .6 + (i % 2) * .12)
    [W(kite(q), x, y, 1.1, rot) for x, y, q, rot in ((1530, 130, CORAL, 14), (2180, 90, GREEN, -12), (60, 120, BLUE, 10))]; [W(gull(), x, y, .7) for x, y in ((560, 420), (1270, 90), (1850, 170))]
    Y = Yard(pg); pg.under(p('M900 1664Q1000 1300 1300 1100T1500 780H1580Q1560 1000 1420 1140T1180 1664Z', '#dccfa8'))
    for i, (x, y, k, kd, q) in enumerate(((560, 1120, 2.3, bear, CORAL), (1900, 1130, 2.3, fox, GREEN))): Y.put(skyballoon('', q), x, y, k); Y.who(C(kind=kd, hat='cap'), x, y - 30.2, k * .52, up=0); Y.put(p('M-24 -36H24L19 0H-19Z', PALE) + ln('M-22 -24H22M-21 -12H21', deep(PALE), 3), x, y + .3, k); [Y.put(sack(), x + s * 88, y + 16, 1) for s in (-1, 1)]
    Y.put(p('M-190 0Q-210 -76 -80 -92Q90 -108 200 -40Q190 0 150 0Z', BLUE) + p('M-110 -88Q-20 -60 -30 0H40Q50 -60 -10 -98Z', WHITE) + p('M60 -88Q110 -50 104 0H150Q160 -40 130 -70Z', WHITE), 1240, 1080, 1.15); Y.who(C(broom_rope(), 1, kind=polarbear), 1010, 1090, 1.3); Y.who(C('', kind=cow), 1470, 1100, 1.3)
    for x, q, fr in ((170, MUST, 0), (2330, LAV, 8), (1520, CORAL, 9)): stall(Y, C, x, 920, q, *FRUITS[fr], 1.3)
    for x, y, q, a, b, h1, h2 in ((330, 1360, CORAL, rabbit, mouse, cupcake(), mug(BLUE)), (1420, 1400, BLUE, goat, penguin, loaf(), openbook()), (2200, 1390, MUST, sheep, cat, cupcake(MINT), lunch())): Y.flat(mat(280, 74, q), x, y, 1.5); Y.who(C(h1, .9, kind=a), x - 110, y - 34, 1.25); Y.who(C(h2, .8, kind=b), x + 110, y - 34, 1.25); Y.put(hamper([loaf(), apple(), loaf()]), x, y - 30, 1.05); Y.put(lunch(), x - 40, y - 8, .9); Y.put(teapot(LAV), x + 46, y - 10, .75)
    for x, y, k_, h, kk in ((760, 1230, squirrel, ln('M-20 0L56 -44', DARK, 10) + rr(40, -56, 26, 18, 4, NAVY), .9), (830, 1420, dog, kite(MUST), .6), (640, 1560, pig, balloons(5, 0), .5), (1100, 1560, frog, map_(), .7), (1760, 1560, owl, flowers(2), .7), (2000, 1580, bear, gui(), .5), (240, 1590, fox, pinwheel(), .7)): Y.who(C(h, kk, kind=k_), x, y, 1.27)
    Y.put(easel(g(skyballoon('', CORAL), 0, -42, .3)), 1200, 1310, 1.6); Y.who(C(brushes(), .6, kind=rabbit, hat='beret'), 1080, 1320, 1.25)
    small = [bushy(1, bits=(WHITE, CORAL)), flowers(1), hamper([apple(), loaf(), apple()]), bench(), g(flower(4, 60)), sack(), balloons(5, 2), crate(apple), bushy(2, bits=(MUST, PINK)), pinwheel(), rock(1), suitcase(CORAL), gift(BLUE), g(flower(0, 60)), sack(MUST), stump(), kegs(), bushy(5, bits=(LAV, WHITE)), ball(), pots3(), boxes(), drum(CORAL), jugs(), fern(LEAF)]
    Y.stuff(35, small, (40, F + 80, PW - 40, PH - 16), n=110); fill(pg, 36, 200, MEADOW, (30, F + 40, PW - 30, PH - 10), (.8, 1.1), 62); Y.done(); return pg
def broom_rope(): return coil()


def undersea():
    """바닷속 마을: 조개 집과 소라 집, 노란 잠수함"""
    F = 820; pg = land('#9cc3c8', '#e6d5b0', F); W = pg.put; C = Cast(26, hats=0); r = random.Random(26)
    pg.under(rr(0, 0, PW, 240, 0, '#b3d2d5') + p('M0 200Q600 240 1200 200T2496 210V330H0Z', '#a8cbcf') + ''.join(p(f'M{x} 0H{x + 110}L{x - 60} {F}H{x - 330}Z', '#c2dcdd', 'fill-opacity=".45"') for x in (420, 900, 1420, 1980, 2480)) + p(f'M0 {F + 30}V640Q260 560 520 660T1100 640T1700 660T2496 600V{F + 30}Z', '#8ab5bd') + p(f'M0 {F + 30}V760Q420 690 860 770T1760 750T2496 740V{F + 30}Z', '#7fabb5') + p(f'M0 {F + 60}Q400 {F - 40} 900 {F + 10}T1800 {F}T2496 {F + 10}V{F + 90}H0Z', '#e6d5b0'))
    pg.under(''.join(ln(f'M{r.randint(0, 2400)} {r.randint(F + 30, PH)}q20 -9 40 0t40 0', '#d8c59c', 5) for _ in range(120)))
    for i in range(22): W([weed(GREEN, 220), coral(CORAL, i), weed('#8fae92', 260), fan(LAV), coral(PINK, i), weed(LEAF, 190), fan(CORAL)][i % 7], 40 + i * 116, F + 6 + (i * 17) % 24, 1.2 + (i % 3) * .3)
    sea_ = [g(fish(CORAL, deep(CORAL)), 0, 0), g(clown(), 0, 0), g(jelly(), 0, 0), g(fish(MUST, deep(MUST)), 0, 0), g(seahorse(), 0, 0), g(puffer(), 0, 0), g(fish(LAV, deep(LAV)), 0, 0), g(turtle(), 0, 0)]
    for i, (x, y) in enumerate((x + r.randint(-50, 50), y + r.randint(-26, 26)) for y in (110, 250, 390) for x in range(120 + (y % 3) * 60, PW, 200)): W(sea_[(i * 3) % 8], x, y, .72 + (i % 3) * .12, r.randint(-10, 10))
    W(whale(), 620, 330, 2.6); W(submarine(''.join(g(pal(k_, wear='shirt', col=q), x, -36, .3) for x, k_, q in ((-54, dog, CORAL), (0, rabbit, BLUE), (54, bear, GREEN)))), 1700, 400, 1.9); [face(pg, 1700 + x * 1.9, 400 - 36 * 1.9, .57) for x in (-54, 0, 54)]
    for x in range(60, PW, 90): W(bub(r.choice([6, 9, 13])), x + r.randint(-30, 30), r.randint(60, 700))
    bubble = lambda s: s + c(0, -78, 54, '#dff0f1', 'fill-opacity=".28" stroke="#eef7f7" stroke-width="5"') + ln('M-34 -100Q-28 -116 -14 -122', '#ffffff', 6) + rr(-22, -34, 44, 9, 4, MUST); Y = Yard(pg)
    Y.put(shellhouse(), 1240, 960, 1.75); Y.who(bubble(C(pearl(), .8, kind=mouse)), 1240, 960.2, 1.3); Y.put(snailhouse(LAV), 400, 960, 1.6); Y.put(snailhouse(MINT), 2060, 960, 1.6); Y.put(snailhouse(PINK), 760, 910, 1.1); Y.put(snailhouse(MUST), 1690, 900, 1.05); Y.put(shellhouse(), 2400, 900, .9)
    for x, y, q, f, sg in ((260, 1220, CORAL, [(pearl(), -50, .8), (coral(PINK), 0, .5), (jar(BLUE), 50, .8)], pearl()), (2210, 1230, BLUE, [(fan(LAV), -50, .5), (pearl(), 4, .8), (vase(CORAL, 1), 56, .7)], g(fish(CORAL, DARK), 0, -22, .7))): stall(Y, C, x, y, q, f, g(sg, 0, -18, .6), 1.4, kind=[pig, frog][x > 1000])
    for x, y, k_, h, kk in ((620, 1150, bear, chest(), .4), (860, 1130, cat, '', 1), (1010, 1190, fox, g(fish(MUST, DARK), 0, 0), .8), (1480, 1190, sheep, openbook(), .9), (1700, 1140, goat, '', 1), (1930, 1180, cow, pearl(), .8), (520, 1420, squirrel, hamper([pearl(), pearl(), pearl()]), .7), (760, 1470, dog, toolbox(), .5), (1460, 1430, polarbear, mug(CORAL), .9), (1700, 1450, rabbit, cupcake(), .9), (2060, 1500, owl, lantern_(), .8), (1100, 1580, pig, gui(), .5)): Y.who(bubble(C(h, kk, kind=k_)), x, y, 1.24)
    Y.put(cafe(CORAL), 1580, 1460, 1.5); Y.on(teapot(BLUE), 1560, 1460, 84, .75); Y.on(cupcake(), 1610, 1460, 84, .85); Y.put(octopus(), 1180, 1370, 1.7); Y.put(chest(), 960, 1420, 1.7); Y.put(turtle(), 2380, 1430, 1.7); Y.put(seal(), 300, 1530, 1.4); face(pg, 300, 1530, 1.4); Y.put(crab(), 640, 1590, 1.1); Y.put(anchor(), 1880, 1590, 1.9); Y.put(submarine(), 2290, 1600, 1.15); Y.put(crab(), 1360, 1590, 1); Y.put(jelly(), 120, 1360, 1.1)
    small = [coral(CORAL, 1), rock(2), weed(GREEN, 110), fan(LAV), anemone(PINK), coral(MUST, 2), rock(0), chest(), pearl(), weed('#8fae92', 130), anemone(LAV), jugs(), coral(PINK, 3), fan(CORAL), rock(1), kegs(), anemone(MUST), coral(LAV, 4), vase(MUST, 0), weed(LEAF, 100), crab_(), trap(), fan(MINT), anemone(CORAL)]
    Y.stuff(37, small, (40, F + 90, PW - 40, PH - 16), n=130); fill(pg, 38, 170, [seastar_(), c(0, 0, 8, WHITE), g(rock(1), 0, 0, .5), seastar_(), bub(9), c(0, 0, 6, PINK), petal('#8fae92'), bub(7), g(rock(0), 0, 0, .45)], (30, F + 60, PW - 30, PH - 10), (.7, 1), 66); Y.done(); return pg
def seastar_(): return g(seastar(), 0, 0, .45)
def crab_(): return g(crab(), 0, 0, .8)


def windmill_():
    """하늘섬 농장: 구름 위에 뜬 섬과 풍차"""
    pg = Page('#cfe2e6'); pg.floor = []; W = pg.put; C = Cast(27, hats=.55); r = random.Random(27)
    pg.under(''.join(g(cloud(k), x, y) for x, y, k in ((180, 120, 2), (700, 70, 1.4), (1350, 130, 1.8), (1900, 60, 1.6), (2340, 180, 1.9), (90, 1420, 2.4), (420, 1610, 2.8), (2300, 1560, 3), (1960, 1640, 2.4), (2440, 1300, 2), (1000, 1650, 2.3), (1500, 1660, 2.6), (30, 700, 1.6))))
    def isle(x, y, w, h): return p(f'M{x - w / 2} {y}Q{x - w * .42:.0f} {y + h * .5:.0f} {x - w * .24:.0f} {y + h * .6:.0f}Q{x - w * .1:.0f} {y + h:.0f} {x + w * .04:.0f} {y + h * .72:.0f}Q{x + w * .2:.0f} {y + h * .9:.0f} {x + w * .3:.0f} {y + h * .5:.0f}Q{x + w * .46:.0f} {y + h * .4:.0f} {x + w / 2} {y}Z', '#b59a7c') + el(x, y, w / 2, w * .1, GRASS)
    for x, y, w, s_ in ((250, 330, 340, cottage()), (2210, 420, 380, None), (1620, 250, 260, None)): pg.under(isle(x, y, w, 150)); W(s_ or bigtree(int(x)), x, y + 4, .8 if s_ else .75); W(bushy(3, bits=(WHITE, CORAL)), x + w * .3, y + 14, .7); W(g(sheep()), x - w * .28, y + 16, .7)
    TOP = 560; pg.under(p(f'M40 {TOP + 330}Q120 1330 520 1420Q760 1640 1080 1540Q1400 1700 1700 1520Q2160 1500 2456 {TOP + 330}Z', '#b59a7c') + p('M300 1240L420 1400M760 1420L800 1560M1240 1500L1200 1580M1700 1420L1660 1530M2120 1300L2040 1430', 'none', f'stroke="{deep("#b59a7c")}" stroke-width="14"') + p(f'M40 {TOP + 340}Q40 {TOP} 640 {TOP - 30}Q1250 {TOP - 90} 1860 {TOP - 30}Q2456 {TOP} 2456 {TOP + 340}Q2400 1290 1900 1350Q1250 1440 600 1350Q90 1290 40 {TOP + 340}Z', GRASS))
    inside = lambda x, y, m=0: ((x - 1248) / (1200 - m)) ** 2 + ((y - 930) / (410 - m)) ** 2 < 1
    for _ in range(300):
        x, y = r.uniform(60, 2430), r.uniform(560, 1340)
        if inside(x, y, 30): pg.under(tuft(round(x), round(y), '#9db487'))
    S = Stream([(1330, 570), (1420, 700), (1360, 860), (1480, 1010), (1440, 1180), (1520, 1390)], 90); pg.under(S.art); Y = Yard(pg); Y.put(cascade(90, 230), 1524, 1610, 1.05)
    Y.put(windmill(), 720, 800, 1.55); Y.put(shed(170, WOOD, CORAL), 1010, 760, 1.3); Y.put(cottage('#efe3cb', BLUE, CORAL), 1830, 720, 1.35); Y.put(barn(), 2130, 850, .85); W(airship(g(pal(fox, wear='scarf', col=CORAL), 0, 0)), 1130, 330, 1.5); face(pg, 1130, 330 - 24, .9); W(airship(g(pal(owl, wear='scarf', col=BLUE), 0, 0)), 2060, 200, 1.0); face(pg, 2060, 184, .6)
    for i in range(14): Y.put([bigtree(i), fir(0, 0, 1.6, '#8fae92'), tree(0, 0, 1.4, GREEN, LEAF)][i % 3], 200 + i * 160, 660 - 70 * math.sin(i / 13 * math.pi) + (i % 2) * 10, .75)
    for x, y, w, f in ((420, 1000, 300, cabbage), (420, 1130, 340, None), (1720, 1010, 300, strawberry), (2060, 1060, 320, None)): Y.put(bed_(w, 2, (lambda j: g(leafy(), 0, 0, 1.5) + c(0, 4, 8, '#d98a55')) if f is None else lambda j, f=f: f(), .6, 42), x, y, 1.15)
    Y.put(washing(330, 5), 1560, 640, 1.2); [Y.put(rr(-5, -110, 10, 110, 2, DARK), x, 742, 1.1) for x in (1560, 1956)]; Y.put(bridge(190, 50, WOOD), 1420, 960, 1.15)
    for x, y, k_, h, kk in ((230, 960, goat, hamper([carrot(), cabbage(), carrot()]), .7), (640, 1010, bear, side(broom()), .75), (690, 1180, rabbit, g(carrot(), 0, 0), .9), (940, 900, pig, sack(), .6), (1140, 860, mouse, hamper([egg(), egg(), egg()]), .7), (1640, 850, cat, shirt_(CORAL), .8), (1900, 960, cow, crate(strawberry, 4), .5), (2260, 1010, dog, flowers(1), .7), (1190, 1170, squirrel, kite(MUST), .6), (1720, 1230, sheep, openbook(), .9), (1980, 1240, polarbear, hamper([apple(), loaf(), apple()]), .7), (430, 1270, frog, bucket(), .7), (980, 1290, penguin, flowers(3), .7)): Y.who(C(h, kk, kind=k_), x, y, 1.24)
    for x, y in ((880, 1060), (1010, 1100), (1110, 1030)): Y.put(hive(), x, y, 1.3)
    for x, y in ((1620, 1120), (1250, 1010), (2200, 1180), (830, 1230)): Y.put(g(sheep()), x, y, .95)
    tea(Y, C, 1880, 860, GREEN); Y.put(barrow([g(pumpkin(), -22, -58, .8), g(pumpkin(), 18, -58, .8), g(pumpkin(), 0, -84, .7)]), 580, 1260, 1.4)
    small = [bushy(1, bits=(WHITE, CORAL)), g(pumpkin(), 0, -30), crate(apple), picket(110), g(flower(4, 60)), haybale(), hen_(), sack(), bushy(2, bits=(MUST, PINK)), milkcan(), crate(corn), flowers(0), g(flower(0, 60)), log(), hen_(), kegs(), picket(110), crate(cabbage, 4), stump(), haystack(), rock(1), birdhouse(), pots3(), jugs()]
    off = lambda x, y: not inside(x, y, 60) or S.near(x, y) or y < 800 and x < 1000; Y.stuff(39, small, (60, 640, PW - 60, 1330), off, 120); fill(pg, 40, 150, MEADOW, (60, 590, PW - 60, 1340), (.8, 1.05), 58, off=lambda x, y: not inside(x, y, 40) or S.near(x, y, 20)); Y.done()
    for i in range(24):
        a = math.pi * (i + .5) / 24; x, y = 1248 - math.cos(a) * 1130, 930 + math.sin(a) * 385 + 20
        if all(abs(x - q) > 130 or not b - 40 < y < b + 130 for q, b, _ in Y.pals): pg.put([bushy(i, bits=(BRIGHT[i % 6],)), rock(i), fern(LEAF)][i % 3], x, y, .95)
    [pg.put(gull(), x, y, .8) for x, y in ((520, 250), (900, 160), (1480, 420), (2380, 640), (130, 560), (1770, 380))]; [pg.put(g(cloud(k), x, y), 0, 0) for x, y, k in ((260, 1480, 1.8), (2200, 1460, 2), (900, 1640, 1.7), (1880, 1620, 1.5))]; return pg
def shirt_(col): return g(shirt(col), 0, -40)
def hen_(): return g(hen(), 0, 0, .55)


def night():
    """등불 야시장: 달밤에 켜진 등과 맛있는 가게"""
    F = 640; pg = land('#4f607a', '#b7a490', F); W = pg.put; C = Cast(28); r = random.Random(28)
    pg.under(''.join(c(r.randint(0, PW), r.randint(0, 330), r.choice([2.5, 3.5, 5]), r.choice(['#f4e6b8', '#dfe5ee'])) for _ in range(120)) + g(moon(), 1250, 120, 2.2)); pg.under(''.join(rr(i * 92 - (j % 2) * 40 + r.randint(-6, 6), F + 14 + j * 44, r.randint(66, 84), 36, 11, r.choice(['#ae9a85', '#b9a692', '#c4b29c'])) for j in range(24) for i in range(29)))
    for i in range(12): w = 190 + (i % 3) * 20; h = 250 + (i * 71) % 110; W(rr(-w / 2, -h, w, h, 0, ['#8d7f7c', '#7f8390', '#958575'][i % 3]) + p(f'M{-w / 2 - 26} {-h + 6}Q{-w / 2 + 4} {-h - 14} {-w / 2 + 26} {-h - 60}H{w / 2 - 26}Q{w / 2 - 4} {-h - 14} {w / 2 + 26} {-h + 6}Z', '#5b6b80') + ''.join(rr(x - 22, -h + 30, 44, 50, 3, GLOW) + ln(f'M{x} {-h + 30}v50M{x - 22} {-h + 55}h44', DARK, 4) for x in (-44, 44)), 90 + i * 212, F - 60, 1)
    signs = [g(steamer(2), 0, -14, .5), g(cookie(0), 0, -12, 1.1), g(mug(CORAL), 0, -16, .9), g(paperlamp(CORAL, 0), 0, -48, .5), g(fish(BLUE, NAVY), 0, -29, .5), g(mask(0), 0, -28, .6)]
    for i, x in enumerate((190, 610, 1030, 1470, 1890, 2310)): W(nightshop(380, signs[i], [WOOD, '#a5715c'][i % 2], [CORAL, BLUE, GREEN, MUST, LAV, CORAL][i]), x, F + 16, 1.05); pg.friend(C([steamer(2), tray(cookie(0)), teapot(BLUE), paperlamp_(), fishes(), mask_()][i], .5, wear='apron'), x, F - 54, 1.15); [W(s_, x + dx, F - 52, .8) for s_, dx in zip([[steamer(2), jar(MUST), steamer(3), bowl(BLUE)], [tiers(), jar(PINK), cookie(1), cake()], [teapot(CORAL), mug(BLUE), teapot(GREEN), jar(LAV)], [pot(CORAL), gift(BLUE), gift(CORAL), jar(MUST)], [fishes(), jar(BLUE), bowl(CORAL), fishes()], [drum(CORAL), blocks(1), teddy(), drum(BLUE)]][i], (-140, -84, 84, 140))]
    for j, (y, n) in enumerate(((90, 11), (250, 12))): W(ln(f'M0 {y - 10}' + ''.join(f'q{PW / n / 2:.0f} 34 {PW / n:.0f} 0' for _ in range(n)), '#8d8573', 4), 0, 0); [W(paperlamp([CORAL, MUST, PINK, GREEN, MUST][(i + j * 2) % 5], 14), (i + .5) * PW / n, y + 4, 1.15 + (i % 3) * .12) for i in range(n)]
    Y = Yard(pg); A = [(steamer(2), .9), (bowl(CORAL), 1), (teapot(MUST), .85), (tray(cookie(2)), .9), (bowl(BLUE), 1), (mug(GREEN), 1), (plates(), 1), (steamer(3), .8)]
    bench_(Y, C, 380, 930, 560, [dict(hold=bowl(CORAL), kind=bear), dict(hold=bun(), hk=.9, kind=mouse), dict(hold=mug(BLUE), hk=.9, kind=goat)], A, WOOD, lite(CORAL, .35)); bench_(Y, C, 2110, 930, 560, [dict(hold=mask(1) and mask_(1), hk=.8, kind=fox), dict(hold=brushes(), hk=.6, kind=rabbit), dict(hold=mask_(2), hk=.8, kind=owl)], [(mask_(0), .9), (paints(), .9), (mask_(1), .9), (paintpot(CORAL), 1), (mask_(2), .9)], WOOD, lite(LAV, .35))
    for i, (x, y, q) in enumerate(((1000, 960, CORAL), (1500, 960, MUST), (230, 1310, GREEN), (2290, 1310, BLUE))): stall(Y, C, x, y, q, *FRUITS[[8, 2, 9, 4][i]], 1.35)
    Y.put(fountain(), 1250, 1200, 1.7)
    for i, (x, y, k_, h, kk) in enumerate(((760, 940, sheep, paperlamp_(), .8), (1250, 950, pig, pinwheel(), .7), (1740, 940, penguin, paperlamp_(), .8), (560, 1130, cat, bun(), .9), (820, 1160, dog, '', 1), (1000, 1230, frog, pinwheel(), .7), (1510, 1230, polarbear, paperlamp_(), .8), (1720, 1150, cow, steamer(2), .6), (1960, 1130, squirrel, gift(MUST), .6), (560, 1390, rabbit, paperlamp_(), .8), (1960, 1390, bear, '', 1), (1060, 1560, fox, bowl(MUST), .9), (1420, 1560, mouse, pinwheel(), .7))): Y.who(C(h, kk, kind=k_), x, y, 1.27)
    Y.flat(mat(300, 76, MUST), 800, 1470, 1.5); Y.who(C(paperboat_(), .7, kind=goat), 710, 1440, 1.25); Y.who(C(crayon(CORAL), 1.2, kind=owl), 890, 1440, 1.25); Y.put(paints(), 800, 1454, 1); Y.put(cart([g(steamer(3), -30, -54, .9), g(steamer(2), 34, -54, .9)], CORAL), 1700, 1470, 1.5); Y.put(lampstand(), 400, 1560, 1.5); Y.put(lampstand(MUST), 2120, 1560, 1.5); Y.put(lampstand(GREEN), 1250, 1480, 1.4)
    small = [steamer(3), stool(), lampstand(), crate(apple), plant(2), bench(), sack(), jugs(), lampstand(MUST), kegs(), hamper([bun(), bun(), bun()]), pinwheel(), gift(CORAL), plant(4, BLUE), lampstand(GREEN), stovepot(), drum(CORAL), crate(corn), boxes(), stool(CORAL), balloons(5, 1), vase(BLUE, 0), steamer(2), crate(eggplant, 4)]
    Y.stuff(41, small, (40, F + 90, PW - 40, PH - 16), n=110); fill(pg, 42, 140, [petal(CORAL), c(0, 0, 7, GLOW), petal(MUST), sheet_(BLUE), petal(LEAF), petal(PINK), c(0, 0, 6, WHITE), cookie(1)], (30, F + 40, PW - 30, PH - 10), (.75, 1), 72); Y.done(); return pg
def paperlamp_(): return g(paperlamp(CORAL, 0), 0, -40, .8)
def paperboat_(): return p('M-30 -10L0 -40L30 -10L0 0Z', BLUE) + p('M0 -40L30 -10H0Z', lite(BLUE))
def mask_(i=0): return g(mask(i), 0, -24)
def lampstand(col=CORAL): return ln('M0 0V-130H30M-16 0H16', DARK, 7) + g(paperlamp(col, 8), 30, -130, .8)


def jungle():
    """정글 탐험대: 옛 돌문과 폭포, 커다란 잎"""
    F = 660; pg = land('#cfe0cc', '#adc194', F, (), [(330, 120, '#b3cba8'), (430, 90, '#a3bd97'), (540, 70, '#93b08a')], 330, '#92aa7c'); W = pg.put; C = Cast(29, hats=.6); r = random.Random(29)
    pg.under(p('M980 660V120Q1060 40 1180 80Q1260 20 1380 70Q1500 50 1540 170V660Z', '#b5ad9c') + p('M1010 660V260Q1080 180 1130 260V660ZM1420 660V240Q1480 190 1510 280V660Z', '#a59d8b')); W(cascade(190, 560), 1270, F + 40, 1.02)
    for i in range(14): W([palm(i, 330), bigtree(i, '#93ab82', '#7c9870'), bamboo(i, 340)][i % 3], [40, 180, 330, 480, 640, 780, 900, 1620, 1760, 1900, 2040, 2180, 2320, 2460][i], F - 20 + (i * 29) % 40, 1.3)
    for i, x in enumerate((420, 700, 1840, 2200)): W(ruin(200), x, F + 20, 1.45)
    for i in range(17): W(ln(f'M0 0Q{r.randint(-40, 40)} {80 + i % 4 * 30} {r.randint(-16, 16)} {150 + i % 5 * 40}', '#8aa37a', 7) + ''.join(el((-9, 9)[j % 2], 30 + j * 30, 12, 7, [GREEN, LEAF][j % 2]) for j in range(4 + i % 4)), 40 + i * 152, 0, 1.1)
    for i, x in enumerate(range(20, PW, 150)): W([bigleaf(), fern(), bushy(i, bits=(CORAL, MUST)), fern(LEAF)][i % 4], x, F + 26, 1.35) if not 1050 < x < 1500 else None
    [W(parrot(q), x, y, 1.4) for x, y, q in ((560, 330, CORAL), (1700, 300, MUST), (980, 210, BLUE), (2110, 340, CORAL), (260, 290, MUST))]; Y = Yard(pg); S = Stream([(1270, 700), (1290, 860), (1150, 1000), (1220, 1160), (1040, 1320), (1080, 1480), (900, 1720)], 150); pg.under(S.art + el(1270, 740, 330, 90, '#cbbd9b') + el(1270, 740, 310, 76, '#a5cad1'))
    Y.put(tent(MUST), 420, 960, 2.3); Y.who(C(map_(), .7, kind=bear, hat='straw'), 420, 960.2, 1.25); Y.put(tent(CORAL), 2060, 950, 2.2); Y.who(C(openbook(), .9, kind=mouse, hat='straw'), 2060, 950.2, 1.2)
    A = [(map_(), .95), (globe(), .8), (telescope_(), .9), (jar(GREEN), .95), (stack(3, 3), .85), (plant(0), .75), (mug(CORAL), .95)]
    bench_(Y, C, 500, 1260, 620, [dict(hold=map_(), hk=.7, kind=goat, hat='straw'), dict(hold=gem(CORAL), hk=.9, kind=fox), dict(hold=openbook(MUST), hk=.9, kind=sheep, hat='straw')], A); bench_(Y, C, 1960, 1250, 620, [dict(hold=vase(CORAL, 1), hk=.8, kind=pig, hat='straw'), dict(hold=brushes(), hk=.6, kind=rabbit), dict(hold=ammonite(), hk=.65, kind=owl)], [(vase(BLUE, 0), .8), (gem(BLUE), 1), (ammonite(), 1), (vase(MUST, 1), .9), (crystal(LAV), .8), (vase(GREEN, 3), 1)])
    Y.put(bridge(330, 70, WOOD), 1190, 1130, 1.2); Y.who(C('', kind=dog, hat='straw'), 1200, 1040, 1.25); Y.put(hammock(g(pal(cat, 1), 0, -14, .85), 280), 1610, 1010, 1.4); face(pg, 1610, 990, 1.19); [Y.put(palm(9 + i, 250), 1610 + s * 206, 1016, 1.3) for i, s in enumerate((-1, 1))]
    for x, y, k_, h, kk in ((820, 930, squirrel, telescope_(), .8), (800, 1420, frog, '', 1), (300, 1480, polarbear, hamper([apple(), apple(), apple()]), .7), (560, 1570, penguin, lantern_(), .8), (1360, 1330, cow, bucket(), .7), (1560, 1470, bear, toolbox(), .5), (1800, 1520, rabbit, plant(3), .6), (2260, 1500, mouse, telescope_(), .8), (1240, 1580, pig, side(broom()), .75)): Y.who(C(h, kk, kind=k_, hat='straw'), x, y, 1.27)
    [Y.put(carved(), x, y, k) for x, y, k in ((160, 1180, 1.7), (2380, 1150, 1.7), (1440, 1560, 1.5), (720, 1130, 1.3))]; Y.put(chest(), 2060, 1560, 1.6); Y.put(turtle(), 1500, 1250, 1.3)
    small = [bigleaf(), rock(0), fern(), crate(apple), bushy(1, bits=(CORAL, WHITE)), plant(5), trunk(), bigleaf(LEAF), carved(), kegs(), fern(LEAF), rock(1), vase(CORAL, 0), bushy(2, bits=(MUST, PINK)), stump(), suitcase(MUST), hamper([apple(), carrot(), apple()]), rock(2), logs(), lanternpost(), reed(1), sack(), boots(GREEN), jugs()]
    off = lambda x, y: S.near(x, y) or (y < 860 and 930 < x < 1620); Y.stuff(43, small, (40, F + 100, PW - 40, PH - 16), off, 120); fill(pg, 44, 170, MEADOW + [butterfly(MUST), butterfly(CORAL)], (30, F + 60, PW - 30, PH - 10), (.7, 1), 66, off=lambda x, y: S.near(x, y, 24) or (y < 850 and 930 < x < 1620)); Y.done(); return pg
def telescope_(): return g(rr(-30, -9, 34, 18, 4, MUST) + rr(2, -12, 30, 24, 4, NAVY), 6, -20, 1, -30)


def mill():
    """물레방아 마을: 시냇물과 돌다리"""
    F = 600; pg = land('#d6e6e6', GRASS, F, [(330, 100, 1.5), (1050, 70, 1.3), (1650, 120, 1.5), (2250, 80, 1.6)], [(380, 110, '#c9d8bb'), (460, 90, '#bccfaa'), (540, 50, '#b0c69c')], 330, '#9db487'); W = pg.put; C = Cast(30, hats=.5)
    for i in range(20): W([fir(0, 0, 1.5, '#8fae92'), tree(0, 0, 1.3, GREEN, LEAF), fir(0, 0, 1.3, '#9db89c')][i % 3], 20 + i * 130, 470 + (i * 47) % 70, .75 + (i % 3) * .1)
    for i, (x, y, k) in enumerate(((1130, 520, .85), (1420, 540, .95), (1720, 520, .85), (2330, 560, 1.1))): W(cottage(['#efe3cb', '#f0dcc6'][i % 2], [CORAL, BLUE, LAV, '#b98f72'][i], GREEN, i), x, y, k)
    S = Stream([(690, 560), (760, 780), (980, 920), (1270, 960), (1500, 1100), (1900, 1130), (2160, 1300), (2560, 1380)], 190); pg.under(S.art); S2 = Stream([(980, 930), (840, 1100), (560, 1190), (300, 1360), (-60, 1420)], 130); pg.under(S2.art + S.art); wet = lambda x, y, m=40: S.near(x, y, m) or S2.near(x, y, m); Y = Yard(pg)
    Y.put(watermill(), 330, 850, 1.75); Y.who(C(sack(), .6, kind=bear, wear='apron'), 330, 850.2, 1.25); Y.put(waterwheel(100), 660, 760, 1.5); W(rr(-140, -8, 280, 16, 3, WOOD), 660, 560, 1)
    Y.put(bridge(430, 90), 1290, 1010, 1.3); Y.who(C(angle_(), 1, kind=cat, hat='straw'), 1230, 1009, 1.25, up=122); Y.who(C('', kind=rabbit), 1360, 1009, 1.25, up=122)
    for x, y, k, q, k_ in ((1880, 1160, 1.15, CORAL, fox), (560, 1230, 1.0, GREEN, mouse)): Y.put(rowboat(pal(k_, wear='shirt', col=BLUE, hat='straw', hatcol=q), q), x, y, k); face(pg, x - 14 * k, y - 10 * k, .9 * k)
    for x, y in ((1660, 1130), (2330, 1340), (900, 960), (380, 1340), (2100, 1240)): Y.put(ducky(), x, y, 1)
    Y.put(cottage('#efe3cb', GREEN, CORAL, 7), 1800, 830, 1.6); Y.put(shed(170, WOOD, CORAL), 2280, 860, 1.4); Y.put(well(), 2060, 900, 1.5); Y.put(washing(330, 8), 1340, 700, 1.15); [Y.put(rr(-5, -100, 10, 100, 2, DARK), x, 800, 1.1) for x in (1340, 1720)]; Y.put(bigtree(3), 960, 740, 1.3); Y.put(bigtree(5), 2440, 1060, 1.6); Y.put(bigtree(8, bits=apple()), 60, 1200, 1.2)
    for x, y, k_, h, kk in ((1150, 830, pig, sack(MUST), .6), (520, 960, goat, sack(), .6), (1500, 860, sheep, shirt_(BLUE), .8), (2180, 960, cow, bucket(), .7), (1620, 940, squirrel, hamper([apple(), apple(), apple()]), .7), (1040, 1400, dog, hamper([apple(), apple(), apple()]), .7), (1440, 1390, polarbear, g(apple()), .9), (760, 1370, penguin, angle_(), 1), (260, 1560, frog, flowers(0), .7), (900, 1590, owl, book(BLUE), .8), (2260, 1580, bear, kite(CORAL), .6)): Y.who(C(h, kk, kind=k_), x, y, 1.27)
    Y.flat(mat(300, 76, CORAL), 1780, 1470, 1.5); Y.who(C(cupcake(), .9, kind=mouse), 1670, 1440, 1.25); Y.who(C(loaf(), .8, kind=rabbit), 1890, 1440, 1.25); Y.put(hamper([loaf(), apple(), loaf()]), 1780, 1440, 1.1); Y.put(barrow([g(pumpkin(), -22, -58, .8), g(pumpkin(), 18, -58, .8), g(pumpkin(), 0, -84, .7)]), 560, 1510, 1.6); Y.put(cart([g(sack(), -32, -54, .9), g(sack(MUST), 6, -54, .9), g(sack(), 40, -54, .8)]), 1340, 1570, 1.4)
    small = [bushy(1, bits=(WHITE, CORAL)), sack(), g(pumpkin(), 0, -30), picket(110), reed(1), stump(), g(flower(4, 60)), logs(), bushy(2, bits=(MUST, PINK)), crate(apple), rock(1), kegs(), g(flower(0, 60)), hen_(), reed(3), birdhouse(CORAL), crate(cabbage, 4), rock(0), flowers(2), log(), milkcan(), fern(LEAF), haybale(), pots3()]
    Y.stuff(45, small, (40, F + 80, PW - 40, PH - 16), wet, 120); fill(pg, 46, 190, MEADOW, (30, F + 30, PW - 30, PH - 10), (.8, 1.1), 62, off=lambda x, y: wet(x, y, 22)); [pg.floor.append(g(pad_(i % 2), x, y, 1.2)) for i, (x, y) in enumerate(((1560, 1090), (1090, 970), (2240, 1370), (700, 1160), (180, 1400), (2430, 1400), (1980, 1190)))]; Y.done(); return pg
def ducky(): return p('M-34 -10Q-30 6 0 6Q30 6 32 -16Q20 -14 12 -18Q-14 -14 -34 -22Z', WHITE) + c(20, -30, 14, WHITE) + p('M32 -32L48 -27L32 -23Z', '#dca25b') + c(23, -33, 2.4, INK) + p('M-20 -12Q-6 4 10 -10Q-6 -16 -20 -12Z', deep(CREAM)) + ln('M-40 6q12 6 24 0t24 0t24 0', '#cfe3e6', 4)


def spa():
    """온천 마을: 김이 나는 돌 온천과 기와집, 단풍나무"""
    F = 600; pg = land('#e3e6da', '#cdbf9f', F, [(300, 90, 1.4), (1900, 80, 1.5)], [(330, 120, '#ccd6c2'), (430, 80, '#bccbb0')]); W = pg.put; C = Cast(31, hats=.15); r = random.Random(31)
    pg.under(''.join(rr(i * 112 - (j % 2) * 50 + r.randint(-10, 10), F + 14 + j * 52, r.randint(70, 100), 42, 18, r.choice(['#c4b594', '#d5c8a9', '#c9ba99'])) for j in range(21) for i in range(24)))
    for i in range(16): W([bamboo(i, 360), bigtree(i, '#d18f72', '#b9775c'), fir(0, 0, 2, '#8fae92'), bigtree(i, '#dcb06a', '#c4964f')][i % 4], 30 + i * 164, 500 + (i * 37) % 50, 1.1)
    for x, w, k in ((420, 560, 1.35), (1250, 460, 1.15), (2060, 560, 1.35)): W(tilehouse(w, ''.join(g(screen_(w / 8 - 6, 134), -w * 3 / 8 + i * w / 8, -22) for i in range(7) if i not in (3,)) + g(p('M-36 0H36V46H-36Z', CORAL) + ln('M-12 4V46M12 4V46', deep(CORAL), 3) + ln('M-14 32q-5 -8 0 -16M0 32q-5 -8 0 -16M14 32q-5 -8 0 -16', WHITE, 4), 0, -164)), x, F + 20, k); [W(paperlamp([CORAL, MUST][i % 2], 6), x + (i - 1.5) * w * k / 3.4, F + 20 - 168 * k, 1.0) for i in range(4)]
    [pg.friend(C(h, .8, kind=k_), x, F + 4, 1.2) for x, k_, h in ((300, owl, mug(GREEN)), (540, fox, folded()), (1250, goat, teapot(BLUE)), (1960, pig, folded()), (2200, cat, mug(CORAL)))]
    Y = Yard(pg); P = [(620, 990, 860, 270, [(-240, 10, bear), (-70, -40, rabbit), (110, 20, dog), (270, -20, mouse)]), (1840, 1020, 900, 280, [(-270, -10, polarbear), (-90, 30, sheep), (90, -40, frog), (270, 10, penguin)]), (1220, 1400, 700, 230, [(-170, 0, cow), (20, -30, squirrel), (190, 10, goat)])]
    for x, y, w, h, who in P:
        pg.under(g(pool(w, h, int(x)), x, y))
        for dx, dy, k_ in who: Y.put(soaking(pal(k_, dx % 3 == 0) + g(rr(-20, -8, 40, 10, 4, WHITE) + rr(-16, -15, 32, 9, 4, [CORAL, BLUE, MUST][abs(dx) % 3]), 0, TOP[k_] + 8)), x + dx, y + dy, 1.32); face(pg, x + dx, y + dy + 45, 1.32)
        Y.put(poolrim(w, h, int(x)), x, y + h * .3); [Y.put(steam(), x + dx, y - h * .22, 1.3) for dx in (-w * .16, w * .06, w * .28)]
    Y.all = [v if not (v[3] and any(abs(v[3][0] - x) < 1 and abs(v[3][1] - (y + h * .3)) < 1 for x, y, w, h, _ in P)) else (v[3][1] + 40, v[1], (lambda x=v[3][0], y=v[3][1]: next(pg.put(poolrim(w, h, int(a)), a, b) for a, b, w, h, _ in P if abs(a - x) < 1)), None) for v in Y.all]
    for x, y, q, k_ in ((180, 1400, BLUE, pig), (2300, 1420, CORAL, owl)): Y.put(woodtub(g(pal(k_), 0, -26, .92)), x, y, 1.75); face(pg, x, y - 45, 1.61)
    for x, y in ((1180, 780), (90, 1130), (2420, 1120), (760, 1560), (1700, 1580)): Y.put(stonelamp(), x, y, 1.5)
    bench_(Y, C, 480, 1530, 440, [dict(hold=mug(GREEN), hk=.9, kind=rabbit), dict(hold=bun(), hk=.9, kind=bear)], [(teapot(GREEN), .9), (steamer(2), .8), (mug(CORAL), 1), (plates(), 1)], '#a5715c'); Y.put(bridge(300, 60, CORAL), 1240, 1050, 1.25); Y.who(C(tub_(60, MUST), .8, kind=mouse), 1240, 1049, 1.25, up=84); Y.who(C(side(broom()), .75, kind=squirrel), 1200, 880, 1.25)
    for x, y, k_, h, kk in ((260, 1230, cat, folded(), .7), (960, 1230, fox, tub_(60, WOOD), .8), (1560, 1270, sheep, folded(), .7), (2060, 1300, dog, hamper([apple(), apple(), apple()]), .7), (1900, 1560, frog, paperlamp_(), .8), (2120, 1580, cow, side(broom()), .75), (980, 1590, penguin, mug(CORAL), .9)): Y.who(C(h, kk, kind=k_, wear='scarf'), x, y, 1.27)
    small = [rock(0), bushy(1, bits=(CORAL, WHITE)), stonelamp(), tub_(70, WOOD), rock(1), fern(), bucket(), hamper([folded_(), folded_(), folded_()]), plant(4), stool(), bushy(2, '#d18f72', '#b9775c'), g(folded(), 0, 0, 1.1), rock(2), lampstand(), vase(BLUE, 0), bench(), bushy(3, bits=(PINK, MUST)), jugs(), woodtub(), steamer(2), reed(2), pots3(), barrel_(), fern(LEAF)]
    off = lambda x, y: any(((x - a) / (w / 2 + 60)) ** 2 + ((y - b) / (h / 2 + 56)) ** 2 < 1 for a, b, w, h, _ in P); Y.stuff(47, small, (40, F + 80, PW - 40, PH - 16), off, 120); fill(pg, 48, 160, [petal('#cf8b6a'), petal('#dcb868'), petal(CORAL), g(rock(1), 0, 0, .4), petal(LEAF), c(0, 0, 7, WHITE), petal('#b9775c')], (30, F + 40, PW - 30, PH - 10), (.8, 1.15), 66, off=off); Y.done(); return pg
def folded_(): return g(folded(), 0, 0, .7)


def desert():
    """사막 오아시스 시장: 낙타와 양탄자, 야자나무"""
    F = 640; pg = land('#dfe6df', '#e8d3aa', F, [(500, 90, 1.2), (1700, 110, 1.3)], [(430, 90, '#ecdcb8'), (520, 60, '#e6d0a4')]); W = pg.put; C = Cast(32, hats=.4); r = random.Random(32); pg.under(c(2180, 170, 70, '#f4dfa6'))
    pg.under(''.join(rr(i * 104 - (j % 2) * 50 + r.randint(-8, 8), F + 14 + j * 48, r.randint(76, 96), 40, 8, r.choice(['#e2cb9f', '#ecdab4', '#e5d0a6'])) for j in range(22) for i in range(26)))
    for i, x in enumerate((140, 420, 720, 1010, 1300, 1600, 1900, 2190, 2430)):
        w, h = 230 + (i % 3) * 40, 300 + (i * 83) % 130; W(desertarch(w, h, ['#e6cfa6', '#dfc49a', '#ecd9b6'][i % 3], ['#a98c70', NAVY, CORAL][i % 3], i), x, F + 10, 1)
        if i % 2 == 0: W(dome(150, [BLUE, CORAL, GREEN, LAV, MUST][i // 2]), x, F - h + 4, .95)
    for i, x in enumerate((270, 570, 870, 1160, 1450, 1750, 2050, 2320)): W(hangrug([CORAL, NAVY, GREEN, MUST][i % 4], [NAVY, MUST, CORAL, BLUE][i % 4]), x, F - 270 + (i % 2) * 40, 1.25); W(palm(i, 260), x + 40, F + 20, 1.2)
    W(bunting(820, 0, 40), 20, 200); W(bunting(820, 3, 40), 840, 210); W(bunting(820, 5, 40), 1660, 200); Y = Yard(pg)
    G = [([(spice(), 0, .85)], g(jar(MUST), 0, -14, .5)), ([(vase(BLUE, 0), -56, .7), (vase(CORAL, 2), -20, .6), (vase(MUST, 1), 18, .8), (vase(GREEN, 0), 56, .7)], g(vase(BLUE, 0), 0, -14, .38)), ([(rolls3(), -20, .7), (folded(), 52, .7)], g(gem(CORAL), 0, -16, .7)), ([(crate(apple), -36, .6), (crate(grapes), 36, .6)], g(grapes(), 0, -29, .4)), ([(lantern__(CORAL), -58, .7), (lantern__(BLUE), 58, .7)], g(star(), 0, -29, .5))]
    for i, (x, y, q) in enumerate(((190, 890, CORAL), (560, 880, BLUE), (1700, 880, GREEN), (2060, 890, MUST), (2360, 1240, LAV))): stall(Y, C, x, y, q, *G[i], 1.4)
    pg.under(g(pool(720, 260, 9), 1180, 1080)); Y.put(palm(11, 240), 830, 1050, 1.5); Y.put(palm(12, 240), 1530, 1060, 1.5); Y.put(duck_(), 1080, 1080, 1.1); Y.put(duck_(), 1290, 1110, 1); Y.put(pad_(1), 1190, 1040, 1.5); Y.all.append((1190, 0, lambda: pg.put(poolrim(720, 260, 9), 1180, 1080), None))
    for x, y, q in ((420, 1180, '#d9b48a'), (1900, 1170, '#cfa57a'), (1180, 860, '#dfc09a')): Y.put(camel(q), x, y, 1.6)
    for x, y, w, q, b in ((360, 1460, 420, CORAL, NAVY), (1300, 1480, 460, NAVY, CORAL), (2080, 1500, 420, GREEN, MUST)): pg.under(g(carpet(w, 150, q, b), x, y, 1.25))
    for x, y, k_, h, kk in ((230, 1400, fox, teapot(MUST), .7), (490, 1410, bear, mug(CORAL), .9), (1130, 1410, rabbit, carpet_(), .5), (1310, 1380, goat, openbook(), .9), (1490, 1410, sheep, vase(BLUE, 1), .8), (1950, 1430, cat, gui(), .5), (2210, 1430, pig, drum(CORAL), .5)): Y.put(cushion(BRIGHT[x % 7]), x, y - 1, 1.3); Y.who(C(h, kk, kind=k_), x, y, 1.27)
    Y.put(cafe(MUST), 360, 1450, 1.4); Y.on(teapot(BLUE), 340, 1450, 78, .7); Y.on(plates(), 390, 1450, 78, .7)
    for x, y, k_, h, kk in ((680, 1210, dog, '', 1), (760, 1360, mouse, vase(CORAL, 0), .6), (1660, 1240, frog, bucket(), .7), (930, 1560, squirrel, rolls3(), .5), (1720, 1590, polarbear, hamper([apple(), apple(), apple()]), .7), (370, 980, owl, folded(), .7), (2230, 1060, cow, spice(), .45), (1440, 900, penguin, '', 1)): Y.who(C(h, kk, kind=k_), x, y, 1.27)
    small = [vase(BLUE, 0), rolls3(), spice(), plant(1), rock(1), vase(CORAL, 2), crate(apple), cushion(CORAL), g(vase(MUST, 1), 0, 0, 1.2), sack(), plant(1, MUST), lantern__(CORAL), jugs(), trunk(), vase(GREEN, 0), cushion(BLUE), hamper([apple(), apple(), apple()]), rock(0), vase(LAV, 2), drum(MUST), kegs(), plant(5), chest(), carpet_()]
    off = lambda x, y: ((x - 1180) / 420) ** 2 + ((y - 1080) / 180) ** 2 < 1; Y.stuff(49, small, (40, F + 80, PW - 40, PH - 16), off, 120); fill(pg, 50, 130, [petal('#c9a96e'), g(rock(1), 0, 0, .4), petal(CORAL), c(0, 0, 7, WHITE), petal(LEAF), tuft(0, 0, '#b9b27f'), gem_(), petal(MUST)], (30, F + 40, PW - 30, PH - 10), (.8, 1.1), 74, off=off); Y.done(); return pg
def lantern__(col): return g(lantern(col, 0), 0, -54)
def carpet_(): return rr(-40, -22, 80, 22, 11, CORAL) + c(-30, -11, 11, lite(CORAL)) + c(-30, -11, 4, CORAL) + rr(-8, -22, 7, 22, 0, MUST) + rr(16, -22, 7, 22, 0, MUST)
def duck_(): return ducky()
def gem_(): return g(gem(BLUE), 0, 0, .5)


def sheepfarm():
    """양 목장: 빨간 헛간과 건초, 털실 잣는 자리"""
    F = 620; pg = land('#d8e6e4', FIELD, F, [(420, 90, 1.5), (1150, 130, 1.2), (1750, 80, 1.6), (2300, 140, 1.2)], [(330, 120, '#cbdab6'), (420, 90, '#bdd0a6'), (510, 70, '#b1c79a')], 360, '#a8bd8f'); W = pg.put; C = Cast(33, hats=.6)
    for i in range(18): W(g(sheep()), 60 + i * 142, 400 + (i * 67) % 130, .34 + (i % 3) * .05)
    for i in range(14): W([tree(0, 0, 1.3, GREEN, LEAF), fir(0, 0, 1.4, '#8fae92')][i % 2], 30 + i * 186, 520 + (i * 29) % 50, .8)
    Y = Yard(pg); Y.put(barn(), 560, 860, 1.6); Y.who(C(hay_(), .9, kind=cow), 560, 860.2, 1.3); Y.put(silo(), 940, 830, 1.45); Y.put(cottage('#efe3cb', BLUE, CORAL, 2), 1330, 800, 1.7); Y.put(shed(190, WOOD, GREEN), 1720, 780, 1.4); Y.put(windmill(), 2180, 830, 1.15); Y.put(bigtree(4), 1960, 800, 1.3); Y.put(bigtree(6, bits=apple()), 90, 860, 1.5); Y.put(bigtree(9), 2430, 860, 1.4)
    def pen(x, y, w): [Y.put(picket(110), x - w / 2 + 55 + i * 110, y, 1.05) for i in range(int(w // 110))]
    pen(1960, 990, 900); pen(1960, 1260, 900)
    for i, (x, y) in enumerate(((1600, 1100), (1740, 1170), (1880, 1090), (2020, 1180), (2160, 1100), (2300, 1180), (2420, 1100), (1960, 1235))): Y.who(sheep(int(i % 5 == 3)), x, y, 1.05)
    Y.who(C(side(broom()), .75, kind=dog, wear='shirt'), 1470, 1130, 1.28)
    A = [(hamper([yarnball(CORAL), yarnball(BLUE), yarnball(MUST)]), .9), (folded(), .85), (thread(CORAL), 1.1), (g(cheese(), 0, -30), .8), (milkcan(), .8), (thread(BLUE), 1.1), (jar(MUST), .9)]
    bench_(Y, C, 480, 1150, 620, [dict(hold=g(cheese(), 0, -26), hk=.8, kind=goat, wear='apron'), dict(hold=milk_(), hk=.8, kind=rabbit), dict(hold=folded(), hk=.7, kind=pig, wear='apron')], A, WOOD, lite(BLUE, .4)); bench_(Y, C, 1240, 1340, 560, [dict(hold=yarnball(CORAL), hk=1, kind=cat), dict(hold=sock_(BLUE), hk=.8, kind=mouse), dict(hold=folded(), hk=.7, kind=owl)], A[2:] + A[:2], WOOD, lite(CORAL, .4))
    Y.put(spinwheel(), 260, 1420, 1.9); Y.who(C(yarnball(MUST), 1, kind=squirrel), 420, 1420, 1.27); Y.put(spinwheel(), 640, 1460, 1.7); Y.who(C(yarnball(BLUE), 1, kind=bear), 780, 1470, 1.27); Y.put(washing(360, 6), 960, 960, 1.25); [Y.put(rr(-5, -100, 10, 100, 2, DARK), x, 1068, 1.1) for x in (960, 1410)]
    Y.put(cart([g(haystack(), 0, -48, 1.1)]), 1620, 1480, 1.6); Y.who(C('', kind=polarbear), 1800, 1490, 1.3); Y.flat(mat(280, 74, MUST), 2150, 1530, 1.45); Y.who(C(loaf(), .8, kind=fox), 2050, 1496, 1.25); Y.who(C(milk_(), .8, kind=frog), 2260, 1500, 1.25); Y.put(hamper([loaf(), g(cheese(), 0, 0), loaf()]), 2150, 1500, 1.1)
    for x, y, k_, h, kk in ((2390, 1400, penguin, bucket(), .7), (100, 1290, mouse, hamper([egg(), egg(), egg()]), .7), (1000, 1580, rabbit, sheepy(), .5), (1400, 1590, goat, hay_(), .9), (120, 1600, cow, milkcan(), .7)): Y.who(C(h, kk, kind=k_), x, y, 1.27)
    small = [haybale(), g(sheep(), 0, 0, .7), milkcan(), bushy(1, bits=(WHITE, CORAL)), hen_(), haystack(), crate(apple), picket(110), g(flower(4, 60)), hamper([yarnball(CORAL), yarnball(BLUE), yarnball(LAV)]), hen_(), sack(), bushy(2, bits=(MUST, PINK)), log(), milkcan(), haybale(), g(pumpkin(), 0, -30), g(sheep(1), 0, 0, .7), stump(), flowers(0), hen_(), crate(cabbage, 4), rock(1), barrel_()]
    off = lambda x, y: x > 1480 and 960 < y < 1280; Y.stuff(51, small, (40, F + 100, PW - 40, PH - 16), off, 120); fill(pg, 52, 200, MEADOW, (30, F + 40, PW - 30, PH - 10), (.8, 1.1), 62); Y.done(); return pg
def yarnball(col): return c(0, -16, 17, col) + ln('M-14 -22Q0 -12 14 -22M-15 -12Q0 -2 14 -10M-4 -32Q-12 -16 -2 0M8 -30Q2 -14 10 -2', lite(col), 3)
def hay_(): return g(haybale(), 0, 0, .8)
def milk_(): return g(milkcan(), 0, 0, .7)
def sheepy(): return g(sheep(), 0, 6, .9)


def canal():
    """비 오는 운하 마을: 색색 집과 배, 우산 쓴 친구들"""
    F = 640; pg = land('#cdd8da', '#cfc4ae', F, [(260, 80, 1.8), (800, 60, 1.6), (1400, 90, 1.9), (2000, 60, 1.7), (2400, 110, 1.5)]); W = pg.put; C = Cast(34, hats=.2); r = random.Random(34)
    for i in range(13): w = 176 + (i % 3) * 20; W(townhouse(w, 360 + (i * 71) % 90, ['#efe3cb', '#e6cdb9', '#dfe0d2', '#d9dce0', '#ecdcc0'][i % 5], [CORAL, NAVY, '#b98f72', LAV, GREEN][i % 5], i, timber=i % 2), 70 + i * 196, F + 6, 1)
    stone = lambda y0, y1, seed: ''.join(rr(i * 92 - (j % 2) * 40 + r.randint(-6, 6), y0 + j * 44, r.randint(66, 84), 36, 11, r.choice(['#c4b8a1', '#d6ccb7', '#cabfa9'])) for j in range(int((y1 - y0) // 44)) for i in range(29))
    A0, A1 = 900, 1230; pg.under(stone(F + 14, A0 - 20, 1) + rr(0, A0 - 24, PW, 20, 0, '#a89d88') + rr(0, A0 - 4, PW, 40, 0, '#b9ae99') + rr(0, A0 + 30, PW, A1 - A0 - 30, 0, '#9dbfc6') + ''.join(ln(f'M{r.randint(0, 2400)} {r.randint(A0 + 50, A1 - 10)}q18 -8 36 0t36 0', '#c5dade', 4) for _ in range(90)) + ''.join(el(r.randint(20, 2470), r.randint(A0 + 50, A1 - 10), 16, 5, 'none', 'stroke="#d5e5e8" stroke-width="3"') for _ in range(40)) + rr(0, A1, PW, 26, 0, '#a89d88') + stone(A1 + 32, PH + 40, 2))
    Y = Yard(pg); [Y.put(rr(-4, -46, 8, 46, 2, NAVY), x, A0 - 14, 1) for x in range(30, PW, 90)]; Y.put(rr(-PW / 2, -50, PW, 7, 3, NAVY), PW / 2, A0 - 13.9, 1)
    for x, y, q, i in ((420, 1060, NAVY, 0), (2050, 1070, CORAL, 1)): ks = [[bear, fox, cat], [pig, sheep, dog]][i]; Y.put(canalboat([pal(k_, wear='shirt', col=BRIGHT[j]) for j, k_ in enumerate(ks)], q), x, y, 1.75); [face(pg, x + v * 1.75, y - 8 * 1.75 - 0, .98) for v in (-58, -5, 48)]
    for x, y, q, k_, uq in ((820, 1190, GREEN, rabbit, CORAL), (1650, 1190, MUST, goat, BLUE), (120, 1200, CORAL, mouse, GREEN)): Y.put(punt(g(rainpal(pal(k_, wear='shirt', col=BLUE), uq), 0, -14, 1), q, g(crate(apple), 74, -24, .6)), x, y, 1.2); face(pg, x, y - 17, 1.2)
    Y.put(bridge(420, 120), 1250, A1 + 20, 1.35); [Y.who(rainpal(C(h, .7, kind=k_), q), x, A1 + 19, 1.2, up=168 - abs(x - 1250) * .12) for x, k_, h, q in ((1180, frog, '', MUST), (1320, penguin, gift(CORAL), LAV))]; [Y.put(ducky(), x, y, 1) for x, y in ((640, 1000), (1500, 1040), (1000, 1070), (2350, 1200), (1880, 1200), (330, 1210))]
    for i, x in enumerate((150, 420, 690, 960, 1240, 1510, 1790, 2070, 2350)): Y.who(rainpal(C([hamper([loaf(), apple(), loaf()]), '', gift(BLUE), flowers(i), ''][i % 5], .7), BRIGHT[i % 7]), x, 790 + (i % 2) * 36, 1.2)
    for i, (x, q) in enumerate(((300, CORAL), (820, GREEN), (1660, MUST), (2200, BLUE))): stall(Y, C, x, 1470 + (i % 2) * 14, q, *FRUITS[[0, 8, 3, 6][i]], 1.4)
    for i, (x, y, k_) in enumerate(((100, 1400, owl), (560, 1420, dog), (1050, 1430, bear), (1420, 1430, squirrel), (1920, 1420, cow), (2420, 1430, cat), (560, 1620, mouse), (1120, 1620, polarbear), (1480, 1600, pig), (1960, 1620, fox))): Y.who(rainpal(C([umbrella_(), '', sack(), gift(MUST), boots(CORAL)][i % 5], .6, kind=k_), BRIGHT[(i * 3) % 7]), x, y, 1.27)
    small = [flowers(0), puddle(), crate(apple), lampost_(), umbstand(), plant(4), puddle(), barrel_(), flowers(2, CORAL), bench(), crate(cabbage, 4), boots(MUST), puddle(), sack(), pots3(), kegs(), bollard(), jugs(), umbrella_open(CORAL), puddle(), bike(), umbrella_open(BLUE), boxes(), plant(3)]
    Y.stuff(53, small, (40, A1 + 70, PW - 40, PH - 16), None, 80); Y.stuff(153, small[::2] + small[1::4], (40, F + 60, PW - 40, A0 - 34), None, 40); fill(pg, 54, 110, [petal(LEAF), petal(CORAL), c(0, 0, 8, '#c5dade'), petal(MUST), sheet_(BLUE), c(0, 0, 6, WHITE)], (30, A1 + 50, PW - 30, PH - 10), (.7, 1), 64); fill(pg, 55, 50, [petal(LEAF), c(0, 0, 8, '#c5dade'), petal(MUST)], (30, F + 30, PW - 30, A0 - 40), (.7, 1), 64)
    Y.done(); r = random.Random(9); pg.put(ln(''.join(f'M{x} {y}l-5 24' for x, y in ((r.randint(0, PW), r.randint(0, 620)) for _ in range(240))), '#e6eded', 3), 0, 0); return pg
def umbrella_(): return g(umbrella(), 0, 8, .7)
def umbrella_open(col): return p('M-62 0Q-50 -58 0 -60Q50 -58 62 0Q48 -10 31 0Q16 -10 0 0Q-16 -10 -31 0Q-48 -10 -62 0Z', col, 'transform="rotate(-24)"') + ln('M0 -4L18 34', DARK, 5)
def puddle(): return el(0, -8, 54, 13, '#b3cbd0') + el(-8, -10, 30, 6, '#c9dde0') + el(18, -6, 12, 3.5, 'none', 'stroke="#e6eded" stroke-width="2.5"')


def ship():
    """커다란 돛단배 갑판: 돛과 밧줄, 바다 여행"""
    F = 780; pg = land('#d3e5e7', '#c9a27a', F, [(260, 160, 1.6), (900, 90, 1.4), (1600, 150, 1.5), (2250, 90, 1.7)]); W = pg.put; C = Cast(35, hats=.5); r = random.Random(35)
    pg.under(rr(0, 470, PW, 330, 0, '#a5cad1') + p('M0 560Q600 530 1200 566T2496 550V800H0Z', '#97c0c9') + ''.join(ln(f'M{r.randint(0, 2400)} {r.randint(486, 690)}q18 -8 36 0t36 0', '#c5dfe3', 4) for _ in range(80)) + p('M0 480V420Q140 380 300 480Z', '#b5cba9') + ln(''.join(f'M0 {y}H{PW}' for y in range(F + 40, PH, 40)) + ''.join(f'M{(j * 331 + i * 260) % PW} {F + 40 + j * 40}v40' for j in range(23) for i in range(10)), '#b9926b', 4))
    W(tower(), 110, 440, .7); [W(s_, x, y, k) for s_, x, y, k in ((sailboat(hull=GREEN), 420, 540, .6), (sailboat(hull=BLUE, stripe=MUST), 2380, 560, .8), (whale(), 1560, 640, 1.6), (sailboat(), 1010, 530, .5))]; [W(gull(), x, y, k) for x, y, k in ((180, 260, .9), (560, 120, .8), (1000, 220, .8), (1500, 90, .9), (2040, 260, .8), (2400, 330, .9))]
    W(rigging(420, 700), 330, F + 6, 1); W(rigging(420, 700), 1290, F + 6, 1); W(rigging(420, 700), 2180, F + 6, 1); [pg.friend(C('', kind=k_, wear='shirt'), x, y, 1.1) for x, y, k_ in ((300, 520, squirrel), (1320, 470, mouse), (2160, 560, cat))]
    W(mast(860, [(-850, 330, 200, CREAM), (-630, 520, 300, WHITE)]), 800, F + 50, 1); W(mast(900, [(-790, 360, 210, CREAM), (-560, 540, 280, WHITE)]), 1740, F + 50, 1); W(crowsnest(pal(fox, wear='shirt', col=BLUE, hat='cap', hatcol=CORAL)), 1740, 214, 1.3); face(pg, 1740, 214, 1.3)
    W(bunting(740, 0, 50), 40, 60); W(bunting(840, 3, 50), 830, 40); W(bunting(620, 5, 50), 1800, 50)
    for x in range(208, PW, 416): W(railing(416, WOOD), x, F + 14, 1)
    W(rr(0, -10, PW, 34, 0, DARK) + ln(f'M0 4H{PW}', PALE, 5), 0, F + 14); [W(ring(), x, F + 6, 1.4) for x in (560, 1040, 1520, 1990)]
    Y = Yard(pg); cabin = rr(-230, -250, 460, 250, 5, '#b98f6c') + ln('M-230 -200H230M-230 -150H230M-230 -100H230M-230 -50H230', '#a67d5c', 4) + rr(-256, -270, 512, 30, 6, DARK) + g(railing(480), 0, -268, .95) + p('M-46 0V-120Q-46 -168 0 -168Q46 -168 46 -120V0Z', NAVY) + c(28, -76, 5, MUST) + ''.join(c(x, -140, 38, MUST) + c(x, -140, 28, '#cfe0e2') + ln(f'M{x - 28} -140h56M{x} -168v56', MUST, 5) for x in (-140, 140)) + g(ledge(150, 'pots', 3), -140, -60, .9) + g(ledge(150, 'pots', 8), 140, -60, .9)
    Y.put(cabin, 2130, 1080, 1.35); W(helm(), 2040, 1080 - 392, 1.5); pg.friend(C('', kind=bear, wear='shirt', col=NAVY, hat='cap'), 2190, 1080 - 408, 1.35)
    A = [(map_(), 1), (globe(), .85), (telescope_(), 1), (jar(BLUE), .95), (stack(5, 3), .9), (tableclock(MUST), .9), (mug(CORAL), 1)]
    bench_(Y, C, 480, 1060, 640, [dict(hold=map_(), hk=.7, kind=goat, hat='straw'), dict(hold=openbook(BLUE), hk=.9, kind=owl), dict(hold=telescope_(), hk=.8, kind=rabbit)], A); bench_(Y, C, 1330, 1080, 560, [dict(hold=pan(BLUE), hk=.6, kind=pig, wear='apron', hat='chef'), dict(hold=g(fish(CORAL, DARK), 0, 0), hk=.8, kind=cat), dict(hold=loaf(), hk=.8, kind=polarbear, wear='apron', hat='chef')], [(bowl(CORAL), 1), (loaf(), 1), (fishes(), .6), (jar(MUST), .95), (plates(), 1)], WOOD, lite(BLUE, .4))
    Y.put(hammock(g(pal(sheep, 1), 0, -14, .85), 280), 930, 1290, 1.5); face(pg, 930, 1269, 1.27); [Y.put(rr(-8, -170, 16, 170, 3, WOOD), 930 + s * 210, 1300, 1.2) for s in (-1, 1)]; Y.put(chest(), 1500, 1340, 2); Y.who(C(gem(CORAL), .9, kind=mouse), 1370, 1350, 1.25); Y.who(C(gem(BLUE), .9, kind=frog), 1650, 1350, 1.25)
    for x, y, k_, h, kk in ((150, 1290, dog, coil(), .7), (400, 1330, penguin, g(fish(BLUE, NAVY), 0, 0), .8), (640, 1390, bear, side(broom()), .75), (1840, 1310, fox, gui(), .5), (2060, 1350, cow, drum(MUST), .5), (2320, 1310, squirrel, trumpet(), .8), (260, 1560, rabbit, bucket(), .7), (840, 1570, goat, barrel_(), .6), (1200, 1580, pig, coil(), .7), (1960, 1590, owl, telescope_(), .8)): Y.who(C(h, kk, kind=k_, wear='shirt'), x, y, 1.27)
    Y.put(rowboat('', CORAL), 1600, 1570, 1.6); Y.put(anchor(), 480, 1560, 2); Y.put(parrot_(), 1020, 1060, 1.6)
    small = [barrel_(), coil(), crate(apple), barrelof(apple), chest(), fishes(), kegs(), bollard(), sack(), bucket(), trap(), crate(corn), coil(), ring(), jugs(), barrelof(lambda: g(fish(BLUE, NAVY), 0, -10, .8, -70)), suitcase(MUST), anchor(), hamper([apple(), loaf(), apple()]), trunk(BLUE), crate(cabbage, 4), gull(0), lantern__(MUST), stack(9, 5)]
    Y.stuff(56, small, (40, F + 90, PW - 40, PH - 16), n=110); fill(pg, 57, 120, [seastar_(), g(fish(CORAL, DARK), 0, 0, .5), coil_(), petal(MUST), sheet_(BLUE), c(0, 0, 7, WHITE), g(gull(0), 0, 0, 1), gem_()], (30, F + 50, PW - 30, PH - 10), (.75, 1), 76); Y.done(); return pg
def parrot_(): return ln('M0 0V-80M-22 -80H22M-18 0H18', DARK, 7) + g(parrot(), 0, -108, 1)
def coil_(): return g(coil(), 0, 0, .6)


for art_, box_ in ((crab(), (-26, -42, 26, 16)), (octopus(), (-26, -30, 26, 12)), (turtle(), (-64, -20, -32, 12)), (jelly(), (-24, -28, 24, -4)), (g(jelly(), 0, 0), (-24, -28, 24, -4)), (seahorse(), (-30, -40, 10, 0)), (g(turtle(), 0, 0), (-64, -20, -32, 12)), (seal(), (-36, -100, 36, -46)), (hen(), (-26, -112, 26, -58)), (sheep(), (-32, -96, 32, -44)), (sheep(1), (-32, -96, 32, -44)), (whale(), (-46, -24, -10, 24)), (ducky(), (4, -46, 50, -14))):
    Page.heads[art_] = box_; Page.heads[g(art_)] = box_
    for k_ in (.8, .7, .55): Page.heads[g(art_, 0, 0, k_)] = tuple(v * k_ for v in box_)
Page.heads |= {camel(q_): (66, -166, 114, -124) for q_ in ('#d9b48a', '#cfa57a', '#dfc09a')}

PLACES = dict(winter=winter, camp=camp, market=market, train=train, balloon=balloon, undersea=undersea, windmill=windmill_, night=night, jungle=jungle, mill=mill, spa=spa, desert=desert, sheep=sheepfarm, canal=canal, ship=ship)
