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


# 보고 그릴 친구: 그림, 다 그리면 놀러 가는 곳, 움직임, 따로 흔들리는 꼬리(왼쪽 위·오른쪽 아래, 축), 고르는 묶음
def model(kind, art, place='forest', move='walk', **more): return dict(kind=kind, art=art, place=place, move=move, **more)
DIGITS = dict(zip('일 이 삼 사 오 육 칠 팔 구'.split(), '123456789'))
CONSONANTS = dict(zip('기역 니은 디귿 리을 미음 비읍 시옷 이응 지읒 치읓 키읔 티읕 피읖 히읗'.split(), 'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'))
VOWELS = dict(zip('아 야 어 여 오 요 우 유 으 이'.split(), 'ㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ'))
MODELS = {
    '토끼': model('animal', sb.lively(rabbit())), '곰': model('animal', sb.lively(bear())), '여우': model('animal', sb.lively(fox()), tail=[37, -62, 84, -4, 32, -24]), '부엉이': model('animal', sb.lively(owl()), move='fly'),
    '돼지': model('animal', sb.lively(pig()), 'farm'), '강아지': model('animal', sb.lively(dog()), 'farm', tail=[42, -60, 70, -16, 38, -24]),
    '펭귄': model('animal', sb.lively(penguin()), 'winter'), '눈사람': model('animal', sb.snowman(), 'winter'),
    '고래': model('animal', sb.lively(whale()), 'sea', 'swim', tail=[47, -26, 80, 26, 40, 0]), '거북이': model('animal', sb.lively(turtle()), 'sea', 'swim'), '물고기': model('animal', sb.fishy(), 'sea', 'swim', tail=[34, -30, 74, 30, 30, 0]),
    '아기 공룡': model('dino', sb.dino(hat=False)), '트리케라톱스': model('dino', sb.trike()), '스테고사우루스': model('dino', sb.stego()), '브라키오사우루스': model('dino', sb.brachio()),
    '프테라노돈': model('dino', sb.ptero(), move='fly'), '플레시오사우루스': model('dino', sb.plesio(), 'sea', 'swim'), '알에서 나온 공룡': model('dino', sb.hatch()),
    **{f'숫자 {n}': model('number', sb.toy(ch, i)) for i, (n, ch) in enumerate(DIGITS.items())}, '숫자 십': model('number', sb.ten()),
    **{n: model('letter', sb.toy(ch, i)) for i, (n, ch) in enumerate(CONSONANTS.items())}, **{f'모음 {n}': model('letter', sb.toy(ch, i + 3)) for i, (n, ch) in enumerate(VOWELS.items())}}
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
def star5(r=32, q=15): return 'M' + 'L'.join(f'{math.cos(math.radians(-90 + 36 * i)) * (q if i % 2 else r):.1f} {math.sin(math.radians(-90 + 36 * i)) * (q if i % 2 else r):.1f}' for i in range(10)) + 'Z'
def house(wall, roof): return rr(-62, -96, 124, 98, 3, wall) + p('M-80 -92L0 -160L80 -92Z', roof) + rr(-18, -52, 36, 54, 3, BROWN)  # 칠교 놀이의 마을에서 쓴다
def drifts(wide, tall): return clouds(*zip(wide, tall))
def many(art, move, *spots): return [part(move, art, *q) for q in spots]
def water(col, wide, tall, move='wave'): return flat(move, lambda w, h: p(waves(h * (wide if w > h else tall), 12, w, h), col))
HILL, NEAR, SNOW, FARSNOW = '#b9cf9f', LIME, WHITE, '#dfe8ec'
at = sb.sit

SCENES = {}
KINDS = dict(dino={}, number={}, letter={}, animal={})
def scene(kind, name, *items): SCENES[name] = [q for it in items for q in (it if isinstance(it, list) else [it])]; KINDS[kind][name] = 1

# ----- 동물과 마을 -----
scene('animal', '바다', sky(), sun(), clouds(((330, 80, .8), (136, 70, .85)), ((520, 60, .72), (381, 110, .72))), part('', sb.isle(), (150, 196, .8), (150, 246, .85)), part('sail', sb.ship(), (636, 196, .95), (510, 244, .95)),
      water('#8fc0cc', .39, .36), water('#7aa6c0', .66, .62, 'waveback'), land(YELLOW, (.9, .85, .88), (.9, .86, .88)), part('sway', sb.weed(), (62, 476, .8), (50, 660, 1)), part('sway', sb.coral(), (822, 476, .95), (620, 664, 1)), part('sway', sb.weed(GREEN), (752, 480, .62), (556, 672, .75)),
      part('swim', sb.fishy(), (160, 372, .95), (130, 556, .95)), part('swim', sb.fishy(PINK, RED), (760, 330, .8), (556, 540, .85)), part('', sb.shell(), (250, 482, .8), (200, 672, .85)), part('sway', sb.star(38), (640, 458, .85), (400, 646, .85)), part('hero', sb.lively(whale()), (436, 318, 2.6), (330, 400, 3)))
scene('animal', '숲', sky(), sun((120, 92, .84), (100, 92, .9)), clouds(((600, 66, .85), (300, 70, .75)), ((350, 90, .7), (545, 110, .8))), land(HILL, (.5, .36, .46), (.42, .33, .4)), land(NEAR, (.7, .62, .68), (.62, .56, .6)),
      part('sway', sb.round_tree(), (232, 336, 1.1), (112, 420, 1.15)), part('sway', sb.apple_tree(), (770, 342, 1.2), (570, 420, 1.3)), part('sway', sb.shroom(), (300, 474, .95), (84, 660, 1.05)), part('sway', sb.bloom(), (66, 474, 1.1), (60, 540, 1)), part('sway', sb.tulip(PURPLE), (172, 480, .95), (180, 676, .95)),
      part('sway', sb.bush(), (640, 398, .8), (420, 440, .7)), part('hop', sb.lively(squirrel()), (800, 476, 1.1), (578, 660, 1.2)), part('hero', sb.lively(fox()), (478, 474, 2.5), (330, 646, 2.6)))
scene('animal', '농장', sky(), sun(), drifts(((360, 74, .85), (150, 60, .7)), ((400, 110, .7), (230, 80, .7))), land(HILL, (.52, .4, .46), (.42, .34, .4)), part('', sb.barn(), (176, 334, 1.12), (160, 420, 1.2)), part('sway', sb.apple_tree(), (806, 332, 1), (580, 400, 1.1)),
      land(NEAR, (.67, .63, .67), (.61, .59, .61)), part('', sb.fence(5), (734, 404, 1.05), (548, 480, 1.05)), part('', sb.hay(), (90, 468, 1.05), (560, 656, 1.1)), part('sway', sb.tulip(), (846, 480, .95), (640, 560, .8)), part('hop', sb.lively(hen()), (250, 474, 1.05), (92, 640, 1.15)), part('hero', sb.lively(pig()), (520, 474, 2.5), (330, 650, 2.6)))
scene('animal', '눈밭', sky('#b9cfe0'), sun((120, 92, .84), (100, 92, .9)), clouds(((360, 72, .85), (290, 66, .75)), ((620, 90, .75), (530, 110, .85))), land(FARSNOW, (.52, .38, .46), (.42, .33, .4)), part('sway', sb.snowy_fir(), (790, 322, 1.15), (596, 396, 1.2)), part('sway', sb.snowy_fir(), (670, 300, .85), (490, 370, .9)),
      part('', sb.igloo(), (170, 338, 1.05), (150, 424, 1.1)), land(SNOW, (.7, .64, .7), (.62, .58, .62)), part('hop', sb.snowman(), (740, 476, 1.05), (560, 660, 1.15)), part('', el(0, 0, 96, 30, SKY), (150, 442, 1.1), (100, 640, 1)), part('hop', sb.fishy(), (150, 422, .85), (100, 616, .85)), part('hero', sb.lively(penguin()), (450, 478, 2.6), (320, 656, 2.9)))
scene('animal', '우주', sky('#5f7ba8'), many(sb.smile_star(), 'sway', ((80, 84, .95), (80, 90, 1)), ((336, 66, .8), (260, 74, .8)), ((606, 88, .9), (96, 340, .9))), many(sb.star(26), 'spin', ((836, 210, 1), (616, 330, 1)), ((330, 300, .9), (560, 480, 1)), ((70, 300, 1), (60, 480, 1))),
      part('drift', sb.planet(), (212, 196, 1.05), (150, 210, 1.05)), part('drift', sb.moon(), (780, 100, 1.05), (570, 130, 1.2)), part('sail', sb.ufo(), (704, 322, 1), (130, 500, .95)), land('#b9b3c6', (.88, .82, .86), (.88, .84, .87)), part('', sb.crater(), (170, 466, .9), (130, 660, .9)), part('', sb.crater(), (720, 470, 1), (560, 664, .9)), part('hero', sb.rocket(), (470, 236, 1.4), (366, 330, 1.75)))
scene('animal', '마을', sky(), sun(), clouds(((300, 66, .8), (124, 70, .8)), ((540, 60, .7), (360, 100, .8))), land(HILL, (.5, .44, .5), (.46, .4, .46)), part('', sb.cottage2(PINK, RED), (136, 332, 1.05), (116, 420, 1)), part('sway', sb.round_tree(), (296, 334, .85), (240, 424, .8)), part('', sb.cottage2(YELLOW, BLUE), (446, 326, .95), (356, 414, .95)),
      part('sway', sb.apple_tree(), (600, 332, .85), (478, 424, .8)), part('', sb.cottage2(SKY, PURPLE), (756, 332, 1.05), (590, 420, .95)), flat('', lambda w, h: rr(-20, h * .7, w + 40, h * .4, 0, '#b8b2a4')), flat('', lambda w, h: ''.join(rr(x, h * .93, 84, 24, 4, WHITE) for x in range(20, w, 150))), part('', sb.lamp(), (838, 470, 1), (626, 650, 1.15)), part('hero', sb.bus(), (440, 458, 1.4), (300, 632, 1.65)))
scene('animal', '트리 마을', sky(), clouds(((560, 66, .85), (330, 60, .7)), ((520, 84, .95), (250, 60, .7))), land(FARSNOW, (.5, .4, .5), (.44, .38, .46)), part('sway', sb.snowy_fir(), (330, 268, .95), (330, 330, 1)), part('sway', sb.snowy_fir(), (846, 262, 1.05), (420, 316, .8)), part('', sb.cottage(), (184, 318, 1.02), (150, 372, 1)),
      land(SNOW, (.68, .6, .66), (.56, .52, .56)), part('sway', sb.tree(), (660, 452, 1.2), (512, 600, 1.4)), part('hop', sb.snowman(), (92, 474, 1), (84, 664, .92)), part('hop', sb.gift(), (806, 474, .95), (606, 668, 1)), part('hop', sb.gift(sb.SKY, sb.YELLOW, 74, 50), (566, 482, .92), (474, 676, .95)), part('hero', sb.dino(), (398, 474, 1.66), (326, 662, 1.5)))
scene('animal', '기차역', sky(), drifts(((640, 70, .85), (120, 70, .75)), ((560, 80, .8), (120, 90, .7))), land(HILL, (.52, .44, .5), (.44, .4, .44)), part('', sb.station(), (330, 340, 1.05), (300, 420, 1.3)), part('sway', sb.round_tree(), (70, 344, 1), (60, 440, .9)), part('sway', sb.apple_tree(), (800, 344, 1.05), (620, 440, 1)), land(NEAR, (.72, .68, .72), (.64, .62, .64)),
      flat('', lambda w, h: g(sb.rail(w), 0, h * .915)), part('drift', sb.smoke(), (736, 128, .8), (606, 380, .7)), part('hop', sb.wagon(), (178, 444, 1.05), (100, 620, .95)), part('hero', sb.loco(), (550, 446, 1.35), (390, 622, 1.35)))
scene('animal', '과자집', sky('#dba0a4'), drifts(((130, 74, .8), (330, 60, .7)), ((110, 90, .8), (300, 64, .7))), land(YELLOW, (.56, .46, .54), (.48, .42, .48)), part('sway', sb.lollipop(LIME), (90, 366, 1.2), (70, 440, 1.2)), part('sway', sb.lollipop(), (820, 366, 1.3), (620, 440, 1.35)), part('', sb.candy_house(), (560, 392, 1.42), (350, 440, 1.5)),
      land(WHITE, (.76, .72, .76), (.64, .61, .64)), part('sway', sb.cane(), (366, 470, 1), (120, 668, 1.1)), part('sway', sb.cane(), (752, 474, 1.05), (620, 668, 1)), part('hop', sb.gingerman(), (650, 478, .85), (500, 672, 1.05)), part('hero', sb.lively(bear()) + sb.scarf(-46, 34), (214, 474, 1.95), (300, 668, 2.05)))
scene('animal', '바닷속', sky('#8fb9c4'), water('#7fa9b6', .3, .28), land(YELLOW, (.84, .78, .82), (.84, .8, .82)), part('sway', sb.weed(), (60, 460, 1.3), (52, 640, 1.3)), part('sway', sb.weed(GREEN), (124, 470, .9), (112, 660, .9)), part('sway', sb.coral(), (820, 460, 1.3), (610, 640, 1.4)), part('sway', sb.coral(RED), (720, 474, .8), (520, 668, .85)),
      part('drift', sb.bubbles(), (190, 160, 1), (90, 200, 1)), part('drift', sb.bubbles(), (800, 110, .9), (600, 120, 1)), part('swim', sb.jelly(), (90, 190, .95), (580, 330, .95)), part('swim', sb.fishy(), (690, 130, .95), (140, 100, 1)), part('swim', sb.lively(turtle()), (710, 316, 1.3), (150, 500, 1.35)), part('', sb.chest(), (300, 474, 1.05), (330, 668, 1.15)), part('hero', sb.submarine(), (440, 260, 1.45), (350, 320, 1.6)))
scene('animal', '등대', sky(), part('', sb.lighthouse(), (240, 380, 1.12), (200, 500, 1.3)), drifts(((520, 70, .8), (700, 90, .8)), ((520, 70, .7), (590, 190, .7))), water('#8fc0cc', .64, .64), part('', sb.rocks(), (240, 404, 1.35), (190, 530, 1.4)), part('drift', sb.gull(), (480, 180, .95), (470, 300, .95)), part('drift', sb.gull(), (790, 200, .75), (600, 380, .7)),
      part('hero', sb.ship() + g(sb.bust(dog()), 0, -52, .7), (640, 408, 1.45), (430, 560, 1.4)), water('#7aa6c0', .82, .82, 'waveback'), part('swim', sb.fishy(PINK, RED), (330, 456, .7), (120, 640, .9)), part('swim', sb.fishy(), (820, 458, .7), (560, 650, .85)))
scene('animal', '눈으로 만든 성', sky('#b9cfe0'), drifts(((120, 70, .8), (300, 56, .7)), ((90, 80, .7), (590, 70, .7))), land(FARSNOW, (.52, .44, .5), (.42, .38, .42)), part('', sb.castle(), (610, 384, 1.25), (390, 430, 1.35)), part('sway', sb.snowy_fir(), (70, 330, 1.05), (70, 420, 1.1)), part('sway', sb.snowy_fir(), (848, 340, 1), (632, 420, .9)),
      land(SNOW, (.76, .7, .76), (.62, .58, .62)), part('hop', sb.snowball(), (434, 478, 1.15), (500, 672, 1.3)), part('hop', sb.snowman(), (800, 476, .9), (90, 660, 1)), part('hero', sb.lively(polarbear()) + sb.scarf(-46, 34), (236, 474, 2.25), (300, 664, 2.2)))

# ----- 공룡 -----
scene('dino', '공룡 숲', sky(), sun(), drifts(((420, 60, .8),), ((330, 70, .8),)), land(HILL, (.54, .44, .52), (.44, .38, .44)), part('', sb.volcano(), (210, 270, .95), (170, 320, 1)), land(NEAR, (.68, .62, .68), (.6, .56, .6)), part('sway', sb.palm(), (72, 440, 1.15), (76, 560, 1.4)), part('sway', sb.palm(), (820, 400, 1.2), (600, 500, 1.3)),
      part('sway', sb.fern(), (560, 484, .95), (100, 676, 1)), part('hop', sb.stego(), (690, 460, .95), (560, 660, .72)), part('sway', sb.fern(), (160, 484, .95), (420, 676, .85)), part('hero', sb.dino(hat=False), (380, 474, 1.75), (270, 660, 1.9)))
scene('dino', '공룡 호수', sky(), sun(), drifts(((130, 60, .7), (560, 60, .7)), ((90, 60, .7), (380, 60, .7))), land(HILL, (.5, .4, .48), (.42, .36, .42)), part('sway', sb.round_tree(), (120, 316, 1.15), (90, 380, 1.1)), part('sway', sb.apple_tree(ORANGE), (800, 320, 1.15), (600, 380, 1.1)), part('sail', sb.ptero(), (290, 130, .66), (190, 130, .72)),
      land(NEAR, (.64, .58, .64), (.56, .53, .56)), part('hero', sb.brachio(), (430, 432, 1.35), (350, 580, 1.75)), water('#8fc0cc', .86, .84), part('swim', sb.fishy(), (190, 462, .7), (120, 650, .85)), part('swim', sb.fishy(PINK, RED), (700, 464, .7), (560, 654, .8)), part('sway', sb.fern(), (74, 430, 1.1), (80, 570, 1.1)), part('sway', sb.fern(), (836, 430, 1.1), (610, 570, 1.1)))
scene('dino', '공룡 바다', sky('#8fb9c4'), water('#7fa9b6', .28, .26), land(YELLOW, (.86, .8, .84), (.86, .82, .84)), part('sway', sb.weed(), (66, 468, 1.35), (56, 650, 1.35)), part('sway', sb.weed(GREEN), (136, 476, .9), (120, 670, .9)), part('sway', sb.coral(), (820, 466, 1.35), (610, 650, 1.45)), part('sway', sb.coral(ORANGE), (724, 480, .8), (516, 672, .85)),
      part('drift', sb.bubbles(), (700, 130, 1), (90, 180, 1.1)), part('swim', sb.fishy(), (140, 250, 1), (130, 290, .95)), part('swim', sb.fishy(PINK, RED), (190, 330, .85), (560, 500, .85)), part('swim', sb.jelly(PINK), (790, 200, .95), (580, 260, .95)), part('', sb.shell(), (250, 482, .85), (230, 676, .9)), part('sway', sb.star(36), (620, 462, .85), (390, 656, .85)), part('hero', sb.plesio(), (440, 312, 1.55), (310, 400, 1.75)))
scene('dino', '공룡 하늘', sky(), sun((110, 92, .84), (96, 92, .9)), part('drift', CLOUD, (300, 70, .9), (420, 70, .9)), part('driftback', CLOUD, (800, 80, .95), (600, 150, .8)), land(HILL, (.7, .6, .68), (.66, .6, .66)), part('', sb.volcano(), (170, 390, 1.1), (150, 520, 1.1)), part('', sb.volcano(), (330, 372, .6), (310, 490, .6)), land(NEAR, (.82, .78, .82), (.78, .75, .78)),
      part('sway', sb.palm(), (820, 460, 1.2), (612, 640, 1.3)), part('sway', sb.fern(), (90, 484, 1), (80, 676, 1.1)), part('hop', sb.egg(), (598, 456, .95), (240, 654, 1)), part('hop', sb.hatch(), (680, 458, .95), (330, 656, 1)), part('hop', sb.egg(SKY, BLUE), (640, 462, .85), (420, 656, .95)), part('', sb.nest(), (640, 478, 1.05), (330, 672, 1.2)), part('hero', sb.ptero(), (510, 210, 1.7), (350, 310, 1.9)))
scene('dino', '공룡 알', sky(), sun(), drifts(((330, 66, .85), (560, 90, .7)), ((330, 80, .8), (180, 56, .6))), land(HILL, (.5, .42, .5), (.42, .36, .42)), part('sway', sb.palm(), (70, 380, 1.15), (70, 440, 1.2)), part('sway', sb.round_tree(), (820, 340, 1.1), (600, 400, 1.15)), land(NEAR, (.68, .64, .68), (.58, .55, .58)), part('hero', sb.trike(), (350, 440, 1.5), (300, 500, 1.55)),
      part('hop', sb.egg(PINK, RED), (600, 442, 1.05), (240, 648, 1.15)), part('hop', sb.egg(SKY, BLUE), (780, 442, 1.05), (440, 648, 1.15)), part('hop', sb.hatch(), (690, 446, 1.2), (340, 652, 1.3)), part('', sb.nest(), (690, 474, 1.35), (340, 676, 1.45)), part('sway', sb.fern(), (90, 486, 1), (76, 676, 1)), part('sway', sb.tulip(ORANGE), (196, 484, .8), (620, 660, 1.1)))
scene('dino', '공룡 소풍', sky(), sun((110, 92, .84), (96, 92, .9)), drifts(((360, 60, .8),), ((330, 70, .8),)), part('', sb.rainbow(), (650, 270, 1.45), (430, 320, 1.6)), land(HILL, (.56, .5, .56), (.46, .42, .46)), land(NEAR, (.72, .68, .72), (.6, .57, .6)), part('sway', sb.apple_tree(), (80, 390, 1.15), (80, 440, 1.15)), part('sway', sb.balloon(), (832, 300, 1), (610, 380, 1.1)), part('sway', sb.balloon(YELLOW), (760, 280, .85), (540, 360, .9)),
      part('hop', sb.dino(hat=False, skin=PINK, plate=PURPLE), (740, 470, 1), (520, 668, 1)), part('', sb.cake(), (566, 474, .85), (300, 674, .9)), part('sway', sb.bloom(ORANGE), (860, 484, .9), (640, 676, .8)), part('hero', sb.stego(), (300, 468, 1.45), (290, 540, 1.6)))

# ----- 숫자: 숫자 친구 옆에 그 수만큼 물건이 있다 -----
def grid(n, tall):
    """n개를 줄로 늘어놓을 자리와 한 칸의 너비. 뒷줄부터 앞줄까지"""
    rows = {1: [1], 2: [2], 3: [3], 4: [2, 2], 5: [2, 3], 6: [3, 3], 7: [3, 4], 8: [4, 4], 9: [4, 5], 10: [5, 5]}[n]
    x0, w, ys = (30, 620, {1: [668], 2: [530, 672]}[len(rows)]) if tall else (330, 550, {1: [462], 2: [312, 474]}[len(rows)])
    return [(x0 + w * (i + .5) / r, ys[k], w / max(rows)) for k, r in enumerate(rows) for i in range(r)]
def count(n, arts, wide, high, move='hop'):
    def spots(tall): return [(round(x), y, round(min((cell - 12) / wide, ((290 if n == 1 else 215) if tall else 200) / high if n < 4 else (138 if tall else 150) / high), 2)) for x, y, cell in grid(n, tall)]
    return [part(move, arts[j % len(arts)], a, b) for j, (a, b) in enumerate(zip(spots(0), spots(1)))]
PLACE = [(HILL, NEAR), (FARSNOW, SNOW), ('#e9d9a8', YELLOW), ('#e6c3c0', PINK)]
def page(kind, name, i, hero, things):
    far, near = PLACE[i % 4]
    scene(kind, name, sky('#b9cfe0' if i % 4 == 1 else '#a9d0da'), sun((840, 66, .62), (90, 84, .8)), drifts(((420, 64, .75), (640, 72, .7)), ((596, 60, .75), (610, 176, .6))), land(far, (.44, .38, .42), (.42, .37, .42)), land(near, (.72, .68, .7), (.6, .57, .6)), things, hero)
def paints(f, *cols): return [f(*q) if isinstance(q, tuple) else f(q) for q in cols]
COUNTED = [([sb.dino(hat=False)], 200, 206, 'hop'), ([sb.snowman()], 170, 212, 'hop'), (paints(sb.gift, (PINK, RED), (SKY, YELLOW), (LIME, PURPLE)), 100, 130, 'hop'), (paints(sb.car, RED, YELLOW, SKY, PURPLE), 196, 112, 'hop'), ([at(sb.smile_star(), 40)], 90, 84, 'sway'),
           (paints(sb.bloom, PINK, ORANGE, PURPLE), 74, 98, 'sway'), ([sb.apple()], 104, 108, 'hop'), (paints(sb.shroom, RED, ORANGE, PURPLE), 94, 88, 'sway'), (paints(sb.lollipop, PINK, SKY, LIME, ORANGE), 82, 154, 'sway'), (paints(sb.egg, (WHITE, ORANGE), (PINK, RED), (SKY, BLUE)), 78, 88, 'hop')]
def star_role(name, ch):
    """주인공 글자의 자리: 팔과 모자까지 종이 안에 들어오는 크기로"""
    q = sb.SHAPES[ch]
    return part('hero', MODELS[name]['art'], (184, 470, round(min(1.75, 318 / (q['w'] + 64), 440 / (q['h'] + 84)), 2)), (330, 342, round(min(1.6, 318 / (q['h'] + 84)), 2)))
for i, n in enumerate([*DIGITS, '십']):
    page('number', f'숫자 {n}', i, star_role(f'숫자 {n}', DIGITS[n]) if n in DIGITS else part('hero', MODELS['숫자 십']['art'], (162, 470, 1.1), (330, 342, 1.35)), count(i + 1, *COUNTED[i]))

# ----- 글자: 글자 친구 옆에 그 자음으로 시작하는 것들이 있다. 그림, 너비, 높이 -----
STARTS = {
    '기역': [(sb.trike(), 310, 190), (at(sb.lively(whale()), 34), 130, 84), (sb.loco(), 334, 186)], '니은': [(sb.round_tree(), 170, 196), (sb.butterfly(), 150, 104), (sb.snowman(), 170, 212)], '디귿': [(sb.lively(pig()), 104, 118), (at(sb.moon(), 56), 110, 110), (at(carrot(), 40), 40, 76)],
    '리을': [(at(sb.rocket(), 152), 164, 306), (sb.lemon(), 106, 100), (at(sb.bow(), 14), 150, 100)], '미음': [(at(octopus(), 40), 100, 86), (at(hat(), 30), 86, 60), (at(sb.fishy(), 34), 120, 70)], '비읍': [(sb.bus(), 260, 124), (at(sb.smile_star(), 40), 90, 84), (sb.shroom(), 94, 88)],
    '시옷': [(sb.apple(), 104, 108), (sb.gift(), 100, 130), (sb.lollipop(), 82, 154)], '이응': [(sb.lively(fox()), 126, 114), (at(umb(PURPLE, '#5f4d73'), 44), 88, 86), (sb.egg(), 78, 88)], '지읒': [(at(sb.submarine(), 64), 290, 214), (sb.car(), 196, 112), (sb.bigbell(), 118, 138)],
    '치읓': [(at(cheese(), 34), 76, 62), (at(book(), 32), 56, 66), (at(candle(YELLOW, ORANGE), 36), 46, 80)], '키읔': [(sb.cake(), 190, 206), (sb.crayon(), 42, 126), (at(sb.cookie(), 46), 110, 104)], '티읕': [(sb.tree(), 240, 356), (sb.lively(rabbit()), 80, 158), (sb.tulip(), 70, 102)],
    '피읖': [(sb.lively(penguin()), 100, 116), (at(grapes(), 36), 62, 78), (sb.balloon(), 86, 162)], '히읗': [(at(p(RAYS, YELLOW) + sb.eye(-14, -4, .9) + sb.eye(14, -4, .9) + ln('M-12 16q12 10 24 0', sb.EDGE, 4), 76), 152, 152), (at(pumpkin(), 32), 80, 72), (sb.heart(), 112, 96)]}
for i, (n, ch) in enumerate(CONSONANTS.items()):
    k = lambda w, h, box: round(min(box[0] / w, box[1] / h), 2)
    a, b, c_ = STARTS[n]
    page('letter', n, i, star_role(n, ch),
         [part('hop', a[0], (470, 322, k(*a[1:], (210, 190))), (140, 520, k(*a[1:], (230, 180)))), part('hop', b[0], (752, 322, k(*b[1:], (210, 180))), (546, 520, k(*b[1:], (220, 180)))), part('hop', c_[0], (612, 478, k(*c_[1:], (270, 170))), (340, 674, k(*c_[1:], (270, 160))))])
for name, five, i in (('모음 친구들', '아 어 오 우 으', 0), ('모음 가족', '야 여 요 유 이', 1)):
    spots = [((92 + j * 168, 400 if j % 2 else 474, 1.02), ((124 + j * 206, 420, .98) if j < 3 else (230 + (j - 3) * 230, 664, 1.05))) for j in range(5)]
    page('letter', name, i, [part('hop', MODELS[f'모음 {v}']['art'], *q) for v, q in zip(five.split(), spots)], [])
DRAW = dict(crayons=[list(x) for x in CRAYONS], doodle=[list(x) for x in DOODLE], models=MODELS, places=PLACES, scenes=SCENES, kinds={k: dict(copy=[n for n, m in MODELS.items() if m['kind'] == k], paint=list(v)) for k, v in KINDS.items()})
