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

# ---------- 더 다양한 물고기 ----------
def tail(x, k, col, y=0): return g(p('M0 0Q12 -24 26 -26Q19 0 26 26Q12 24 0 0Z', col), x, y, k)  # 갈라진 꼬리
def dots(pts, r, col): return ''.join(c(x, y, r, col) for x, y in pts)
def butterfly_fish(): return (tail(30, .6, '#f3ecd8') + p('M-46 4L-26 -10Q-10 -44 22 -38Q38 -20 36 0Q38 22 22 40Q-10 44 -26 14Z', '#ecc95f') + p('M-28 -13Q-24 -26 -16 -33L-10 34Q-20 26 -27 13Z', '#4b4a4a') + p('M22 -38Q38 -20 36 0Q38 22 22 40Q28 0 22 -38Z', '#d99a4e')
                             + ln('M0 -30Q6 0 0 32M11 -32Q17 0 11 34', '#d9b04a', 3) + c(-20, -4, 6.5, '#f7f1df') + c(-20, -4, 4.2, INK) + c(21, -16, 6, '#4b4a4a'))
def moorish(): return (ln('M-2 -36Q16 -74 58 -78', '#f7f1df', 6) + tail(32, .6, '#4b4a4a') + p('M-50 6L-30 -8Q-14 -42 14 -42Q34 -30 36 0Q34 32 14 44Q-14 40 -30 14Z', '#f3ead0') + p('M-28 -11Q-18 -36 -4 -41L0 41Q-18 36 -29 15Z', '#4b4a4a') + p('M18 -40Q35 -28 36 0Q34 30 17 42Q25 0 18 -40Z', '#4b4a4a')
                       + p('M2 -42Q12 -42 18 -40Q25 0 17 42L4 43Q10 0 2 -42Z', '#ecc95f') + p('M-46 1L-32 -6L-32 4Z', '#e0935a') + c(-18, -7, 6, '#fff') + c(-18, -7, 4, INK))
def lionfish(): return (''.join(ln(f'M{x} -16L{x2} {y}', '#c98873', 4) + c(x2, y, 4, '#f1ddcf') for x, x2, y in ((-14, -24, -52), (-4, -8, -58), (6, 9, -58), (16, 26, -50))) + ''.join(ln(f'M-6 8Q{x * .5:.0f} {y * .7:.0f} {x} {y}', '#c98873', 5) + c(x, y, 4, '#f1ddcf') for x, y in ((-30, 46), (-12, 54), (8, 54), (28, 46)))
                        + p('M34 0Q46 -22 58 -18Q64 0 58 18Q46 22 34 0Z', '#e2ab98') + p('M-46 2Q-36 -24 -4 -24Q28 -20 40 0Q28 20 -4 22Q-36 24 -46 2Z', '#f1ddcf') + ''.join(p(f'M{x} {-y}Q{x + 6} 0 {x} {y}L{x + 8} {y - 1}Q{x + 14} 0 {x + 8} {1 - y}Z', '#b5614e') for x, y in ((-20, 22), (-3, 23), (13, 19), (27, 12))) + ln('M-34 -16L-40 -30', '#c98873', 4) + eye(-31, -5) + smile(-39, 8))
def parrotfish(): return (p('M36 0Q46 -26 62 -28Q54 0 62 28Q46 26 36 0Z', '#5fae9d') + p('M-24 -24Q6 -44 36 -14L30 -6ZM-10 24Q12 40 32 16L26 8Z', '#e59a86') + p('M-52 2Q-46 -28 -8 -28Q30 -24 44 0Q30 24 -8 28Q-46 30 -52 2Z', '#6fc0b4') + p('M-54 0Q-44 -4 -38 4Q-44 14 -51 11Z', '#f1ddb0') + ln('M-52 5H-41', '#b89a63', 2)
                          + p('M-34 12Q-14 22 0 14Q-10 28 -24 25Z', '#e59a86') + ''.join(ln(f'M{x} {y}q7 6 0 12', '#4b9c90', 3) for x, y in ((-8, -16), (6, -16), (20, -12), (-1, -3), (13, -3), (27, -4), (6, 9), (19, 7))) + eye(-30, -9))
def boxfish(): return (tail(38, .55, '#d9a63f') + p('M4 -28Q16 -44 28 -34L20 -22ZM8 28Q18 42 28 32L22 22Z', '#d9a63f') + rr(-40, -30, 82, 60, 22, '#efcf5f') + p('M-38 12Q0 24 40 12Q38 30 20 30H-18Q-36 30 -38 12Z', '#f8e9b4') + p('M-6 2Q14 -8 16 6Q12 16 -2 12Z', '#d9a63f') + dots([(-16, -18), (0, -20), (16, -18), (30, -12), (-4, -8), (26, 2)], 4, '#5a5348') + eye(-26, -6, 6) + el(-41, 7, 5, 6, '#e0b04a'))
def flyingfish(): return (p('M40 0L66 -22Q58 -2 74 24Q50 18 40 0Z', '#5f86a8') + p('M-6 -10Q8 -56 52 -62Q42 -30 18 -6Z', '#a9cfe0') + ln('M0 -12Q18 -40 46 -56M8 -10Q24 -32 42 -42', '#7fb0c8', 3) + p('M-54 2Q-38 -18 -4 -16Q28 -12 46 0Q28 14 -4 15Q-38 18 -54 2Z', '#7099bb') + p('M-54 2Q-10 12 46 0Q28 14 -4 15Q-38 18 -54 2Z', '#e6ecec') + p('M2 10Q16 30 34 30Q28 14 14 6Z', '#a9cfe0') + eye(-37, -4, 5.4) + smile(-46, 6, 7))
def seabream(): return (tail(38, 1, '#d47c70') + p('M-26 -24L-18 -42L-6 -36L4 -44L14 -34L24 -34L34 -12ZM0 24Q12 38 26 28L28 14Z', '#d47c70') + p('M-52 6Q-42 -32 -6 -32Q28 -28 46 0Q28 24 -6 27Q-42 28 -52 6Z', '#e79c8f') + p('M-51 8Q-14 20 46 0Q28 24 -6 27Q-42 28 -51 8Z', '#f6dcd2') + dots([(-4, -18), (10, -18), (22, -10), (4, -8), (-10, -6), (16, -2)], 2.8, '#8fc4cf') + p('M-14 6Q4 2 8 14Q-4 20 -14 12Z', '#d47c70') + ln('M-20 -14Q-13 0 -20 13', '#d47c70', 3) + eye(-33, -8, 5.6) + smile(-44, 9))
def marlin(): return (ln('M-46 -4L-92 -8', '#5b7893', 6) + p('M48 0Q58 -30 72 -34Q64 0 72 34Q58 30 48 0Z', '#4d6a86') + p('M-34 -14Q-26 -50 -8 -46Q10 -28 40 -14L34 -4Z', '#5f86b5') + ln('M-22 -20V-38M-10 -20V-40M4 -18V-30', '#4d6a86', 2.6) + p('M-56 0Q-40 -20 -6 -18Q32 -14 54 0Q32 14 -6 17Q-40 20 -56 0Z', '#6586a6') + p('M-55 2Q-10 14 54 0Q32 14 -6 17Q-40 20 -55 2Z', '#e3eaeb') + p('M-18 10Q-10 32 10 36Q4 20 0 10Z', '#4d6a86') + eye(-38, -4) + smile(-48, 6, 7))
def mackerel(): return (tail(42, .8, '#4f7f86') + p('M-14 -16L0 -30L8 -15ZM18 -12l8 -8 4 8M16 12l8 8 6 -8M-14 14L-2 26L4 14Z', '#4f7f86') + p('M-54 2Q-36 -20 -4 -18Q28 -15 48 0Q28 15 -4 17Q-36 20 -54 2Z', '#e3e9e4') + p('M-54 0Q-36 -20 -4 -18Q28 -15 48 0Q0 6 -54 0Z', '#5f9aa0') + ''.join(ln(f'M{x} -15q6 6 0 12', '#35646b', 3.4) for x in (-18, -7, 4, 15, 26)) + eye(-38, -3) + smile(-46, 7, 7))
def pollock(): return (p('M50 0L62 -16Q58 0 62 16Z', '#8a7a63') + p('M-28 -16Q-20 -34 -8 -16ZM-2 -16Q8 -32 18 -13ZM24 -11Q32 -24 42 -6ZM-10 16Q2 30 14 14ZM20 12Q30 24 40 6Z', '#8a7a63') + p('M-58 2Q-42 -20 -10 -18Q30 -14 54 0Q30 14 -10 17Q-42 20 -58 2Z', '#b7a587') + p('M-58 3Q-10 12 54 0Q30 14 -10 17Q-42 20 -58 3Z', '#efe7d3') + ''.join(ln(f'M{x} {y}q5 -4 10 0t10 0', '#8a7a63', 4) for x, y in ((-24, -8), (2, -8), (26, -4))) + eye(-41, -4, 6) + smile(-51, 7, 8))
def lumpfish(): return (p('M34 2Q44 -16 54 -14Q50 2 54 18Q44 20 34 2Z', '#7fa8a0') + p('M-6 -34L4 -48L14 -36L24 -40L30 -20ZM10 32Q22 42 30 30L28 20Z', '#7fa8a0') + el(-4, 0, 42, 36, '#9cc4b9') + p('M-42 10Q-6 28 36 10Q26 36 -4 36Q-34 36 -42 10Z', '#dcebe0') + dots([(-4, -24), (12, -20), (24, -8), (2, -10), (16, -4), (-12, -14)], 3.4, '#7fa8a0') + p('M-4 8Q14 2 16 16Q8 26 -4 18Z', '#7fa8a0') + eye(-26, -10, 6.4) + smile(-32, 7, 12))
def beluga(): return (p('M44 0Q56 -18 74 -16Q68 0 74 16Q56 18 44 0Z', '#d3dde0') + p('M-54 6Q-58 -20 -40 -32Q-22 -38 -8 -27Q30 -26 50 0Q34 28 -8 29Q-46 30 -54 6Z', '#f3f6f4') + p('M-50 14Q-14 24 40 14Q22 28 -8 29Q-42 30 -50 14Z', '#dde6e7') + p('M-14 18Q-14 40 4 42Q12 28 2 16Z', '#d3dde0') + ln('M-24 -30Q-34 -24 -46 -22', '#dde6e7', 3) + eye(-34, -6, 4.6) + smile(-45, 7, 14) + el(-27, 6, 6, 3.6, '#efcdc4'))
def smelt(): return tail(40, .6, '#9fb9c4') + p('M-2 -11L10 -26L18 -9ZM2 11L12 22L20 9Z', '#9fb9c4') + p('M-50 2Q-34 -14 -4 -13Q26 -10 44 0Q26 10 -4 12Q-34 14 -50 2Z', '#c9dde3') + ln('M-26 -1Q6 -5 38 0', '#f6f7ee', 5) + p('M-50 0Q-34 -14 -4 -13Q26 -10 44 0Q0 -8 -50 0Z', '#8fb3bf') + eye(-35, -2, 5) + smile(-43, 6, 6)
def ratfish(): return (ln('M28 2Q52 6 86 -4', '#8c97a6', 6) + p('M-14 -20L-10 -48Q8 -36 10 -16ZM14 -14Q34 -22 48 -2L20 4Z', '#8c97a6') + p('M-54 4Q-52 -26 -20 -26Q14 -22 46 2Q10 22 -20 24Q-50 24 -54 4Z', '#b3bdc8') + p('M-16 6Q-6 44 24 42Q20 16 0 2Z', '#8c97a6') + dots([(-8, -12), (4, -9), (14, -4), (24, 0), (-2, -1)], 3, '#eef1ee') + c(-34, -7, 9, '#a9d6c4') + c(-34, -7, 5.4, INK) + c(-36, -9, 1.8, '#fff') + smile(-46, 10, 9))
def shark(col='#8d989c', dark='#727d82', belly='#dfe4df'): return (p('M50 0Q58 -30 76 -36Q70 -6 72 22Q58 16 50 0Z', dark) + p('M-10 -22Q0 -50 18 -50Q16 -30 26 -16Z', dark) + p('M-62 0Q-44 -28 -8 -26Q30 -20 56 0Q30 18 -8 22Q-48 24 -62 0Z', col) + p('M-61 2Q-10 14 56 0Q30 18 -8 22Q-48 24 -61 2Z', belly) + p('M-12 12Q-8 38 14 42Q14 22 8 10Z', dark) + ln('M-16 -10q4 7 0 14M-8 -10q4 7 0 14M0 -10q4 7 0 14', dark, 3) + eye(-38, -6, 5) + smile(-46, 9, 14))
def redfish(): return (tail(38, .8, '#c9604f') + p('M-28 -22L-24 -42L-14 -32L-6 -44L2 -32L12 -42L18 -28L32 -24L34 -8ZM-2 24Q10 38 24 28L26 12Z', '#c9604f') + p('M-50 6Q-42 -28 -8 -28Q28 -22 44 0Q28 22 -8 26Q-42 28 -50 6Z', '#e0806a') + p('M-50 8Q-12 18 44 0Q28 22 -8 26Q-42 28 -50 8Z', '#f3c9b8') + p('M-12 4Q8 0 12 16Q-2 24 -12 14Z', '#c9604f') + c(-31, -8, 9.5, '#f6e6b9') + c(-31, -8, 6, INK) + c(-33, -10, 1.9, '#fff') + smile(-42, 10, 10))
def sunfish(): return (p('M-6 -36Q8 -76 26 -72Q30 -50 26 -26ZM-6 36Q8 76 26 72Q30 50 26 26Z', '#7f93a3') + p('M30 -34Q48 -24 46 0Q48 24 30 34Z', '#7f93a3') + ''.join(c(43, y, 7, '#7f93a3') for y in (-20, -7, 7, 20)) + p('M-46 0Q-38 -42 6 -42Q36 -38 36 0Q36 38 6 42Q-38 42 -46 0Z', '#a7b8c3') + p('M-44 10Q-10 26 32 18Q26 40 6 42Q-34 42 -44 10Z', '#dbe3e4') + p('M0 -4Q16 -14 20 0Q16 12 2 8Z', '#7f93a3') + dots([(-4, -28), (10, -26), (20, -16), (4, -16)], 3, '#dbe3e4') + eye(-26, -7, 6) + el(-44, 3, 4, 5, '#6d8090'))
def oarfish(): return (''.join(ln(f'M-52 -12Q{x} {y} {x2} {y2}', '#d9674f', 4) + c(x2, y2, 4, '#e88d76') for x, y, x2, y2 in ((-58, -30, -48, -44), (-50, -26, -34, -40), (-46, -22, -22, -34))) + ln('M-46 -8Q-28 -24 -8 -10T32 -8T78 -8', '#d9674f', 7) + p('M-66 4Q-60 -16 -44 -14Q-26 -22 -8 -6Q12 8 30 -6Q52 -18 84 -6Q56 -2 36 12Q10 24 -12 10Q-28 2 -44 12Q-62 16 -66 4Z', '#c3d2da') + dots([(-28, -4), (-12, 3), (4, 9), (20, 8), (36, 0), (52, -5)], 3, '#7f97a5') + ln('M-44 10Q-40 26 -30 36', '#d9674f', 3) + c(-29, 38, 4, '#e88d76') + eye(-50, -2, 5) + smile(-59, 6, 7))
def coelacanth(): return (p('M36 -14Q62 -26 66 0Q62 26 36 14ZM62 -7L76 0L62 7Z', '#8da3bd') + p('M-20 -22Q-12 -46 4 -42Q8 -28 6 -20ZM16 -18Q30 -38 40 -26Q38 -14 30 -8Z', '#8da3bd') + p('M-54 4Q-44 -26 -8 -26Q28 -22 48 0Q28 22 -8 25Q-46 28 -54 4Z', '#7089a8') + p('M-22 16Q-26 40 -10 46Q2 36 -4 18ZM12 16Q14 36 28 36Q34 22 26 10Z', '#8da3bd') + ''.join(p(f'M{x} {y}q6 -6 12 0q-4 8 -12 0Z', '#c9d6df') for x, y in ((-16, -12), (2, -14), (20, -8), (-8, 2), (10, 0), (28, 2), (-20, 12), (2, 12), (18, 10))) + eye(-36, -6, 5.6) + smile(-44, 8, 12))
def hammerhead(): return (p('M48 0Q58 -28 76 -32Q68 -4 70 20Q58 14 48 0Z', '#7389a0') + p('M-4 -18Q8 -48 24 -46Q20 -28 30 -12Z', '#7389a0') + p('M-52 0Q-30 -22 -2 -20Q32 -16 54 0Q32 15 -2 18Q-30 20 -52 0Z', '#93a7ba') + p('M-46 4Q0 14 54 0Q32 15 -2 18Q-30 20 -46 4Z', '#dde4e6') + p('M-10 10Q-4 36 18 38Q14 20 8 8Z', '#7389a0') + p('M-62 -38Q-46 -44 -42 -30L-34 -2L-42 28Q-46 42 -62 36Q-68 30 -62 18Q-56 0 -62 -20Q-68 -32 -62 -38Z', '#93a7ba') + eye(-56, -30, 4.6) + eye(-56, 28, 4.6) + ln('M-20 -8q4 7 0 14M-12 -8q4 7 0 14', '#7389a0', 3) + ln('M-50 -5q-5 6 0 12', INK, 2.4))
def whaleshark(): return (p('M56 0Q66 -34 84 -38Q78 -4 80 24Q66 18 56 0Z', '#83a2bb') + p('M14 -20Q24 -44 40 -42Q38 -26 44 -10Z', '#83a2bb') + p('M-66 0Q-66 -24 -36 -27Q24 -28 62 0Q24 24 -36 25Q-66 24 -66 0Z', '#6f91ad') + p('M-66 6Q-10 18 62 0Q24 24 -36 25Q-62 24 -66 6Z', '#e6ecea') + p('M-20 14Q-16 42 8 44Q8 24 0 12Z', '#83a2bb') + dots([(-26, -16), (-10, -18), (6, -18), (22, -13), (-18, -5), (-2, -6), (14, -5), (30, -4), (46, -3)], 3.4, '#dcebf1') + eye(-52, -5, 4.6) + ln('M-66 7Q-54 12 -42 9', INK, 2.6))
def hatchet(): return (tail(30, .6, '#7f94a6') + p('M-2 -24L10 -38L18 -20Z', '#7f94a6') + p('M-42 -6Q-30 -30 -2 -28Q24 -22 34 -4Q24 4 16 12Q10 38 -12 40Q-40 34 -42 -6Z', '#b9cbd6') + p('M-40 6Q-14 16 16 12Q10 38 -12 40Q-36 34 -40 6Z', '#dfe8ea') + c(-24, -10, 9.5, '#f5efcf') + c(-24, -12, 6, INK) + c(-26, -14, 1.9, '#fff') + ln('M-41 2Q-34 8 -30 4', INK, 2.6))
def gulper(): return (ln('M-6 -8Q26 -30 44 -4T84 0', '#4a4a68', 11) + p('M-60 -22Q-30 -34 -4 -18Q12 -6 8 4Q0 40 -28 40Q-52 38 -62 -8Z', '#5d5d80') + p('M-60 -14Q-30 -14 0 -2Q-6 32 -28 33Q-48 30 -60 -14Z', '#c98a94') + p('M-60 -22Q-30 -34 -4 -18Q6 -10 4 -2Q-30 -16 -62 -12Z', '#6d6d92') + eye(-46, -20, 4))
def barreleye(): return (tail(38, .7, '#93a3b3') + p('M0 -20L12 -34L22 -16ZM-6 20Q8 44 26 34L16 14Z', '#93a3b3') + p('M-50 8Q-46 -10 -20 -20Q20 -24 42 0Q24 22 -12 24Q-46 26 -50 8Z', '#7a8c9f') + p('M-50 4Q-50 -30 -22 -33Q2 -32 8 -14Q-14 -10 -24 6Q-38 10 -50 4Z', '#cfe6ea', 'opacity=".72"') + ''.join(rr(x, -22, 11, 18, 5, '#5fae86') + c(x + 5.5, -21, 5, '#a9e0b6') + c(x + 5.5, -21, 2.6, INK) for x in (-36, -20)) + c(-46, 9, 2.6, INK) + smile(-42, 16, 8))


CAST = {
    # 이름, 그림, 움직임, 매달리는 모습(입의 자리: 물고기는 왼쪽 끝, 서 있는 친구는 위쪽), 빛
    'clown': ('흰동가리', clown(), 'hide', [-40, 0]), 'tang': ('남양쥐돔', tang(), 'swim', [-42, 0]), 'seahorse': ('해마', seahorse(), 'bob', [0, -50]), 'turtle': ('바다거북', seaturtle(), 'slow', [-64, 0]),
    'octopus': ('문어', octopus(), 'dart', [0, -44]), 'crab': ('꽃게', crab(), 'floor', [0, -36]), 'puffer': ('복어', puffer(), 'puff', [-36, 0]), 'ray': ('가오리', ray(), 'slow', [-40, 0]), 'shrimp': ('새우', shrimp(), 'floor', [-44, -6]),
    'jelly': ('해파리', jelly(), 'bob', [0, -42]), 'squid': ('오징어', squid(), 'dart', [-56, 0]), 'cod': ('대구', cod(), 'swim', [-54, 2]), 'salmon': ('연어', cod('#d99b86', '#bd7c69', '#efd5c6'), 'swim', [-54, 2]),
    'narwhal': ('일각고래', narwhal(), 'slow', [-52, 0]), 'flatfish': ('가자미', flatfish(), 'floor', [-48, 0]), 'seastar': ('불가사리', seastar(), 'floor', [0, -42]), 'eel': ('곰치', eel(), 'hide', [-56, 0]),
    'dumbo': ('덤보문어', dumbo(), 'bob', [0, -42]), 'angler': ('초롱아귀', angler(), 'slow', [-44, 0], glow(-50, -44, 8, '#f3dc8c')), 'lantern': ('샛비늘치', lantern(), 'swim', [-44, 0], ''.join(glow(x, 12 - abs(x) * .1, 3.4, '#bfe6e2') for x in (-14, 0, 14))),
    'lampjelly': ('빛나는 해파리', lampjelly(), 'bob', [0, -42], c(0, -14, 52, '#cdb9ee', 'opacity=".2"') + ''.join(glow(x, y, 3.2, '#e4d6fb') for x, y in ((-22, -4), (22, -4), (0, -32)))),
    # 더 다양한 물고기
    'butterfly': ('나비고기', butterfly_fish(), 'swim', [-46, 4]), 'moorish': ('깃대돔', moorish(), 'slow', [-50, 6]), 'lionfish': ('쏠배감펭', lionfish(), 'slow', [-46, 2]), 'parrotfish': ('파랑비늘돔', parrotfish(), 'swim', [-52, 4]),
    'boxfish': ('거북복', boxfish(), 'swim', [-46, 7]), 'flyingfish': ('날치', flyingfish(), 'swim', [-54, 2]), 'seabream': ('참돔', seabream(), 'swim', [-52, 6]), 'marlin': ('청새치', marlin(), 'swim', [-56, 0]),
    'mackerel': ('고등어', mackerel(), 'swim', [-54, 2]), 'pollock': ('명태', pollock(), 'swim', [-58, 2]), 'lumpfish': ('뚝지', lumpfish(), 'slow', [-44, 6]), 'beluga': ('흰고래', beluga(), 'slow', [-54, 6]),
    'smelt': ('빙어', smelt(), 'swim', [-50, 2]), 'ratfish': ('은상어', ratfish(), 'slow', [-54, 4]), 'shark': ('상어', shark(), 'slow', [-62, 0]), 'redfish': ('불볼락', redfish(), 'swim', [-50, 6]),
    'sunfish': ('개복치', sunfish(), 'slow', [-46, 2]), 'oarfish': ('산갈치', oarfish(), 'slow', [-66, 4]), 'coelacanth': ('실러캔스', coelacanth(), 'slow', [-54, 4]), 'hammerhead': ('귀상어', hammerhead(), 'swim', [-60, 0]),
    'whaleshark': ('고래상어', whaleshark(), 'slow', [-66, 2]), 'hatchet': ('도끼고기', hatchet(), 'swim', [-42, 0], ''.join(glow(x, y, 2.8, '#bfe6f2') for x, y in ((-30, 24), (-18, 32), (-5, 31)))), 'gulper': ('펠리컨장어', gulper(), 'slow', [-60, -14], glow(86, 0, 4.5, '#f0b9c4')), 'barreleye': ('통안어', barreleye(), 'slow', [-50, 8]),
}

# 크기: 실제 비율 그대로가 아니라 큰 종류와 작은 종류가 눈에 띄게 다른 만큼. 가장 작아도 아이가 알아보고 잡을 수 있게 44px은 넘긴다
SIZE = dict(whaleshark=1.75, shark=1.5, beluga=1.5, oarfish=1.5, narwhal=1.45, hammerhead=1.4, sunfish=1.35, marlin=1.35, ray=1.3, coelacanth=1.25, turtle=1.2, eel=1.15, cod=1.1, salmon=1.05,
            octopus=1.05, gulper=1, squid=1, seabream=1, ratfish=1, parrotfish=1, pollock=.95, jelly=.9, lampjelly=.9, angler=.9, flatfish=.9, lionfish=.85, crab=.8, puffer=.8, moorish=.8, mackerel=.8, lumpfish=.8, flyingfish=.8, redfish=.8,
            tang=.72, boxfish=.7, dumbo=.7, butterfly=.66, seahorse=.65, seastar=.65, barreleye=.65, smelt=.75, lantern=.62, hatchet=.62, clown=.6, shrimp=.6)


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
    'coral': dict(sky='#cfe0df', far='#a9c6b4', water=['#9fd0d2', '#6fb0bc', '#4c8fa3'], back='#5b9aa8', floor='#dccaa0', light='#e9dcb9', captain=cat(), hull=['#b5705f', '#8f5548', '#efe6d2'], cast=['clown', 'tang', 'seahorse', 'turtle', 'octopus', 'crab', 'puffer', 'ray', 'shrimp', 'jelly', 'seastar', 'squid', 'butterfly', 'moorish', 'lionfish', 'parrotfish', 'boxfish', 'flyingfish', 'seabream', 'marlin'],
                  den={'clown': anemone('#c78f9e', '#ecc7c0')}, reef=[fan('#cf8577', '#e0a596'), brain('#d9a86c', '#b98849'), tubes('#a58cb5', '#7d668f'), fan('#d9a35f', '#e9c384'), rock('#7c9a94', '#96b1a9')], kelp=[kelp('#7fa878', '#5f8a62', h) for h in (150, 210)]),
    'ice': dict(sky='#d9e4ea', far='#f1f5f5', water=['#b4d5e0', '#83b0c7', '#5b8cab'], back='#6d9cb8', floor='#c3cdd0', light='#dfe6e6', captain=penguin(), hull=['#6f8ea6', '#547188', '#f1efe4'], cast=['cod', 'salmon', 'narwhal', 'flatfish', 'seastar', 'squid', 'jelly', 'crab', 'eel', 'ray', 'shrimp', 'octopus', 'mackerel', 'pollock', 'lumpfish', 'beluga', 'smelt', 'ratfish', 'shark', 'redfish'],
                den={'eel': cave('#7d93a3', '#9bb0bd', '#46596a')}, reef=[crystal('#9cc3d6', '#c3dfe8'), rock('#7d93a3', '#9bb0bd'), brain('#b9a9c4', '#9484a3'), crystal('#a9cbdc', '#d3e8ee')], kelp=[kelp('#7f9f93', '#5f8276', h) for h in (130, 180)]),
    'deep': dict(sky='#b9c3d3', far='#8b9ab0', water=['#6f93ad', '#3f6283', '#2b4463'], back='#36547a', floor='#6c7490', light='#8089a6', captain=bear(), hull=['#8a7462', '#6b5847', '#eadfc6'], cast=['angler', 'lantern', 'lampjelly', 'dumbo', 'squid', 'eel', 'shrimp', 'octopus', 'ray', 'seastar', 'crab', 'flatfish', 'sunfish', 'oarfish', 'coelacanth', 'hammerhead', 'whaleshark', 'hatchet', 'gulper', 'barreleye'],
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
    cast={k: dict(name=v[0], art=v[1], move=v[2], mouth=v[3], size=SIZE[k], glow=v[4] if len(v) > 4 else '') for k, v in CAST.items()},
    seas={k: dict(wide=sea(k, W, H, 176, 612), tall=sea(k, H, W, 292, 962), captain=d['captain'], boat=boat_big(d), den=d['den'], reef=d['reef'], kelp=d['kelp'], cast=d['cast'], water=d['water'][0]) for k, d in SEAS.items()},
    hook=HOOK, tub=TUB, splash=SPLASH)
