"""배우는 놀이 그림: 마트 놀이의 가게와 물건, 초성 찾기의 낱말 카드와 글자 친구"""
from parts import *  # noqa: F403
from friends import *  # noqa: F403
from village import *  # noqa: F403
import themes

# 이름, 세는 말, 그림
GOODS = dict(
    apple=('사과', '개', apple()), carrot=('당근', '개', carrot()), fish=('물고기', '마리', fish('#86a3b3', '#5f7c8c')), milk=('우유', '병', milk()),
    egg=('달걀', '개', egg()), strawberry=('딸기', '개', strawberry()), corn=('옥수수', '개', corn()), cheese=('치즈', '개', cheese()),
    pumpkin=('호박', '개', pumpkin()), eggplant=('가지', '개', eggplant()), mush=('버섯', '개', mush()), honey=('꿀단지', '개', honey()), grapes=('포도', '송이', grapes()),
    ball=('공', '개', ball()), book=('책', '권', book()), pencil=('연필', '자루', pencil()), hat=('모자', '개', hat()), cup=('컵', '개', cup('#86a3b3', '#5f7c8c')),
    candle=('초', '개', candle()), yarn=('털실', '개', yarn()), umbrella=('우산', '개', umb('#c5838a', '#9a5d65')))


def shop():
    s = rr(0, 0, W, H, 0, '#dcd6c2') + ''.join(rr(x, 0, 60, H, 0, '#d5cfb9') for x in range(0, 1133, 120))
    s += ''.join(p(f'M{i * 81} 0h81v78a40.5 34 0 0 1 -81 0Z', '#a5b88a' if i % 2 else '#efe7d6') for i in range(14))
    s += rr(356, 232, 700, 16, 6, '#94775f') + rr(356, 384, 700, 16, 6, '#94775f') + rr(346, 150, 14, 250, 4, '#84705f') + rr(1052, 150, 14, 250, 4, '#84705f')
    return s + rr(0, 532, W, 212, 0, '#b98f6b') + rr(0, 520, W, 26, 8, '#cda57f') + ''.join(ln(f'M{x} 552V744', '#a87e5b', 4) for x in range(90, 1133, 150))


def crate(): return rr(-70, -8, 140, 50, 8, '#a07a5c') + ln('M-66 16H66', '#84634a', 4)
def basket(): return (p('M-190 -44H190L164 56H-164Z', '#c2a274') + ln('M-184 -18H184M-176 14H176M-120 -42l12 96M-40 -42l4 96M40 -42l-4 96M120 -42l-12 96', '#a58557', 4)
                      + rr(-196, -52, 392, 18, 9, '#b08f5e'))


SHOPS = dict(
    grocery=dict(bg=shop(), cast='forest', goods='apple carrot fish milk egg strawberry corn cheese'.split()),
    farmstand=dict(bg=recolor(shop(), to={'#dcd6c2': '#d6d9c6', '#d5cfb9': '#cdd2bc', '#a5b88a': '#cf9f86', '#b98f6b': '#a98f70', '#cda57f': '#c2a886', '#a87e5b': '#98805f'}),
                   cast='farm', goods='pumpkin eggplant mush honey grapes corn strawberry carrot'.split()),
    things=dict(bg=recolor(shop(), to={'#dcd6c2': '#d5dadd', '#d5cfb9': '#ccd3d7', '#a5b88a': '#8fa9b8', '#b98f6b': '#ab917d', '#cda57f': '#c3aa95', '#a87e5b': '#9a816c'}),
                cast='winter', goods='ball book pencil hat cup candle yarn umbrella'.split()))


def an(f, k=.62): return g(f(), 0, 40, k)


def butterfly():
    wing = p('M0 -4Q10 -40 38 -34Q46 -8 0 4Z', '#d79c86') + p('M0 2Q34 2 28 24Q12 34 0 8Z', '#c5838a') + c(26, -22, 5, '#f0e4cf')
    return wing + f'<g transform="scale(-1 1)">{wing}</g>' + el(0, 0, 4, 17, '#5d5148') + ln('M-1 -16Q-6 -30 -14 -32M1 -16Q6 -30 14 -32', '#5d5148', 2.6)


# 그림만 보고 이름이 하나로 떠오르고, 쌍자음 없이 시작하는 낱말만 쓴다
WORDS = {
    '나비': butterfly(), '포도': grapes(), '고래': whale(), '사과': apple(), '당근': carrot(), '치즈': cheese(), '우유': milk(), '모자': hat(), '우산': umb('#c5838a', '#9a5d65'),
    '열쇠': key('#d2aa5c', '#a5803a'), '시계': clock(), '버섯': mush(), '조개': shell(), '연필': pencil(), '문어': octopus(), '해마': seahorse(), '돼지': an(pig), '염소': an(goat),
    '펭귄': an(penguin), '양말': sock(), '장갑': mitten('#8f93b8', '#666a90'), '호박': pumpkin(), '가지': eggplant(), '사슴': an(reindeer), '오리': g(duck(), -4, 32, 1.05), '여우': an(fox), '등대': lighthouse(), '왕관': crown()}
LONG_WORDS = {
    '개구리': an(frog), '다람쥐': an(squirrel), '도토리': acorn(), '옥수수': corn(), '고양이': an(cat), '강아지': an(dog), '물고기': fish('#86a3b3', '#5f7c8c'), '눈사람': snowman(), '해파리': jelly(),
    '부엉이': an(owl), '거북이': turtle()}


def letterfield():
    return rr(0, 0, W, H, 0, '#d5dade') + p('M0 420Q280 380 600 410T1133 392V744H0Z', '#bccad0') + p('M0 560Q300 530 640 552T1133 540V744H0Z', '#a9bac1')


def letter_body(a='#86a5a3', b='#6d8c8a'):
    """자음 친구의 몸. 글자는 앱에서 얹는다."""
    return el(-22, 60, 15, 7, b) + el(22, 60, 15, 7, b) + c(-34, -54, 13, a) + c(34, -54, 13, a) + rr(-52, -58, 104, 116, 30, a) + eyes(16, -34, 0, 4.5)


LETTERS = dict(
    sky=dict(bg=letterfield(), body=letter_body(), tray=['#7f9097', '#c5d0d3'], line='#93a6ae', edge='#8296a0', slot='#6d8c8a'),
    meadow=dict(bg=recolor(letterfield(), to={'#d5dade': '#d9dfd0', '#bccad0': '#c3cfae', '#a9bac1': '#afc09a'}), body=letter_body('#8d9cb8', '#73829e'), tray=['#9d8a6e', '#c9b797'], line='#97a98a', edge='#8f9d7c', slot='#73829e'),
    dusk=dict(bg=recolor(letterfield(), to={'#d5dade': '#e3d8d3', '#bccad0': '#d2c1c0', '#a9bac1': '#bfaab0'}), body=letter_body('#a78fa6', '#8c748b'), tray=['#8f7b84', '#dccfcf'], line='#b09a9c', edge='#a08c92', slot='#8c748b'))
LEARN = dict(goods=GOODS, shops=SHOPS, crate=crate(), basket=basket(), words=WORDS, longWords=LONG_WORDS, letters=LETTERS)
