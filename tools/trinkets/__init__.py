"""풍경마다 다른 숨는 물건 그림. 풍경 하나에 파일 하나(THINGS: 이름 -> SVG), 목록은 tools/hides.py에 있다.

그림체는 keepsakes.py와 같다: 갈색 손그림 윤곽선, 수채 물감의 번짐, 종이 결. 모양은 가운데가 0인 140칸 안에 그린다."""
import importlib
import math
from keepsakes import INK, box, cord, eye, flat, glow, mix, oval, part, pen, turn

DARK, WHITE, STEEL = '#4b3a30', '#fbf5e8', '#b9c3c4'


def both(s): return s + f'<g transform="scale(-1 1)">{s}</g>'
def move(x, y, s, k=1): return f'<g transform="translate({x} {y}) scale({k})">{s}</g>'
def ring(x, y, a, b, c, **k): return part(oval(x, y, a) + oval(x, y, b), c, **k)


def face(x, y, w=13, r=4, blush='#e99a92'):
    """순한 얼굴: 점 눈, 분홍 볼, 작은 웃음"""
    return (flat(oval(x - w * 1.5, y + w * .55, w * .42, w * .3), blush, .75) + flat(oval(x + w * 1.5, y + w * .55, w * .42, w * .3), blush, .75)
            + eye(x - w, y, r) + eye(x + w, y, r) + pen(f'M{x - w * .4} {y + w * .4}q{w * .4} {w * .45} {w * .8} 0', 2.8))


def star(n, a, b, x=0, y=0, turned=-90):
    p = [(x + (a if i % 2 == 0 else b) * math.cos(math.radians(turned + i * 180 / n)), y + (a if i % 2 == 0 else b) * math.sin(math.radians(turned + i * 180 / n))) for i in range(2 * n)]
    return 'M' + 'L'.join(f'{u:.1f} {v:.1f}' for u, v in p) + 'Z'


def around(n, s, start=0): return ''.join(f'<g transform="rotate({start + i * 360 / n:.1f})">{s}</g>' for i in range(n))
def dots(c, *v, o=1): return ''.join(flat(oval(*p), c, o) for p in v)


def load(scene): return importlib.import_module(f'trinkets.{scene}').THINGS


def draw(svg, seed, size=400):
    """물건 하나의 SVG. 선이 자로 그은 듯하지 않게 조금 흔든다"""
    return (f'<svg width="{size}" height="{size}" viewBox="-80 -80 160 160"><defs><filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.4"/></filter>'
            f'<filter id="hand" filterUnits="userSpaceOnUse" x="-80" y="-80" width="160" height="160"><feTurbulence type="fractalNoise" baseFrequency=".024" numOctaves="1" seed="{seed}"/><feDisplacementMap in="SourceGraphic" scale="6" xChannelSelector="R" yChannelSelector="G"/></filter></defs>'
            f'<g filter="url(#hand)">{svg}</g></svg>')


# 여러 풍경에서 함께 쓰는 틀. 귀, 무늬, 빛깔을 바꾸어 서로 다른 동물과 물건이 된다
def wheel(x, y, r=13, c='#6e5a4e', hub='#e9d9b8'): return part(oval(x, y, r), c) + flat(oval(x, y, r * .42), hub)


def beast(c, ears='round', belly='#f4e3c4', back='', front='', inner=None):
    """앞을 보고 앉은 작은 동물. back은 몸 뒤(꼬리, 갈기), front는 얼굴 위(무늬, 주둥이)에 그린다"""
    inner = inner or mix(c, '#f3b9a8', .6)
    ear = {'round': part(oval(-30, -50, 14), c, flat(oval(-30, -49, 7), inner)), 'point': part('M-42 -34L-38 -68L-14 -52Z', c, flat('M-36 -44L-34 -58L-24 -50Z', inner)),
           'side': part('M-32 -34C-50 -50 -66 -38 -62 -30C-54 -20 -42 -20 -30 -24Z', c, flat('M-36 -32C-48 -40 -56 -36 -56 -32C-50 -26 -44 -26 -36 -28Z', inner)), 'none': ''}[ears]
    paws = both(part(oval(-20, 60, 14, 8), c))
    return back + both(ear) + part('M-26 8C-44 30 -40 62 -20 64H20C40 62 44 30 26 8Z', c, flat(oval(0, 44, 18, 20), belly)) + paws + part('M-40 -22C-40 -58 40 -58 40 -22C40 14 -40 14 -40 -22Z', c, front)


def look(y=-24, w=15, nose='#5b4038'):
    """동물의 순한 얼굴"""
    return dots('#e99a92', (-w * 1.7, y + 12, 7, 5), (w * 1.7, y + 12, 7, 5), o=.7) + eye(-w, y, 4.8) + eye(w, y, 4.8) + flat(oval(0, y + 9, 5.4, 4), nose) + pen(f'M-7 {y + 16}q3.5 4 7 0q3.5 4 7 0', 2.8)


def fowl(c, belly, beak='#e6a24f', wing=None, tail=None, legs=True, top=''):
    """옆을 보는 작은 새. 오른쪽을 본다"""
    wing = wing or mix(c, '#5a4a58', .25)
    return ((pen('M-4 42V60M-12 61H4M12 40V60M6 61H20', 4) if legs else '') + top + part(f'M46 -28L68 -20L45 -11Z', beak) + part(tail or 'M-34 4L-68 12L-62 26L-32 24Z', wing)
            + part('M-44 10C-38 -6 -20 -10 -8 -22C-8 -50 16 -60 32 -52C50 -44 52 -24 44 -8C44 26 20 46 -6 44C-30 42 -46 28 -44 10Z', c, flat('M60 -10C20 0 0 18 -14 60H60Z', belly) + flat(oval(34, -16, 7, 5), '#e8a093', .7))
            + part('M-32 6C-18 -8 6 -4 12 8C6 26 -18 28 -40 14Z', wing) + eye(28, -30, 4.8))


def bottle(c, cap, inside='', neck=9): return part(box(-neck - 2, -66, 2 * neck + 4, 18, 4), cap) + part(f'M-{neck} -50H{neck}V-34C30 -26 30 -12 30 -2V48C30 62 -30 62 -30 48V-2C-30 -12 -30 -26 -{neck} -34Z', c, inside) + glow('M-20 0V34', 5)
def car(c, cabin, extra='', wheels=(-30, 30), glass='#cfe3e8'): return part(cabin, c, '') + part('M-66 2C-66 -8 -58 -10 -50 -10H50C62 -10 68 0 68 12V34H-66Z', c, extra) + ''.join(wheel(x, 38, 14) for x in wheels)
def bloom(c, r=14, n=5, heart='#f6dc8a', line=3.6): return around(n, part(oval(0, -r, r * .72, r * .8), c, line=line)) + part(oval(0, 0, r * .62), heart, line=line * .85)
def fruit(c, d=None, leaf='#8aa467', mark=''): return part(d or 'M0 -34C30 -46 58 -26 54 10C50 44 24 62 0 58C-24 62 -50 44 -54 10C-58 -26 -30 -46 0 -34Z', c, mark) + pen('M0 -36C0 -48 4 -56 8 -62', 5) + (part('M6 -46C16 -66 40 -62 48 -54C38 -42 20 -38 6 -46Z', leaf) if leaf else '') + glow('M-38 -2Q-36 -18 -24 -24', 5)
