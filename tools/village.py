"""마을 그림 부품: 집과 바구니"""
from parts import *  # noqa: F403
from friends import *  # noqa: F403

def house(x,y,k,wall,roof,shape=0):
    rf=['M-62 -76L0 -128L62 -76Z','M-60 -76L-42 -116H42L60 -76Z'][shape]
    return g(rr(-50,-78,100,78,3,wall)+(rr(24,-124,14,34,2,'#8a7462'))+p(rf,roof)+rr(-13,-38,26,38,4,'#7f6a59')+rr(-40,-62,20,20,3,'#9fb7bb')+rr(20,-62,20,20,3,'#9fb7bb')+ln('M-30 -62v20M30 -62v20',wall,2.5)+rr(-43,-41,26,8,2,'#a57f63')+c(-36,-45,4,'#c5838a')+c(-28,-46,4,'#dcb45f')+c(-21,-45,4,'#c5838a'),x,y,k)

def basket(x,y,it): return g(''.join(g(it(),-16+i*16,-24,.38) for i in range(3))+p('M-32 -20H32L24 6H-24Z','#c2a274')+ln('M-30 -10H30M-14 -20l3 26M14 -20l-3 26','#a58557',3),x,y)
