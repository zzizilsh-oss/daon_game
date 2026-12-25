"""바다 낚시: 세 바다의 배경, 바다 친구들, 배와 바늘. 친구는 왼쪽을 보고, 가운데가 원점이며 약 90px이다."""
from parts import *  # noqa: F403 (그림 부품)
from friends import *  # noqa: F403

DARK = '#33413f'
def eye(x, y, r=5): return c(x, y, r, INK) + c(x - 1.5, y - 1.8, r * .32, '#fff')
def smile(x, y, w=8): return ln(f'M{x - w / 2} {y}q{w / 2} {w * .5} {w} 0', INK, 2.4)
def glow(x, y, r, col): return c(x, y, r * 2.6, col, 'opacity=".16"') + c(x, y, r * 1.6, col, 'opacity=".32"') + c(x, y, r, '#fdf6d8')


# ---------- 바다 친구들 ----------
def tang(): return (p('M34 0Q50 -26 58 -24Q52 0 58 24Q50 26 34 0Z', '#e2c26c') + p('M-20 -24Q6 -46 34 -18L30 -6ZM-14 24Q8 42 32 16L28 6Z', '#4f6f96') + el(-2, 0, 42, 29, '#6c90bb')
                    + p('M-10 -14Q14 -26 34 -4Q20 -8 12 4Q2 14 -8 4Q-16 -6 -10 -14Z', '#46638a') + eye(-27, -6) + smile(-34, 8))
def seaturtle(): return (p('M-20 14Q-34 44 -14 52Q4 44 6 18Z', '#8fa974') + p('M26 14Q40 30 52 26Q50 12 34 4Z', '#8fa974') + el(-50, -6, 18, 14, '#a5bb86') + eye(-55, -9, 4) + smile(-60, 0, 7)
                         + p('M-40 10Q-36 -34 4 -34Q42 -32 50 10Q6 26 -40 10Z', '#7d8f5f') + p('M-16 -20L4 -27L22 -18L18 2L-8 4ZM-30 -8L-21 -16L-13 6L-32 7ZM28 -15L41 3L24 5Z', '#9dae7a') + p('M-40 10Q6 26 50 10Q46 20 6 22Q-32 20 -40 10Z', '#d9d3a8')
                         + p('M-26 6Q-52 24 -50 40Q-28 40 -10 14Z', '#a5bb86'))
def squid(): return (''.join(ln(f'M26 {y}Q42 {y * 1.6:.0f} 60 {y * 1.3 + d:.0f}', '#cf9d92', 7) for y, d in ((-12, -4), (-4, 5), (5, -5), (13, 4))) + p('M-32 -4Q-24 -34 -4 -26L-6 26Q-24 34 -32 4Z', '#cf9d92')
                     + p('M-58 0Q-30 -22 10 -20Q34 -18 34 0Q34 18 10 20Q-30 22 -58 0Z', '#e6bcb0') + eye(16, -8) + eye(16, 9) + ''.join(c(x, y, 3, '#d5a598') for x, y in ((-26, -4), (-12, 8), (-8, -9))))
def ray(): return (ln('M36 0Q60 4 76 -8', '#7f8fa6', 5) + p('M-40 0Q-34 -14 -18 -18Q0 -52 22 -54Q22 -24 42 0Q22 24 22 54Q0 52 -18 18Q-34 14 -40 0Z', '#93a3ba') + p('M-24 0Q-10 -20 16 -18Q30 0 16 18Q-10 20 -24 0Z', '#a9b7ca')
                   + eye(-25, -9, 4.4) + eye(-25, 9, 4.4) + ''.join(c(x, y, 3.4, '#dbe3ea') for x, y in ((8, -32), (18, -22), (8, 32), (18, 22), (4, 0), (16, 6), (14, -8))))
def shrimp(): return (ln('M-34 -12Q-58 -26 -62 -44M-34 -10Q-62 -14 -72 -28', '#c9806b', 3) + ''.join(ln(f'M{x} {y}l-5 15', '#c9806b', 4) for x, y in ((-18, 12), (-6, 17), (7, 19), (19, 18))) + p('M38 22L58 14L56 30L48 40Z', '#c9806b')
                      + p('M-44 -6Q-36 -30 -4 -28Q40 -24 44 22Q38 34 26 28Q20 4 -8 12Q-34 16 -44 -6Z', '#e0a08a') + ln('M-10 -27Q-18 -8 -12 11M8 -24Q0 -6 6 9M24 -14Q14 -2 20 14M36 2Q26 8 26 24', '#c9806b', 3) + eye(-30, -10, 5))
def eel(): return (p('M-58 -2Q-50 -22 -28 -18Q-8 -14 4 2Q14 14 28 4Q42 -8 58 -4Q70 2 72 10Q56 8 44 20Q24 38 2 22Q-14 10 -28 12Q-50 16 -58 -2Z', '#b3a65f') + ln('M-26 -18Q-6 -14 6 2Q16 14 30 4Q44 -8 58 -4', '#8f8447', 5)
                   + eye(-42, -7) + smile(-49, 5, 10) + ''.join(c(x, y, 3.4, '#8f8447') for x, y in ((-20, -2), (-4, 8), (12, 22), (28, 16), (44, 6))))
def cod(col='#8ca3a8', fin_='#6d868d', belly='#dbe2dd'): return (p('M36 0Q52 -22 62 -22Q56 0 62 22Q52 22 36 0Z', fin_) + p('M-18 -20Q-4 -40 14 -34Q22 -24 26 -14ZM-6 20Q6 34 20 28L20 12Z', fin_) + p('M-54 2Q-40 -26 -6 -24Q28 -20 44 0Q28 20 -6 22Q-40 24 -54 2Z', col)
                   + p('M-54 2Q-20 14 44 0Q28 20 -6 22Q-40 24 -54 2Z', belly) + eye(-34, -5) + ln('M-18 -12Q-12 0 -18 12', fin_, 3) + smile(-45, 7) + ''.join(c(x, y, 2.6, fin_) for x, y in ((-4, -12), (8, -8), (18, -10), (2, -4), (28, -4))))
def narwhal(): return ln('M-46 -10L-82 -30', '#e9dcb8', 6) + ln('M-56 -12l4 -7M-65 -17l4 -7M-73 -22l3 -6', '#c9b88a', 2.4) + fin(36, 2, .9, '#8398a8') + p('M-52 6Q-50 -30 -6 -30Q32 -30 44 0Q38 30 -6 30Q-50 32 -52 6Z', '#a9bac5') + p('M-51 12Q-20 22 24 20Q10 30 -6 30Q-46 32 -51 12Z', '#e6ebe9') + p('M-12 18Q-10 38 6 40Q12 26 4 16Z', '#8398a8') + eye(-30, -3) + smile(-42, 9) + ''.join(c(x, y, 3, '#8398a8') for x, y in ((0, -20), (14, -14), (4, -9), (24, -6)))
def flatfish(): return p('M40 0L60 -15Q56 0 60 15Z', '#a98f6b') + el(-2, 0, 48, 29, '#a98f6b') + el(-2, 0, 39, 21, '#c4aa84') + eye(-30, -8, 5) + eye(-18, -13, 5) + smile(-36, 5) + ''.join(c(x, y, 4, '#a98f6b') for x, y in ((0, 4), (14, -7), (20, 7), (-8, 11)))
def dumbo(): return (p('M-34 -14Q-62 -34 -60 -8Q-52 4 -32 2ZM34 -14Q62 -34 60 -8Q52 4 32 2Z', '#d69a83') + p('M-38 12Q-42 38 -26 30Q-18 44 -8 32Q0 46 8 32Q18 44 26 30Q42 38 38 12Z', '#d69a83') + p('M-38 14Q-42 -42 0 -42Q42 -42 38 14Q0 26 -38 14Z', '#e8b59e') + eye(-14, -4) + eye(14, -4) + smile(0, 7, 12)
                     + el(-24, 6, 6, 4, '#dc9c88') + el(24, 6, 6, 4, '#dc9c88'))
def angler(): return (p('M34 0Q50 -20 56 -16Q50 0 56 18Q48 20 34 0Z', '#5c5a78') + ln('M-10 -32Q-24 -62 -48 -46', '#5c5a78', 5) + p('M4 -30Q18 -46 30 -26L28 -14Z', '#5c5a78') + el(-4, 0, 42, 34, '#77759a') + p('M-44 6Q-22 22 4 12Q-6 36 -26 27Q-40 20 -44 6Z', '#efe6d2') + ln('M-44 6Q-22 22 4 12', '#4a4863', 3)
                      + eye(-20, -8, 6.5) + p('M10 6Q26 2 26 16Q16 20 8 14Z', '#5c5a78'))
def lantern(): return p('M32 0L54 -18Q48 0 54 18Z', '#5b7d93') + p('M-46 0Q-22 -28 8 -22Q30 -16 38 0Q30 16 8 22Q-22 28 -46 0Z', '#7398ad') + eye(-26, -4, 6) + smile(-35, 7)
def lampjelly(): return jelly()


CAST = {
    # 이름, 그림, 움직임, 매달리는 모습(입의 자리: 물고기는 왼쪽 끝, 서 있는 친구는 위쪽), 빛
    'clown': ('흰동가리', clown(), 'hide', [-40, 0]), 'tang': ('남양쥐돔', tang(), 'swim', [-42, 0]), 'seahorse': ('해마', seahorse(), 'bob', [0, -50]), 'turtle': ('바다거북', seaturtle(), 'slow', [-64, 0]),
    'octopus': ('문어', octopus(), 'dart', [0, -44]), 'crab': ('꽃게', crab(), 'floor', [0, -36]), 'puffer': ('복어', puffer(), 'puff', [-36, 0]), 'ray': ('가오리', ray(), 'slow', [-40, 0]), 'shrimp': ('새우', shrimp(), 'floor', [-44, -6]),
    'jelly': ('해파리', jelly(), 'bob', [0, -42]), 'squid': ('오징어', squid(), 'dart', [-56, 0]), 'cod': ('대구', cod(), 'swim', [-54, 2]), 'salmon': ('연어', cod('#d99b86', '#bd7c69', '#efd5c6'), 'swim', [-54, 2]),
    'narwhal': ('일각고래', narwhal(), 'slow', [-52, 0]), 'flatfish': ('가자미', flatfish(), 'floor', [-48, 0]), 'seastar': ('불가사리', seastar(), 'floor', [0, -42]), 'eel': ('곰치', eel(), 'hide', [-56, 0]),
    'dumbo': ('덤보문어', dumbo(), 'bob', [0, -42]), 'angler': ('초롱아귀', angler(), 'slow', [-44, 0], glow(-50, -44, 8, '#f3dc8c')), 'lantern': ('샛비늘치', lantern(), 'swim', [-44, 0], ''.join(glow(x, 12 - abs(x) * .1, 3.4, '#bfe6e2') for x in (-14, 0, 14))),
    'lampjelly': ('빛나는 해파리', lampjelly(), 'bob', [0, -42], c(0, -14, 52, '#cdb9ee', 'opacity=".2"') + ''.join(glow(x, y, 3.2, '#e4d6fb') for x, y in ((-22, -4), (22, -4), (0, -32)))),
}


# ---------- 바다 속 물건: 원점은 바닥 ----------
def fan(col, dark): return ln('M0 6V-40M0 -18Q-26 -26 -34 -62M0 -30Q28 -36 34 -74M0 -40Q-8 -66 -12 -92M0 -40Q10 -60 14 -98M-24 -40Q-40 -44 -48 -58M24 -46Q42 -46 50 -60', col, 13) + ln('M0 4V-40M0 -40Q-8 -66 -12 -90', dark, 4)
def brain(col, dark): return p('M-62 6Q-66 -50 0 -54Q66 -50 62 6Z', col) + ln('M-44 -4Q-40 -34 -20 -28Q-6 -20 -16 -4M2 -2Q-2 -40 18 -38Q36 -34 26 -16Q20 -4 34 -2M-18 -42Q0 -48 10 -44M46 -8q2 -10 -4 -18', dark, 4)
def tubes(col, dark): return ''.join(p(f'M{x - 14} 6L{x - 17} {-h}H{x + 17}L{x + 14} 6Z', col) + el(x, -h, 17, 7, dark) for x, h in ((-34, 58), (32, 74), (0, 96)))
def anemone(col, tip): return ''.join(ln(f'M{x * .6:.0f} -8Q{x * .7:.0f} {-h * .6:.0f} {x} {-h}', col, 12) + c(x, -h, 8, tip) for x, h in ((-58, 40), (58, 42), (-40, 62), (42, 64), (-20, 74), (21, 76), (0, 80))) + p('M-46 6Q-50 -24 0 -26Q50 -24 46 6Z', col)
def rock(col, light): return p('M-86 8Q-92 -44 -48 -52Q-34 -92 14 -84Q46 -80 54 -48Q92 -40 88 8Z', col) + p('M-70 -20Q-64 -42 -42 -44Q-30 -76 6 -76Q-14 -62 -18 -40Q-50 -38 -70 -20Z', light)
def cave(col, light, hole): return p('M-104 8Q-112 -62 -62 -82Q-20 -118 36 -100Q104 -84 106 8Z', col) + p('M-88 -26Q-82 -64 -52 -72Q-20 -102 16 -96Q-10 -78 -26 -66Q-70 -58 -88 -26Z', light) + p('M-44 8Q-52 -58 4 -60Q58 -58 50 8Z', hole)
def crystal(col, light): return p('M-54 8L-62 -40L-40 -66L-22 8Z', col) + p('M-26 8L-30 -84L0 -118L24 -80L22 8Z', light) + p('M18 8L26 -50L50 -68L62 -30L54 8Z', col) + p('M-30 -84L0 -118L-6 8H-26Z', '#fff', 'opacity=".3"')
def vent(col, light): return p('M-52 8Q-40 -30 -26 -84H18Q30 -34 50 8Z', col) + el(-4, -84, 22, 8, '#39434f') + p('M-38 0Q-26 -34 -18 -76H-6Q-16 -36 -18 0Z', light)
def kelp(col, dark, h): return ln(f'M0 6C16 {-h * .25:.0f} -16 {-h * .5:.0f} 2 {-h * .75:.0f}S-6 {-h:.0f} 0 {-h}', dark, 7) + ''.join(p(f'M0 {-y}Q{s * 30} {-y - 26} {s * 40} {-y - 4}Q{s * 24} {-y + 10} 0 {-y}Z', col) for i, y in enumerate(range(24, h, 30)) for s in ((1,) if i % 2 else (-1,)))


SEAS = {
    # 하늘, 먼 언덕, 물(위, 가운데, 아래), 먼 바닥, 바닥, 바닥의 밝은 줄
    'coral': dict(sky='#cfe0df', far='#a9c6b4', water=['#9fd0d2', '#6fb0bc', '#4c8fa3'], back='#5b9aa8', floor='#dccaa0', light='#e9dcb9', captain=cat(), hull=['#b5705f', '#8f5548', '#efe6d2'], cast=['clown', 'tang', 'seahorse', 'turtle', 'octopus', 'crab', 'puffer', 'ray', 'shrimp', 'jelly', 'seastar', 'squid'],
                  den={'clown': anemone('#c78f9e', '#ecc7c0')}, reef=[fan('#cf8577', '#e0a596'), brain('#d9a86c', '#b98849'), tubes('#a58cb5', '#7d668f'), fan('#d9a35f', '#e9c384'), rock('#7c9a94', '#96b1a9')], kelp=[kelp('#7fa878', '#5f8a62', h) for h in (150, 210)]),
    'ice': dict(sky='#d9e4ea', far='#f1f5f5', water=['#b4d5e0', '#83b0c7', '#5b8cab'], back='#6d9cb8', floor='#c3cdd0', light='#dfe6e6', captain=penguin(), hull=['#6f8ea6', '#547188', '#f1efe4'], cast=['cod', 'salmon', 'narwhal', 'flatfish', 'seastar', 'squid', 'jelly', 'crab', 'eel', 'ray', 'shrimp', 'octopus'],
                den={'eel': cave('#7d93a3', '#9bb0bd', '#46596a')}, reef=[crystal('#9cc3d6', '#c3dfe8'), rock('#7d93a3', '#9bb0bd'), brain('#b9a9c4', '#9484a3'), crystal('#a9cbdc', '#d3e8ee')], kelp=[kelp('#7f9f93', '#5f8276', h) for h in (130, 180)]),
    'deep': dict(sky='#b9c3d3', far='#8b9ab0', water=['#6f93ad', '#3f6283', '#2b4463'], back='#36547a', floor='#6c7490', light='#8089a6', captain=bear(), hull=['#8a7462', '#6b5847', '#eadfc6'], cast=['angler', 'lantern', 'lampjelly', 'dumbo', 'squid', 'eel', 'shrimp', 'octopus', 'ray', 'seastar', 'crab', 'flatfish'],
                 den={'eel': cave('#59617e', '#6f7896', '#2a3149')}, reef=[vent('#59617e', '#767fa0'), tubes('#8f7fae', '#5f5480'), rock('#59617e', '#6f7896'), fan('#a97f9c', '#c9a3bd')], kelp=[kelp('#5f8f95', '#44707a', h) for h in (120, 170)]),
}


def sea(name, w, h, top, bed):
    """물 위에서 바닥까지. top은 물결의 높이, bed는 바닥의 높이"""
    d = SEAS[name]; random.seed(name)
    s = f'<linearGradient id="sea-{name}{w}" x2="0" y2="1"><stop stop-color="{d["water"][0]}"/><stop offset=".45" stop-color="{d["water"][1]}"/><stop offset="1" stop-color="{d["water"][2]}"/></linearGradient><linearGradient id="beam-{name}{w}" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".26"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
    s += rr(0, 0, w, top + 30, 0, d['sky']) + p(f'M0 {top - 8}Q{w * .1:.0f} {top - 44} {w * .24:.0f} {top - 30}T{w * .5:.0f} {top - 16}T{w * .8:.0f} {top - 40}T{w} {top - 14}V{top + 20}H0Z', d['far'])
    s += p(f'M-10 {top}' + ''.join(f'q22 -9 44 0t44 0' for _ in range(w // 88 + 2)) + f'V{h}H-10Z', f'url(#sea-{name}{w})')
    for i in range(4 if w > h else 3):  # 물속으로 내려오는 햇빛
        x = w * (.08 + .27 * i) + random.randint(-20, 20); n = 46 + 22 * (i % 2)
        s += p(f'M{x:.0f} {top + 8}h{n}L{x + n * 2.3 + 130:.0f} {bed}h{-n * 2.2:.0f}Z', f'url(#beam-{name}{w})')
    b = d['back']
    s += p(f'M0 {bed - 70}Q{w * .07:.0f} {bed - 170} {w * .16:.0f} {bed - 120}Q{w * .24:.0f} {bed - 210} {w * .34:.0f} {bed - 96}T{w * .56:.0f} {bed - 60}Q{w * .66:.0f} {bed - 150} {w * .76:.0f} {bed - 128}Q{w * .88:.0f} {bed - 230} {w} {bed - 120}V{h}H0Z', b, 'opacity=".55"')
    s += p(f'M0 {bed}Q{w * .18:.0f} {bed - 34} {w * .4:.0f} {bed - 6}T{w * .78:.0f} {bed - 10}T{w} {bed - 16}V{h}H0Z', d['floor']) + ln(f'M{w * .04:.0f} {bed + 22}Q{w * .2:.0f} {bed + 4} {w * .36:.0f} {bed + 24}M{w * .56:.0f} {bed + 28}Q{w * .74:.0f} {bed + 8} {w * .95:.0f} {bed + 18}', d['light'], 6)
    return s + ''.join(el(x, bed + 14 + random.randint(0, h - int(bed) - 24), 5, 3, d['light']) for x in range(20, w, 54))


def boat_big(d):
    a, b, trim = d['hull']
    return (p('M-150 -34H150Q138 34 96 38H-104Q-138 32 -150 -34Z', a) + p('M-143 2Q-134 34 -104 38H96Q130 34 143 2Z', b) + rr(-158, -44, 316, 15, 7, trim) + ''.join(c(x, -10, 8, trim) for x in (-84, -40, 4, 48, 92)))


# 바늘: 고리의 위쪽이 원점. 끝이 둥글고, 매달리는 손잡이처럼 보인다
HOOK = ln('M0 6V34A18 18 0 1 0 36 30', '#fff', 17, 'transform="translate(-6 0)" opacity=".75"') + ln('M0 6V34A18 18 0 1 0 36 30', '#6b7680', 9, 'transform="translate(-6 0)"') + ln('M0 8V32', '#a9b4bb', 3, 'transform="translate(-8 0)"') + c(30, 30, 8, '#d9785f') + c(28, 28, 2.6, '#f2c4b2') + c(-6, 0, 9, '#fff', 'opacity=".75"') + c(-6, 0, 7, '#d9785f')
TUB = [el(0, -14, 150, 21, '#7fb3bd') + el(0, -14, 150, 21, 'none', 'stroke="#c96f5f" stroke-width="13"'), p('M-157 -14Q-150 40 0 44Q150 40 157 -14Q140 12 0 13Q-140 12 -157 -14Z', '#d9826f') + ''.join(p(f'M{x - 20} {y}L{x + 18} {y2}L{x + 14} {y2 + 27}L{x - 16} {y + 27}Z', '#f3e9d6') for x, y, y2 in ((-96, 9, 13), (0, 14, 14), (96, 13, 9)))]
SPLASH = ''.join(p('M0 0Q-7 -12 0 -24Q7 -12 0 0Z', '#eaf5f6', f'transform="rotate({a}) translate(0 -14)"') for a in (-70, -38, -12, 14, 40, 72))

FISHING = dict(
    cast={k: dict(name=v[0], art=v[1], move=v[2], mouth=v[3], glow=v[4] if len(v) > 4 else '') for k, v in CAST.items()},
    seas={k: dict(wide=sea(k, W, H, 176, 612), tall=sea(k, H, W, 292, 962), captain=d['captain'], boat=boat_big(d), den=d['den'], reef=d['reef'], kelp=d['kelp'], cast=d['cast'], water=d['water'][0]) for k, d in SEAS.items()},
    hook=HOOK, tub=TUB, splash=SPLASH)
