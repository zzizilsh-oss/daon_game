"""풍경마다 물건이 놓일 자리. 눈으로 보고 하나씩 고른 것이다(장면 좌표 2496x1664).

이름.txt의 한 줄은 자리의 종류와 자리들이다.
  s x,y ...            선반, 탁자, 바닥 위에 세워 둔다. (x, y)는 물건 밑의 가운데
  l x,y ...            평평한 곳에 눕혀 둔다. (x, y)는 물건의 가운데 (h, p, w, a도 같다)
  h x,y ...            고리나 줄, 난간에 건다. (x, y)는 물건의 맨 위
  n x,y ...            아무것도 없는 벽에 못을 박고 건다
  p x,y ...            바구니, 상자, 더미 속. 앞에 `테두리: `가 있으면 그 꺾은선 아래는 가려진다. 테두리는 x,y를 /로 잇는다
  w x,y ... / a x,y .. 물속, 하늘
  b x,y<X,Y ...        앞 물건 뒤에 세워 둔다. (X, Y)는 그 앞 물건의 한 점(dense_masks.py가 찾은 윤곽)
자리 뒤에 !1.2는 크기, *.7은 밝기를 곱한다. #부터는 설명이다."""
import pathlib, re

# 물건마다 놓일 수 있는 모습. hides.py의 차례대로
POSES = {n: v.split() for n, v in dict(
    shop='lp lp lp sp lp sp p lh ph s h sp p hp lp sp sp lp lp lp',
    undersea='sp sp w sp slp w w w wp w w w s sp shl phl sp spw lh lph',
    camp='lp lp lp slh s ph lh ph a sl s slp lp slp lp sph sph sl s s',
    green='s s slh sp lp a a sp lph ph s lp lp lp lp slp lp slp sp lph',
    market='lpw sa lp p lp sp shp slp s lp slh ph lp sh lp slp lp sp slp s',
    clock='lhp sp lp sp lph slh s sa slp s lp s lp sl sh ph s slp s lp',
    winter='lph s ha h phl lh lph lp hlp hlp ph lp lp sp sp s s sp hl lp',
    library='lp lp lph ls s s slp lh lp slp sp lp sh s s s slp s lap sp',
    balloon='a a a a a a a lp lph lpa sp lpa lp sp sp s hlp sp ps lp',
    toys='sl s s lph lp s lphs ls lp sp hl s sp slp slp sp sp s sp s',
    sheep='s sh lhp s slh s s s s s lp lph lph s sp sh slp slh lp s',
    night='hlp hs pla h sl hsp lp lps lp ah lp lp hlp slpa h s sph sp lp slp',
    museum='s shl s s s slhp slh lp slp s s sp lph lph sl lph s s s slp',
    jungle='s s sl s h s s s sw sw s s s ph hslp s s sl s slp',
    bakery='sp s lp lp lp lph lph s s slp s s s hlp s lph lp s s slp',
    harbor='slwh lwp hl sw sw sw lph hlp lp s wsh s sw lp slh hlw ls sph hl slp',
    train='lp ph sh lp sp slh slp sp s s lps s lph s s s ph s s sh',
    windmill='ah a a a ah sa ha lp lph lps sp pl as sa slph lp a lp as sh',
    space='sp ah ah s ah s lp s lph s s slph s sh s lp lhp sa s sp',
    desert='sp sp sl hsp sa sp shp s lp sp ph lp lp sh hlp lp lp lph sp slp',
    glass='a sa sw hlp shlp h s slh lp sa hlp s s lsh hlp slp s sl lps s',
    post='s s slp lp slp s hlp h lp lph sp sa slp hlps lph s hlp sp lph sp',
    mill='s sw sw lph s s lph saw s ph s lph slh s lp sa wl s s s',
    music='sh lp shp sp slh slp slp s h hlp lp hs h sh sp s lph lph lphs sp',
    ship='s lph lph wa w w slp sp lph w sw slp lh hlp slp hl lps lp hlp lph',
    herbs='hlp lp sp sp lph lp lphs s slph slph lp slp slp lps lps hlp hlp s s hlp',
    spa='swp sp slpw lph h hl s lph sph sl lp sp w sw pls slph sl sp slh slp',
    toymaker='sp sp s sp s sp s s s sp sp s s s s sp sp sp sp shl',
    canal='a s s s s s lp lp slp sp sa slp lph slhp lp slp sh sph s s',
    pottery='lp sp sp slhp lph p lph s sp s slp lp lp lps lph lph lps slp lp s').items()}


def load(name):
    """자리마다 dict(way, x, y, k=크기, light=밝기, rim=가려지는 선, front=앞 물건의 점들)"""
    out = []
    for line in (pathlib.Path(__file__).parent / f'{name}.txt').read_text().splitlines():
        line = line.split('#')[0].strip()
        if not line: continue
        way, rest = line.split(' ', 1); rim = None
        if ':' in rest: rim, rest = rest.split(':'); rim = [tuple(map(int, p.split(','))) for p in rim.strip().split('/')]
        for word in rest.split():
            k, light = re.search(r'!([\d.]+)', word), re.search(r'\*([\d.]+)', word); at, *front = re.split(r'[!*]', word)[0].split('<')
            x, y = map(int, at.split(',')); out.append(dict(way=way, x=x, y=y, k=float(k[1]) if k else 1, light=float(light[1]) if light else None, rim=rim, front=[tuple(map(int, f.split(','))) for f in front]))
    return out
