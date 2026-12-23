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
    grocery=dict(outside='#cfdcd6', floor='#b98f6b', bg=shop(), cast='forest', goods='apple carrot fish milk egg strawberry corn cheese'.split()),
    farmstand=dict(outside='#cbdbe0', floor='#a98f70', bg=recolor(shop(), to={'#dcd6c2': '#d6d9c6', '#d5cfb9': '#cdd2bc', '#a5b88a': '#cf9f86', '#b98f6b': '#a98f70', '#cda57f': '#c2a886', '#a87e5b': '#98805f'}),
                   cast='farm', goods='pumpkin eggplant mush honey grapes corn strawberry carrot'.split()),
    things=dict(outside='#d3dfe6', floor='#ab917d', bg=recolor(shop(), to={'#dcd6c2': '#d5dadd', '#d5cfb9': '#ccd3d7', '#a5b88a': '#8fa9b8', '#b98f6b': '#ab917d', '#cda57f': '#c3aa95', '#a87e5b': '#9a816c'}),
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


# ---------- 숫자 친구: 둥근 조각을 다섯씩 이어 붙이고 머리에 새싹을 단다 ----------
NUMBER_COLORS = {1: ('#d9b36a', '#b08a40'), 2: ('#a8b98a', '#7c9060'), 3: ('#c98f84', '#b3776c'), 4: ('#8fabb8', '#6b8a99'), 5: ('#b7a1bd', '#8f7897'), 6: ('#d3a77c', '#b0804f'), 7: ('#8fb5a4', '#66907d'),
                 8: ('#c79aa8', '#a57283'), 9: ('#a5a9c9', '#7b80a8'), 10: ('#c4b08a', '#97825a')}


def number_friend(n, s=46):
    a, b = NUMBER_COLORS[n]
    rows, w = (n + 4) // 5, min(n, 5) * s
    top = -rows * s
    # 위 줄이 다 차지 않으면 새싹은 위 줄 가운데에 난다
    sx = 0 if n % 5 == 0 or rows == 1 else -w / 2 + (n - 5) * s / 2
    o = g(ln('M0 0q-2 -12 0 -20', '#7c9270', 5) + p('M0 -18Q-24 -40 -26 -20Q-12 -10 0 -18Z', '#8fa67f') + p('M0 -18Q24 -40 26 -20Q12 -10 0 -18Z', '#8fa67f'), sx, top)
    for i in range(n):
        x, y = -w / 2 + i % 5 * s, -s * (1 + i // 5)
        o += rr(x + 1.5, y + 1.5, s - 3, s - 3, 15, a) + ln(f'M{x + 12} {y + 10}h{s - 26}', '#ffffff', 4, 'opacity=".28"')
    d = 11 if n == 1 else 15
    return el(0, 3, w / 2, 5, '#6b825e', 'opacity=".5"') + o + eyes(d, -s / 2 - 3, 0, 4.5) + ln(f'M-6 {-s / 2 + 5}q6 6 12 0', INK, 2.6) + c(-d - 7, -s / 2 + 5, 4, b) + c(d + 7, -s / 2 + 5, 4, b)


def hills():
    s = rr(0, 0, W, H, 0, '#cfdcd9') + p('M0 230Q220 170 480 214T1133 190V744H0Z', '#b7cbb9') + p('M0 330Q300 280 620 316T1133 296V744H0Z', '#a5bc9f')
    return s + tree(56, 300, .72, '#8fab8c', '#83a081') + tree(1086, 290, .72, '#8fab8c', '#83a081') + tree(330, 252, .42, '#9bb596', '#8fab8c')


LOOKS = dict(meadow=dict(bg=hills(), line='#94ad92'),
             autumn=dict(bg=recolor(hills(), to={'#cfdcd9': '#e2dccd', '#b7cbb9': '#d8c7a3', '#a5bc9f': '#c4b086', '#8fab8c': '#c99a6c', '#83a081': '#b88a5e', '#9bb596': '#cfa67c'}), line='#b3a27c'),
             evening=dict(bg=recolor(hills(), to={'#cfdcd9': '#d9d6e2', '#b7cbb9': '#bfc3d3', '#a5bc9f': '#a4b2bd', '#8fab8c': '#8a9bb0', '#83a081': '#7d8ea4', '#9bb596': '#9aa9bb'}), line='#9a9fb5'))


# ---------- 글자 합치기: 받침과 쌍자음이 없는 낱말 ----------
def pizza(): return p('M-36 -22Q0 -42 36 -22L4 38Q0 42 -4 38Z', '#e3c06c') + ln('M-36 -22Q0 -42 36 -22', '#b98553', 9) + c(-10, -10, 7, '#b9665b') + c(13, -9, 7, '#b9665b') + c(1, 13, 7, '#b9665b') + ln('M-1 -22h5M-14 6l3 3', '#7c9270', 4)
def pants(): return p('M-26 -36H26L32 38H8L0 -6L-8 38H-32Z', '#7f93b3') + rr(-27, -38, 54, 10, 3, '#64789a') + ln('M0 -28V-8M-18 -26q0 10 -8 11M18 -26q0 10 8 11', '#64789a', 3)
def skirt(): return p('M-18 -30H18L38 32Q0 44 -38 32Z', '#c5838a') + rr(-20, -36, 40, 10, 4, '#a5646c') + ln('M-8 -24L-15 35M8 -24L15 35', '#a5646c', 3)
def bus(): return rr(-44, -28, 88, 52, 11, '#d9b05c') + ''.join(rr(x, -18, 18, 18, 4, '#dfe9ea') for x in (-36, -13, 10)) + rr(32, -18, 8, 34, 3, '#dfe9ea') + ln('M-44 10H28', '#b98d3d', 4) + c(-22, 25, 10, '#5d5a55') + c(22, 25, 10, '#5d5a55') + c(-22, 25, 4, '#c9c5ba') + c(22, 25, 4, '#c9c5ba')
def spider(): return ln('M0 -44V-20', '#a9b0a8', 3) + ln('M-14 -2Q-32 -18 -40 -6M-16 6Q-36 0 -42 16M-15 14Q-30 18 -34 34M14 -2Q32 -18 40 -6M16 6Q36 0 42 16M15 14Q30 18 34 34', '#6c6470', 5) + c(0, 6, 25, '#847a8c') + c(-8, 2, 7, '#f6f3ea') + c(8, 2, 7, '#f6f3ea') + c(-7, 3, 3.5, INK) + c(9, 3, 3.5, INK) + ln('M-6 16q6 5 12 0', INK, 2.6)
def tofu(): return p('M-36 -12L-14 -30H38L18 -12Z', '#fbf8ee') + p('M18 -12L38 -30V12L18 30Z', '#d9d2bf') + rr(-36, -12, 54, 42, 3, '#eee8d8') + ln('M-26 34H30', '#b9c3bb', 5)
def banana(): return p('M-30 -28Q-26 26 34 20Q40 14 34 8Q-2 8 -16 -32Z', '#e3c462') + p('M-22 -34Q-34 20 12 36Q22 36 20 28Q-10 14 -8 -34Z', '#d6b04c') + p('M-30 -28L-24 -42H-12L-8 -32Z', '#8a7148')
def tomato(): return el(0, 6, 35, 31, '#c96f5f') + el(-13, -4, 8, 5, '#dc9285', 'transform="rotate(-24 -13 -4)"') + ''.join(g(p('M0 0Q-6 -10 0 -20Q6 -10 0 0Z', '#7c9270'), 0, -22, 1, a) for a in (90, 145, 215, 270)) + ln('M0 -22V-34', '#7c9270', 5)
def sweetpotato(): return p('M-42 8Q-34 -24 2 -24Q34 -24 43 -6Q32 24 -4 26Q-32 26 -42 8Z', '#a8687c') + ln('M-22 -6h10M4 -12h12M-6 10h10M18 6h8', '#8a5063', 3.5)
def piano(): return rr(-42, -34, 84, 66, 6, '#7d6a5c') + rr(-36, -28, 72, 20, 3, '#94806f') + rr(-42, -2, 84, 24, 2, '#f6f3ea') + ''.join(ln(f'M{x} -2V22', '#c9c5ba', 2) for x in range(-28, 42, 14)) + ''.join(rr(x - 4, -2, 8, 14, 1, '#4f4a45') for x in (-28, -14, 14, 28)) + rr(-40, 32, 8, 10, 2, '#66564a') + rr(32, 32, 8, 10, 2, '#66564a')


BLEND_WORDS = {**{w: WORDS[w] for w in '나비 포도 치즈 우유 모자 오리 여우 가지'.split()}, '나무': g(tree(0, 38, .46, '#8fab8c', '#83a081')), '피자': pizza(), '바지': pants(), '치마': skirt(), '버스': bus(), '거미': spider(), '두부': tofu()}
BLEND_LONG = {**{w: LONG_WORDS[w] for w in '도토리 개구리 해파리'.split()}, '바나나': banana(), '토마토': tomato(), '고구마': sweetpotato(), '피아노': piano()}


def vowel_body(a='#d9a28f', b='#c28672'):
    return el(-22, 60, 15, 7, b) + el(22, 60, 15, 7, b) + ln('M0 -56q2 -14 14 -18', b, 5) + c(16, -76, 7, b) + rr(-52, -58, 104, 116, 30, a) + eyes(16, -34, 0, 4.5)


def village_hill():
    return (rr(0, 0, W, H, 0, '#d9dfd0') + p('M0 300Q280 250 600 286T1133 262V744H0Z', '#c3cfae') + p('M0 470Q300 430 640 462T1133 446V744H0Z', '#afc09a')
            + tree(66, 262, .72, '#93ab86', '#869f7a') + tree(1072, 256, .72, '#93ab86', '#869f7a'))


BLEND = dict(
    meadow=dict(bg=village_hill(), line='#97ad8c', consonant=letter_body(), vowel=vowel_body(), ink=['#6d8c8a', '#c28672'], roofs=['#b08474', '#8d9aa5', '#a59a6c'], tray=['#9d8a6e', '#c9b797']),
    snow=dict(bg=recolor(village_hill(), to={'#d9dfd0': '#d3dce2', '#c3cfae': '#dfe6e8', '#afc09a': '#c9d5da', '#93ab86': '#a9bfc4', '#869f7a': '#9bb2b8'}), line='#9fb0b8', consonant=letter_body('#8d9cb8', '#73829e'), vowel=vowel_body('#cf9f9f', '#b58282'),
              ink=['#73829e', '#b58282'], roofs=['#8d9cb0', '#ab8e96', '#86a3a0'], tray=['#8296a0', '#b9c8ce']),
    sunset=dict(bg=recolor(village_hill(), to={'#d9dfd0': '#ecdccb', '#c3cfae': '#dcc5a8', '#afc09a': '#c9b28f', '#93ab86': '#bd9a72', '#869f7a': '#ad8a63'}), line='#bba383', consonant=letter_body('#8fa587', '#748b6d'), vowel=vowel_body('#c88d7f', '#aa7164'),
                ink=['#748b6d', '#aa7164'], roofs=['#a5776a', '#7f94a0', '#9b8f5f'], tray=['#94785c', '#dcc9a9']))
LEARN = dict(goods=GOODS, shops=SHOPS, crate=crate(), basket=basket(), words=WORDS, longWords=LONG_WORDS, letters=LETTERS,
             numbers=dict(friends={n: number_friend(n) for n in NUMBER_COLORS}, colors=NUMBER_COLORS, looks=LOOKS), blendWords=BLEND_WORDS, blendLong=BLEND_LONG, blend=BLEND)
