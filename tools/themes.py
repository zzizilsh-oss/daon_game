"""게임별 주제: 배경과 부품을 묶는다. 게임 코드는 주제 이름만 바꿔 쓴다."""
from parts import *  # noqa: F403
from friends import *  # noqa: F403
F = '#7b6653'
paw = lambda k: g(el(0, 6, 9, 8, F) + ''.join(el(x, y, 3.6, 5, F) for x, y in ((-12, -3), (-4, -10), (5, -10), (12, -3))), 0, 0, k)

# 친구들 집 찾기: (그림, 좋아하는 것, 흔적)
FARM = dict(
    cow=(cow, milk, p('M-16 -8Q-10 -20 2 -12Q12 -4 2 4Q-12 8 -16 -8Z', F) + c(12, 9, 6, F) + el(-10, 13, 7, 4, F)), pig=(pig, corn, ln('M-16 8Q-10 -14 2 -6T-2 6T16 4', F, 5)),
    sheep=(sheep, yarn, ''.join(c(x, y, 8, F) for x, y in ((-10, 5), (0, -5), (10, 5), (0, 8)))), horse=(horse, apple, g(horseshoe(), 0, 2, .48)),
    dog=(dog, bone, paw(1.15)), cat=(cat, lambda: fish('#86a3b3', '#5f7c8c'), ln('M-4 -8l-14 -4M-4 -1h-15M-4 6l-14 4M4 -8l14 -4M4 -1h15M4 6l14 4', F, 3) + c(0, -2, 3.5, F)),
    goat=(goat, clover, ln('M-4 12Q-4 -10 -16 -13M4 12Q4 -10 16 -13', F, 6)), hen=(hen, egg, ln('M0 16V-13M0 6L-13 -8M0 6L13 -8', F, 5)))
WINTER = dict(
    polarbear=(polarbear, honey, el(0, 6, 15, 11, F) + ''.join(c(x, y, 4.5, F) for x, y in ((-15, -8), (-5, -13), (6, -13), (16, -8)))), arcticfox=(arcticfox, egg, paw(.95)),
    snowyowl=(snowyowl, moon, ln('M0 16V-13M0 6L-13 -8M0 6L13 -8', F, 5)), hare=(hare, carrot, el(-9, -6, 5, 13, F) + el(9, -6, 5, 13, F) + c(-5, 16, 4.5, F) + c(5, 16, 4.5, F)),
    penguin=(penguin, lambda: fish('#86a3b3', '#5f7c8c'), p('M0 14L-16 -8L-7 -5L0 -13L7 -5L16 -8Z', F)), seal=(seal, ball, p('M-3 14Q-22 4 -14 -12Q-4 -8 -3 14ZM3 14Q22 4 14 -12Q4 -8 3 14Z', F)),
    reindeer=(reindeer, bell, el(-6, 0, 4.5, 13, F, 'transform="rotate(10 -6 0)"') + el(6, 0, 4.5, 13, F, 'transform="rotate(-10 6 0)"')), walrus=(walrus, shell, rr(-9, -13, 6, 27, 3, F) + rr(3, -13, 6, 27, 3, F)))


def barnyard():
    s = rr(0, 0, W, H, 0, '#d3dcd2') + p('M0 150Q260 90 560 124T1133 100V744H0Z', '#b9c8a6')
    s += g(rr(-5, -96, 10, 96, 3, '#efe7d6') + ''.join(g(rr(-5, -58, 10, 56, 3, '#e2d8c3'), 0, -96, 1, a) for a in (20, 110, 200, 290)), 200, 158, .8) + tree(330, 150, .5, '#93ab86', '#869f7a') + tree(870, 134, .5, '#93ab86', '#869f7a')
    s += p('M26 640V262L170 128H963L1107 262V640Z', '#b98a78') + p('M8 270L164 116H969L1125 270L1107 276L960 140H173L26 276Z', '#8f7a6c') + ''.join(ln(f'M{x} {max(150, 262 - (x - 26) * .93, 262 - (1107 - x) * .93):.0f}V640', '#ad7f6d', 3) for x in range(62, 1100, 42))
    s += p('M0 566Q340 540 700 558T1133 552V744H0Z', '#c2b183')
    return s + ''.join(ln(f'M{x} {606 + x % 5 * 22}l14 -7M{x + 6} {614 + x % 5 * 22}l16 2', '#ab9a6c', 3) for x in range(20, 1120, 74))


def snowhill():
    s = rr(0, 0, W, H, 0, '#b3c3ce') + p('M0 160Q240 96 560 128T1133 104V744H0Z', '#c5d2d9')
    for x, k in ((40, .6), (104, .78), (700, .6), (760, .76), (1096, .7)): s += fir(x, 176, k, '#8fa8ab') + g(p('M0 -170L20 -122L6 -128L-6 -120L-20 -122Z', '#f1f3f1'), x, 176, k)
    s += p('M-10 640V330Q60 130 330 150Q520 164 580 150Q880 110 1040 190Q1133 240 1143 340V640Z', '#e6ebeb') + ln('M20 330Q90 176 330 176M640 164Q900 140 1030 214', '#f6f8f6', 6) + p('M0 566Q340 530 700 556T1133 548V744H0Z', '#d3dde0')
    return s + ''.join(c((x * 157) % W, 30 + (x * 91) % 520, 3, '#fbfcfa') for x in range(46))


DOORS = dict(farm=(barnyard(), {'#6f8060': '#8a6a4c', '#73875f': '#b3a274'}, '#8fa085'), winter=(snowhill(), {'#6f8060': '#a9bfca', '#73875f': '#c3d0d5', '#4f4a3f': '#4b5a66'}, '#8298a5'))


# 징검다리: 물가 배경은 색만 바꾸고, 발판과 친구는 따로 그린다
def floe(k): return p(STONE_D[k], '#6d95a8', 'transform="translate(3 6)"') + p(STONE_D[k], '#eef3f3') + p('M-22 8Q0 20 24 6Q18 24 0 24Q-18 22 -22 8Z', '#d3e0e4')
def leafpad(k): return p(STONE_D[k], '#5f8483', 'transform="translate(3 6)"') + p(STONE_D[k], ('#c08a55', '#b9a052')[k]) + ln('M-26 6Q0 0 27 -8M-8 3l-7 -13M8 0l8 12', ('#a37040', '#9c843c')[k], 3)
STONE_D = ['M-34 -3Q-32 -29 -3 -31Q32 -32 35 -3Q36 26 3 29Q-32 31 -34 -3Z', 'M-35 2Q-34 -27 0 -30Q34 -29 34 0Q32 29 -2 30Q-34 29 -35 2Z']
def berg(f): return p('M-34 24L-24 -8L-6 -32L8 -14L20 -22L34 24Z', '#c9dbe2') + p('M-6 -32L8 -14L2 24H-14Z', '#e4eef0') + (g(seal(1), 2, 24, .42) if f else '')
def boulder(f): return p('M-34 22Q-38 -14 -10 -26Q24 -32 34 0Q38 20 28 24H-28Z', '#8b9088') + p('M-22 -6Q-12 -22 8 -22Q-4 -12 -22 -6Z', '#a5aaa0') + (g(mush(), 12, -18, .5) if f else '')
def igloo(): return p('M-54 26Q-54 -36 0 -36Q54 -36 54 26Z', '#eef3f3') + ln('M-44 -6H44M-52 12H52M-16 -34V-6M16 -34V-6M-32 -6V12M32 -6V12', '#c3d3d9', 3) + p('M-18 26V8Q-18 -10 0 -10Q18 -10 18 8V26Z', '#5b7382')
def stump(): return p('M-40 26Q-32 0 -36 -20H36Q32 0 40 26Z', '#8a6d53') + el(0, -20, 36, 12, '#c9a97f') + el(0, -20, 20, 6.5, 'none', 'stroke="#a98560" stroke-width="3"') + g(mush(), 40, 8, .7)
STONES = dict(
    winter=dict(water={'#8fb0b0': '#7fa3b5', '#d8cfb2': '#f3f6f5', '#b9c3a0': '#dbe4e6', '#a9b691': '#c9d6da', '#8d9d74': '#b3c4c9'}, tiles=[floe(0), floe(1)], link='#dfe9ea', pads=[berg(0), berg(1)], goal=igloo(), hero=g(penguin(), 0, 8, .62), dot='#9dbccb', ghost='#c9dde6', line='#a9bcc4', done='#d9a85c', mark='#b8643f'),
    autumn=dict(water={'#8fb0b0': '#86a3a0', '#d8cfb2': '#c9b48c', '#b9c3a0': '#cdb98a', '#a9b691': '#bda676', '#8d9d74': '#a58a55'}, tiles=[leafpad(0), leafpad(1)], link='#8a6a4c', pads=[boulder(0), boulder(1)], goal=stump(), hero=g(frog(), 0, 6, .62), dot='#a3bcb8', ghost='#bcd0cb', line='#a58a55', done='#f1e3b8', mark='#a24b38'))


# 거울 놀이: 심거나 놓는 것 다섯 가지
def coral(col='#d08f7e'): return ln('M0 0V-44M0 -16Q-22 -20 -24 -44M0 -22Q22 -26 24 -52M-22 -32l-12 -10M23 -40l12 -8', col, 10)
def stand(svg, y=-26, k=.95): return g(svg, 0, y, k)
def packet(col, art): return p('M-41 -50H41V44Q41 52 33 52H-33Q-41 52 -41 44Z', '#f0e9d8') + p('M-41 -50H41V-34H-41Z', col) + g(art, 0, 36, .82)
def seashore():
    s = rr(0, 0, W, H, 0, '#d9e2df') + rr(0, 96, W, 90, 0, '#94b7bd') + ln('M60 128h70M300 150h90M520 122h60M760 146h80M960 126h70', '#b3cdd0', 4) + g(boat(), 250, 112, .9) + g(lighthouse(), 960, 96, 1.5) + p('M900 160Q960 130 1030 160Z', '#a9a698')
    s += p('M0 178Q280 160 560 176T1133 168V744H0Z', '#e6d8b8') + rr(94, 226, 945, 376, 34, '#c4ab80') + rr(108, 238, 917, 350, 26, '#d8c39a') + rr(230, 622, 674, 112, 26, '#a9c0bd')
    return s + ''.join(c(x, y, 4, '#cdb88e') for x, y in ((30, 240), (62, 330), (24, 450), (70, 560), (110, 690), (190, 650), (1066, 230), (1108, 340), (1072, 470), (1112, 590), (1000, 660), (940, 700)))
def vegfarm():
    s = rr(0, 0, W, H, 0, '#dde0cc') + p('M0 200Q220 140 480 184T1133 160V744H0Z', '#c3cc9f') + p('M0 250Q300 206 620 236T1133 220V744H0Z', '#aebb88')
    s += g(rr(-70, -80, 140, 80, 3, '#b07a68') + p('M-84 -76L-50 -126H50L84 -76Z', '#8f7a6c') + rr(-26, -52, 52, 52, 3, '#efe7d6') + ln('M-26 -52L26 0M26 -52L-26 0', '#b07a68', 4), 250, 222, .95) + tree(90, 236, .8, '#93ab74', '#869f68') + tree(1050, 236, .8, '#93ab74', '#869f68')
    s += ''.join(g(p('M-34 0Q-30 -44 0 -44Q30 -44 34 0Z', '#d3b56e') + ln('M-18 -10l6 -22M2 -8l0 -26M20 -10l-6 -20', '#b99a52', 3), x, 224, .9) for x in (720, 800, 880))
    return s + rr(94, 226, 945, 376, 34, '#7f6a55') + rr(108, 238, 917, 350, 26, '#94795f') + rr(230, 622, 674, 112, 26, '#c9b797')
BEACH = [stand(shell(), -24), stand(seastar(), -28, .8), coral('#c98a94'), stand(conch(), -20, .92), stand(jelly(), -26, .8)]
VEG = [stand(carrot(), -22), stand(cabbage(), -26, .95), stand(corn(), -30, .92), stand(eggplant(), -28, .9), stand(strawberry(), -26, .92)]
ladybug = lambda: el(0, 0, 21, 25, '#bf6457') + ln('M0 -24V24', '#5d5148', 3) + p('M-15 -17Q0 -38 15 -17Z', '#5d5148') + ''.join(c(x, y, 4.5, '#5d5148') for x, y in ((-10, -4), (10, -4), (-8, 11), (8, 11)))
MIRROR = dict(beach=dict(bg=seashore(), kinds=BEACH, colors=['#dcae9d', '#d08f7e', '#c98a94', '#e2c3a0', '#a493bd'], start=el(0, 0, 24, 9, '#c4ab80'), hole='#c4ab80', guide=g(crab(), 0, 0, .8)),
              veg=dict(bg=vegfarm(), kinds=VEG, colors=['#cf8a56', '#8fa67f', '#e0bf69', '#7d6a93', '#c4666a'], start=sprout(), hole='#7f6a55', guide=ladybug()))

# 짝꿍 카드 묶음 12가지씩. 동물(발밑 기준)은 가운데로 맞춘다
_an = lambda f, k=.74, dy=48: g(f(0), 0, dy, k)
DECKS = dict(
    forest=[_an(f) for f in (rabbit, bear, fox, squirrel, owl, hedgehog, frog, mouse)] + [g(duck(), -4, 32, 1.05), acorn(), mush(), g(flower(1, 60), 0, 46, .9)],
    farm=[_an(f) for f in (cow, pig, sheep, horse, dog, cat, goat, hen)] + [pumpkin(), corn(), strawberry(), apple()],
    sea=[f() for f in (whale, octopus, crab, turtle, jelly, seahorse, puffer, clown, seastar, conch, boat, lighthouse)],
    winter=[_an(f) for f in (polarbear, arcticfox, snowyowl, penguin, seal, walrus, reindeer)] + [_an(hare, .6, 48), snowflake(), snowman(), scarfhat(), pinetree()],
    things=[umb('#c5838a', '#9a5d65'), key('#d2aa5c', '#a5803a'), cup('#86a3b3', '#5f7c8c'), hat(), bell(), clock(), ball(), book(), candle(), crown(), pencil(), yarn()])
DECK_STYLE = dict(forest=['#6f8f93', '#8fabad', '#a9c0c0', '#dfe3cf'], farm=['#a97f6c', '#c39c8a', '#e0c6b4', '#ece0c4'], sea=['#5f8494', '#7fa3b1', '#a9cad3', '#d3e3e4'], winter=['#7c8fa6', '#9cadc1', '#cfdae6', '#dbe4ea'], things=['#8a7f9b', '#a79db6', '#cbc3d6', '#e6dfe6'])
