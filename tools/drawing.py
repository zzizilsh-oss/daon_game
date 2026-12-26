"""그림 그리기: 보고 그릴 친구들, 배경까지 칠하는 밑그림, 아이 그림 보기"""
from parts import *  # noqa: F403
from friends import *  # noqa: F403
import themes
import storybook as sb

# 이름, 색, 처음에 고른 크레용은 주황
CRAYONS = [('빨강', '#c8675a'), ('주황', '#e09a5f'), ('노랑', '#e3c062'), ('연두', '#8fae72'), ('초록', '#4f7d6a'), ('하늘색', '#8fb9c4'),
           ('파랑', '#4f7596'), ('보라', '#86709f'), ('분홍', '#dba0a4'), ('갈색', '#a5775a'), ('하양', '#f3efe4'), ('검정', '#4a4642')]
RED, ORANGE, YELLOW, LIME, GREEN, SKY, BLUE, PURPLE, PINK, BROWN, WHITE, BLACK = (q for _, q in CRAYONS)

# 아이가 마음대로 그린 듯한 그림: 길, 색, 굵기 (897x496 종이). 고르는 화면과 이야기에 쓴다
DOODLE = [
    ('M690 150C740 118 800 140 806 190C810 246 742 266 704 236C668 206 664 172 694 148M700 170C730 190 760 170 790 190M694 200C730 220 760 210 798 214M712 226C740 240 760 236 786 230', YELLOW, 17),
    ('M640 180L612 176M660 250L636 272M742 282L744 312M826 250L850 268M836 176L866 164', YELLOW, 13),
    ('M150 262L152 430C220 434 290 428 340 432L336 260', BROWN, 14), ('M124 270C170 220 214 170 244 146C286 184 330 226 366 268C290 262 210 268 124 270Z', RED, 14),
    ('M222 430L220 342C240 330 262 332 272 344L274 430', BLUE, 13), ('M286 296C300 290 316 292 318 304C320 322 300 326 288 318Z', BLUE, 11),
    ('M470 236C510 220 540 246 534 280C526 314 470 316 456 282C450 260 456 244 474 234M492 312C490 344 494 368 492 392M490 336C466 344 448 352 432 330M492 336C520 348 540 342 556 320M492 392C480 414 470 424 462 440M492 392C504 414 514 426 524 438', BLACK, 11),
    ('M478 262v2M510 262v2M476 286C488 298 504 298 514 284', BLACK, 10), ('M462 236C452 214 470 200 490 206C512 196 536 208 528 232', BROWN, 13),
    ('M30 452C120 440 210 458 300 450C430 440 560 462 690 448C760 442 820 456 864 450M40 470C200 462 360 476 540 466C660 460 780 472 858 466', LIME, 16),
] + [q for x, col in ((600, PINK), (664, PURPLE), (762, ORANGE)) for q in ((f'M{x} 446C{x + 4} 420 {x - 4} 400 {x} 384', GREEN, 9), (f'M{x} 380C{x - 26} 380 {x - 22} 350 {x} 360C{x + 4} 336 {x + 30} 350 {x + 14} 368C{x + 30} 386 {x + 6} 398 {x} 380', col, 11))]


def waves(y, a, w, h):
    return f'M-40 {y}' + ''.join(f'q15 {-a} 30 0t30 0' for _ in range(-40, w + 60, 60)) + f'V{h + 20}H-40Z'


def seabed():
    s = rr(0, 0, W, H, 0, '#9fc3ca') + p(waves(208, 14, W, H), '#8fb7c1') + p(waves(372, 14, W, H), '#7fa9b6') + p(waves(550, 14, W, H), '#6e9aa9')
    s += p(f'M0 {H - 90}Q340 {H - 130} 680 {H - 96}T{W} {H - 110}V{H}H0Z', '#d9cba6')
    return s + ''.join(ln(f'M{x} {H - 88}q22 {-h // 2} 0 {-h}', '#5f8f78', 13) for x, h in ((80, 150), (140, 110), (1000, 170), (1064, 120)))


# 보고 그릴 친구: 그림, 다 그리면 놀러 가는 곳, 움직임, 따로 흔들리는 꼬리(왼쪽 위·오른쪽 아래, 축)
MODELS = {
    '토끼': dict(art=rabbit(), place='forest', move='walk'), '곰': dict(art=bear(), place='forest', move='walk'),
    '여우': dict(art=fox(), place='forest', move='walk', tail=[37, -62, 84, -4, 32, -24]), '부엉이': dict(art=owl(), place='forest', move='fly'),
    '돼지': dict(art=pig(), place='farm', move='walk'), '강아지': dict(art=dog(), place='farm', move='walk', tail=[42, -60, 70, -16, 38, -24]),
    '펭귄': dict(art=penguin(), place='winter', move='walk'), '눈사람': dict(art=snowman(), place='winter', move='walk'),
    '고래': dict(art=whale(), place='sea', move='swim', tail=[47, -26, 80, 26, 40, 0]), '거북이': dict(art=turtle(), place='sea', move='swim'),
    '물고기': dict(art=fish('#d79c86', '#a86f5c'), place='sea', move='swim', tail=[25, -26, 48, 26, 22, 0])}
PLACES = dict(sea=dict(bg=seabed(), ground='#d9cba6'))


# ---------- 배경까지 칠하는 밑그림 ----------
# 부분마다 가로 종이(897x496)와 세로 종이(680x690)에서의 자리와 그림, 다 칠한 뒤의 움직임을 적는다
WIDE, TALL = (897, 496), (680, 690)
def part(move, art, wide, tall): return dict(move=move, wide=[*wide, art(*WIDE) if callable(art) else art], tall=[*tall, art(*TALL) if callable(art) else art])
def flat(move, art): return part(move, art, (0, 0, 1), (0, 0, 1))


def sky(col='#a9d0da'): return flat('', lambda w, h: rr(-20, -20, w + 40, h + 40, 0, col))
def land(col, wide, tall, move=''):
    """땅과 언덕: 높이(종이 높이에 대한 비율) 셋을 잇는다"""
    def art(w, h):
        a, b, c_ = (h * v for v in (wide if w > h else tall))
        return p(f'M-20 {a:.0f}Q{w * .28:.0f} {b:.0f} {w * .56:.0f} {(b + c_) / 2:.0f}T{w + 20} {c_:.0f}V{h + 20}H-20Z', col)
    return flat(move, art)


RAYS = 'M0 -42A42 42 0 1 1 -.1 -42Z' + ''.join(f'M{math.cos(a - .15) * 53:.1f} {math.sin(a - .15) * 53:.1f}L{math.cos(a) * 76:.1f} {math.sin(a) * 76:.1f}L{math.cos(a + .15) * 53:.1f} {math.sin(a + .15) * 53:.1f}Z' for a in (math.pi / 4 * i for i in range(8)))
def sun(wide=(770, 94, .86), tall=(585, 90, .9)): return part('spin', p(RAYS, YELLOW), wide, tall)
CLOUD = p('M-58 22Q-84 20 -78 -4Q-70 -24 -46 -18Q-36 -46 -4 -40Q22 -38 28 -16Q58 -24 64 2Q66 22 44 22Z', '#dfe8ea')
def clouds(*spots): return [part('drift' if i % 2 else 'driftback', CLOUD, *s) for i, s in enumerate(spots)]
TREE = rr(-10, -66, 20, 66, 4, BROWN) + p('M0 -176Q50 -168 48 -118Q38 -62 0 -60Q-38 -62 -48 -118Q-50 -168 0 -176Z', LIME)
FIR = rr(-9, -26, 18, 26, 2, BROWN) + p('M0 -170L34 -104H18L48 -62H26L58 -22H-58L-26 -62H-48L-18 -104H-34Z', GREEN)
WEED = p('M-9 0Q-30 -40 -10 -78Q8 -104 0 -140Q34 -104 14 -62Q-2 -30 11 0Z', LIME)
FISH = p('M26 0Q46 -20 56 -18Q50 0 56 18Q46 20 26 0Z', ORANGE) + p('M-36 0Q-14 -28 14 -20Q34 -12 34 0Q34 12 14 20Q-14 28 -36 0Z', ORANGE) + c(-18, -4, 4, INK)
BLOOM = rr(-4, -46, 8, 46, 3, GREEN) + ''.join(el(0, -13, 11, 15, col, f'transform="translate(0 -56) rotate({a})"') for a, col in ((a, PINK) for a in range(0, 360, 72))) + c(0, -56, 11, YELLOW)
SHROOM = p('M-15 0Q-18 -30 -12 -40H12Q18 -30 15 0Z', '#ece0c8') + p('M-42 -36Q-36 -80 0 -80Q36 -80 42 -36Z', RED)
def star5(r=32, q=15): return 'M' + 'L'.join(f'{math.cos(math.radians(-90 + 36 * i)) * (q if i % 2 else r):.1f} {math.sin(math.radians(-90 + 36 * i)) * (q if i % 2 else r):.1f}' for i in range(10)) + 'Z'
STAR = p(star5(), YELLOW)
SAIL = p('M-4 -96V-8H-58Q-40 -60 -4 -96Z', YELLOW) + p('M6 -78Q40 -50 48 -8H6Z', PINK) + p('M-72 0H72Q60 38 34 40H-38Q-62 36 -72 0Z', RED)
ISLE = p('M-110 30Q-84 -46 -6 -50Q80 -44 112 30Z', LIME) + rr(-9, -104, 18, 60, 2, BROWN) + p('M0 -168Q44 -160 40 -118Q30 -90 0 -94Q-34 -90 -40 -120Q-42 -160 0 -168Z', GREEN)
BARN = rr(-90, -110, 180, 112, 4, RED) + p('M-108 -106L0 -186L108 -106Z', BROWN) + rr(-32, -66, 64, 68, 3, WHITE)
FENCE = ''.join(p(f'M{x} 0V-52L{x + 13} -66L{x + 26} -52V0Z', WHITE) for x in range(-80, 60, 34))
IGLOO = p('M-90 0Q-90 -100 0 -100Q90 -100 90 0Z', SKY) + p('M-32 0V-22Q-32 -54 0 -54Q32 -54 32 -22V0Z', BLUE)
SNOWMAN = c(0, -36, 36, WHITE) + c(0, -92, 28, WHITE) + rr(-20, -146, 40, 32, 3, BLUE) + rr(-32, -118, 64, 10, 3, BLUE) + c(-9, -96, 4, INK) + c(9, -96, 4, INK) + ln('M-9 -82q9 7 18 0', INK, 3)
ROCKET = p('M-34 30L-70 84L-28 74Z', RED) + p('M34 30L70 84L28 74Z', RED) + p('M-22 78L0 132L22 78Z', ORANGE) + p('M0 -128Q50 -76 38 80H-38Q-50 -76 0 -128Z', WHITE) + p('M0 -128Q34 -92 40 -46H-40Q-34 -92 0 -128Z', RED) + c(0, -6, 23, SKY)
PLANET = c(0, 0, 44, ORANGE) + p('M-80 18Q-84 4 -46 -4L-44 4Q-60 10 -50 15Q0 26 58 -14Q62 -20 42 -18L40 -26Q84 -30 80 -14Q56 26 0 32Q-60 38 -80 18Z', YELLOW)
MOON = p('M12 -40A42 42 0 1 0 38 24A34 34 0 1 1 12 -40Z', YELLOW)
UFO = p('M-34 -8Q-34 -46 0 -46Q34 -46 34 -8Z', SKY) + p('M-78 6Q-60 -16 0 -16Q60 -16 78 6Q60 30 0 30Q-60 30 -78 6Z', PURPLE)
def house(wall, roof): return rr(-62, -96, 124, 98, 3, wall) + p('M-80 -92L0 -160L80 -92Z', roof) + rr(-18, -52, 36, 54, 3, BROWN)
BUS = rr(-120, -96, 240, 104, 22, YELLOW) + ''.join(rr(x, -78, 48, 42, 6, SKY) for x in (-104, -48, 8)) + rr(66, -78, 38, 70, 6, SKY) + c(-66, 10, 25, BLACK) + c(66, 10, 25, BLACK)

SCENES = {
    '바다': [sky(), sun(), *clouds(((305, 84, .8), (136, 70, .95)), ((502, 60, .72), (381, 110, .72))), part('', ISLE, (152, 183, .78), (163, 232, .8)), part('sail', SAIL, (664, 165, .84), (503, 214, .86)),
           flat('wave', lambda w, h: p(waves(h * (.36 if w > h else .33) + 14, 12, w, h), '#8fc0cc')), flat('waveback', lambda w, h: p(waves(h * (.66 if w > h else .62), 12, w, h), '#7aa6c0')),
           land('#dcc48a', (.88, .83, .86), (.88, .83, .86)), part('sway', WEED, (72, 462, .85), (54, 642, 1.1)), part('sway', WEED, (135, 462, .62), (102, 642, .77)), part('sway', WEED, (834, 462, .8), (632, 642, 1.05)),
           part('swim', FISH, (190, 392, .95), (177, 545, .95)), part('swim', FISH, (745, 308, .8), (520, 552, .8)), part('sway', STAR, (592, 461, .85), (450, 642, .85)), part('hero', whale(), (413, 312, 2.75), (313, 390, 3.2))],
    '숲': [sky(), sun((120, 92, .84), (100, 92, .9)), *clouds(((590, 70, .85), (300, 76, .8)), ((350, 100, .7), (545, 120, .8))), land('#a9c39a', (.5, .36, .46), (.42, .33, .4)), land(LIME, (.7, .62, .68), (.62, .56, .6)),
          part('sway', TREE, (236, 330, 1.15), (112, 420, 1.3)), part('sway', TREE, (796, 336, 1.3), (590, 414, 1.4)), part('sway', FIR, (120, 380, 1.1), (232, 398, 1)),
          part('sway', SHROOM, (300, 462, .95), (96, 640, 1.1)), part('sway', BLOOM, (64, 470, 1.1), (40, 540, 1.1)), part('sway', BLOOM, (182, 470, 1), (164, 666, 1)), part('hop', squirrel(), (800, 474, 1.05), (578, 580, 1.1)), part('hero', fox(), (480, 470, 2.65), (296, 640, 2.8))],
    '농장': [sky(), sun(), *clouds(((360, 78, .85), (150, 84, .85)), ((560, 110, .7), (370, 130, .8))), land('#b9cf9f', (.52, .4, .46), (.42, .34, .4)), part('', BARN, (180, 330, 1.1), (180, 420, 1.2)), part('sway', TREE, (800, 330, 1), (570, 390, 1.15)),
           land(LIME, (.66, .62, .66), (.6, .58, .6)), part('', FENCE, (730, 400, 1.15), (560, 476, 1.15)), part('sway', BLOOM, (90, 470, 1.1), (90, 650, 1.25)), part('sway', BLOOM, (846, 474, 1.05), (600, 662, 1.2)), part('hop', hen(), (240, 470, 1.05), (130, 540, 1)), part('hero', pig(), (500, 470, 2.6), (340, 646, 3))],
    '눈밭': [sky('#b9cfe0'), sun((120, 92, .84), (100, 92, .9)), *clouds(((360, 72, .85), (290, 72, .8)), ((620, 96, .75), (530, 116, .85))), land('#dfe8ec', (.52, .38, .46), (.42, .33, .4)), part('sway', FIR, (770, 320, 1.15), (590, 400, 1.3)), part('sway', FIR, (660, 300, .85), (480, 372, .95)),
           part('', IGLOO, (180, 336, 1.25), (150, 420, 1.25)), land(SKY, (.7, .64, .7), (.62, .58, .62)), part('hop', SNOWMAN, (730, 470, 1.15), (545, 640, 1.4)), part('hop', FISH, (190, 430, 1.1), (86, 610, .95)), part('hero', penguin(), (440, 474, 2.7), (300, 652, 3.1))],
    '우주': [sky('#5f7ba8'), part('spin', STAR, (90, 90, 1.1), (80, 90, 1.2)), part('spin', STAR, (330, 70, .85), (236, 64, .9)), part('spin', STAR, (590, 100, 1), (90, 330, 1)), part('spin', STAR, (820, 300, 1.05), (600, 330, 1.05)), part('spin', STAR, (110, 316, .9), (560, 480, 1.1)),
           part('drift', PLANET, (228, 200, 1.15), (150, 200, 1.2)), part('drift', MOON, (760, 110, 1.35), (560, 120, 1.5)), part('sail', UFO, (680, 330, 1.05), (130, 450, 1.1)), land('#b9b3c6', (.86, .8, .84), (.86, .82, .85)), part('hero', ROCKET, (456, 236, 1.6), (350, 330, 2))],
    '마을': [sky(), sun(), *clouds(((300, 72, .85), (130, 76, .85)), ((520, 96, .75), (360, 120, .85))), land('#b9cf9f', (.5, .44, .5), (.46, .4, .46)), part('', house(PINK, RED), (150, 330, 1.15), (120, 420, 1.15)), part('', house(YELLOW, BLUE), (420, 322, 1.05), (350, 408, 1.05)),
           part('sway', TREE, (292, 332, .95), (238, 424, 1)), part('', house(SKY, PURPLE), (730, 330, 1.15), (560, 420, 1.15)), part('sway', TREE, (580, 330, 1), (456, 424, 1)), flat('', lambda w, h: rr(-20, h * .7, w + 40, h * .4, 0, '#b8b2a4')), flat('', lambda w, h: ''.join(rr(x, h * .93, 84, 14, 4, WHITE) for x in range(20, w, 150))),
           part('hero', BUS, (440, 422, 1.5), (330, 590, 1.75))]}
SCENES['트리 마을'] = [
    sky(), *clouds(((560, 66, .85), (330, 60, .7)), ((520, 84, .95), (250, 60, .7))), land('#dfe8ec', (.5, .4, .5), (.44, .38, .46)),
    part('sway', sb.snowy_fir(), (330, 268, .95), (330, 330, 1)), part('sway', sb.snowy_fir(), (846, 262, 1.05), (420, 316, .8)), part('', sb.cottage(), (184, 318, 1.02), (150, 372, 1.0)),
    land(sb.WHITE, (.68, .6, .66), (.56, .52, .56)), part('sway', sb.tree(), (660, 452, 1.2), (512, 600, 1.4)),
    part('hop', sb.snowman(), (92, 474, 1.0), (84, 664, .92)), part('hop', sb.gift(), (806, 474, .95), (606, 668, 1)), part('hop', sb.gift(sb.SKY, sb.YELLOW, 74, 50), (566, 482, .92), (474, 676, .95)),
    part('hero', sb.dino(), (398, 474, 1.66), (326, 662, 1.5))]
MODELS['아기 공룡'] = dict(art=sb.dino(hat=False), place='forest', move='walk')
DRAW = dict(crayons=[list(x) for x in CRAYONS], doodle=[list(x) for x in DOODLE], models=MODELS, places=PLACES, scenes=SCENES)
