"""숨은그림의 큰 그림: 집 안 열세 곳."""
from places import *  # noqa: F403

SHED = [petal(MUST), sheet_(BLUE), crayon(CORAL), petal(LEAF), button(BLUE), crayon(GREEN), petal(CORAL), sheet_(CORAL), g(star(), 0, 0, .6), c(0, 0, 8, WHITE)]


def shop():
    """동물 마을 가게: 화덕과 진열대, 벽을 채운 병과 빵"""
    F = 690; pg = hall('#e6dcc0', 'plank', '#cfa87e', F); W = pg.put; C = Cast(1)
    rafters(pg, 44, (560, 1500, 2060), foot=F); hang(pg, [herbs(0), panhang(), baskethang(), garlic(), herbs(1), lantern(), panhang(), herbs(2), baskethang(loaf()), garlic(), herbs(3), lantern(CORAL), panhang(), herbs(4), baskethang(carrot()), garlic(), herbs(1), panhang(), lantern(), herbs(2), baskethang()], 40)
    W(oven(), 300, F + 12, 1.62); W(ledge(200, 'dishes', 1), 90, 330, 1.05); W(ledge(170, 'jars', 2), 96, 440, 1.05); W(logs(), 80, F + 10, 1.2)
    for i, (x, ks) in enumerate(((700, ['jars', 'bread', 'bottles', 'jars', 'veg']), (938, ['bottles', 'jars', 'linen', 'jars', 'veg']), (1176, ['dishes', 'bottles', 'jars', 'bread', 'veg']), (1392, ['jars', 'jars', 'dishes', 'bottles', 'veg']))): W(rack(206, ks, i + 3, [WOOD, '#a5715c'][i % 2]), x, F + 8, 1.12)
    W(ladder(330, 46), 1060, F + 14); pg.friend(pal(squirrel, wear='apron', col=GREEN, hold=jar(CORAL), hk=.8), 1060, F - 150, 1.05)
    W(window(170, 170, cur=CORAL), 1780, 330, 1.3); W(ledge(260, 'pots', 7), 1780, 520, 1.15); W(picture(80, 64, g(apple(), 0, 0, .7), MUST), 1580, 250, 1.1); W(picture(70, 86, g(carrot(), 0, 0, .7), BLUE), 1590, 390, 1.1); W(counter(230, MINT), 1780, F + 10, 1.05); W(rack(210, ['dishes', 'linen', 'jars', 'linen', 'bottles'], 9), 2210, F + 8, 1.14); W(coats(), 2050, F + 10, 1.4); W(rack(140, ['gifts', 'books', 'jars', 'books', 'gifts'], 10, '#a5715c'), 2412, F + 8, 1.14)
    Y = Yard(pg); [pg.under(g(rug(w, h, q), x, y)) for x, y, w, h, q in ((1290, 1290, 700, 86, GREEN), (2080, 1420, 620, 80, CORAL), (560, 1560, 560, 60, MUST))]
    bench_(Y, C, 330, 960, 430, [dict(hold=loaf(), kind=bear, wear='apron', col=CORAL, hat='chef'), dict(hold=rollpin(), kind=pig, wear='apron', col=BLUE, hat='chef')], [(flourbag(), .9), (loaf(), 1), (bowl(BLUE), 1), (bun(), 1), (tray(bun()), .9), (pie(), .9)])
    Y.put(stall3([apple(), carrot(), cabbage()]), 880, 960, 1.45); Y.put(stall3([corn(), eggplant(), strawberry()]), 1280, 960, 1.45); Y.who(C(hamper([apple(), carrot(), apple()]), .7, kind=rabbit), 760, 1090); Y.who(C(hamper([corn(), loaf(), corn()]), .7, kind=mouse), 960, 1096, 1.1); Y.who(C(crate(apple, 4), .5, kind=goat), 1180, 1100)
    Y.who(C(kind=cow, wear='apron'), 1640, 890, 1.25); Y.put(counter(320, PALE), 1660, 960, 1.15); [Y.on(s, x, 960, 106, k) for s, x, k in ((till(), 1540, 1.1), (scale_(), 1660, 1.05), (jar(MUST, lid=BLUE), 1742, 1), (letters(4), 1800, .8))]
    Y.put(armchair(CORAL), 1960, 930, 1.5); Y.who(C(book(BLUE), 1, kind=fox, up=26), 1960, 931, 1.3); Y.put(lamp(170, MUST), 2110, 930, 1.2); Y.put(stack(7, 7), 2190, 940, 1.1)
    bench_(Y, C, 2090, 1370, 420, ['', dict(hold=teapot(BLUE), hk=.6), ''], [(mug(MUST), .9), (plates(), .9), (cupcake(), 1), (cake(), .9), (teapot(LAV), .8), (loaf(), .9)], cloth=lite(CORAL, .35)); Y.put(chair(), 1800, 1390, 1.25); Y.put(chair(s=-1), 2390, 1390, 1.25)
    Y.who(C(side(broom()), .75, kind=squirrel, wear='apron'), 1330, 1300, 1.3); Y.put(barrelof(apple), 1080, 1300, 1.3); Y.put(barrelof(corn), 1160, 1330, 1.25); Y.put(cat_nap(), 1480, 1340, 1.25)
    Y.put(umbstand(), 2430, 1160, 1.4); Y.put(cart([g(crate(pumpkin, 4), 0, -54, .95), g(crate(cabbage), 0, -92, .8)]), 760, 1390, 1.4); Y.who(C(kind=dog), 930, 1400, 1.25); Y.put(table(260, 60, WOOD, lite(GREEN, .3)), 330, 1330, 1.3); [Y.on(s, x, 1330, 86, k) for s, x, k in ((loaf(), 200, 1.1), (hamper([loaf(), bun(), loaf()]), 290, .95), (tray(bun()), 390, 1), (pie(), 465, .9))]; Y.who(C(loaf(), .9, kind=polarbear), 560, 1300)
    Y.who(C(gift(CORAL), .7, kind=mouse), 460, 1560, 1.15); Y.who(C(jar(MUST), .9, kind=frog), 640, 1564, 1.15); Y.put(trunk(), 550, 1600, 1.3); Y.who(C(hamper([strawberry(), apple(), strawberry()]), .7), 1250, 1560); Y.who(C(sack(), .6), 1700, 1580); Y.put(rocker(), 2300, 1600, 1.3)
    small = [crate(apple), hamper([loaf(), loaf(), bun()]), sack(), plant(4, BLUE), crate(corn), kegs(), hamper([egg(), egg(), egg()]), jugs(), crate(cabbage, 4, PALE, .5), plant(3), boxes(), g(pumpkin(), 0, -30), stool(), flourbag(), crate(strawberry), plant(0, MUST), pots3(), stack(5, 5), crate(eggplant, 4), hamper([carrot(), corn(), carrot()]), tub_(70, BLUE), sack(MUST), crate(pumpkin, 4, WOOD, .5), milkcan(), gift(LAV)]
    Y.stuff(1, small, (40, F + 80, PW - 40, PH - 16)); fill(pg, 2, 150, [apple(), petal(LEAF), g(carrot(), 0, 0, .8, 60), egg(), petal(MUST), g(strawberry(), 0, 0, .9), g(corn(), 0, 0, .8, 70), petal(CORAL)], (30, F + 30, PW - 30, PH - 10), (.38, .55), 74); Y.done(); return pg


def toys():
    """장난감 가게: 장난감으로 가득한 벽과 큰 인형의 집, 기찻길"""
    F = 740; pg = hall('#d3e0dc', 'dot', '#dcc09a', F); W = pg.put; C = Cast(2)
    pg.put(rr(0, 0, PW, 34, 0, CORAL) + ln(f'M0 28H{PW}', deep(CORAL), 5), 0, 0); hang(pg, [ln('M0 -40V0', '#a59a83', 3) + s for s in (kite(MUST), plane(CORAL), g(skyballoon(teddy(), BLUE), 0, 130, .55), plane(BLUE), kite(LAV), g(airship(), 0, 100, .5), plane(GREEN), kite(CORAL), g(skyballoon(teddy('#b9b4ac'), MUST), 0, 130, .55), plane(LAV), kite(GREEN))], 84, 110, PW - 110, 1.35)
    for i, (x, w, ks) in enumerate(((136, 224, ['toys', 'gifts', 'toys', 'toys', 'toys']), (380, 224, ['toys', 'toys', 'books', 'toys', 'gifts']), (1010, 230, ['toys', 'toys', 'toys', 'gifts', 'toys']), (1260, 230, ['gifts', 'toys', 'toys', 'toys', 'books']), (2130, 224, ['toys', 'toys', 'gifts', 'toys', 'toys']), (2370, 224, ['books', 'toys', 'toys', 'gifts', 'toys']))): W(rack(w, ks, i + 20, [CORAL, BLUE, GREEN, MUST][i % 4], 72), x, F + 8, 1.12)
    W(window(190, 200, cur=MUST), 690, 370, 1.25); W(ledge(280, 'toys', 31, CORAL), 690, 610, 1.1); W(dollhouse(), 1640, F + 14, 3.6); W(wallclock(LAV), 1900, 270, 1.6); W(picture(90, 70, g(clown(), 0, 0, .7), CORAL), 1910, 410, 1.2); W(ledge(170, 'toys', 33, BLUE), 1910, 560, 1.1); W(gift(MUST, CORAL), 1880, F + 10, 1.8)
    W(ladder(360, 46), 260, F + 16); pg.friend(pal(cat, wear='apron', col=CORAL, hold=teddy(), hk=.6), 260, F - 170, 1.05); W(ladder(330, 46), 1140, F + 16); pg.friend(pal(mouse, wear='shirt', col=MUST, hold=ball(), hk=.7), 1140, F - 130, 1.05)
    Y = Yard(pg); [pg.under(g(rug(w, h, q), x, y)) for x, y, w, h, q in ((1240, 1330, 880, 130, BLUE), (420, 1500, 660, 80, GREEN), (2080, 1480, 640, 86, CORAL))]
    pg.under(el(1240, 1330, 340, 74, 'none', f'stroke="{DARK}" stroke-width="22" stroke-dasharray="9 17"') + el(1240, 1330, 340, 74, 'none', f'stroke="{STEEL}" stroke-width="7"'))
    Y.put(toytrain(5), 960, 1290, 1.6); Y.put(blocks(1), 1250, 1330, 1.7); Y.who(C(blocks(2), .5, kind=bear), 1130, 1352, 1.3); Y.put(toytrain(4), 1330, 1420, 1.5); Y.who(C(toytrain(2), .5, kind=rabbit), 1490, 1350, 1.25); Y.put(house_mini(), 960, 1450, 1.2); Y.put(snowtree(1), 1600, 1300, .8)
    Y.who(C(kind=goat, wear='apron'), 800, 850, 1.3); Y.put(counter(420, CORAL), 800, 924, 1.15); [Y.on(s, x, 924, 106, k) for s, x, k in ((till(), 610, 1.1), (gift(BLUE), 690, 1), (teddy('#d9c3a5'), 890, 1.1), (balloons(5, 1), 980, .8))]
    Y.who(C(gift(CORAL), .7, kind=fox), 560, 1080); Y.who(C(teddy(), .6, kind=sheep), 720, 1090); Y.who(C(plane(BLUE), .8, kind=dog), 900, 1080)
    Y.put(rocker(), 1180, 1010, 1.7); Y.who(C(kind=frog, wear='shirt'), 1180, 1010.1, 1.0, up=92); Y.put(rocker(), 1390, 1040, 1.4)
    Y.put(tent(LAV), 2030, 1000, 1.7); Y.who(C(openbook(CORAL), .9, kind=owl), 2030, 1000.2, .95); Y.put(teddy(), 2220, 1000, 2.2); Y.put(teddy('#b9b4ac'), 2340, 1020, 1.8); Y.put(teddy('#e0cdb0'), 2436, 1040, 1.6)
    Y.put(sandbox(), 420, 1210, 1.5); Y.who(C('', kind=pig), 250, 1230); Y.who(C(bucket(), .8, kind=polarbear), 590, 1236); Y.put(xylo(), 90, 1100, 1.6); Y.put(drum(BLUE), 90, 1240, 1.5)
    for i, (x, k_) in enumerate(((230, cow), (400, squirrel), (570, penguin))): Y.who(C([blocks(3), drum(MUST), book(CORAL)][i], [.5, .5, .8][i], kind=k_), x, 1500 + (i % 2) * 14)
    Y.put(dollhouse(), 2080, 1420, 1.9); Y.who(C(teddy(), .55, kind=rabbit), 1900, 1470); Y.who(C(g(crown(), 0, 0, .8), .8, kind=mouse), 2250, 1470); Y.put(slide(pal(cat, wear='shirt', col=GREEN), BLUE), 1760, 1170, 1.5); face(pg, 1793, 1083, 1.08); Y.put(cradle(), 2400, 1300, 1.5); Y.put(chess(), 1690, 1540, 1.9); Y.who(C('', kind=fox), 1600, 1560); Y.who(C('', kind=hen, wear='', hat=''), 1790, 1560)
    small = [blocks(3), teddy(), drum(MUST), gift(BLUE), toytrain(3), ball(), xylo(), pinwheel(), rocker(), blocks(6), gift(CORAL), plane(LAV), teddy('#d9c3a5'), kite(MUST), stack(12, 5), dollhouse(), hamper([ball(), ball(), ball()]), drum(CORAL), chess(), blocks(0), boxes(), balloons(5, 3), paints(), toytrain(2)]
    Y.stuff(3, small, (40, F + 90, PW - 40, PH - 16)); fill(pg, 4, 150, [blocks(0), g(star(), 0, 0, .8), crayon(CORAL), c(0, 0, 13, BLUE), crayon(BLUE), rr(-13, -13, 26, 26, 5, MUST), c(0, 0, 13, CORAL), petal(GREEN), rr(-13, -13, 26, 26, 5, LAV)], (30, F + 30, PW - 30, PH - 10), (.5, .75), 76, off=lambda x, y: abs(((x - 1240) / 340) ** 2 + ((y - 1330) / 74) ** 2 - 1) < .5); Y.done(); return pg


def slope(pg, F, col=WOOD, rise=430, flat=1100):
    """비스듬한 다락 지붕"""
    a, b = (PW - flat) / 2, (PW + flat) / 2; pg.under(p(f'M0 0H{PW}V{rise}L{b:.0f} 60H{a:.0f}L0 {rise}Z', col) + ln(''.join(f'M{x} 0V{rise - (rise - 60) * x / a:.0f}M{PW - x} 0V{rise - (rise - 60) * x / a:.0f}' for x in range(56, int(a), 56)), deep(col), 4))
    pg.put(p(f'M0 {rise + 30}L{a:.0f} 60H{b:.0f}L{PW} {rise + 30}V{rise - 16}L{b + 12:.0f} 24H{a - 12:.0f}L0 {rise - 16}Z', deep(col, .82)), 0, 0)
    for x in (a, b): pg.put(rr(-17, 0, 34, F - 60, 0, deep(col, .9)), x, 60)


def clock():
    """다락방 시계 공방: 비스듬한 지붕 아래 시계와 톱니바퀴"""
    F = 730; pg = hall('#ead9bd', 'plank', '#bf9872', F); W = pg.put; C = Cast(3); slope(pg, F)
    for i, (x, y, s, k) in enumerate(((760, 190, wallclock(CORAL), 1.8), (900, 150, cuckoo(GREEN), 1.2), (1030, 210, wallclock(BLUE), 1.4), (1150, 150, cuckoo(CORAL), 1.2), (1290, 200, wallclock(MUST), 2.1), (1430, 150, cuckoo(BLUE), 1.2), (1560, 200, wallclock(GREEN), 1.5), (1690, 160, wallclock(LAV), 1.7), (760, 340, cuckoo(BLUE), 1.1), (1040, 350, wallclock(MUST), 1.2), (1560, 340, cuckoo(MUST), 1.2), (1710, 350, wallclock(CORAL), 1.3), (510, 340, wallclock(MINT), 1.3), (1990, 350, wallclock(BLUE), 1.4), (360, 440, cuckoo(CORAL), 1), (2140, 440, cuckoo(GREEN), 1.1))): W(s, x, y, k)
    W(window(200, 220, cur=LAV), 900, 430, .95); W(window(200, 220, cur=LAV), 1430, 430, .95); W(gear(MUST, 60), 1165, 400, 1.35); W(gear(CORAL, 40), 1258, 452, 1.1); W(gear(BLUE, 34), 1090, 482, 1.2); W(gear(STEEL, 26), 1186, 520, 1)
    for x, k, q in ((60, 1.1, WOOD), (170, 1.35, '#a5715c'), (300, 1.2, WOOD), (2190, 1.2, '#a5715c'), (2320, 1.35, WOOD), (2440, 1.1, '#a5715c')): W(longcase(q), x, F + 10, k)
    for i, (x, ks) in enumerate(((560, ['clocks', 'parts', 'books', 'clocks']), (1940, ['clocks', 'books', 'parts', 'clocks']))): W(rack(210, ks, i + 40), x, F + 8, 1.08)
    W(desk(230, 74), 900, F + 14, 1.15); W(tableclock(CORAL), 830, F - 74, 1.1); W(readlamp(GREEN), 900, F - 74, 1.1); W(tableclock(BLUE), 970, F - 74, 1.1); W(rack(220, ['parts', 'clocks'], 45, '#a5715c'), 1170, F + 8, 1.1); W(desk(230, 74, '#a5715c'), 1430, F + 14, 1.15); W(gearf(MUST, 22), 1370, F - 74, 1.1); W(tableclock(GREEN), 1440, F - 74, 1.1); W(stack(3, 5), 1510, F - 74, 1); W(longcase(MUST), 1710, F + 10, 1.35)
    W(ladder(330, 46), 1830, F + 16); pg.friend(pal(cat, wear='apron', col=BLUE, hold=tableclock(MUST), hk=.6), 1830, F - 130, 1.05); W(ladder(300, 46), 680, F + 16); pg.friend(pal(squirrel, wear='shirt', col=GREEN, hold=gearf(CORAL), hk=.7), 680, F - 110, 1.05)
    Y = Yard(pg); [pg.under(g(rug(w, h, q), x, y)) for x, y, w, h, q in ((1250, 1240, 760, 90, NAVY), (430, 1420, 600, 74, CORAL), (2060, 1460, 620, 80, GREEN))]
    A = [(tableclock(CORAL), 1), (gearf(MUST), 1), (toolbox(BLUE), .8), (tableclock(GREEN), .95), (gearf(STEEL, 16), 1), (jar(MUST), .9), (readlamp(CORAL), 1), (tableclock(LAV), .9)]
    bench_(Y, C, 1250, 1110, 700, [dict(hold=gearf(MUST), kind=bear, wear='apron'), dict(hold=tableclock(CORAL), hk=.65, kind=rabbit), dict(hold=gearf(BLUE), kind=fox), dict(hold=tableclock(MUST), hk=.65, kind=pig)], A)
    bench_(Y, C, 380, 980, 400, [dict(hold=map_(), kind=goat, wear='apron'), dict(hold=tableclock(GREEN), hk=.65, kind=mouse)], A[2:] + A[:2]); bench_(Y, C, 2120, 990, 400, [dict(hold=gearf(CORAL), kind=owl), dict(hold=brushes(), hk=.6, kind=dog)], A[4:] + A[:4])
    Y.put(longcase(CORAL), 470, 1400, 1.5); Y.who(C(brushes(), .6, kind=sheep, wear='apron'), 330, 1400); Y.put(stool(), 580, 1410, 1.3); Y.on(tableclock(MUST), 580, 1410, 58, 1.1); Y.who(C(toolbox(CORAL), .6, kind=polarbear), 700, 1420)
    Y.put(gearf(MUST, 70), 960, 1420, 1.2); Y.put(gearf(CORAL, 44), 1080, 1440, 1.2); Y.who(C(side(broom()), .75, kind=frog, wear='apron'), 1250, 1440, 1.25); Y.put(gearf(BLUE, 52), 1420, 1420, 1.1)
    bench_(Y, C, 2070, 1440, 440, [dict(hold=gearf(GREEN), kind=cow, wear='apron'), dict(hold=cupcake(), kind=penguin), dict(hold=tableclock(BLUE), hk=.65, kind=cat)], [(teapot(BLUE), .9), (tableclock(CORAL), .95), (cake(), .8), (mug(MUST), .9)], cloth=lite(BLUE, .4)); Y.put(longcase(BLUE), 1700, 1400, 1.4)
    small = [toolbox(CORAL), stack(41, 6), tableclock(MUST), gearf(CORAL, 34), stool(), boxes(), plant(0), gearf(STEEL, 26), planks(), tableclock(BLUE), trunk(), plant(5, BLUE), hamper([gearf(MUST), gearf(CORAL), gearf(BLUE)]), jar(MUST), gearf(GREEN, 30), stack(43, 4), suitcase(CORAL), tableclock(LAV), umbstand(), plant(4), lamp(110, MUST), crate(lambda: gearf(MUST, 22), 4), paints(), gramophone()]
    Y.stuff(5, small, (40, F + 80, PW - 40, PH - 16)); fill(pg, 6, 150, [gear(MUST, 16), gear(STEEL, 12), petal(CORAL), gear(CORAL, 14), sheet_(BLUE), gear(BLUE, 13), button(MUST), crayon(GREEN)], (30, F + 30, PW - 30, PH - 10), (.6, 1), 74); Y.done(); return pg


def space():
    """우주선 공방: 밤하늘 아래 큰 우주선과 조종판"""
    F = 760; pg = hall(NIGHT, 'none', '#c9bba6', F, 'tile', '#8b98a8'); W = pg.put; C = Cast(4, hats=.1); r = random.Random(4)
    pg.under(''.join(c(r.randint(20, PW), r.randint(20, 560), r.choice([2.5, 3.5, 5]), r.choice(['#f4e6b8', '#dfe5ee', '#e9c9b4'])) for _ in range(170)))
    for x, y, q, R, k in ((250, 180, CORAL, 74, 1), (560, 110, BLUE, 34, 0), (760, 300, MUST, 44, 0), (1720, 190, LAV, 62, 1), (2060, 110, GREEN, 38, 0), (2300, 230, PINK, 84, 1), (980, 130, MINT, 40, 1)): W(planet(q, R, k), x, y)
    W(g(moon(), 0, 0, 1.5), 1500, 130); [W(g(star(), 0, 0, k), x, y) for x, y, k in ((420, 300, .7), (640, 210, .5), (1880, 320, .7), (2150, 330, .5), (880, 220, .5), (1600, 330, .6), (110, 330, .5))]
    W(g(rocket(g(pal(dog, wear='scarf', col=CORAL), 0, -178, .5)), 0, 0), 1240, F + 60, 1.75); face(pg, 1240, F + 60 - 178 * 1.75, .875)
    for x in (30, 480, 950, 1530, 1990, 2466): W(rr(-16, -F, 32, F, 0, '#8b98a8') + ln(f'M-16 -{F - 40}L16 -{F - 110}M-16 -{F - 180}L16 -{F - 250}M-16 -{F - 320}L16 -{F - 390}', '#a5b0bd', 6), x, F + 4)
    W(rr(0, 0, PW, 30, 0, '#8b98a8') + ln(f'M0 26H{PW}', '#a5b0bd', 5), 0, 0); W(lights(900, 26), 40, 30, 1.0); W(lights(880, 26), 1560, 30, 1)
    for i, (x, ks) in enumerate(((150, ['parts', 'books', 'maps']), (380, ['maps', 'parts', 'jars']), (2110, ['parts', 'maps', 'books']), (2350, ['books', 'jars', 'parts']))): W(rack(212, ks, i + 50, [NAVY, '#7d8fa6'][i % 2], 70), x, F + 8, 1.12)
    W(panel(330, BLUE), 700, F + 14, 1.2); W(panel(330, LAV), 1770, F + 14, 1.2); W(pegboard(1, 260), 700, 520, 1.15); W(picture(180, 110, g(planet(CORAL, 24), -36, 4) + g(planet(GREEN, 16, 0), 40, -16) + ln('M-70 40Q0 -60 70 30', WHITE, 3, 'stroke-dasharray="6 8"'), MUST, NAVY), 1770, 500, 1.3); W(ladder(420, 50), 1085, F + 70, 1); W(ladder(420, 50), 1400, F + 70, 1)
    pg.friend(pal(squirrel, wear='apron', col=MUST, hold=brushes(), hk=.6), 1085, F - 180, 1.1); pg.friend(pal(rabbit, wear='shirt', col=GREEN, hold=toolbox(), hk=.5), 1400, F - 120, 1.1)
    Y = Yard(pg); [pg.under(g(rug(w, h, q, lite(NAVY, .7)), x, y)) for x, y, w, h, q in ((1240, 900, 760, 86, NAVY), (450, 1330, 640, 80, LAV), (2050, 1330, 640, 80, CORAL))]
    for x, k_, h, kk in ((880, bear, toolbox(CORAL), .55), (1030, fox, map_(), .7), (1470, cat, gearf(MUST), .8), (1610, pig, helmet(), .8)): Y.who(C(h, kk, kind=k_, wear='shirt', col=[BLUE, CORAL, MUST, GREEN][x % 4]), x, 960, 1.28)
    Y.put(toolbox(MUST), 1200, 950, 1.3); Y.put(paintpot(CORAL), 1290, 960, 1.3); Y.put(paintpot(BLUE), 1340, 970, 1.2)
    A = [(globe(), 1), (readlamp(CORAL), 1), (helmet(), 1), (stack(51, 3), .9), (jar(BLUE), .9), (tableclock(MUST), .9), (brushes(), .9)]
    bench_(Y, C, 440, 1200, 560, [dict(hold=map_(), hk=.7, kind=owl), dict(hold=openbook(MUST), hk=.9, kind=mouse), dict(hold=g(planet(CORAL, 26), 0, -26), hk=.8, kind=penguin)], A, cloth=lite(NAVY, .45)); bench_(Y, C, 2040, 1200, 560, [dict(hold=helmet(), hk=.8, kind=cow), dict(hold=gearf(BLUE), kind=goat), dict(hold=toolbox(GREEN), hk=.55, kind=polarbear)], A[3:] + A[:3], cloth=lite(CORAL, .4))
    Y.put(telescope(), 800, 1260, 2.2); Y.who(C('', kind=sheep), 920, 1290); Y.put(g(rocket(), 0, 0), 1240, 1330, .55); Y.who(C(blocks(1), .5, kind=frog), 1120, 1370); Y.who(C(gearf(MUST), .8, kind=rabbit), 1370, 1370); Y.put(panel(260, MINT), 1650, 1330, 1.15)
    Y.put(cart([g(barreltank(MINT), -34, -54, .7), g(barreltank(CORAL), 0, -54, .7), g(barreltank(MUST), 34, -54, .7)]), 700, 1540, 1.4); Y.who(C('', kind=dog, wear='shirt', col=BLUE), 890, 1560, 1.3); Y.who(C(hamper([apple(), loaf(), apple()]), .7, kind=bear), 1700, 1580, 1.3); Y.put(snailcar(), 1330, 1590, 1.5); Y.put(trunk(NAVY), 220, 1560, 1.4); Y.on(helmet(), 220, 1560, 92, 1.1)
    small = [barreltank(MINT), helmet(), toolbox(BLUE), barreltank(CORAL), boxes(), gearf(MUST, 34), stack(55, 5), g(rocket(), 0, 0, .3), barreltank(LAV), paintpot(MUST), globe(), stool(BLUE), plant(5), crate(apple), suitcase(MUST), gearf(STEEL, 28), telescope(), panel(110, LAV), planks(), kegs(), plant(2, BLUE), gearf(CORAL, 26), hamper([gearf(MUST), gearf(BLUE), gearf(CORAL)]), helmet(MUST)]
    Y.stuff(7, small, (40, F + 110, PW - 40, PH - 16), off=lambda x, y: y < 960 and 1050 < x < 1440); fill(pg, 8, 150, [gear(MUST, 13), g(star(), 0, 0, .7), sheet_(BLUE), gear(STEEL, 12), crayon(CORAL), button(BLUE), c(0, 0, 8, WHITE), g(star(), 0, 0, .5)], (30, F + 60, PW - 30, PH - 10), (.7, 1), 76); Y.done(); return pg
def snailcar(): return rr(-50, -34, 100, 22, 8, CREAM) + rr(-44, -50, 40, 20, 6, BLUE) + ln('M30 -34V-78', STEEL, 5) + p('M10 -78Q30 -104 50 -78Z', CORAL) + ''.join(c(x, -10, 12, DARK) + c(x, -10, 5, CREAM) for x in (-36, 0, 36))


def bakery():
    """과자 부엌: 큰 화덕, 케이크 진열장, 과자 집"""
    F = 700; pg = hall('#f2ddd2', 'tile', '#e2b9a0', F, 'tile'); W = pg.put; C = Cast(5, hats=0)
    W(rr(0, 0, PW, 32, 0, WOOD), 0, 0); hang(pg, [panhang(), pendant(20, CORAL), panhang(), herbs(2), pendant(20, MUST), panhang(), bunchspoon(), pendant(20, GREEN), panhang(), garlic(), pendant(20, CORAL), bunchspoon(), panhang(), pendant(20, BLUE), herbs(0), panhang(), pendant(20, MUST), panhang()], 28, 70, PW - 70, 1.15)
    W(oven(), 1240, F + 12, 1.75); W(window(180, 180, cur=PINK), 330, 350, 1.2); W(window(180, 180, cur=PINK), 2160, 350, 1.2); W(ledge(260, 'cakes', 1, PALE), 330, 540, 1.1); W(ledge(260, 'jars', 2, PALE), 2160, 540, 1.1)
    for i, (x, w, ks) in enumerate(((110, 190, ['sweets', 'cakes', 'bread', 'sweets', 'dishes']), (640, 230, ['sweets', 'cakes', 'bread', 'cakes', 'bread']), (890, 210, ['dishes', 'sweets', 'cakes', 'bread', 'sweets']), (1600, 210, ['cakes', 'sweets', 'bread', 'dishes', 'cakes']), (1850, 230, ['bread', 'cakes', 'sweets', 'cakes', 'sweets']), (2390, 190, ['dishes', 'bread', 'sweets', 'cakes', 'jars']))): W(rack(w, ks, i + 60, PALE, 68), x, F + 8, 1.1)
    W(counter(260, MINT), 330, F + 12, 1.1); W(sinktap(), 280, F - 90, 1.1); W(plates(), 390, F - 90, 1); W(counter(260, CORAL), 2160, F + 12, 1.1); W(tiers(), 2080, F - 90, 1); W(cakestand(MINT), 2180, F - 90, 1); W(cakestand(MUST), 2270, F - 90, .9)
    Y = Yard(pg); chef = lambda h, k_, kk=.72: dict(hold=h, hk=kk, kind=k_, wear='apron', hat='chef')
    A = [(cakestand(PINK), .95), (tray(cookie(0)), .9), (bowl(BLUE), 1), (cupcake(MINT), 1.05), (flourbag(), .85), (tray(cookie(2)), .9), (cakestand(MUST), .9), (jar(PINK), .9), (cupcake(MUST), 1.05), (pie(), .95)]
    bench_(Y, C, 620, 980, 760, [chef(rollpin(), bear, .8), chef(bowl(WHITE), rabbit), chef(cupcake(), pig), chef(cookie(1), mouse, 1)], A, PALE, lite(MINT, .4)); bench_(Y, C, 1860, 980, 760, [chef(cake(), polarbear, .55), chef(cookie(2), squirrel, 1), chef(tray(cookie(0)), cow, .6), chef(cupcake(MUST), cat)], A[5:] + A[:5], PALE, lite(CORAL, .4))
    Y.who(C(loaf(), .9, **{'kind': fox, 'wear': 'apron', 'hat': 'chef'}), 1180, 900, 1.28); Y.put(cart([g(tray(loaf(), 3), 0, -58, 1.1), g(tray(bun()), 0, -88, 1.1)]), 1320, 930, 1.3)
    Y.put(gingerhouse(), 1240, 1350, 3.0); Y.who(C(cookie(2), 1, kind=mouse), 1040, 1360, 1.2); Y.who(C(brushes(), .6, kind=frog, wear='apron'), 1440, 1366, 1.25); Y.put(tiers(), 1590, 1330, 1.6); Y.put(cakestand(PINK), 880, 1330, 1.7)
    bench_(Y, C, 360, 1400, 520, [chef(cookie(0), dog, 1), chef(rollpin(), goat, .8), chef(tray(cookie(1)), penguin, .6)], A[3:] + A[:3], WOOD, lite(MUST, .4)); bench_(Y, C, 2100, 1400, 520, [dict(hold=cupcake(), kind=owl), dict(hold=mug(CORAL), hk=.85, kind=sheep), dict(hold=cookie(0), hk=1, kind=rabbit)], [(teapot(BLUE), .95), (cake(), .95), (plates(), .9), (tiers(), .8), (mug(MUST), .9)], WOOD, lite(PINK, .3))
    Y.who(C(side(broom()), .75, kind=squirrel, wear='apron'), 1820, 1560, 1.25); Y.who(C(crate(strawberry, 4), .5, kind=bear), 700, 1590, 1.25); Y.put(cart([g(crate(strawberry), 0, -54, .95), g(crate(apple), 0, -92, .8)], CORAL), 1000, 1570, 1.35)
    small = [flourbag(), crate(strawberry), cakestand(MINT), hamper([loaf(), bun(), loaf()]), sack(), tiers(), milkcan(), jar(PINK), hamper([egg(), egg(), egg()]), crate(apple), gift(CORAL), flourbag(), g(gingerhouse(), 0, 0, .9), pots3(), stool(CORAL), kegs(), cakestand(LAV), boxes(), crate(lambda: g(cookie(0), 0, 10), 5), plant(3), milkcan(), pan(BLUE), sack(MUST), hamper([cookie(0), cookie(1), cookie(2)])]
    Y.stuff(9, small, (40, F + 80, PW - 40, PH - 16)); fill(pg, 10, 150, [cookie(0), c(0, 0, 7, CORAL), cookie(1), g(strawberry(), 0, 0, .8), cookie(2), petal(MUST), c(0, 0, 7, BLUE), egg()], (30, F + 40, PW - 30, PH - 10), (.55, .8), 76); Y.done(); return pg
def bunchspoon(): return rr(-52, 0, 104, 8, 3, DARK) + ''.join(ln(f'M{x} 6V50', PALE, 5) + (el(x, 60, 8, 12, PALE) if i % 2 else rr(x - 9, 48, 18, 24, 4, STEEL)) for i, x in enumerate((-38, -13, 13, 38)))


def herbs_():
    """숲속 약초 가게: 큰 나무 속, 둥근 창과 병이 가득한 선반"""
    F = 740; pg = hall('#d8dcc0', 'sprig', '#b9966f', F); W = pg.put; C = Cast(6)
    pg.under(''.join(p(f'M{x} {F}Q{x + 40} {F * .5:.0f} {x - 20} 0H{x + 90}Q{x + 80} {F * .5:.0f} {x + 110} {F}Z', '#a5835f') + ln(f'M{x + 40} {F}Q{x + 66} {F * .5:.0f} {x + 30} 0', '#957453', 5) for x in (-40, 800, 1590, 2420)))
    W(p(f'M0 0H{PW}V60Q2200 20 1900 84T1300 60T700 88T0 60Z', '#a5835f') + ln(f'M0 30Q600 60 1200 26T{PW} 34', '#957453', 6), 0, 0); hang(pg, [herbs(i % 5) if i % 4 != 3 else [lantern(), baskethang(g(leafy(), 0, 0)), hanging(30, i)][i // 4 % 3] for i in range(27)], 62, 50, PW - 50, 1.25)
    for x, q in ((500, MUST), (1240, GREEN), (2030, CORAL)): W(c(0, 0, 150, WOOD) + c(0, 0, 130, '#cfe0d6') + p('M-130 20Q-60 -30 10 16T129 10Q120 130 0 130T-130 20Z', '#a3bd97') + g(tree(0, 0, 1, GREEN, LEAF), -50, 90, .6) + g(fir(0, 0, 1, '#8fae92'), 54, 90, .6) + ln('M0 -130V130M-130 0H130', WOOD, 11) + g(plank(230, goods('pots', 210, x), WOOD), 0, 150), x, 400, 1.0)
    for i, (x, w, ks) in enumerate(((210, 230, ['bottles', 'jars', 'bottles', 'jars', 'pots']), (740, 150, ['jars', 'bottles', 'jars', 'bottles', 'jars']), (1000, 170, ['bottles', 'jars', 'books', 'bottles', 'jars']), (1500, 170, ['jars', 'pots', 'bottles', 'jars', 'bottles']), (1770, 150, ['bottles', 'jars', 'bottles', 'books', 'jars']), (2310, 220, ['jars', 'bottles', 'jars', 'books', 'pots']))): W(rack(w, ks, i + 70, [WOOD, '#a5715c'][i % 2]), x, F + 8, 1.12)
    W(stovepot(), 500, F + 14, 1.5); W(counter(240, GREEN), 1240, F + 12, 1.05); W(jugs(), 1180, F - 86, .9); W(teapot(CORAL), 1290, F - 86, .9); W(barrel_(), 2000, F + 12, 1.5); W(barrel_(), 2096, F + 12, 1.4)
    W(ladder(340, 46), 1086, F + 16); pg.friend(pal(squirrel, wear='apron', col=MUST, hold=jar(GREEN), hk=.8), 1086, F - 160, 1.05); pg.friend(pal(cat, wear='apron', col=LAV, hold=bottle(CORAL), hk=.8), 2140, F - 6, 1.2)
    Y = Yard(pg); [pg.under(g(rug(w, h, q), x, y)) for x, y, w, h, q in ((1230, 1360, 800, 100, GREEN), (400, 1540, 620, 70, MUST), (2120, 1500, 600, 76, LAV))]
    leaf = lambda i: hamper([g(leafy(), 0, 0, 1.3), g(flower(i % 5, 6), 0, 14), g(leafy(), 0, 0, 1.3)]); bowls = lambda q: bowl(q) + ln('M10 -20L26 -48', PALE, 7) + ''.join(c(x, -23, 6, GREEN) for x in (-12, 0))
    A = [(jar(GREEN), 1), (bowls(CORAL), .95), (bottle(LAV), 1), (leaf(1), .7), (stack(61, 3), .85), (bottle(MUST), 1), (scale_(), .85), (jar(CORAL), 1), (plant(0), .7), (bowls(BLUE), .95)]
    bench_(Y, C, 520, 1010, 620, [dict(hold=bowls(MUST), kind=bear, wear='apron'), dict(hold=herb_(LAV), hk=.9, kind=rabbit), dict(hold=openbook(GREEN), hk=.9, kind=goat)], A); bench_(Y, C, 1840, 1010, 640, [dict(hold=bottle(GREEN), kind=owl), dict(hold=herb_(MUST), hk=.9, kind=mouse), dict(hold=bowls(BLUE), kind=pig, wear='apron')], A[4:] + A[:4], '#a5715c')
    Y.who(C(teapot(MUST), .7, kind=polarbear), 1180, 1000, 1.28); Y.put(well(), 1330, 1010, 1.2)
    tea(Y, C, 1230, 1330, GREEN, arts=(teapot(CORAL), cupcake(MINT))); Y.who(C(leaf(2), .7, kind=fox), 960, 1340, 1.25); Y.who(C(herb_(CORAL), .9, kind=sheep), 1500, 1340, 1.25); Y.put(stump(), 1640, 1320, 1.6); Y.on(plant(3, BLUE), 1640, 1320, 48, 1)
    bench_(Y, C, 360, 1440, 480, [dict(hold=leaf(0), hk=.65, kind=frog), dict(hold=bowls(GREEN), kind=dog, wear='apron')], A[6:] + A[:6]); Y.put(cart([g(plant(i, BRIGHT[i]), -44 + i * 30, -54, .8) for i in range(4)], GREEN), 2050, 1440, 1.4); Y.who(C('', kind=cow, wear='apron'), 2240, 1450, 1.3); Y.who(C(side(broom()), .75, kind=squirrel), 800, 1590, 1.2); Y.put(armchair(GREEN), 1760, 1590, 1.35); Y.who(C(book(MUST), .9, kind=mouse, up=22), 1760, 1591, 1.2)
    small = [leaf(0), plant(0), kegs(), plant(4, BLUE), crate(cabbage, 4), jugs(), sack(), plant(2, MUST), leaf(3), stump(), plant(3), stack(66, 6), g(pumpkin(), 0, -30), tub_(64, GREEN), pots3(), jar(LAV), crate(lambda: g(leafy(), 0, 0, 1.2), 5), logs(), plant(5, LAV), stool(), hamper([carrot(), leafy(), carrot()]), milkcan(), trunk(), stovepot()]
    Y.stuff(11, small, (40, F + 80, PW - 40, PH - 16)); fill(pg, 12, 150, [petal(LEAF), petal(GREEN), g(leafy(), 0, 0, .8), petal(LAV), petal(MUST), c(0, 0, 8, WHITE), g(clover(), 0, 0, .5), petal(CORAL)], (30, F + 30, PW - 30, PH - 10), (.7, 1), 72); Y.done(); return pg
def herb_(col): return g(herbs({GREEN: 0, LAV: 1, MUST: 2, CORAL: 3}.get(col, 0)), 0, -64, .8)


def post():
    """우체국: 편지 칸으로 가득한 벽, 이층 난간, 소포 수레"""
    F1, F = 400, 830; pg = hall('#e9dfc8', 'stripe', '#c9a27a', F); W = pg.put; C = Cast(7); pg.under(paper('dot', 0, 0, PW, F1, '#d5dfe0'))
    for i, x in enumerate((150, 410, 900, 1160, 1600, 2090, 2350)): W(pigeon(236, 6, 7, i, [WOOD, '#a5715c'][i % 2]), x, F1 - 20, 1.06)
    W(arch(180, 270), 655, F1 - 36); W(arch(180, 270), 1375, F1 - 36); W(window(130, 150, cur=CORAL), 1845, 190, 1.15); W(ledge(170, 'parcels', 4), 1845, 330, 1)
    for i, x in enumerate((530, 790, 1270, 1480, 1730, 1975)): W([lantern(), hanging(40, i), lantern(CORAL)][i % 3], x, 0, 1.1)
    F_ = lambda s, x, k=1.1, y=F1 - 6: pg.friend(s, x, y, k)
    F_(C(letters(4), .8, kind=owl), 280); F_(C(parcel(), .8, kind=mouse), 660); F_(C(letter(CORAL), 1, kind=cat), 1030); F_(C(mailsack(), .55, kind=dog), 1375); F_(C(letters(5), .8, kind=squirrel), 1720); F_(C(parcel(tie=BLUE), .8, kind=frog), 2220)
    for x in range(208, PW, 416): W(railing(416), x, F1 + 8)
    W(rr(-PW / 2, -8, PW, 42, 0, WOOD) + ln(f'M{-PW / 2} 4H{PW / 2}', PALE, 5), PW / 2, F1 + 10); W(bunting(700, 1, 20), 40, F1 + 40); W(bunting(700, 4, 20), 1760, F1 + 40)
    for i, x in enumerate((130, 380, 1010, 1260, 1510, 2360)): W(pigeon(230, 7, 7, i + 20, ['#a5715c', WOOD][i % 2]), x, F + 6, 1.05)
    W(stairs(330, 420, 12), 1960, F + 8, 1.02); W(window(170, 170, cur=GREEN), 700, 600, 1.05); W(ledge(220, 'parcels', 8), 700, 765, 1); W(wallclock(CORAL), 545, 540, 1.3); W(scale_(), 850, F + 8, 1.7); W(postbox(CORAL), 1700, F + 14, 1.5); W(ladder(270, 44), 1136, F + 14); pg.friend(pal(rabbit, wear='shirt', col=NAVY, hat='cap', hatcol=CORAL, hold=letters(3), hk=.8), 1136, F - 100, 1.05); pg.friend(C(parcel(), .7, kind=mouse), 2126, F - 236, 1.05)
    Y = Yard(pg); mail = lambda h, k_, kk=.8: dict(hold=h, hk=kk, kind=k_, wear='shirt', col=BLUE, hat='cap', hatcol=NAVY); [pg.under(g(rug(w, h, q), x, y)) for x, y, w, h, q in ((1280, 1420, 760, 90, BLUE), (430, 1560, 600, 60, CORAL))]
    A = [(letters(5), .95), (parcel(), .95), (scale_(), .9), (letters(3, 2), .95), (parcel(tie=GREEN), .95), (till(), .95), (letters(6, 4), .9), (jar(MUST), .9), (parcel('#c39a6e', BLUE), .9)]
    bench_(Y, C, 520, 1060, 800, [mail(letters(3), goat), mail(parcel(), bear), mail(letter(MUST), pig, 1), mail(letters(4), polarbear)], A); bench_(Y, C, 1620, 1070, 700, [mail(parcel(tie=MUST), fox), mail(letters(5), sheep), mail(letter(), penguin, 1)], A[3:] + A[:3], '#a5715c')
    Y.put(trolley(g(parcels(1), 0, -22, 1)), 1190, 1330, 1.4); Y.who(C(**mail('', dog)), 1370, 1350, 1.3); Y.put(cart([g(mailsack(BLUE), -34, -54, .7), g(mailsack(CORAL), 6, -54, .7), g(mailsack(GREEN), 40, -54, .6)]), 1960, 1360, 1.45); Y.who(C(**mail('', bear)), 2160, 1370, 1.3)
    for x, k_, h in ((300, rabbit, letter(CORAL)), (470, cow, gift(BLUE)), (640, squirrel, letters(2))): Y.who(C(h, .8, kind=k_), x, 1330 + x % 3 * 8, 1.22)
    Y.put(mailsack(), 860, 1360, 1.5); Y.put(mailsack(CORAL), 960, 1390, 1.4); Y.put(bike(CORAL), 1650, 1400, 1.6); bench_(Y, C, 380, 1590, 420, [dict(hold=brushes(), hk=.6, kind=cat), dict(hold=letter(BLUE), hk=1, kind=frog)], [(letters(4), .95), (paints(), .9), (gift(MUST), .8), (stack(9, 3), .9)], cloth=lite(MUST, .4)); Y.who(C(parcel(tie=GREEN), 1, kind=mouse), 1000, 1590, 1.2); Y.who(C(parcels(3), .4, kind=polarbear), 1820, 1590, 1.3)
    small = [parcels(2), mailsack(), parcel(w=70, h=50), hamper([letter(), letter(), letter()]), boxes(), parcels(5), postbox(BLUE), gift(CORAL), mailsack(GREEN), stack(71, 5), parcel('#dcc6a2', CORAL, 80, 44), plant(0), umbstand(), suitcase(MUST), parcels(7), stool(), plant(4, BLUE), crate(lambda: letter(CORAL), 5), mailsack(MUST), scale_(), parcel(tie=BLUE, w=64, h=56), gift(LAV), trunk(), postbox(CORAL)]
    Y.stuff(13, small, (40, F + 80, PW - 40, PH - 16)); fill(pg, 14, 150, [letter(CORAL), sheet_(BLUE), letter(BLUE), petal(MUST), letter(MUST), sheet_(CORAL), g(star(), 0, 0, .5), letter(GREEN)], (30, F + 30, PW - 30, PH - 10), (.55, .8), 80); Y.done(); return pg


def toymaker():
    """장난감 공방: 톱밥 날리는 작업대, 연장 벽, 칠하는 자리"""
    F = 680; pg = hall('#ddd3b8', 'plank', '#caa57c', F); W = pg.put; C = Cast(8); rafters(pg, 44, (820, 1660), foot=F)
    hang(pg, [lantern(), ln('M0 0V30', '#a59a83', 3) + g(plane(CORAL), 0, 54), gearhang(MUST), ln('M0 0V30', '#a59a83', 3) + g(sailboat(), 0, 150, .5), lantern(CORAL), ln('M0 0V30', '#a59a83', 3) + g(kite(BLUE), 0, 66), gearhang(CORAL), ln('M0 0V30', '#a59a83', 3) + g(plane(GREEN), 0, 54), lantern(), ln('M0 0V30', '#a59a83', 3) + g(kite(LAV), 0, 66), gearhang(BLUE), ln('M0 0V30', '#a59a83', 3) + g(plane(MUST), 0, 54), lantern(CORAL)], 42, 110, PW - 110, 1.2)
    W(pegboard(0, 260), 250, 330, 1.35); W(pegboard(2, 260), 250, 470, 1.35); W(window(170, 170, cur=GREEN), 610, 360, 1.2); W(ledge(250, 'paints', 3), 610, 540, 1.1); W(pegboard(3, 260), 1030, 300, 1.3); W(pegboard(1, 260), 1450, 300, 1.3); W(window(170, 170, cur=GREEN), 1880, 360, 1.2); W(ledge(250, 'toys', 4), 1880, 540, 1.1)
    for i, (x, w, ks) in enumerate(((1010, 280, ['toys', 'paints', 'toys']), (1430, 340, ['parts', 'toys', 'toys']), (2160, 220, ['toys', 'thread', 'linen', 'toys', 'toys']), (2392, 190, ['toys', 'toys', 'paints', 'toys', 'parts']))): W(rack(w, ks, i + 80, [WOOD, '#a5715c'][i % 2], 68), x, F + 8, 1.12)
    W(planks(), 90, F + 12, 1.3); W(planks(), 210, F + 12, 1.3); W(planks(), 150, F - 46, 1.3); W(logs(), 380, F + 12, 1.4); W(desk(260, 74), 610, F + 14, 1.15); W(brushes(), 540, F - 74, 1); W(paints(), 640, F - 74, 1); W(desk(260, 74, '#a5715c'), 1880, F + 14, 1.15); W(sewing(), 1840, F - 74, 1.15); W(folded(), 1950, F - 74, .9)
    Y = Yard(pg); [pg.under(g(rug(w, h, q), x, y)) for x, y, w, h, q in ((2050, 1330, 660, 86, CORAL), (520, 1500, 640, 74, BLUE))]; ap = lambda h, k_, kk=.7: dict(hold=h, hk=kk, kind=k_, wear='apron')
    A = [(paintpot(CORAL), 1.05), (toytrain(2), .9), (toolbox(BLUE), .8), (blocks(2), .8), (paintpot(MUST), 1.05), (rollpin(), .8), (drum(MUST), .75), (paintpot(BLUE), 1.05), (gearf(MUST), .9), (plane(LAV), 1)]
    bench_(Y, C, 520, 960, 760, [ap(blocks(1), bear, .5), ap(brushes(), goat, .6), ap(plane(CORAL), rabbit, .8), ap(toytrain(2), dog, .55)], A); bench_(Y, C, 1530, 950, 800, [ap(drum(CORAL), fox, .5), ap(brushes(), pig, .6), ap(toolbox(GREEN), polarbear, .5), ap(sailboat(), mouse, .22)], A[5:] + A[:5], '#a5715c')
    Y.put(rocker(), 1180, 1290, 2.3); Y.who(C(**ap(brushes(), squirrel, .6)), 1000, 1300, 1.3); Y.who(C(**ap(paintpot(CORAL), cow, .9)), 1360, 1310, 1.3); Y.put(paintpot(MUST), 1090, 1330, 1.4); Y.put(paintpot(BLUE), 1270, 1336, 1.4)
    bench_(Y, C, 2060, 1290, 520, [dict(hold=teddy(), hk=.55, kind=sheep), dict(hold=thread(CORAL), hk=1, kind=cat), dict(hold=teddy('#b9b4ac'), hk=.55, kind=owl)], [(sewing(), .85), (thread(CORAL), 1.1), (teddy('#d9c3a5'), .9), (thread(BLUE), 1.1), (folded(), .8), (hamper([thread(CORAL), thread(GREEN), thread(LAV)]), .75)], cloth=lite(LAV, .4))
    Y.put(dollhouse(), 420, 1460, 2.6); Y.who(C(**ap(brushes(), frog, .6)), 230, 1480, 1.25); Y.who(C(**ap(house_mini(), mouse, .35)), 640, 1490, 1.25); Y.who(C(side(broom()), .75, kind=penguin), 840, 1560, 1.25); Y.put(cart([g(blocks(1), -30, -54, .9), g(teddy(), 30, -54, .9)], CORAL), 1560, 1500, 1.4); Y.who(C('', kind=rabbit), 1740, 1510, 1.25); Y.put(easel(g(rocker(), 0, -62, .6)), 1880, 1580, 1.3)
    small = [planks(), toolbox(CORAL), paintpot(GREEN), teddy(), logs(), stool(), blocks(5), drum(CORAL), hamper([ball(), ball(), ball()]), paintpot(LAV), rocker(), boxes(), gearf(MUST, 28), toytrain(3), planks(), folded(), plane(BLUE), hamper([thread(CORAL), thread(BLUE), thread(MUST)]), toolbox(MUST), plant(4), xylo(), stump(), crate(lambda: g(ball(), 0, 0, .8), 5), pinwheel()]
    Y.stuff(15, small, (40, F + 90, PW - 40, PH - 16)); fill(pg, 16, 150, [p('M-12 4Q0 -14 12 -2Q2 -6 -4 6Z', PALE), crayon(CORAL), gear(MUST, 11), p('M-12 4Q0 -14 12 -2Q2 -6 -4 6Z', '#ecd9b4'), button(BLUE), rr(-14, -6, 28, 10, 2, '#dcc6a2'), c(0, 0, 8, CORAL), rr(-9, -9, 18, 18, 3, BLUE)], (30, F + 30, PW - 30, PH - 10), (.7, 1.05), 72); Y.done(); return pg


def pottery():
    """그릇 공방: 큰 가마, 물레, 꽃 핀 안뜰"""
    F = 700; pg = hall('#ecdcc6', 'brick', '#d5bfa3', F, 'stone'); W = pg.put; C = Cast(9)
    pg.under(rr(1060, 0, 740, F, 0, '#cfe2e4') + g(cloud(1.3), 1220, 150) + g(cloud(1), 1590, 220) + p(f'M1060 {F}V420Q1240 340 1420 400T1800 380V{F}Z', '#b3c9a4') + rr(1060, 540, 740, F - 540, 0, '#a9c09a') + ln(''.join(f'M{x} 548v{F - 550}' for x in range(1080, 1800, 26)), '#9ab48b', 5))
    for s, x, y, k in ((townhouse(130, 170, '#efe3cb', CORAL, 3), 1160, 520, .9), (townhouse(120, 150, '#f0dcc6', BLUE, 4), 1700, 510, .9), (bigtree(4), 1330, 560, 1.1), (bigtree(6, '#a3b98d', GREEN), 1560, 560, 1)): W(s, x, y, k)
    W(fountain(), 1430, F - 20, 1.5); [W(plant(i % 5, BRIGHT[i]), 1110 + i * 92, F + (i % 2) * 8, 1.15) for i in range(8) if i not in (3, 4)]; W(bushy(3, bits=(CORAL, WHITE)), 1240, 640, 1.1); W(bushy(4, bits=(MUST, PINK)), 1640, 640, 1.1)
    rafters(pg, 46, (1050, 1810), foot=F); hang(pg, [herbs(1), jughang(CORAL), hanging(24, 1), jughang(BLUE), lantern(), herbs(2), jughang(MUST), hanging(24, 2), lantern(CORAL), jughang(GREEN), hanging(24, 0), herbs(0), jughang(LAV), lantern(), jughang(CORAL), herbs(3), hanging(24, 4)], 42, 90, PW - 90, 1.15)
    W(kiln(), 300, F + 14, 1.62)
    for i, (x, w, ks) in enumerate(((640, 210, ['vases', 'dishes', 'vases', 'empty', 'vases']), (876, 220, ['dishes', 'vases', 'empty', 'vases', 'dishes']), (1960, 220, ['vases', 'empty', 'dishes', 'vases', 'vases']), (2200, 220, ['dishes', 'vases', 'vases', 'dishes', 'empty']), (2410, 160, ['vases', 'dishes', 'vases', 'empty', 'vases']))): W(rack(w, ks, i + 90, [WOOD, '#a5715c'][i % 2], 70), x, F + 8, 1.12)
    W(ledge(150, 'vases', 5), 88, 300, 1); W(logs(), 520, F + 14, 1.1)
    Y = Yard(pg); ap = lambda h, k_, kk=.7: dict(hold=h, hk=kk, kind=k_, wear='apron')
    for i, (x, k_, q, kd) in enumerate(((760, bear, '#b99a85', 0), (1010, pig, '#c98f6c', 1), (1260, cat, '#b99a85', 3))): Y.who(C(**ap('', k_)), x, 960, 1.32); Y.put(wheel_(g(vase(q, kd), 0, -58, .8)), x, 1006, 1.35); Y.put(bucket(clay(), [CORAL, BLUE, GREEN][i]), x + 104, 1010, 1.05)
    A = [(vase(BLUE, 0), .85), (brushes(), .9), (vase(WHITE, 1), .95), (paintpot(BLUE), 1), (bowl(CORAL), 1), (vase(CORAL, 2), .8), (mug(MUST), 1), (paintpot(CORAL), 1), (plates(), 1), (vase(GREEN, 3), 1)]
    bench_(Y, C, 1920, 980, 760, [ap(brushes(), rabbit, .6), ap(vase(CORAL, 1), sheep, .8), ap(vase(BLUE, 0), squirrel, .6), ap(brushes(), goat, .6)], A)
    Y.who(C(**ap(tray(vase(CREAM, 1), 3), polarbear, .55)), 480, 980, 1.3); Y.put(cart([g(crate(lambda: g(vase(CORAL, 1), 0, 20, .8), 5), 0, -54, .95), g(crate(lambda: g(vase(BLUE, 1), 0, 20, .8), 5), 0, -94, .8)]), 260, 1030, 1.4)
    bench_(Y, C, 420, 1360, 600, [ap(clay(), dog, .8), ap(rollpin(), mouse, .8), ap(vase('#b99a85', 1), frog, .8)], [(clay(), 1), (vase('#b99a85', 3), 1), (rollpin(), .9), (vase('#c98f6c', 0), .85), (clay(), .9), (bowl('#b99a85'), 1)], '#a5715c'); tea(Y, C, 1230, 1330, BLUE, arts=(teapot(CORAL), vase(WHITE, 1))); tea(Y, C, 1700, 1390, MUST, arts=(teapot(LAV), bowl(BLUE)))
    Y.who(C(vase(LAV, 0), .7, kind=fox), 2140, 1330, 1.28); Y.who(C(hamper([mush_(), apple(), apple()]), .7, kind=cow), 2320, 1340, 1.28); Y.put(rug(300, 34, CORAL), 2230, 1400, 1); Y.who(C(side(broom()), .75, kind=owl), 860, 1560, 1.25); Y.who(C(crate(lambda: g(vase(MUST, 1), 0, 20, .8), 4), .5, kind=penguin), 1440, 1580, 1.25)
    small = [g(vase(BLUE, 0), 0, 0, 1.1), jugs(), g(vase(CORAL, 2), 0, 0, 1.1), plant(4), bucket(clay()), g(vase(GREEN, 1), 0, 0, 1.2), pots3(), kegs(), crate(lambda: g(vase(WHITE, 1), 0, 20, .8), 5), g(vase(MUST, 3), 0, 0, 1.3), plant(0, BLUE), stool(), g(vase(NAVY, 0), 0, 0, 1.2), clay(), plant(5, CORAL), logs(), jugs(), g(vase(LAV, 2), 0, 0, 1.1), sack(), plant(3, MUST), wheel_(g(clay(), 0, -58, .7)), paintpot(CORAL), hamper([bun(), apple(), bun()]), g(vase(WHITE, 0), 0, 0, 1.2)]
    Y.stuff(17, small, (40, F + 90, PW - 40, PH - 16)); fill(pg, 18, 150, [petal(LEAF), p('M-10 4L-4 -10L10 -6L6 6Z', CORAL), petal(CORAL), p('M-10 4L-4 -10L10 -6L6 6Z', BLUE), g(clay(), 0, 0, .4), petal(MUST), p('M-10 4L-4 -10L10 -6L6 6Z', WHITE), c(0, 0, 8, '#b99a85')], (30, F + 30, PW - 30, PH - 10), (.7, 1), 76); Y.done(); return pg
def jughang(col): return ln('M0 0V16', '#a59a83', 3) + ln('M0 16q10 0 10 10', DARK, 4) + g(mug(col), -6, 54, 1.25)
def gearhang(col): return ln('M0 0V20', '#a59a83', 3) + g(gear(col, 22), 0, 48)
def mush_(): return apple()


def music():
    """음악 집: 막이 열린 무대와 악기 공방"""
    F = 720; pg = hall('#e6d2cf', 'stripe', '#c79f78', F); W = pg.put; C = Cast(10); r = random.Random(10)
    pg.under(rr(760, 0, 980, F + 10, 0, '#8fa3ae') + ''.join(c(r.randint(800, 1700), r.randint(130, 520), r.choice([4, 6]), GLOW) for _ in range(46)) + g(moon(), 1440, 250, 1.3))
    for i, x in enumerate((840, 1010, 1190, 1370, 1540, 1660)): W(note([CORAL, MUST, GREEN, PINK, BLUE, MUST][i]), x, 300 + (i * 67) % 150, 1.7)
    W(rr(-520, -40, 1040, 60, 6, WOOD) + ln('M-520 -8H520', deep(WOOD), 5), 1250, F + 18); pg.floor = []
    st = F - 24; W(bigharp(), 890, st, 1.5); pg.friend(pal(rabbit, wear='bow', col=CORAL), 990, st, 1.3); W(piano(), 1180, st, 1.35); pg.friend(pal(cat, wear='bow', col=NAVY), 1330, st, 1.3); pg.friend(pal(bear, wear='bow', col=MUST, hold=trumpet(), hk=.85, up=14), 1470, st, 1.35); W(drum(CORAL), 1580, st, 1.4); W(drum(BLUE), 1650, st, 1.1)
    W(curtain(300, F - 20, CORAL), 760, 0); W(curtain(300, F - 20, CORAL, -1), 1740, 0); W(rr(-500, 0, 1000, 60, 0, deep(CORAL, .9)) + ''.join(p(f'M{-500 + i * 100} 56h100q0 60 -50 60t-50 -60Z', [CORAL, deep(CORAL, .93)][i % 2]) + c(-450 + i * 100, 116, 7, MUST) for i in range(10)), 1250, 0)
    for i in range(5): W(ln('M0 -40V-20', '#a59a83', 4) + g(violin(['#c07d52', '#a9764f', '#d29a5e'][i % 3]), 0, 100), 90 + i * 88, 130, 1.35)
    for i in range(4): W(ln('M0 -40V-20', '#a59a83', 4) + g(guitar(), 0, 116, .85), 1830 + i * 92, 130, 1.25)
    W(window(150, 150, cur=MUST), 640, 260, 1.05); W(g(trumpet(), 0, 0), 2300, 160, 1.4, -16); W(g(trumpet(), 0, 0), 2400, 250, 1.4, 12); W(g(trumpet(), 0, 0), 2290, 300, 1.3, -10)
    for i, (x, w, ks) in enumerate(((140, 240, ['music', 'books', 'music', 'books']), (400, 240, ['books', 'music', 'books', 'music']), (1880, 230, ['music', 'books', 'music', 'books']), (2380, 210, ['books', 'music', 'books', 'music']))): W(rack(w, ks, i + 100, [WOOD, '#a5715c'][i % 2], 70), x, F + 8, 1.12)
    W(cello(), 610, F + 12, 1.6); W(cello(), 710, F + 12, 1.5); W(gramophone(), 2130, F + 12, 1.5); W(plant(5, BLUE), 2230, F + 12, 1.3)
    Y = Yard(pg); [pg.under(g(rug(w, h, q), x, y)) for x, y, w, h, q in ((1260, 1180, 900, 120, NAVY), (430, 1420, 640, 80, GREEN), (2080, 1470, 620, 80, MUST))]
    orch = [(vio(), .62), (side(cello()), .55), (gui(), .5), (trumpet(), .85), (vio('#d29a5e'), .62), (drum(MUST), .55)]
    for i, (x, k_) in enumerate(zip((930, 1060, 1190, 1330, 1460, 1590), (fox, sheep, mouse, frog, penguin, dog))): h, kk = orch[i]; Y.who(C(h, kk, kind=k_, wear='bow'), x, 1090 + abs(i - 2.5) * -14, 1.24); Y.put(stand(), x + 56, 1150 + abs(i - 2.5) * -14, 1.05)
    Y.put(plinth(120), 1260, 1290, 1.1); Y.who(C(ln('M0 -10L34 -60', WHITE, 6), 1, kind=goat, wear='bow', col=CORAL, up=10), 1260, 1262, 1.35); Y.put(tuba(), 1700, 1090, 1.4)
    A = [(violin(), .75), (toolbox(BLUE), .8), (paintpot(MUST), 1), (g(bell(), 0, -30), .85), (jar(CORAL), .9), (rollpin(), .8), (violin('#a9764f'), .75), (stack(91, 3), .9)]
    bench_(Y, C, 380, 990, 560, [dict(hold=vio('#d29a5e'), hk=.6, kind=polarbear, wear='apron'), dict(hold=brushes(), hk=.6, kind=squirrel, wear='apron'), dict(hold=toolbox(CORAL), hk=.5, kind=pig, wear='apron')], A); bench_(Y, C, 2130, 1000, 520, [dict(hold=trumpet(), hk=.8, kind=cow), dict(hold=openbook(CORAL), hk=.9, kind=owl), dict(hold=g(bell(), 0, -30), hk=.8, kind=rabbit)], A[3:] + A[:3], '#a5715c')
    for i, (x, k_) in enumerate(((260, mouse), (430, bear), (600, cat))): Y.put(cushion(BRIGHT[i]), x, 1420, 1.2); Y.who(C([xylo(), drum(CORAL), book(BLUE)][i], [.6, .5, .8][i], kind=k_), x, 1412, 1.2)
    Y.put(gramophone(), 2080, 1440, 1.9); Y.who(C('', kind=fox), 1890, 1470); Y.who(C(cupcake(), .9, kind=polarbear), 2270, 1470); Y.put(piano(), 900, 1500, 1.4); Y.put(stool(CORAL), 900, 1560, 1.3); Y.who(C(gui(), .5, kind=goat), 1100, 1530, 1.3); Y.put(sofa(230, BLUE), 1530, 1530, 1.35); [Y.who(C(h, .8, kind=k_, up=0), x, 1531, 1.15, up=40) for x, k_, h in ((1460, sheep, mug(CORAL)), (1600, frog, openbook(MUST)))]
    small = [drum(CORAL), stand(), violin(), g(guitar(), 0, 0, .9), tuba(), xylo(), stack(95, 6), plant(0), gramophone(), drum(BLUE), stool(), cello(), suitcase(MUST), g(bell(), 0, -30), plant(4, BLUE), hamper([sheet_(BLUE), sheet_(CORAL), sheet_(GREEN)]), violin('#a9764f'), drum(LAV), boxes(), trumpet_(), plant(2), stand(), lamp(120, MUST), toolbox(GREEN)]
    Y.stuff(19, small, (40, F + 90, PW - 40, PH - 16)); fill(pg, 20, 150, [note(CORAL), sheet_(BLUE), note(BLUE), petal(MUST), note(GREEN), sheet_(CORAL), note(LAV), g(star(), 0, 0, .5)], (30, F + 40, PW - 30, PH - 10), (.55, .8), 74); Y.done(); return pg


def vio(col='#c07d52'): return g(violin(col), -34, 14, 1, 62)
def gui(): return g(guitar(), -44, 28, 1, 62)


def museum():
    """박물관: 큰 공룡 뼈와 유리 진열장, 이층 난간"""
    F1, F = 330, 800; pg = hall('#dfe3dc', 'none', '#dccbb0', F, 'tile'); W = pg.put; C = Cast(11); pg.under(rr(0, 0, PW, F1, 0, '#e9dfcd') + rr(0, F1, PW, F - F1 - 20, 0, '#a9bcb8'))
    W(p('M-460 330Q-440 -40 0 -60Q440 -40 460 330Z', WHITE) + p('M-430 330Q-410 -10 0 -30Q410 -10 430 330Z', '#cfe0e2') + ln('M0 -30V330M-220 20L-150 330M220 20L150 330M-400 150H400M-300 40Q0 -30 300 40', WHITE, 10) + g(cloud(1.4), -200, 120) + g(cloud(1.1), 220, 90), 1250, 0)
    for i, (x, s, q) in enumerate(((110, g(ammonite(), 0, 24), CORAL), (290, g(fish(BLUE, NAVY), 0, 0, .8), MUST), (460, g(fern(), 0, 34, .6), BLUE), (630, g(crystal(), 0, 28, .9), GREEN), (1860, g(turtle(), 0, 24, .6), BLUE), (2030, g(whale(), 0, 0, .7), CORAL), (2200, g(butterfly(CORAL), 0, 0, 1.5), GREEN), (2380, g(gem(LAV), 0, 24, 1.5), MUST))): W(picture(116, 96, s, q, '#f0eadb'), x, 130 + (i % 2) * 22, 1.15)
    for i, x in enumerate((200, 545, 1950, 2290)): W(pendant(10, [MUST, CORAL, BLUE, GREEN][i]), x, 0, 1.05)
    F_ = lambda s, x, k=1.1: pg.friend(s, x, F1 - 4, k); [F_(C(h, kk, kind=k_), x) for x, k_, h, kk in ((120, cat, book(CORAL), .7), (380, sheep, '', 1), (590, mouse, openbook(), .8), (1900, dog, '', 1), (2120, squirrel, map_(), .8), (2380, frog, '', 1))]
    for x in (208, 520, 1980, 2288): W(railing(416 if x in (208, 2288) else 330), x, F1 + 8)
    for x0, w in ((0, 700), (1800, 696)): W(rr(0, -8, w, 42, 0, WOOD) + ln(f'M0 4H{w}', PALE, 5), x0, F1 + 10)
    for x in (30, 690, 1808, 2466): W(column(F - F1 - 30, '#efe6d2'), x, F + 4, 1)
    for i, (x, ks) in enumerate(((170, ['gems', 'vases', 'gems', 'sea', 'gems']), (400, ['vases', 'gems', 'books', 'gems', 'vases']), (2060, ['sea', 'gems', 'vases', 'gems', 'maps']), (2310, ['gems', 'maps', 'gems', 'vases', 'books']))): W(rack(216, ks, i + 110, ['#a5715c', WOOD][i % 2], 70), x, F + 8, 1.08)
    W(fern(), 590, F + 6, 1.5); W(armor(), 1910, F + 10, 1.7)
    Y = Yard(pg); pg.under(el(1250, 960, 720, 120, '#cdb994')); Y.put(plinth(1000), 1250, 960, 1.15); Y.put(dino(), 1330, 934, 1.55); [Y.put(ropepost(), x, 1060, 1.25) for x in range(700, 1800, 110)]; [Y.put(fern(GREEN), x, 948, .9) for x in (780, 1700)]; Y.put(bigleaf(), 1010, 950, .9); Y.put(rock(1), 1500, 950, 1.3); Y.put(egg_(), 1400, 954, 1.4)
    for i, (x, k_, h, kk) in enumerate(((780, bear, map_(), .7), (930, rabbit, '', 1), (1080, fox, sheet_(BLUE), .9), (1240, pig, '', 1), (1400, polarbear, brushes(), .6), (1560, goat, openbook(MUST), .9), (1710, cow, '', 1))): Y.who(C(h, kk, kind=k_), x, 1190 + (i % 2) * 20, 1.24)
    G = [(gem(BLUE), 1), (ammonite(), .9), (crystal(LAV), .8), (pearl(), .9), (gem(CORAL), 1), (vase(GREEN, 1), .8), (crystal(MINT), .8), (egg_(), .8)]
    for i, (x, y) in enumerate(((210, 1010), (490, 1020), (2060, 1010), (2330, 1020), (300, 1330), (2160, 1340), (1250, 1420), (860, 1450), (1680, 1450))): Y.put(case([G[(i * 3 + j) % 8] for j in range(4)], 220, [WOOD, '#a5715c'][i % 2]), x, y, 1.18)
    for i, (x, y, k_, h, kk) in enumerate(((120, 1370, owl, book(GREEN), .8), (490, 1370, mouse, '', 1), (1960, 1380, penguin, '', 1), (2360, 1390, squirrel, openbook(), .9), (1040, 1480, cat, '', 1), (1460, 1490, dog, map_(), .7), (640, 1540, frog, gem(MUST), .9), (1880, 1570, sheep, '', 1))): Y.who(C(h, kk, kind=k_), x, y, 1.22)
    Y.put(armor(), 700, 1390, 1.5); Y.put(easel(g(dino(), -6, -64, .13)), 1240, 1600, 1.4); Y.who(C(brushes(), .6, kind=rabbit, hat='beret'), 1380, 1620, 1.25); Y.put(bench(), 330, 1580, 1.5); Y.who(C(lunch(), .8, kind=bear), 330, 1580.2, 1.2, up=34); Y.put(telescope(), 2180, 1590, 2)
    small = [plant(5), g(vase(BLUE, 0), 0, 0, 1.2), globe(), crystal(LAV), fern(), stack(97, 5), stool(), gem(CORAL), plant(2, MUST), g(ammonite(), 0, 0, 1.4), trunk(), g(vase(CORAL, 2), 0, 0, 1.2), umbstand(), carved(), plant(0, BLUE), egg_(), suitcase(BLUE), crystal(MINT), bench(GREEN), g(vase(GREEN, 1), 0, 0, 1.3), boxes(), plant(4)]
    Y.stuff(21, small, (40, F + 100, PW - 40, PH - 16), off=lambda x, y: y < 1110 and 640 < x < 1880); fill(pg, 22, 150, [sheet_(BLUE), petal(LEAF), crayon(CORAL), petal(MUST), c(0, 0, 8, WHITE), sheet_(CORAL), g(star(), 0, 0, .5), crayon(BLUE)], (30, F + 60, PW - 30, PH - 10), (.7, .95), 84, off=lambda x, y: y < 1090 and 600 < x < 1900); Y.done(); return pg
def egg_(): return el(0, -24, 19, 25, CREAM) + ''.join(c(x, y, 4, q) for x, y, q in ((-7, -32, GREEN), (6, -38, CORAL), (8, -20, GREEN), (-5, -14, CORAL)))


def glasswall(pg, F, col, arch_=1):
    """유리 벽 너머로 바깥이 보인다"""
    pg.under(rr(0, 0, PW, F, 0, '#d3e4e2') + g(cloud(1.6), 420, 130) + g(cloud(1.3), 1260, 90) + g(cloud(1.7), 2050, 160) + p(f'M0 {F}V430Q300 330 700 420T1500 390T{PW} 420V{F}Z', '#b9cfb0') + p(f'M0 {F}V540Q500 470 1000 540T2000 520T{PW} 540V{F}Z', '#a9c3a0'))
    for i in range(12): pg.put(tree(0, 0, 1, *[(GREEN, LEAF), ('#a3b98d', GREEN)][i % 2]) if i % 3 else fir(0, 0, 1, '#8fae92'), 90 + i * 212, F - 90 + (i * 37) % 40, .9 + (i % 2) * .15)
    for x in range(0, PW + 1, 208): pg.put(rr(-8 if x % 416 else -14, -F, 16 if x % 416 else 28, F, 0, col), x, F)
    for y in ((180, 400) if arch_ else (150, 330, 510)): pg.put(rr(0, y, PW, 10, 0, col), 0, 0)
    if arch_: [pg.put(ln(f'M-416 400Q-416 {180} 0 {60}Q416 180 416 400', col, 20) + ln('M-208 400V146M208 400V146M0 400V60', col, 10), x, 0) for x in (416, 1248, 2080)]
    else: [pg.put(ln(f'M0 {F * .5:.0f}L{s * 700} 0', col, 18), x, 0) for x, s in ((0, 1), (PW, -1))]
    pg.put(rr(0, F - 64, PW, 64, 0, '#cfc6b4') + ln(f'M0 {F - 42}H{PW}M0 {F - 20}H{PW}', '#bdb3a0', 4) + rr(0, F - 74, PW, 14, 0, col), 0, 0)


def green():
    """온실 텃밭: 채소 심는 책상과 작은 연못"""
    F = 640; pg = hall('#d3e4e2', 'none', '#d3c3a4', F, 'stone', '#cfc6b4'); W = pg.put; C = Cast(12, hats=.6); glasswall(pg, F, WOOD, 0)
    hang(pg, [hanging(40 + (i % 3) * 26, i) if i % 3 != 2 else [birdhang(BLUE), baskethang(carrot()), lantern()][i // 3 % 3] for i in range(20)], 0, 70, PW - 70, 1.35)
    for i, (x, ks) in enumerate(((150, ['pots', 'empty', 'pots', 'pots']), (420, ['empty', 'pots', 'pots', 'empty']), (1250, ['pots', 'pots', 'empty', 'pots']), (2080, ['pots', 'empty', 'pots', 'pots']), (2340, ['empty', 'pots', 'pots', 'empty']))): W(rack(232, ks, i + 120, [WOOD, GREEN][i % 2], 74), x, F + 14, 1.1)
    for i, x in enumerate((640, 760, 900, 1020, 1480, 1600, 1740, 1880)): W([plant(5, BRIGHT[i]), bigleaf(), plant(0, BRIGHT[i]), fern()][i % 4], x, F + 10, 1.45)
    W(ladder(300, 46), 560, F + 16); pg.friend(pal(rabbit, wear='apron', col=BLUE, hat='straw', hatcol=CORAL, hold=plant(3), hk=.6), 560, F - 100, 1.1)
    Y = Yard(pg); seedling = tray(g(sprout(), 0, 4, .9), 4) + rr(-46, -14, 92, 12, 3, '#a98c70')
    A = [(seedling, 1), (plant(0), .8), (pot(CORAL), 1.1), (hamper([carrot(), cabbage(), carrot()]), .75), (plant(3, BLUE), .8), (seedling, 1), (jar(MUST), .9), (plant(4), .8), (pot(BLUE), 1.1)]
    bench_(Y, C, 450, 900, 720, [dict(hold=plant(2), hk=.6, kind=bear, wear='apron'), dict(hold=pot(MUST), hk=.8, kind=mouse), dict(hold=g(leafy(), 0, 0, 1.5), hk=1, kind=goat, wear='apron'), dict(hold=plant(3), hk=.6, kind=pig)], A); bench_(Y, C, 2010, 900, 760, [dict(hold=plant(1, BLUE), hk=.6, kind=fox), dict(hold=hamper([apple(), corn(), apple()]), hk=.65, kind=cow), dict(hold=pot(CORAL), hk=.8, kind=owl), dict(hold=plant(4), hk=.6, kind=dog, wear='apron')], A[4:] + A[:4])
    pg.under(g(pool(620, 230, 3), 1240, 1060)); Y.put(pad_(1), 1100, 1050, 1.6); Y.put(pad_(), 1360, 1020, 1.5); Y.put(pad_(1), 1300, 1100, 1.6); Y.who(C('', kind=frog, wear='', hat=''), 1190, 1060, 1.1); Y.put(pad_(), 1190, 1066, 1.9); Y.put(poolrim(620, 230, 3), 1240, 1060); Y.put(reed(1), 960, 1040, 1.5); Y.put(reed(2), 1530, 1050, 1.5)
    beds = [cabbage, carrot, corn, strawberry, eggplant]
    for i, (x, y, w) in enumerate(((330, 1200, 420), (2110, 1200, 440), (1240, 1440, 480))): Y.put(bed_(w, 2, lambda j, i=i: g([cabbage, g_carrot, g_corn][i](), 0, 0), .62, 44), x, y, 1.15)
    for x, y, k_, h, kk in ((700, 1260, sheep, hamper([carrot(), carrot(), carrot()]), .7), (90, 1240, squirrel, side(broom(GREEN)), .75), (1770, 1250, polarbear, crate(cabbage, 4), .5), (940, 1470, rabbit, g(carrot(), 0, 0, 1), .8), (1560, 1480, penguin, g(corn(), 0, 0, 1), .8)): Y.who(C(h, kk, kind=k_, up=0), x, y, 1.27)
    Y.put(barrow([g(crate(carrot), -4, -40, .8), g(crate(apple), -4, -70, .6)]), 520, 1430, 1.55); Y.who(C('', kind=cat, wear='shirt'), 330, 1440, 1.25); Y.put(barrow([g(plant(i, BRIGHT[i]), -34 + i * 20, -42, .7) for i in range(4)], CORAL), 1980, 1440, 1.55); Y.who(C('', kind=mouse), 2150, 1450, 1.2); Y.put(well(), 2380, 1390, 1.35)
    small = [plant(0), pots3(), g(pumpkin(), 0, -30), plant(4, BLUE), crate(carrot), sack(), bushy(1, bits=(CORAL, MUST)), plant(1, MUST), boots(GREEN), hamper([apple(), cabbage(), apple()]), plant(5), stump(), g(flower(4, 60), 0, 0), plant(3), crate(corn), tub_(70, GREEN), fern(), plant(2, LAV), birdhouse(), g(pumpkin(), 0, -30, .8), bushy(2, bits=(WHITE, PINK)), crate(cabbage, 4), pot(CORAL), jugs()]
    Y.stuff(23, small, (40, F + 90, PW - 40, PH - 16), off=lambda x, y: ((x - 1240) / 360) ** 2 + ((y - 1050) / 150) ** 2 < 1); fill(pg, 24, 150, [petal(LEAF), g(clover(), 0, 0, .5), petal(CORAL), tuft(0, 0, LEAF), petal(MUST), c(0, 0, 8, WHITE), petal(GREEN), g(sprout(), 0, 0, .7)], (30, F + 30, PW - 30, PH - 10), (.7, 1), 72, off=lambda x, y: ((x - 1240) / 350) ** 2 + ((y - 1050) / 140) ** 2 < 1); Y.done(); return pg
def birdhang(col): return ln('M0 0V16', '#a59a83', 3) + g(birdhouse(col).replace(rr(-4, -62, 8, 62, 2, DARK), ''), 0, 148)
def g_carrot(): return g(leafy(), 0, 6, 1.4) + c(0, 6, 8, '#d98a55')
def g_corn(): return ln('M0 20V-50', LEAF, 6) + g(corn(), 6, -20, .6) + g(leafy(), 0, 0, 1)


def glass():
    """유리 꽃 온실: 둥근 지붕, 꽃 책상, 차 마시는 자리"""
    F = 680; pg = hall('#d3e4e2', 'none', '#dcb9a0', F, 'plank', '#cfc6b4'); W = pg.put; C = Cast(13, hats=.55); glasswall(pg, F, '#9db89c', 1)
    hang(pg, [[hanging(50, i), cage(), hanging(90, i), lantern(GREEN), hanging(30, i), birdhang(CORAL)][i % 6] for i in range(19)], 0, 90, PW - 90, 1.4)
    blooms = [CORAL, WHITE, MUST, PINK, LAV]
    for i in range(13): W(bushy(i, bits=(blooms[i % 5], blooms[(i + 2) % 5])) if i % 2 else g(fern([GREEN, LEAF][i % 4 // 2]), 0, 0, 1.1), 90 + i * 192, F + 12, 1.5)
    for i, x in enumerate((180, 800, 1660, 2330)): W(g(ln('M0 0V-150', DARK, 9) + leaves(0, -190, 62, GREEN, LEAF, 7, i) + ''.join(c(a, b, 9, MUST) for a, b in ((-34, -200), (0, -170), (30, -214), (22, -168), (-14, -226))) + g(pot(CORAL), 0, 0, 1.5), 0, 0), x, F + 18, 1.25)
    Y = Yard(pg); [pg.under(g(rug(w, h, q), x, y)) for x, y, w, h, q in ((1250, 1080, 760, 96, GREEN), (440, 1500, 600, 72, CORAL))]; bq = lambda i: bucket(''.join(g(flower((i + j) % 5, 30), -14 + j * 14, -34, .7) for j in range(3)), BRIGHT[i % 7])
    A = [(bq(0), .95), (plant(3), .8), (g(vase(BLUE, 0), 0, 0), .8), (bq(2), .95), (pot(MUST), 1.1), (plant(4, BLUE), .8), (bq(4), .95), (jar(CORAL), .9)]; bun_ = lambda i: g(flower(i, 24), 0, 10)
    bench_(Y, C, 440, 950, 700, [dict(hold=bun_(0), hk=.9, kind=goat, wear='apron'), dict(hold=bun_(2), hk=.9, kind=rabbit), dict(hold=plant(3), hk=.6, kind=bear, wear='apron'), dict(hold=bun_(4), hk=.9, kind=mouse)], A, '#9db89c'); bench_(Y, C, 2060, 960, 680, [dict(hold=plant(4), hk=.6, kind=pig, wear='apron'), dict(hold=bun_(1), hk=.9, kind=cat), dict(hold=pot(BLUE), hk=.8, kind=sheep)], A[3:] + A[:3], '#9db89c')
    tea(Y, C, 1080, 1060, CORAL); tea(Y, C, 1420, 1090, BLUE); Y.put(fountain(), 1250, 1360, 1.8)
    for i, a in enumerate((-300, -190, 190, 300)): Y.put(plant(3, BRIGHT[i]), 1250 + a, 1370, 1.35)
    Y.put(flowercart(), 760, 1300, 1.5); Y.who(C(bun_(3), .9, kind=fox, wear='apron'), 930, 1320, 1.28); Y.put(barrow([g(flower(i % 5, 20), -30 + i * 12, -44, .8) for i in range(6)], CORAL), 1700, 1330, 1.6); Y.who(C('', kind=dog), 1870, 1340, 1.28); Y.who(C(bq(1), .7, kind=frog), 300, 1290, 1.25); Y.who(C(bq(3), .7, kind=polarbear), 480, 1300, 1.25)
    Y.put(easel(g(flower(0, 20), 0, -66, .9)), 430, 1500, 1.5); Y.who(C(brushes(), .6, kind=squirrel, hat='beret'), 270, 1510, 1.28); Y.put(paints(), 560, 1520, 1.2); Y.put(bench('#9db89c'), 2150, 1390, 1.7); [Y.who(C(h, .8, kind=k_), x, 1390.2, 1.2, up=40) for x, k_, h in ((2090, cow, openbook()), (2220, penguin, cupcake()))]; Y.who(C(side(broom()), .75, kind=owl), 1000, 1580, 1.25); Y.who(C(hamper([apple(), apple(), apple()]), .7, kind=mouse), 1650, 1590, 1.25); [Y.put(butterfly(q), x, y, 1.1) for x, y, q in ((640, 1180, MUST), (1560, 1230, LAV), (2330, 1240, CORAL), (1180, 1500, WHITE))]
    small = [bq(0), plant(0), pots3(), bushy(5, bits=(CORAL, WHITE)), bq(2), plant(4, BLUE), hive(), plant(1, MUST), bq(4), g(flower(4, 60)), plant(5), stool('#9db89c'), g(vase(LAV, 0), 0, 0, 1.2), plant(3), fern(), crate(lambda: g(flower(1, 4), 0, 6), 5), plant(2, CORAL), bushy(6, bits=(MUST, LAV)), birdhouse(CORAL), bq(5), jugs(), g(flower(0, 60)), stack(99, 4), tub_(70, MINT)]
    Y.stuff(25, small, (40, F + 90, PW - 40, PH - 16)); fill(pg, 26, 150, [petal(CORAL), petal(LEAF), petal(WHITE), g(flower(0, 0), 0, 0, .4), petal(MUST), petal(PINK), g(flower(3, 0), 0, 0, .4), petal(LAV)], (30, F + 30, PW - 30, PH - 10), (.7, 1), 72); Y.done(); return pg


PLACES = dict(shop=shop, toys=toys, green=green, glass=glass, clock=clock, space=space, bakery=bakery, herbs=herbs_, post=post, toymaker=toymaker, pottery=pottery, music=music, museum=museum)
