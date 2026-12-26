"""그림 그리기: 세 가지 그리기, 지우개와 되돌리기, 선을 벗어나 칠하기, 돌리기, 살아 움직이기"""
import io

import pytest
from PIL import Image
from play import *


def begin(pg, mode, kind='animal', **kw): configure(pg, **kw); fast(pg); enter(pg, 'draw', mode=mode, kind=kind); ready(pg)
def crayon(pg, i): tap(pg, *ask(pg, f"return at(L.querySelector('[data-crayon=\"{i}\"]'))"))
def alive(pg): until(pg, '() => {' + LAYER + "return L && L.querySelectorAll('[data-alive]').length > 0}")


@pytest.mark.parametrize('side', ['wide', 'tall'])
@pytest.mark.parametrize('mode,help', [('free', 1), ('copy', 0), ('copy', 1), ('copy', 2), ('paint', 1)])
def test_every_way_of_drawing_to_the_end(page, mode, help, side):
    if side == 'tall': turn(page)
    begin(page, mode, draw=help)
    for i in range(2):
        ready(page); mark_done(page); draw(page); alive(page)
        until(page, '() => {' + LAYER + "return !L || L.id !== 'done'}")
    until(page, "document.getElementById('stage').dataset.scene === 'home'")


PAPER_FITS = '''async () => {
  const { ART } = await import('./js/art.js'), { put } = await import('./js/core.js'), stage = document.getElementById('stage');
  const all = Object.keys(ART.draw.models);
  const box = (g) => { const q = [...g.querySelectorAll('path,rect,ellipse,circle')].map((n) => { const b = n.getBBox(), m = g.getScreenCTM().inverse().multiply(n.getScreenCTM()), p = [[b.x, b.y], [b.x + b.width, b.y], [b.x, b.y + b.height], [b.x + b.width, b.y + b.height]].map(([x, y]) => [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f]); return [Math.min(...p.map((c) => c[0])), Math.min(...p.map((c) => c[1])), Math.max(...p.map((c) => c[0])), Math.max(...p.map((c) => c[1]))]; }); return q.sort((a, b) => a[0] - b[0] || a[1] - b[1]); };
  const papers = [...document.querySelectorAll('[data-role=paper]')].flatMap(box).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const gaps = all.map((n) => { const g = put(stage, ART.draw.models[n].art); g.querySelectorAll('[fill=none]').forEach((e) => e.remove()); const q = box(g); g.remove(); return q.length !== papers.length ? 999 : Math.max(...q.map((b, i) => Math.max(...b.map((v, j) => Math.abs(v - papers[i][j]))))); });
  return Math.min(...gaps);
}'''


@pytest.mark.parametrize('side', ['wide', 'tall'])
@pytest.mark.parametrize('mode', ['copy', 'paint'])
@pytest.mark.parametrize('kind', KINDS)
def test_every_friend_and_scene_comes_alive(page, kind, mode, side):
    """모든 보기 그림과 색칠 장면을 가로와 세로에서 깨워 본다"""
    n = page.evaluate("async ([k, m]) => (await import('./js/art.js')).ART.draw.kinds[k][m].length", [kind, mode])
    assert n == dict(copy=dict(dino=7, number=10, letter=24, animal=11), paint=dict(dino=6, number=10, letter=16, animal=12))[mode][kind]
    if side == 'tall': turn(page)
    for _ in range(-(-n // 2)):
        begin(page, mode, kind)
        for i in range(2):
            ready(page); mark_done(page); at = paper(page)
            stroke(page, [at(.1, .5), at(.5, .52), at(.9, .5)], 1); stroke(page, [at(.5, .1), at(.52, .9)], 1); tap(page, *role(page, 'done')); alive(page)
            assert ask(page, "return L.querySelectorAll('[data-alive]').length") >= (1 if mode == 'copy' else 5)
            if mode == 'copy': assert page.evaluate(PAPER_FITS) < 0.5  # 뒤에 깐 흰 종이가 그림과 꼭 맞는다
            if i == 0: until(page, '() => {' + LAYER + "return L && L.id !== 'done'}")
    assert page.evaluate("([k, m]) => JSON.parse(localStorage.getItem('calm-play-theme'))[`draw-${m === 'copy' ? 'model' : 'scene'}-${k}`].length", [kind, mode]) == n % 2 * (n - 1)  # 한 번씩 모두 나왔다


@pytest.mark.parametrize('side', ['wide', 'tall'])
def test_finished_picture_can_be_opened_while_painting(page, side):
    if side == 'tall': turn(page)
    begin(page, 'paint'); at = paper(page); stroke(page, [at(.3, .3), at(.6, .6)], 1)
    tap(page, *role(page, 'peek')); assert ask(page, "return Boolean(L.querySelector('[data-role=big]'))")
    page.wait_for_timeout(100); tap(page, *at(.5, .5)); assert ask(page, "return !L.querySelector('[data-role=big]')") and lines_drawn(page) == 1  # 접을 때 누른 것은 칠이 되지 않는다
    stroke(page, [at(.2, .7), at(.6, .8)], 1); assert lines_drawn(page) == 2


def test_empty_paper_is_not_finished(page):
    begin(page, 'free'); tap(page, *role(page, 'done')); page.wait_for_timeout(300)
    assert not ask(page, "return Boolean(L.querySelector('[data-role=next]'))")


def test_eraser_cuts_only_what_it_touches_and_can_be_undone(page):
    begin(page, 'free'); at = paper(page)
    stroke(page, [at(x / 20, .5) for x in range(2, 19)], 1); stroke(page, [at(x / 20, .2) for x in range(2, 19)], 1)
    assert lines_drawn(page) == 2
    tap(page, *role(page, 'eraser')); stroke(page, [at(.5, .4), at(.5, .6)], 1)
    assert lines_drawn(page) == 3  # 가운데가 지워져 두 조각이 되고, 위의 선은 그대로다
    tap(page, *at(.5, .85)); assert lines_drawn(page) == 3
    tap(page, *role(page, 'undo')); assert lines_drawn(page) == 2
    crayon(page, 0); stroke(page, [at(.3, .7), at(.4, .8)], 1); assert lines_drawn(page) == 3  # 크레용을 고르면 다시 그린다
    for _ in range(5): tap(page, *role(page, 'undo'))
    assert lines_drawn(page) == 0


def test_line_stops_at_the_edge_of_the_paper(page):
    begin(page, 'free'); at = paper(page)
    stroke(page, [at(.8, .5), at(.97, .5), at(1.03, .5), at(1.03, .6), at(.97, .6), at(.8, .6)], 1)
    assert lines_drawn(page) == 2
    ends = ask(page, "const w = L.sheet().w; return [...L.querySelectorAll('[data-role=sheet] g > path')].filter(p => /^#(?!fff$)/.test(p.getAttribute('stroke'))).map(p => { const n = p.getTotalLength(), a = p.getPointAtLength(0).x, b = p.getPointAtLength(n).x; return w - Math.max(a, b) })")
    assert len(ends) == 2 and max(ends) < 1  # 종이 끝까지 빈틈없이 닿는다


@pytest.mark.parametrize('side', ['wide', 'tall'])
def test_paint_goes_wherever_the_finger_goes(page, side):
    """선 하나를 위에서 아래까지 그으면 칸의 경계를 넘어 모두 칠해지고, 살아나도 그대로다"""
    if side == 'tall': turn(page)
    pixel = lambda pg, x, y: Image.open(io.BytesIO(pg.screenshot(clip=dict(x=x, y=y, width=1, height=1)))).convert('RGB').getpixel((0, 0))
    red = lambda q: q[0] - q[2] > 50
    begin(page, 'paint'); at = paper(page); crayon(page, 0); fast(page, 1)
    line = [at(.5, v / 20) for v in range(1, 20)]
    stroke(page, [at(.5, .02), at(.5, .5), at(.5, .98)], 1)
    assert lines_drawn(page) == 1
    seen = [pixel(page, *p) for p in line]; ink = lambda q: max(q) < 115  # 밑그림의 선은 칠한 위에 그대로 보인다. 농장 그림은 네 군데를 지난다
    assert sum(red(q) for q in seen) >= 14 and sum(red(q) or ink(q) for q in seen) >= 17  # 처음부터 칠해 둔 것이 지나는 자리는 두 곳까지 뺀다
    tap(page, *role(page, 'done')); alive(page)
    painted = ask(page, "return [...L.querySelectorAll('[data-role=sheet] g[clip-path*=cell]')].filter(g => g.querySelector('path')).length")
    assert painted >= 2
    page.wait_for_timeout(100); at = paper(page)
    assert sum(red(pixel(page, *at(.5, v / 20))) for v in range(1, 20)) >= 14


def test_drawing_kept_by_the_last_version_opens(page):
    """칸마다 자리를 따로 적던 전 버전의 그림도 이어 그린다"""
    fast(page); begin(page, 'paint'); at = paper(page); stroke(page, [at(.3, .3), at(.6, .6)], 1); go_home(page)
    page.evaluate("""() => { const k = 'calm-play-sketch', s = JSON.parse(localStorage.getItem(k)); s.strokes = s.strokes.map(q => ({ ...q, pts: q.pts.map((v, i) => (v - (i % 2 ? 50 : 100)) / 2), w: q.w / 2, cell: 1, at: [100, 50, 2] })); localStorage.setItem(k, JSON.stringify(s)) }""")
    pick_again(page); assert lines_drawn(page) == 1
    x, y, sw = ask(page, "const p = [...L.querySelectorAll('[data-role=sheet] g > path')].find(p => p.nextSibling?.getAttribute('stroke') === '#fff'), a = p.getPointAtLength(0), s = L.sheet(); return [a.x / s.w, a.y / s.h, Number(p.getAttribute('stroke-width'))]")
    assert (x, y, sw) == pytest.approx((.3, .3, 64), abs=.02)


def test_drawing_survives_turning(page):
    for mode in ('free', 'copy', 'paint'):
        begin(page, mode); at = paper(page)
        stroke(page, [at(.2, .3), at(.5, .4), at(.8, .3)], 1)
        path = "return [...L.querySelectorAll('[data-role=sheet] path')].filter(p => p.getAttribute('stroke') === '#fff').map(p => p.getAttribute('d'))"
        before = ask(page, path); assert len(before) == 1
        turn(page); assert ask(page, path) == before
        w, h = page.viewport_size['width'], page.viewport_size['height']; at = paper(page)
        for x, y in (at(0, 0), at(1, 1)): assert 0 <= x <= w and 0 <= y <= h
        stroke(page, [at(.2, .6), at(.8, .6)], 1); assert lines_drawn(page) == 2
        turn(page)


def test_turning_while_drawing_keeps_the_line(page):
    begin(page, 'free'); at = paper(page)
    page.mouse.move(*at(.2, .2)); page.mouse.down(); page.mouse.move(*at(.5, .5), steps=6); turn(page); page.mouse.up()
    assert lines_drawn(page) == 1
    tap(page, *role(page, 'undo')); assert lines_drawn(page) == 0


def test_separate_drawings_move_separately(page):
    begin(page, 'free'); at = paper(page)
    for x in (.15, .5, .85): stroke(page, [at(x, .3), at(x + .04, .4), at(x, .5)], 1); tap(page, *at(x + .01, .4))
    fast(page, 1); tap(page, *role(page, 'done')); alive(page)
    assert ask(page, "return L.querySelectorAll('[data-alive]').length") == 3
    where = lambda: ask(page, "return [...L.querySelectorAll('[data-alive]')].map(n => n.getAttribute('transform'))")
    a = where(); page.wait_for_timeout(400); b = where()
    assert len(set(b)) == 3 and all(p != q for p, q in zip(a, b))


def test_unfinished_drawing_wakes_before_bedtime(page):
    """놀이 시간이 끝나 자러 가기 전에 그리던 그림도 살아 움직인다"""
    begin(page, 'free'); at = paper(page); stroke(page, [at(.3, .3), at(.6, .6)], 1)
    fast(page, 1); page.evaluate("testing.session.used = testing.settings.minutes * 60 + 160"); alive(page); assert scene(page) == 'draw'
    fast(page); until(page, "['sleep', 'end'].includes(document.getElementById('stage').dataset.scene)")


KEPT = "localStorage.getItem('calm-play-sketch')"
def go_home(page): tap(page, 62, 62); until(page, "document.getElementById('stage').dataset.scene === 'home' && document.querySelectorAll('#stage > g').length === 1")
def pick_again(page):
    page.evaluate("testing.app.go('draw')"); until(page, "document.querySelectorAll('#stage > g').length === 1 && Boolean(document.querySelector('[data-mode=again]'))")
    page.wait_for_timeout(100); tap(page, *((372, 1032) if tall(page) else (566, 654))); until(page, "!document.querySelector('[data-mode]')"); ready(page)


@pytest.mark.parametrize('mode', MODES['draw'])
def test_unfinished_drawing_can_be_continued(page, mode):
    """집으로 가거나 앱이 다시 열려도 그리던 그림이 남아 있고, 기기를 돌려도 이어 그릴 수 있다"""
    fast(page); before = set(page.evaluate("Object.keys(localStorage)")); begin(page, mode); at = paper(page)
    # 저장할 때 소수 둘째 자리에서 반올림하므로 0.2까지는 같은 선으로 본다
    shape = lambda: ask(page, "return [...L.querySelectorAll('[data-role=sheet] g > path')].filter(p=>/^#/.test(p.getAttribute('stroke'))).flatMap(p=>[Number(p.getAttribute('stroke-width')),...p.getAttribute('d').match(/-?[\\d.]+/g).map(Number)])")
    stroke(page, [at(.3, .3), at(.5, .4), at(.6, .6)], 1); tap(page, *ask(page, "return at(L.querySelector('[data-crayon=\"7\"]'))")); stroke(page, [at(.2, .7), at(.4, .8)], 1)
    drawn = lines_drawn(page); was = shape(); assert drawn >= 2
    assert set(page.evaluate("Object.keys(localStorage)")) <= before | {'calm-play', 'calm-play-day', 'calm-play-theme', 'calm-play-sketch'}
    go_home(page); page.reload(); until(page, 'Boolean(window.testing)'); fast(page); turn(page)
    pick_again(page); assert lines_drawn(page) == drawn and shape() == pytest.approx(was, abs=.2)
    at = paper(page); stroke(page, [at(.7, .2), at(.8, .3)], 1); assert lines_drawn(page) == drawn + 1
    for _ in range(3): tap(page, *role(page, 'undo'))
    assert lines_drawn(page) == drawn - 2
    stroke(page, [at(.7, .2), at(.8, .3)], 1); tap(page, *role(page, 'done')); alive(page); assert page.evaluate(KEPT) is None  # 다 그리면 지운다


def test_kept_drawing_is_gone_the_next_day(page):
    fast(page); begin(page, 'free'); at = paper(page); stroke(page, [at(.3, .3), at(.6, .6)], 1); go_home(page)
    assert page.evaluate(KEPT)
    page.evaluate("localStorage.setItem('calm-play-sketch', localStorage.getItem('calm-play-sketch').replace(/\"day\":\"[^\"]+\"/, '\"day\":\"2020-1-1\"'))")
    page.evaluate("testing.app.go('draw')"); until(page, "Boolean(document.querySelector('[data-mode]'))"); assert not page.evaluate("Boolean(document.querySelector('[data-mode=again]'))")
    page.evaluate("testing.session.day = '2020-1-1'; testing.app.go('home')"); page.wait_for_timeout(1300); assert page.evaluate(KEPT) is None


def test_palm_does_not_stop_the_finger(page):
    begin(page, 'free'); at = paper(page); down, up = at(.85, .85), at(.2, .2)
    longest = lambda: ask(page, "return Math.max(0,...[...L.querySelectorAll('[data-role=sheet] g > path')].map(p=>p.getTotalLength()))")
    # 손바닥이 먼저 닿고 손가락이 나중에 닿는다
    finger(page, 'down', 1, *down); finger(page, 'move', 1, down[0] + 4, down[1] + 3); finger(page, 'down', 2, *up)
    for i in range(1, 9): finger(page, 'move', 2, up[0] + i * 30, up[1] + i * 6); finger(page, 'move', 1, down[0] + 4 + i, down[1])
    finger(page, 'up', 2, up[0] + 240, up[1] + 48); assert lines_drawn(page) == 1 and 200 < longest() < 280
    # 손바닥을 댄 채 점을 찍고, 한 줄 더 긋는다. 손바닥을 떼어도 점이 생기지 않는다
    finger(page, 'down', 3, *at(.5, .5)); finger(page, 'up', 3, *at(.5, .5)); assert lines_drawn(page) == 2
    finger(page, 'down', 4, *at(.4, .6)); finger(page, 'move', 4, *at(.45, .65)); finger(page, 'move', 4, *at(.5, .7)); finger(page, 'up', 4, *at(.5, .7)); assert lines_drawn(page) == 3
    finger(page, 'up', 1, *down); assert lines_drawn(page) == 3
    # 그리는 도중에 닿은 손바닥은 선을 끊지 않는다
    finger(page, 'down', 5, *at(.1, .5)); finger(page, 'move', 5, *at(.2, .5)); finger(page, 'down', 6, *down)
    finger(page, 'move', 6, down[0] + 30, down[1]); finger(page, 'move', 5, *at(.3, .5)); finger(page, 'up', 5, *at(.3, .5)); assert lines_drawn(page) == 4
    page.wait_for_timeout(450); finger(page, 'up', 6, down[0] + 30, down[1]); assert lines_drawn(page) == 4
    stroke(page, [at(.6, .1), at(.7, .2)], 1); assert lines_drawn(page) == 5


def test_tools_are_big_enough(page):
    for _ in range(2):
        turn(page); begin(page, 'free')
        for w, h in ask(page, "return [...L.querySelectorAll('[data-crayon],[data-role=undo],[data-role=eraser],[data-role=done],[data-role^=size]')].map(n => { const r = n.getBoundingClientRect(); return [r.width, r.height] })"): assert w >= 44 and h >= 44
