"""그림 부품: 모든 그림을 SVG 문자열로 만든다. 단위는 1133x744 무대 좌표."""
import math, random
W, H = 1133, 744

INK='#33413f'
def el(cx,cy,rx,ry,f,x=''): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{f}" {x}/>'
def c(cx,cy,r,f,x=''): return el(cx,cy,r,r,f,x)
def p(d,f='none',x=''): return f'<path d="{d}" fill="{f}" {x}/>'
def ln(d,s,w,x=''): return p(d,'none',f'stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {x}')
def rr(x,y,w,h,r,f,e=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" {e}/>'
def g(s,x=0,y=0,k=1,rot=0,e=''): return f'<g transform="translate({x} {y}) rotate({rot}) scale({k})" {e}>{s}</g>'
def t(x,y,s,size,f,a='middle'): return f'<text x="{x}" y="{y}" font-size="{size}" fill="{f}" text-anchor="{a}">{s}</text>'
def eyes(dx,y,sl,r=4.5,col=INK):
    if sl: return ''.join(ln(f'M{s*dx-7} {y}q7 6 14 0',col,3) for s in(-1,1))
    return c(-dx,y,r,col)+c(dx,y,r,col)
# --- 동물: 원점은 발밑 중앙, 높이 약 120
def rabbit(sl=0):
    b,d,i='#e6dccd','#cdbfab','#d9a99a'
    return (el(-17,-122,12,34,b,'transform="rotate(-8 -17 -122)"')+el(17,-122,12,34,b,'transform="rotate(8 17 -122)"')
      +el(-17,-120,5,23,i,'transform="rotate(-8 -17 -120)"')+el(17,-120,5,23,i,'transform="rotate(8 17 -120)"')
      +el(0,-28,38,31,b)+el(-20,-4,16,8,d)+el(20,-4,16,8,d)+el(0,-70,37,32,b)+eyes(15,-73,sl)+el(0,-62,5,3.6,i)
      +ln('M0 -58v4M0 -54q-5 5 -9 1M0 -54q5 5 9 1',INK,2.2))
def bear(sl=0):
    b,d,m='#a98467','#8d6b52','#d8c0a6'
    return (c(-31,-104,14,b)+c(31,-104,14,b)+c(-31,-104,7,d)+c(31,-104,7,d)+el(0,-32,48,36,b)+el(0,-26,27,24,m)
      +el(-27,-4,19,9,d)+el(27,-4,19,9,d)+el(0,-80,43,37,b)+el(0,-69,19,14,m)+eyes(18,-86,sl)+el(0,-75,7,5,INK)+ln('M-6 -65q6 5 12 0',INK,2.4))
def hedgehog(sl=0):
    s,sp,f='#8a7566','#6f5c50','#e2cdb2'
    pts=[]
    for k in range(27):
        a=math.radians(172+ k*(196/26)); r=60 if k%2 else 50
        pts.append(f'{math.cos(a)*r*1.12+4:.1f} {-38+math.sin(a)*r:.1f}')
    body='M'+'L'.join(pts)+'L58 -6Q0 4 -50 -6Z'
    q=''.join(ln(f'M{x} {y}l5 -9',sp,3) for x,y in[(0,-70),(22,-78),(18,-52),(40,-60),(42,-34),(24,-28),(0,-46)])
    return p(body,s,f'stroke="{s}" stroke-width="6" stroke-linejoin="round"')+q+p('M-14 -58Q-44 -60 -70 -30Q-74 -22 -64 -18Q-40 -2 -10 -8Z',f)+c(-70,-27,6,INK)+(ln('M-46 -36q6 5 12 0',INK,3) if sl else c(-40,-37,4.5,INK))+el(-28,-4,11,6,sp)+el(28,-4,11,6,sp)
def owl(sl=0):
    b,d,m='#8f8a7d','#736e63','#ddd3bf'
    return (p('M-38 -96L-30 -72L30 -72L38 -96Q20 -92 0 -92Q-20 -92 -38 -96Z',b)+el(0,-48,41,48,b)+el(0,-34,25,29,m)+p('M-41 -52Q-54 -22 -30 -10Q-24 -34 -41 -52Z',d)+p('M41 -52Q54 -22 30 -10Q24 -34 41 -52Z',d)
      +c(-16,-70,16,m)+c(16,-70,16,m)+eyes(16,-70,sl,6)+p('M-5 -62L5 -62L0 -52Z','#c99a5b')+ln('M-10 -2v3M10 -2v3','#c99a5b',5))
def duck(k=1):
    return g(el(0,-20,36,22,'#e9dba6')+p('M-32 -26L-52 -40L-40 -12Z','#e9dba6')+el(-4,-20,18,11,'#d6c48a')+c(24,-48,18,'#e9dba6')+p('M39 -52Q56 -48 57 -43Q48 -38 38 -41Z','#cf9562')+c(29,-52,3,INK),k=k)
def tree(x,y,k,a,b,tr='#6f6256'):
    return g(rr(-7,-60,14,60,5,tr)+el(0,-108,46,62,a)+p('M0 -170A46 62 0 0 1 0 -46Q22 -100 0 -170Z',b),x,y,k)
def fir(x,y,k,a): return g(rr(-5,-24,10,24,3,'#5e5a50')+p('M0 -170L34 -96L20 -98L46 -48L28 -51L54 -16L-54 -16L-28 -51L-46 -48L-20 -98L-34 -96Z',a,f'stroke="{a}" stroke-width="8" stroke-linejoin="round"'),x,y,k)

def tuft(x,y,col,k=1): return g(ln('M-9 0q-1 -10 -6 -15M0 0v-20M9 0q1 -10 6 -15',col,3.5),x,y,k)


def flower(kind,h,k=1,st='#7c9270'):
    o=ln(f'M0 0Q{6 if kind%2 else -6} {-h/2} 0 {-h}',st,6)+p(f'M0 {-h*.3}Q26 {-h*.3-24} 34 {-h*.3-4}Q18 {-h*.3+8} 0 {-h*.3}Z',st)+p(f'M0 {-h*.45}Q-26 {-h*.45-22} -34 {-h*.45-2}Q-18 {-h*.45+9} 0 {-h*.45}Z',st)
    if kind==0: b=''.join(el(0,-22,11,20,'#d79c86',f'transform="rotate({a})"') for a in range(0,360,45))+c(0,0,13,'#e3c27a')
    elif kind==1: b=p('M-26 -34L-13 -20L0 -40L13 -20L26 -34Q34 14 0 16Q-34 14 -26 -34Z','#c5838a')+p('M0 -40L13 -20L26 -34Q34 14 0 16Q14 -8 0 -40Z','#b37279')
    elif kind==2: b=''.join(c(x,y,8,q) for x,y,q in[(-9,20,'#8f93b8'),(9,18,'#a3a7c7'),(-10,4,'#a3a7c7'),(9,2,'#8f93b8'),(-7,-12,'#8f93b8'),(7,-14,'#a3a7c7'),(0,-28,'#8f93b8')])
    elif kind==3: b=''.join(el(0,-18,15,17,'#ece6d6',f'transform="rotate({a})"') for a in range(0,360,72))+c(0,0,10,'#d7ab63')
    else: b=''.join(el(0,-30,10,17,'#dcb45f',f'transform="rotate({a})"') for a in range(0,360,30))+c(0,0,23,'#8a6a4c')+c(0,0,14,'#765943')
    return g(o+g(b,0,-h),k=k)
def sprout(): return ln('M0 0V-26','#7c9270',6)+p('M0 -24Q-26 -44 -30 -22Q-14 -14 0 -24Z','#8fa67f')+p('M0 -24Q26 -44 30 -22Q14 -14 0 -24Z','#8fa67f')
def seeds(kind):
    cols=['#d79c86','#c5838a','#8f93b8','#ece6d6','#dcb45f']
    return p('M-41 -50H41V44Q41 52 33 52H-33Q-41 52 -41 44Z','#f0e9d8')+p('M-41 -50H41V-34H-41Z',cols[kind] if kind!=3 else '#b9c3a0')+(rr(-33,-28,66,74,6,'#b9c3a0') if kind==3 else '')+g(flower(kind,46,1,'#7c9270' if kind!=3 else '#5f7a58'),0,42,.72)

def fish(a,b): return p('M-38 0Q-10 -30 22 -4L42 -20Q36 0 42 20L22 4Q-10 30 -38 0Z',a)+c(-20,-4,3.5,b)+ln('M-6 -13Q2 0 -6 13M6 -9Q12 0 6 9',b,2.5)
def spoon(a,b): return rr(-4,-16,8,60,4,a)+el(0,-28,14,20,a)+ln('M-5 -36Q-9 -28 -5 -20',b,2.5)
def mitten(a,b): return p('M-20 20V-12Q-20 -38 2 -38Q22 -38 22 -12V-6Q32 -20 40 -12Q42 -2 22 16V20Z',a)+rr(-24,20,50,14,6,a)+ln('M-24 20H26',b,2.5)+ln('M-10 24v7M1 24v7M12 24v7',b,2.5)
def key(a,b): return p('M0 -42A17 17 0 1 0 .1 -42ZM0 -33A8 8 0 1 1 -.1 -33Z',a,'fill-rule="evenodd"')+rr(-4,-10,8,50,3,a)+rr(2,18,14,7,2,a)+rr(2,31,11,7,2,a)
def cup(a,b): return p('M-28 -22H24V8Q22 28 0 28H-4Q-26 28 -28 8Z',a)+ln('M25 -12Q44 -14 41 2Q37 14 22 12',a,7)+ln('M-28 -14H24',b,2.5)
def umb(a,b): return p('M-42 0Q-38 -40 0 -40Q38 -40 42 0Q32 -8 21 0Q11 -8 0 0Q-11 -8 -21 0Q-32 -8 -42 0Z',a)+ln('M0 -44V32Q0 42 9 42Q17 42 17 34',a,5)+ln('M-21 0Q-18 -28 0 -40Q18 -28 21 0',b,2.5)

def fox(sl=0):
    b,d,w='#c98a5e','#a86f49','#f0e4cf'
    return (p('M30 -12Q84 -8 74 -56Q58 -40 34 -36Z',b)+p('M74 -56Q58 -46 56 -36Q66 -26 76 -36Z',w)+p('M-36 -112L-40 -72L-8 -90Z',b)+p('M36 -112L40 -72L8 -90Z',b)+p('M-32 -102L-33 -82L-18 -90Z',d)+p('M32 -102L33 -82L18 -90Z',d)
      +el(0,-30,34,32,b)+el(0,-24,18,22,w)+el(-18,-4,14,8,d)+el(18,-4,14,8,d)+p('M-42 -78Q0 -106 42 -78Q30 -46 0 -42Q-30 -46 -42 -78Z',b)+p('M-40 -74Q-16 -76 0 -56Q16 -76 40 -74Q28 -46 0 -42Q-28 -46 -40 -74Z',w)+eyes(17,-73,sl)+el(0,-49,6,4.5,INK))
def squirrel(sl=0):
    b,d,w='#a9765a','#8a5d45','#ecdcc4'
    return (p('M22 -6Q86 -10 70 -74Q60 -108 34 -96Q56 -80 42 -56Q30 -40 22 -40Z',b)+ln('M40 -18Q72 -34 58 -78',d,5)+p('M-24 -112L-26 -84L-8 -92Z',b)+p('M24 -112L26 -84L8 -92Z',b)
      +el(0,-30,31,30,b)+el(0,-25,18,21,w)+el(-15,-4,13,7,d)+el(15,-4,13,7,d)+el(0,-72,33,28,b)+el(0,-62,16,11,w)+eyes(14,-76,sl)+el(0,-67,5,3.6,INK))
# 물건
def book(a='#b98876',b='#f1eadb'): return rr(-26,-32,52,64,5,a)+rr(-18,-28,42,56,3,b)+rr(-26,-32,46,62,5,a)+ln('M-16 -32V30',b,3)+ln('M-4 -14H12M-4 -4H12',b,3)
def sock(a='#8f93b8',b='#ece6d6'): return p('M-16 -36H12V2Q34 10 34 24Q34 34 22 34H-2Q-18 32 -16 12Z',a)+rr(-18,-38,32,13,4,b)+ln('M-16 -12H12',b,5)
def candle(a='#ece6d6',b='#d9a24f'): return rr(-10,-14,20,46,3,a)+p('M0 -42Q-11 -26 0 -18Q11 -26 0 -42Z',b)+rr(-22,28,44,8,4,'#8a7462')
def hat(a='#7f9ba3',b='#dcb45f'): return el(0,20,42,10,a)+p('M-24 20Q-24 -28 0 -28Q24 -28 24 20Z',a)+p('M-25 8H25V17H-25Z',b)
def carrot(): return p('M-14 -16Q0 -26 14 -16L0 40Z','#cf8a56')+ln('M0 -20l-12 -16M0 -20v-20M0 -20l12 -16','#6f8a5c',6)
def bell(a='#d2aa5c',b='#a5803a'): return p('M-28 20Q-20 12 -20 -8Q-20 -30 0 -30Q20 -30 20 -8Q20 12 28 20Z',a)+c(0,26,7,b)+ln('M-27 20H27',b,4)+c(0,-33,5,b)
def apple(): return p('M0 -14Q-30 -28 -30 4Q-28 34 -8 32Q0 28 8 32Q28 34 30 4Q30 -28 0 -14Z','#bd6b62')+ln('M0 -14Q0 -26 6 -34','#7b695b',5)+p('M6 -24Q20 -40 30 -28Q20 -18 6 -24Z','#7c9270')
def acorn(): return p('M-18 -4Q-18 24 0 34Q18 24 18 -4Z','#b98d58')+p('M-24 -4Q-24 -26 0 -26Q24 -26 24 -4Z','#84664a')+ln('M0 -26V-36','#84664a',5)
def honey(): return rr(-24,-18,48,46,14,'#d2a24d')+rr(-22,-30,44,14,6,'#a57f3a')
def mush(): return rr(-9,-4,18,34,7,'#ece0c8')+p('M-32 0Q-28 -34 0 -34Q28 -34 32 0Z','#b9756a')+c(-12,-14,5,'#f1e6d4')+c(9,-20,5,'#f1e6d4')+c(16,-7,3.5,'#f1e6d4')
def berry(): return c(-12,8,13,'#7f7fae')+c(12,8,13,'#7f7fae')+c(0,-10,13,'#9292bd')+ln('M0 -22V-34','#6f8a5c',4)+p('M0 -30Q18 -42 24 -28Q12 -22 0 -30Z','#7c9270')

