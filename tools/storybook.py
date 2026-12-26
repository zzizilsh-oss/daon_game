"""그림 그리기의 그림책풍 부품: 굵은 테두리, 또렷한 크레용 색, 크고 순한 눈. 모두 직접 그린 우리만의 친구와 소품이다.
원점은 발밑(바닥) 가운데. 색은 아이가 고르는 크레용과 같은 색만 써서 보기 그림과 똑같이 칠할 수 있다."""
import json, pathlib, re
from parts import *  # noqa: F403
from friends import bear, rabbit, fox  # 창밖을 내다보는 친구들

RED, ORANGE, YELLOW, LIME, GREEN, SKY, BLUE, PURPLE, PINK, BROWN, WHITE = '#c8675a', '#e09a5f', '#e3c062', '#8fae72', '#4f7d6a', '#8fb9c4', '#4f7596', '#86709f', '#dba0a4', '#a5775a', '#f3efe4'
EDGE = '#4b443d'


def eye(x, y, k=1.0, look=0): return g(el(0, 0, 11, 14, '#fffdf8', f'stroke="{EDGE}" stroke-width="2.6"') + el(look, 2, 7, 9.5, INK) + c(look - 2.4, -2, 2.8, '#fffdf8'), x, y, k)
def bauble(x, y, col, r=14): return rr(x - 4, y - r - 7, 8, 9, 2, YELLOW) + c(x, y, r, col)
def scallop(x1, x2, y, n, drop):
    """오른쪽에서 왼쪽으로 가는 물결 끝단"""
    w = (x1 - x2) / n
    return ''.join(f'q{w / 2:.1f} {drop} {w:.1f} 0' for _ in range(n))


# ---------- 아기 공룡: 오른쪽을 보고 한 팔을 든다. 키 약 200 ----------
def dino(hat=True, hold=None, skin=LIME, plate=ORANGE):
    s = p('M-26 -58Q-78 -44 -104 -88Q-122 -22 -66 -8Q-40 -2 -10 -8Z', skin)
    s += p('M-54 -84Q-78 -88 -76 -112Q-56 -116 -40 -100Z', plate) + p('M-50 -52Q-76 -56 -80 -76Q-58 -84 -42 -70Z', plate)
    s += p('M-32 -100Q-56 -66 -44 -30Q-34 -6 6 -6Q46 -6 48 -44Q48 -78 32 -100Z', skin)
    s += p('M12 -92Q40 -78 42 -46Q40 -16 12 -14Q-8 -24 -8 -52Q-8 -80 12 -92Z', YELLOW)
    s += p('M-42 0Q-46 -24 -20 -25Q4 -24 2 0Z', skin) + p('M14 0Q10 -24 36 -25Q60 -23 56 0Z', skin)
    s += (hold or '') + p('M24 -84Q48 -88 64 -110Q76 -122 86 -112Q92 -100 80 -88Q58 -62 28 -60Q14 -72 24 -84Z', skin)
    s += p('M-20 -84Q-34 -70 -26 -54Q-14 -44 -4 -54Q0 -70 -4 -82Z', skin)
    if not hat: s += p('M-44 -148Q-70 -152 -70 -176Q-50 -184 -34 -168Z', plate) + p('M-22 -182Q-32 -204 -14 -218Q4 -206 4 -186Z', plate)
    s += p('M-48 -146Q-48 -196 4 -196Q46 -196 54 -164Q94 -160 92 -130Q88 -102 38 -100Q-46 -98 -48 -146Z', skin)
    s += eye(26, -153, 1.12, 2) + el(4, -128, 9, 6, PINK) + el(76, -143, 3, 4, INK) + ln('M34 -122Q58 -106 80 -124', EDGE, 4)
    s += p('M-34 -110Q4 -92 44 -106Q52 -94 44 -84Q2 -72 -36 -88Q-44 -100 -34 -110Z', RED) + p('M-34 -100Q-62 -92 -74 -66L-52 -54Q-42 -72 -22 -82Z', RED)
    if hat: s += p('M-44 -174Q-44 -226 0 -226Q38 -224 42 -184Z', BLUE) + p('M-52 -178Q-52 -192 -38 -190Q6 -204 42 -194Q56 -192 52 -178Q50 -168 38 -172Q2 -180 -36 -166Q-50 -164 -52 -178Z', WHITE) + c(-4, -232, 15, WHITE)
    return s


# ---------- 소품 ----------
def tree():
    """눈 쌓인 트리. 높이 약 330"""
    def tier(y, top, w, n, drop): return p(f'M0 {top}Q{w * .42:.0f} {(y + top) / 2 + 14:.0f} {w} {y}' + scallop(-w, w, y, n, drop) + f'Q{-w * .42:.0f} {(y + top) / 2 + 14:.0f} 0 {top}Z', GREEN)
    s = rr(-15, -44, 30, 46, 4, BROWN) + tier(-40, -190, 118, 5, 26) + tier(-120, -250, 94, 4, 24) + tier(-196, -310, 68, 3, 22)
    s += p('M0 -314Q22 -278 38 -254Q26 -244 16 -256Q8 -240 -2 -254Q-14 -240 -20 -256Q-30 -246 -38 -254Q-20 -280 0 -314Z', WHITE)
    s += ''.join(bauble(*q) for q in ((-28, -208, RED), (30, -214, YELLOW), (-50, -132, SKY), (8, -140, PINK), (56, -128, RED), (-70, -52, YELLOW), (-14, -62, RED), (44, -54, PURPLE)))
    return s + p('M0 -352L10 -329L35 -327L16 -311L22 -286L0 -300L-22 -286L-16 -311L-35 -327L-10 -329Z', YELLOW)
def snowy_fir(): return rr(-10, -26, 20, 28, 3, BROWN) + p('M0 -170Q22 -120 62 -88Q48 -80 36 -86Q54 -54 78 -28Q0 -8 -78 -28Q-54 -54 -36 -86Q-48 -80 -62 -88Q-22 -120 0 -170Z', GREEN) + p('M0 -172Q16 -140 36 -116Q22 -108 12 -120Q2 -106 -10 -120Q-22 -108 -36 -116Q-16 -140 0 -172Z', WHITE)
def snowman():
    s = ln('M44 -78L84 -112M70 -100L72 -122M70 -100L90 -98', BROWN, 7) + ln('M-44 -78L-78 -60M-66 -66L-80 -78', BROWN, 7)
    s += c(0, -48, 50, WHITE) + c(0, -122, 39, WHITE) + c(4, -50, 5, INK) + c(4, -30, 5, INK)
    s += p('M-34 -100Q0 -82 36 -100Q46 -90 40 -78Q0 -62 -38 -78Q-44 -92 -34 -100Z', ORANGE) + p('M14 -82L40 -86L44 -40L20 -36Z', ORANGE)
    s += c(-13, -130, 5, INK) + c(15, -130, 5, INK) + p('M-2 -124Q-30 -124 -38 -112Q-20 -106 2 -110Q8 -118 -2 -124Z', ORANGE) + ln('M4 -100Q16 -98 22 -110', EDGE, 3.6)
    return s + p('M-36 -146Q-32 -190 2 -190Q36 -188 38 -146Z', PURPLE) + p('M-44 -148Q-44 -160 -30 -158Q2 -166 32 -158Q46 -158 44 -146Q42 -136 30 -140Q0 -148 -30 -138Q-44 -136 -44 -148Z', YELLOW) + c(2, -196, 14, YELLOW)
def gift(box=PINK, band=RED, w=92, h=70):
    a = w / 2
    return (rr(-a + 5, -h, w - 10, h, 4, box) + rr(-14, -h, 28, h, 0, band) + rr(-a, -h - 16, w, 28, 5, box) + rr(-14, -h - 16, 28, 28, 0, band)
            + p(f'M0 {-h - 16}Q-14 {-h - 54} -40 {-h - 46}Q-52 {-h - 26} -30 {-h - 16}Z', band) + p(f'M0 {-h - 16}Q14 {-h - 54} 40 {-h - 46}Q52 {-h - 26} 30 {-h - 16}Z', band))
def wreath(): return p('M0 -30A30 30 0 1 1 -.1 -30ZM0 -13A13 13 0 1 0 .1 -13Z', GREEN, 'fill-rule="evenodd"') + p('M0 26Q-24 12 -26 28Q-22 42 0 32Q22 42 26 28Q24 12 0 26Z', RED)
def cottage():
    """눈 덮인 집. 너비 약 280, 높이 약 250"""
    s = rr(52, -240, 40, 74, 2, BROWN) + p('M44 -232Q42 -256 72 -256Q102 -256 100 -232Q90 -224 80 -232Q66 -222 44 -232Z', WHITE) + p('M-104 0V-120L0 -196L104 -120V0Z', YELLOW)
    s += p('M-34 0V-72Q-34 -106 0 -106Q34 -106 34 0Z', BROWN) + g(wreath(), 0, -62, .72)
    for x in (-72, 72): s += rr(x - 22, -84, 44, 46, 5, SKY) + ln(f'M{x} -84V-38M{x - 22} -61H{x + 22}', EDGE, 3.4)
    s += p('M0 -222Q64 -190 134 -122Q146 -104 128 -98Q112 -92 102 -106Q88 -96 78 -118Q62 -112 54 -138Q38 -134 30 -158Q12 -156 0 -172Q-12 -156 -30 -158Q-38 -134 -54 -138Q-62 -112 -78 -118Q-88 -96 -102 -106Q-112 -92 -128 -98Q-146 -104 -134 -122Q-64 -190 0 -222Z', WHITE)
    return s


# ---------- 친구들의 눈과 볼 ----------
def lively(art, cheeks=True):
    """다른 놀이의 친구들 그림에 그림책풍의 크고 순한 눈과 볼을 넣는다"""
    dots = [tuple(map(float, m)) for m in re.findall(r'<ellipse cx="(-?[\d.]+)" cy="(-?[\d.]+)" rx="([\d.]+)" ry="\3" fill="#33413f" />', art)]
    for x, y, r in dots:
        num = lambda v: f'{v:g}'
        art = art.replace(f'<ellipse cx="{num(x)}" cy="{num(y)}" rx="{num(r)}" ry="{num(r)}" fill="#33413f" />', eye(x, y, round(r * .16, 2)))
    pair = [q for q in dots if (-q[0], q[1], q[2]) in dots]
    if cheeks and pair: art += ''.join(el(round(x * 1.75, 1), y + 13, 5.5, 3.6, PINK) for x, y, _ in pair)
    return art
def scarf(y=-48, w=33, col=RED): return p(f'M{-w} {y - 7}Q0 {y + 9} {w} {y - 7}Q{w + 7} {y + 4} {w - 2} {y + 10}Q0 {y + 22} {-w + 2} {y + 10}Q{-w - 7} {y + 4} {-w} {y - 7}Z', col) + p(f'M{w - 24} {y + 10}L{w - 5} {y + 7}L{w + 1} {y + 38}L{w - 18} {y + 41}Z', col)
def sit(art, y=42, k=1.0): return g(art, 0, -y * k, k)  # 가운데가 원점인 물건을 바닥에 놓는다


# ---------- 공룡들: 오른쪽을 본다 ----------
def head(x, y, k, skin, extra=''): return g(extra + p('M-44 6Q-46 -40 0 -44Q34 -44 44 -20Q78 -18 78 8Q74 32 34 34Q-40 36 -44 6Z', skin) + eye(18, -10, 1.0, 2) + el(0, 12, 8, 5.4, PINK) + el(62, -2, 2.8, 3.6, INK) + ln('M30 14Q48 26 68 12', EDGE, 3.8), x, y, k)
def trike():
    s = p('M-60 -70Q-104 -66 -128 -34Q-92 -26 -56 -34Z', SKY) + p('M-76 0V-40H-38V0Z', SKY) + p('M22 0V-40H60V0Z', SKY)
    s += p('M-84 -56Q-84 -112 -16 -114Q62 -112 66 -56Q64 -16 -10 -18Q-82 -16 -84 -56Z', SKY) + p('M-52 0V-34Q-34 -46 -16 -34V0Z', SKY) + p('M44 0V-34Q62 -46 80 -34V0Z', SKY)
    s += p('M44 -72Q16 -96 28 -132Q24 -168 62 -172Q92 -190 114 -164Q146 -150 136 -112Q128 -70 92 -62Q62 -56 44 -72Z', PINK) + ''.join(c(x, y, 9, YELLOW) for x, y in ((40, -132), (62, -156), (94, -164), (122, -140)))
    s += p('M70 -118Q74 -148 112 -144Q144 -142 154 -118Q184 -108 172 -84Q158 -62 112 -64Q66 -66 70 -118Z', SKY) + p('M96 -140Q92 -176 108 -190Q122 -168 120 -140Z', WHITE) + p('M130 -138Q136 -170 154 -178Q160 -154 150 -128Z', WHITE) + p('M156 -112Q172 -134 184 -132Q186 -114 174 -100Z', WHITE)
    return s + eye(116, -108, 1.0, 2) + el(98, -88, 8, 5.4, PINK) + ln('M124 -80Q146 -72 162 -88', EDGE, 3.8)
def stego():
    s = ''.join(p(f'M{x - w} {y + 12}Q{x - w - 4} {y - h * .6:.0f} {x} {y - h}Q{x + w + 4} {y - h * .6:.0f} {x + w} {y + 12}Z', ORANGE) for x, y, w, h in ((-84, -78, 14, 34), (-52, -102, 18, 46), (-8, -112, 21, 56), (38, -100, 18, 46)))
    s += p('M-70 -78Q-120 -70 -148 -96Q-138 -36 -66 -32Z', GREEN) + p('M-138 -86L-166 -98L-150 -72Z', WHITE) + p('M-128 -70L-154 -62L-128 -52Z', WHITE) + p('M-70 0V-38H-34V0Z', GREEN) + p('M26 0V-38H62V0Z', GREEN)
    s += p('M-92 -54Q-84 -110 -10 -112Q66 -108 74 -58Q66 -18 -8 -20Q-86 -16 -92 -54Z', GREEN) + p('M-48 0V-32Q-30 -44 -12 -32V0Z', GREEN) + p('M46 0V-32Q64 -44 82 -32V0Z', GREEN) + ''.join(c(x, y, 9, LIME) for x, y in ((-50, -70), (-18, -84), (18, -66), (-24, -52)))
    return s + head(98, -76, .82, GREEN)
def brachio():
    s = p('M-70 -66Q-118 -58 -146 -22Q-100 -16 -58 -32Z', PURPLE) + p('M-66 0V-40H-28V0Z', PURPLE) + p('M22 0V-40H58V0Z', PURPLE)
    s += p('M-84 -56Q-84 -112 -18 -114Q24 -116 40 -148Q50 -186 46 -226H92Q100 -150 84 -96Q76 -18 -6 -20Q-82 -16 -84 -56Z', PURPLE) + p('M-44 0V-34Q-26 -46 -6 -34V0Z', PURPLE) + p('M42 0V-34Q60 -46 78 -34V0Z', PURPLE)
    s += ''.join(c(x, y, r, PINK) for x, y, r in ((-44, -84, 11), (-14, -94, 9), (-22, -62, 9), (66, -138, 9), (72, -176, 8)))
    return s + head(76, -240, .84, PURPLE)
def ptero():
    """날개를 편 프테라노돈. 원점은 몸 가운데"""
    s = p('M-20 -8Q-60 -86 -160 -84Q-138 -58 -134 -34Q-108 -38 -92 -14Q-66 -22 -18 24Z', ORANGE) + p('M20 -8Q60 -86 160 -84Q138 -58 134 -34Q108 -38 92 -14Q66 -22 18 24Z', ORANGE)
    s += p('M-16 46L-22 72H-6L-2 50Z', YELLOW) + p('M16 46L22 72H6L2 50Z', YELLOW) + p('M0 -30Q34 -24 30 14Q26 54 0 58Q-26 54 -30 14Q-34 -24 0 -30Z', ORANGE) + p('M0 -14Q18 -8 17 16Q14 42 0 44Q-14 42 -17 16Q-18 -8 0 -14Z', YELLOW)
    s += p('M-26 -72Q-64 -100 -84 -92Q-68 -60 -28 -50Z', RED) + p('M-34 -58Q-34 -94 2 -94Q30 -92 36 -70L92 -46Q60 -32 22 -30Q-34 -28 -34 -58Z', ORANGE)
    return s + eye(6, -64, .95, 2) + el(-12, -46, 7, 5, PINK) + ln('M22 -46Q44 -40 62 -46', EDGE, 3.6)
def plesio():
    """물속의 플레시오사우루스. 원점은 몸 가운데"""
    s = p('M-86 6Q-128 4 -156 -20Q-146 34 -84 34Z', BLUE) + p('M-30 34Q-66 78 -98 74Q-88 34 -58 14Z', BLUE) + p('M46 34Q52 82 24 98Q2 64 10 26Z', BLUE)
    s += p('M-100 16Q-86 -44 -16 -44Q30 -44 52 -74Q64 -104 62 -134H104Q114 -66 92 -20Q70 50 -22 52Q-84 50 -100 16Z', BLUE) + p('M-84 26Q-20 40 62 14Q30 50 -22 52Q-66 50 -84 26Z', SKY) + ''.join(c(x, y, r, SKY) for x, y, r in ((-52, -8, 10), (-20, -20, 9), (12, -10, 10), (80, -78, 8)))
    return s + head(90, -146, .86, BLUE)
def egg(a=WHITE, b=ORANGE): return p('M0 -86Q38 -78 38 -34Q36 0 0 0Q-36 0 -38 -34Q-38 -78 0 -86Z', a) + c(-12, -52, 10, b) + c(14, -34, 11, b) + c(-10, -20, 8, b)
def hatch(): return p('M-32 -52Q-34 -96 2 -98Q38 -96 34 -50Z', LIME) + eye(-11, -70, .8) + eye(13, -70, .8) + ln('M-6 -54q7 6 14 0', EDGE, 3.4) + p('M-38 -36L-26 -52L-12 -38L0 -54L13 -38L27 -52L38 -36Q36 0 0 0Q-36 0 -38 -36Z', WHITE) + c(-10, -20, 9, ORANGE) + c(16, -24, 8, ORANGE)
def nest(): return p('M-120 -34Q0 -8 120 -34Q116 4 70 6H-70Q-116 4 -120 -34Z', BROWN) + ln('M-92 -16L-60 -8M-40 -10L-8 -4M20 -6L54 -12M70 -4L96 -18', EDGE, 3.4)
def volcano(): return p('M-150 0Q-70 -40 -44 -150H44Q70 -40 150 0Z', BROWN) + p('M-46 -150Q0 -166 46 -150Q54 -110 38 -102Q26 -100 24 -118Q12 -128 10 -88Q0 -72 -10 -88Q-12 -124 -26 -114Q-30 -92 -44 -106Q-52 -122 -46 -150Z', RED) + p('M-34 -162Q-60 -166 -52 -190Q-54 -214 -28 -212Q-14 -236 12 -222Q42 -230 44 -202Q62 -184 40 -166Q0 -156 -34 -162Z', WHITE)
def palm():
    leaf = ''.join(g(p('M0 0Q30 -34 84 -10Q60 0 54 14Q40 6 30 14Q16 4 0 0Z', GREEN), 0, 0, 1, a) for a in (150, 110, 60, 20, -40, -100, -150))
    return p('M-12 0Q-20 -80 4 -150H22Q4 -76 16 0Z', BROWN) + ln('M-13 -30H13M-12 -62H11M-7 -94H12M0 -124H17', EDGE, 3.2) + g(leaf, 12, -152) + c(4, -142, 13, ORANGE) + c(26, -140, 13, ORANGE)
def fern(): return ''.join(g(p('M0 0Q-15 -36 0 -72Q15 -36 0 0Z', LIME), 0, 0, 1, a) for a in (-62, -31, 62, 31, 0))


# ---------- 풀과 나무, 하늘 ----------
CROWN = 'M-40 -70Q-84 -76 -78 -116Q-92 -156 -50 -164Q-30 -204 8 -190Q50 -200 60 -162Q96 -148 80 -110Q84 -74 40 -70Q0 -56 -40 -70Z'
def apple_tree(fruit=RED): return p('M-14 0Q-8 -40 -16 -78H16Q8 -40 16 0Z', BROWN) + p(CROWN, GREEN) + ''.join(c(x, y, 13, fruit) for x, y in ((-42, -120), (-4, -156), (44, -132), (6, -100)))
def round_tree(): return p('M-12 0Q-6 -40 -14 -78H14Q6 -40 12 0Z', BROWN) + p(CROWN, LIME) + ln('M-40 -112Q-30 -98 -16 -106M12 -140Q24 -126 38 -136', EDGE, 3.4)
def bush(col=GREEN): return p('M-60 0Q-82 -6 -74 -32Q-66 -54 -42 -48Q-30 -78 2 -72Q34 -76 42 -48Q70 -52 74 -28Q80 -4 60 0Z', col)
def bloom(col=PINK, eye_=YELLOW): return p('M-4 0Q-8 -28 -3 -50H4Q0 -28 5 0Z', GREEN) + p('M2 -10Q26 -34 40 -20Q26 0 2 -4Z', GREEN) + ''.join(el(0, -15, 12, 16, col, f'transform="translate(0 -66) rotate({a})"') for a in range(0, 360, 72)) + c(0, -66, 12, eye_)
def tulip(col=RED): return p('M-4 0Q-8 -28 -3 -56H4Q0 -28 5 0Z', GREEN) + p('M2 -6Q30 -20 34 -50Q8 -40 2 -14Z', GREEN) + p('M-2 -6Q-30 -20 -34 -50Q-8 -40 -2 -14Z', GREEN) + p('M-26 -96L-12 -80L0 -100L12 -80L26 -96Q34 -50 0 -48Q-34 -50 -26 -96Z', col)
def shroom(col=RED): return p('M-16 0Q-20 -30 -13 -42H13Q20 -30 16 0Z', WHITE) + p('M-46 -36Q-40 -86 0 -86Q40 -86 46 -36Q0 -26 -46 -36Z', col) + c(-18, -58, 9, WHITE) + c(10, -68, 9, WHITE) + c(26, -48, 7, WHITE)
def star(r=40, col=YELLOW): return p('M' + 'L'.join(f'{math.cos(math.radians(-90 + 36 * i)) * (r * .5 if i % 2 else r):.1f} {math.sin(math.radians(-90 + 36 * i)) * (r * .5 if i % 2 else r):.1f}' for i in range(10)) + 'Z', col)
def smile_star(r=44): return star(r) + eye(-9, -2, .5) + eye(9, -2, .5) + ln('M-6 9q6 6 12 0', EDGE, 3)
def bubbles(): return c(0, 0, 15, WHITE) + c(26, -30, 12, WHITE) + c(2, -58, 13, WHITE)
def balloon(col=RED): return ln('M0 -62Q-14 -36 0 0', EDGE, 3) + p('M0 -160Q44 -156 42 -112Q38 -78 0 -66Q-38 -78 -42 -112Q-44 -156 0 -160Z', col) + p('M0 -70L12 -52H-12Z', col)
def rainbow():
    band = lambda r, col: p(f'M{-r} 0A{r} {r} 0 0 1 {r} 0H{r - 26}A{r - 26} {r - 26} 0 0 0 {26 - r} 0Z', col)
    return band(130, RED) + band(104, YELLOW) + band(78, SKY)
def heart(): return p('M0 0Q-70 -44 -52 -84Q-28 -110 0 -76Q28 -110 52 -84Q70 -44 0 0Z', RED)


# ---------- 과자 ----------
def lollipop(a=PINK, b=WHITE): return rr(-6, -92, 12, 92, 5, WHITE) + c(0, -112, 40, a) + p('M0 -112Q26 -122 30 -138A40 40 0 0 1 38 -100Q20 -92 0 -112ZM0 -112Q-4 -84 10 -73A40 40 0 0 1 -28 -84Q-24 -102 0 -112ZM0 -112Q-24 -122 -22 -145A40 40 0 0 1 14 -149Q18 -128 0 -112Z', b)
def cane(): return p('M-12 0V-82Q-12 -122 28 -122Q66 -120 66 -84Q54 -72 42 -84Q42 -98 28 -98Q12 -98 12 -80V0Z', WHITE) + ''.join(p(f'M-12 {y}L12 {y - 14}V{y - 30}L-12 {y - 16}Z', RED) for y in (-6, -42, -78)) + p('M30 -122L28 -98L42 -92L56 -112Z', RED)
def gingerman(): return p('M-22 -98Q-24 -134 0 -134Q24 -134 22 -98Q62 -96 60 -76Q54 -64 24 -70Q22 -44 40 -14Q34 6 16 0Q6 -10 0 -28Q-6 -10 -16 0Q-34 6 -40 -14Q-22 -44 -24 -70Q-54 -64 -60 -76Q-62 -96 -22 -98Z', ORANGE) + c(-9, -112, 4.5, INK) + c(9, -112, 4.5, INK) + ln('M-8 -101q8 7 16 0', EDGE, 3.2) + c(0, -78, 7, RED) + c(0, -56, 7, RED)
def candy_house():
    s = p('M-112 0V-118L0 -204L112 -118V0Z', ORANGE) + p('M-30 0V-66Q-30 -100 0 -100Q30 -100 30 0Z', BROWN) + c(16, -44, 5, YELLOW)
    for x in (-72, 72): s += c(x, -62, 24, YELLOW) + ln(f'M{x} -86V-38M{x - 24} -62H{x + 24}', EDGE, 3.4)
    s += p('M0 -236Q70 -200 142 -128Q154 -108 134 -102Q118 -98 108 -114Q92 -102 82 -128Q64 -120 56 -148Q38 -142 30 -168Q12 -164 0 -182Q-12 -164 -30 -168Q-38 -142 -56 -148Q-64 -120 -82 -128Q-92 -102 -108 -114Q-118 -98 -134 -102Q-154 -108 -142 -128Q-70 -200 0 -236Z', WHITE)
    return s + ''.join(c(x, y, 13, q) for x, y, q in ((0, -210, RED), (-46, -180, LIME), (46, -180, SKY), (-92, -138, YELLOW), (92, -138, PINK))) + g(heart(), 0, -122, .36)
def cake():
    s = el(0, -6, 92, 13, SKY) + p('M-70 -8V-62H70V-8Q0 8 -70 -8Z', YELLOW) + p('M-74 -64Q-74 -84 0 -84Q74 -84 74 -64V-48' + scallop(-74, 74, 0, 5, 24) + 'Z', PINK) + p('M-46 -80V-118H46V-80Q0 -68 -46 -80Z', WHITE) + p('M-50 -118Q-50 -134 0 -134Q50 -134 50 -118V-106' + scallop(-50, 50, 0, 4, 20) + 'Z', RED)
    return s + ''.join(rr(x - 6, -166, 12, 36, 3, q) + p(f'M{x} -192Q{x - 13} -174 {x} -166Q{x + 13} -174 {x} -192Z', ORANGE) for x, q in ((-24, SKY), (0, LIME), (24, PURPLE)))
def cookie(): return p(re.search('d="([^"]+)"', star(56))[1], ORANGE) + ''.join(c(x, y, 7, q) for x, y, q in ((0, -26, RED), (-20, -4, GREEN), (20, -4, SKY), (0, 12, YELLOW)))


# ---------- 탈것과 집 ----------
def wheel(x, r=26, y=None): return c(x, -r if y is None else y, r, '#6d655e') + c(x, -r if y is None else y, r * .5, WHITE)
def bus():
    s = rr(-128, -122, 256, 108, 24, YELLOW) + rr(-128, -52, 256, 16, 0, ORANGE)
    s += ''.join(rr(x, -104, 48, 44, 7, SKY) for x in (-112, -56, 0)) + rr(66, -106, 44, 88, 7, SKY) + ln('M88 -106V-18', EDGE, 3.4)
    s += ''.join(g(f, x, -62, .42) for x, f in ((-88, bust(bear())), (-32, bust(rabbit())), (24, bust(fox()))))
    return s + c(118, -40, 9, WHITE) + wheel(-72) + wheel(46)
def bust(art): return f'<g transform="translate(0 48)">{lively(art, False)}</g>'
def car(col=RED): return p('M-96 -24V-50Q-94 -64 -70 -66L-48 -102Q-44 -110 -32 -110H28Q38 -110 44 -102L64 -68Q96 -66 98 -44V-24Q98 -16 90 -16H-88Q-96 -16 -96 -24Z', col) + p('M-52 -68L-34 -98H-6V-68Z', SKY) + p('M6 -68V-98H28L46 -68Z', SKY) + c(88, -46, 8, YELLOW) + wheel(-52, 24) + wheel(54, 24)
def loco():
    s = rr(-150, -52, 300, 24, 6, RED) + p('M150 -52L184 -20H150Z', ORANGE) + rr(-20, -124, 160, 76, 30, GREEN) + rr(18, -126, 16, 78, 2, YELLOW) + rr(70, -126, 16, 78, 2, YELLOW)
    s += p('M92 -122V-160H84V-178H128V-160H120V-122Z', BROWN) + p('M34 -124Q34 -148 52 -148Q70 -148 70 -124Z', YELLOW) + c(142, -86, 13, YELLOW)
    s += rr(-134, -166, 116, 118, 6, RED) + rr(-114, -146, 76, 56, 6, SKY) + g(bust(bear()), -76, -92, .56) + rr(-148, -184, 144, 22, 9, BLUE)
    return s + wheel(-96, 34) + wheel(-14, 27) + wheel(48, 27) + wheel(108, 27) + rr(-20, -32, 132, 10, 5, YELLOW)
def wagon(col=PURPLE): return rr(-92, -34, 14, 10, 2, BROWN) + gift_pile() + p('M-80 -92H80L72 -26H-72Z', col) + rr(-86, -98, 172, 16, 6, YELLOW) + wheel(-42, 24) + wheel(42, 24)
def gift_pile(): return g(gift(PINK, RED, 72, 40), -34, -90, .95) + g(gift(SKY, YELLOW, 66, 28), 40, -90, .95)
def smoke(): return p('M-40 14Q-66 12 -58 -10Q-60 -34 -34 -32Q-20 -54 6 -42Q34 -52 40 -26Q62 -14 44 8Q0 22 -40 14Z', WHITE)
def station():
    s = rr(-150, -170, 24, 170, 3, BROWN) + rr(126, -170, 24, 170, 3, BROWN) + rr(-126, -160, 252, 160, 0, YELLOW) + p('M-40 0V-70Q-40 -112 0 -112Q40 -112 40 0Z', BROWN)
    for x in (-84, 84): s += rr(x - 24, -106, 48, 58, 22, SKY) + ln(f'M{x} -106V-48M{x - 24} -76H{x + 24}', EDGE, 3.4)
    return s + p('M-176 -156Q-170 -210 -70 -226Q0 -276 70 -226Q170 -210 176 -156Z', RED) + c(0, -196, 30, WHITE) + ln('M0 -196V-214M0 -196L13 -188', EDGE, 5)
def rail(w): return ''.join(rr(x, -8, 24, 26, 3, BROWN) for x in range(-20, w + 40, 62)) + rr(-30, -14, w + 60, 12, 0, '#a9a49a')
def cottage2(wall=PINK, roof=RED):
    s = rr(40, -196, 32, 62, 2, BROWN) + rr(-84, -112, 168, 112, 3, wall) + p('M-108 -106Q-104 -116 -60 -152L0 -206L60 -152Q104 -116 108 -106Q100 -96 0 -98Q-100 -96 -108 -106Z', roof) + p('M-22 0V-52Q-22 -78 0 -78Q22 -78 22 0Z', BROWN) + c(12, -34, 4, YELLOW)
    for x in (-54, 54): s += rr(x - 18, -76, 36, 38, 4, SKY) + ln(f'M{x} -76V-38M{x - 18} -57H{x + 18}', EDGE, 3.2)
    return s + c(0, -138, 15, YELLOW)
def lamp(): return rr(-6, -130, 12, 130, 2, GREEN) + rr(-20, -10, 40, 12, 4, GREEN) + p('M-20 -132L-28 -178H28L20 -132Z', YELLOW) + p('M-34 -176L0 -204L34 -176Z', GREEN)
def barn():
    s = p('M-104 0V-118L-70 -168L0 -200L70 -168L104 -118V0Z', RED) + p('M0 -218L82 -180L128 -112L108 -102L70 -160L0 -192L-70 -160L-108 -102L-128 -112L-82 -180Z', WHITE)
    return s + rr(-40, -78, 80, 78, 3, WHITE) + ln('M-40 -78L40 0M40 -78L-40 0', EDGE, 3.4) + c(0, -124, 22, YELLOW) + ln('M0 -146V-102M-22 -124H22', EDGE, 3.4)
def fence(n=5): return ''.join(p(f'M{x} 0V-56L{x + 14} -72L{x + 28} -56V0Z', WHITE) for x in range(-n * 20, n * 20, 40)) + rr(-n * 20 - 10, -46, n * 40 + 8, 13, 3, WHITE)
def hay(): return rr(-56, -64, 112, 64, 18, YELLOW) + ln('M-30 -46Q-6 -58 14 -46M-36 -28Q0 -40 34 -28M-20 -12Q8 -20 30 -12', EDGE, 3.2)
def ship(col=RED):
    s = rr(-4, -160, 9, 104, 2, BROWN) + p('M-10 -152V-62H-74Q-54 -120 -10 -152Z', YELLOW) + p('M12 -140Q56 -104 66 -62H12Z', PINK) + p('M4 -184L38 -172L4 -160Z', SKY)
    return s + p('M-92 -52H92Q80 0 48 0H-50Q-80 -4 -92 -52Z', col) + p('M-92 -52H92L88 -36H-88Z', WHITE) + ''.join(c(x, -20, 9, SKY) for x in (-34, 0, 34))
def isle(): return p('M-126 0Q-96 -70 -6 -74Q92 -68 128 0Z', YELLOW) + g(palm(), -8, -58, .82)
def submarine(col=ORANGE):
    s = p('M-126 -22L-160 -56V22Z', YELLOW) + rr(-34, -108, 74, 54, 12, RED) + p('M8 -104V-148H44V-130H26V-104Z', '#a9a49a')
    s += p('M-130 0Q-128 -64 -10 -66Q118 -64 126 0Q118 62 -10 64Q-128 62 -130 0Z', col) + p('M-126 14Q-10 34 124 14Q108 62 -10 64Q-116 62 -126 14Z', YELLOW) + c(-72, -12, 25, SKY) + c(-4, -12, 25, SKY) + c(72, -12, 34, SKY)
    return s + g(bust(rabbit()), 72, 2, .62)
def coral(col=PINK): return p('M-14 0Q-10 -36 -30 -52Q-58 -62 -54 -92Q-42 -106 -32 -92Q-32 -76 -16 -70Q-8 -92 -14 -122Q-4 -142 10 -122Q8 -92 12 -66Q30 -74 30 -100Q40 -118 52 -102Q56 -64 22 -44Q10 -30 16 0Z', col)
def weed(col=LIME): return p('M-11 0Q-34 -40 -12 -80Q8 -110 0 -152Q36 -110 16 -66Q-2 -30 13 0Z', col)
def shell(col=PINK): return p('M-14 0Q-52 -18 -40 -46Q-22 -70 0 -70Q22 -70 40 -46Q52 -18 14 0Z', col) + ln('M0 -4V-62M-6 -6Q-20 -30 -22 -54M6 -6Q20 -30 22 -54', EDGE, 3.2)
def chest(): return rr(-58, -56, 116, 56, 5, BROWN) + p('M-62 -54Q-62 -98 0 -98Q62 -98 62 -54Z', BROWN) + rr(-64, -62, 128, 14, 3, YELLOW) + rr(-14, -70, 28, 32, 5, YELLOW) + c(0, -56, 4.5, INK)
def fishy(a=ORANGE, b=YELLOW): return p('M30 0Q56 -30 70 -26Q62 0 70 26Q56 30 30 0Z', b) + p('M-14 -28Q6 -52 24 -26Z', b) + p('M-48 0Q-24 -38 14 -30Q40 -18 42 0Q40 18 14 30Q-24 38 -48 0Z', a) + p('M-2 -32Q14 0 -2 32Q12 34 18 29Q32 0 18 -29Q12 -34 -2 -32Z', b) + eye(-23, -6, .72, -1) + ln('M-38 10Q-30 17 -22 12', EDGE, 3)
def jelly(col=PURPLE): return ln('M-24 -4q-10 18 0 34t0 34M0 -4q-10 20 0 38t0 38M24 -4q-10 18 0 34t0 34', EDGE, 4) + p('M-50 0Q-52 -72 0 -74Q52 -72 50 0' + scallop(-50, 50, 0, 4, 18) + 'Z', col) + eye(-15, -34, .75) + eye(15, -34, .75) + ln('M-8 -16q8 7 16 0', EDGE, 3.2)
def lighthouse():
    s = p('M20 -232L330 -296V-150Z', YELLOW) + p('M-20 -232L-330 -296V-150Z', YELLOW) + p('M-62 0L-40 -190H40L62 0Z', WHITE) + p('M-50 -104L-45 -148H45L50 -104Z', RED) + p('M-60 -18L-55 -62H55L60 -18Z', RED)
    return s + rr(-54, -206, 108, 20, 5, BLUE) + rr(-28, -256, 56, 52, 3, YELLOW) + p('M-40 -252Q-30 -294 0 -298Q30 -294 40 -252Z', RED) + c(0, -304, 9, YELLOW) + p('M-17 0V-36Q-17 -54 0 -54Q17 -54 17 0Z', BROWN) + c(0, -126, 13, SKY)
def rocks(): return p('M-130 0Q-126 -40 -84 -44Q-62 -78 -18 -58Q18 -86 56 -52Q110 -50 130 0Z', '#a9a49a')
def gull(): return p('M-16 -6Q-54 -54 -98 -34Q-62 -20 -36 14Z', WHITE) + p('M10 -10Q34 -62 82 -52Q52 -28 34 10Z', WHITE) + p('M-44 14Q-30 -18 14 -16Q22 -36 42 -28Q56 -22 52 -6Q34 30 -12 28Q-30 28 -44 14Z', WHITE) + p('M52 -18L76 -10L52 -4Z', ORANGE) + c(40, -16, 4, INK)
def castle():
    top = lambda x, w, y: 'M{} {}V{}'.format(x, 0, y) + ''.join(f'h{w / 5:.1f}v{14 if i % 2 == 0 else -14}' for i in range(4)) + f'h{w / 5:.1f}V0Z'
    s = ''.join(rr(x - 3, -252 - d, 6, 54, 0, BROWN) + p(f'M{x + 3} {-250 - d}L{x + 46} {-236 - d}L{x + 3} {-222 - d}Z', q) for x, d, q in ((-118, 0, RED), (0, 34, YELLOW), (118, 0, PURPLE)))
    s += p(top(-52, 104, -238), SKY) + p(top(-158, 80, -204), WHITE) + p(top(78, 80, -204), WHITE) + p(top(-92, 184, -130), WHITE) + p('M-36 0V-52Q-36 -88 0 -88Q36 -88 36 0Z', BLUE)
    s += ''.join(rr(x - 13, -156, 26, 40, 13, BLUE) for x in (-118, 118)) + rr(-14, -196, 28, 40, 14, BLUE)
    return s + ln('M-148 -88h26M-134 -60h30M92 -84h28M112 -52h30M-76 -92h22M54 -100h22M-72 -36h20M56 -44h20', EDGE, 3)
def igloo(): return p('M-112 0Q-112 -124 0 -126Q112 -124 112 0Z', SKY) + ln('M-104 -44H104M-82 -86H82M0 -126V-86M-50 -86V-44M50 -86V-44M-84 -44V0M84 -44V0', EDGE, 3.4) + p('M-44 0V-28Q-42 -70 0 -70Q42 -70 44 -28V0Z', WHITE) + p('M-26 0V-24Q-24 -48 0 -48Q24 -48 26 -24V0Z', BLUE)
def snowball(): return c(0, -56, 56, WHITE) + ln('M-34 -70Q-26 -90 -8 -94M22 -26Q36 -34 40 -52', EDGE, 3.4)
def rocket(pilot=True):
    s = p('M-20 66Q-34 108 0 152Q34 108 20 66Z', ORANGE) + p('M-11 66Q-16 94 0 118Q16 94 11 66Z', YELLOW) + p('M-40 10Q-84 40 -80 92L-34 70Z', RED) + p('M40 10Q84 40 80 92L34 70Z', RED)
    s += p('M0 -154Q58 -96 48 24L38 74H-38L-48 24Q-58 -96 0 -154Z', WHITE) + p('M0 -154Q36 -118 46 -72Q0 -58 -46 -72Q-36 -118 0 -154Z', RED) + rr(-42, 48, 84, 18, 4, BLUE) + c(0, -18, 34, YELLOW) + c(0, -18, 26, SKY)
    return s + (g(bust(bear()), 0, -4, .5) if pilot else '')
def planet(a=ORANGE, b=YELLOW): return c(0, 0, 50, a) + ln('M-40 -26Q0 -14 38 -30M-36 34Q0 26 36 34', EDGE, 3.2) + p('M-92 22Q-98 4 -52 -6L-50 4Q-70 12 -58 18Q0 32 66 -16Q72 -24 48 -22L46 -32Q98 -36 92 -16Q64 32 0 38Q-70 44 -92 22Z', b)
def moon(): return p('M14 -52A54 54 0 1 0 50 32A44 44 0 1 1 14 -52Z', YELLOW)
def ufo(): return p('M-40 -10Q-40 -58 0 -58Q40 -58 40 -10Z', SKY) + g(hatchling(), 0, -10, .5) + p('M-92 8Q-70 -20 0 -20Q70 -20 92 8Q70 36 0 36Q-70 36 -92 8Z', PURPLE) + ''.join(c(x, 10, 10, YELLOW) for x in (-52, 0, 52))
def hatchling(): return p('M-34 0Q-40 -58 0 -62Q40 -58 34 0Z', LIME) + eye(-12, -34, .85) + eye(12, -34, .85) + ln('M-7 -14q7 6 14 0', EDGE, 4)
def crater(): return el(0, 0, 46, 14, PURPLE)


# ---------- 물건 ----------
def crayon(col=RED): return p('M-20 0V-96L-9 -124H9L20 -96V0Z', col) + rr(-20, -78, 40, 52, 0, WHITE) + ln('M-20 -88H20M-20 -14H20', EDGE, 3.2)
def lemon(): return p('M-52 -36Q-42 -46 -38 -56Q0 -88 38 -56Q42 -46 52 -36Q42 -26 38 -16Q0 16 -38 -16Q-42 -26 -52 -36Z', YELLOW) + ln('M-20 -54Q-6 -62 10 -58', EDGE, 3.2) + p('M4 -68Q14 -96 44 -88Q34 -66 4 -68Z', LIME)
def bow(): return p('M-8 -46Q-38 -6 -46 0L-22 -2L-14 14L8 -36Z', RED) + p('M8 -46Q38 -6 46 0L22 -2L14 14L-8 -36Z', RED) + p('M0 -48Q-30 -92 -62 -78Q-78 -46 -58 -26Q-30 -24 0 -48Z', RED) + p('M0 -48Q30 -92 62 -78Q78 -46 58 -26Q30 -24 0 -48Z', RED) + rr(-15, -64, 30, 32, 10, YELLOW)
def bigbell(): return c(0, -112, 11, YELLOW) + p('M-58 -14Q-42 -26 -40 -60Q-38 -104 0 -104Q38 -104 40 -60Q42 -26 58 -14Q0 2 -58 -14Z', YELLOW) + c(0, -2, 13, ORANGE) + ln('M-46 -30Q0 -18 46 -30', EDGE, 3.4)
def apple(): return ln('M0 -72Q0 -90 10 -98', EDGE, 5) + p('M6 -82Q24 -108 46 -96Q34 -74 6 -82Z', LIME) + p('M0 -72Q-46 -92 -50 -44Q-46 4 -16 2Q0 -4 16 2Q46 4 50 -44Q46 -92 0 -72Z', RED) + ln('M-34 -50Q-32 -62 -22 -64', EDGE, 3.2)
def butterfly():
    side = lambda s: (p('M4 -44Q30 -106 70 -92Q92 -60 60 -40Q30 -32 4 -40Z', PINK) + p('M4 -36Q40 -40 56 -20Q60 10 32 8Q12 0 4 -28Z', ORANGE) + c(50, -68, 12, YELLOW)) if s > 0 else f'<g transform="scale(-1 1)">{side(1)}</g>'
    return side(1) + side(-1) + ln('M-4 -76Q-8 -98 -22 -100M4 -76Q8 -98 22 -100', EDGE, 3.4) + p('M0 -82Q12 -78 10 -62Q8 -20 0 2Q-8 -20 -10 -62Q-12 -78 0 -82Z', BROWN)


# ---------- 숫자 친구와 글자 친구: 글자 모양 그대로의 통통한 몸에 얼굴과 팔다리 ----------
SHAPES = json.loads((pathlib.Path(__file__).parent / 'glyphs.json').read_text())
BODY = [LIME, PINK, SKY, ORANGE, PURPLE, YELLOW, RED]
def toy(ch, i, topper=True, face=True):
    q, col = SHAPES[ch], BODY[i % 7]; up = 26; (lx, ly), (rx, ry) = q['arms']; a, b = q['feet']; shoe = BLUE if col != BLUE else RED
    if b - a < 60: m = (a + b) / 2; a, b = m - 14, m + 14
    else: a, b = a + 16, b - 16
    s = ln(f'M{a:g} {-up - 6}V-9M{b:g} {-up - 6}V-9', EDGE, 6) + p(f'M{a - 20:g} 0Q{a - 22:g} -18 {a - 2:g} -18Q{a + 13:g} -17 {a + 12:g} 0Z', shoe) + p(f'M{b + 20:g} 0Q{b + 22:g} -18 {b + 2:g} -18Q{b - 13:g} -17 {b - 12:g} 0Z', shoe)
    s += ln(f'M{lx + 6:g} {ly - up:g}Q{lx - 20:g} {ly - up + 4:g} {lx - 24:g} {ly - up + 24:g}M{rx - 6:g} {ry - up:g}Q{rx + 20:g} {ry - up - 2:g} {rx + 26:g} {ry - up - 24:g}', EDGE, 6) + c(round(lx - 24, 1), round(ly - up + 28, 1), 10, WHITE) + c(round(rx + 27, 1), round(ry - up - 28, 1), 10, WHITE)
    x, y = q['top'][0], q['top'][1] - up
    hats = [p(f'M{x} {y + 6}Q{x - 4} {y - 14} {x + 2} {y - 22}', 'none', f'stroke="{EDGE}" stroke-width="5" stroke-linecap="round"') + p(f'M{x + 2} {y - 20}Q{x + 8} {y - 48} {x + 36} {y - 42}Q{x + 32} {y - 18} {x + 2} {y - 20}Z', LIME) + p(f'M{x + 2} {y - 20}Q{x - 8} {y - 44} {x - 32} {y - 36}Q{x - 26} {y - 14} {x + 2} {y - 20}Z', LIME),
            p(f'M{x - 26} {y + 10}L{x} {y - 48}L{x + 26} {y + 10}Q{x} {y + 18} {x - 26} {y + 10}Z', YELLOW if col != YELLOW else RED) + c(x, y - 50, 10, WHITE),
            p(f'M{x} {y}Q{x - 24} {y - 34} {x - 44} {y - 22}Q{x - 52} {y + 4} {x - 38} {y + 14}Q{x - 20} {y + 14} {x} {y}Z', RED if col != RED else SKY) + p(f'M{x} {y}Q{x + 24} {y - 34} {x + 44} {y - 22}Q{x + 52} {y + 4} {x + 38} {y + 14}Q{x + 20} {y + 14} {x} {y}Z', RED if col != RED else SKY) + c(x, y, 10, YELLOW)]
    s += p(q['d'], col, f'fill-rule="evenodd" transform="translate(0 {-up})"') + (g(hats[i % 3], round(x * .2, 1), round(y * .2, 1), .8) if topper else '')
    if not face: return s
    fx, fy = q['face'][0], q['face'][1] - up
    k = q['k']
    return s + eye(round(fx - 14 * k, 1), round(fy - 5 * k, 1), k) + eye(round(fx + 14 * k, 1), round(fy - 5 * k, 1), k) + ln(f'M{fx - 10 * k:.1f} {fy + 14 * k:.1f}q{10 * k:.1f} {10 * k:.1f} {20 * k:.1f} 0', EDGE, 3.4)
def ten(): return g(toy('1', 3), -62, 0) + g(toy('0', 6), 52, 0)
