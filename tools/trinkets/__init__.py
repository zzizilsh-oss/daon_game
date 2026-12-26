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
