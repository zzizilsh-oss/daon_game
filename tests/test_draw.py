"""그림 그리기: 세 가지 그리기, 지우개와 되돌리기, 칸 밖으로 안 나가기, 돌리기, 살아 움직이기"""
import pytest
from play import *


def begin(pg, mode, **kw): configure(pg, **kw); fast(pg); enter(pg, 'draw', mode=mode); ready(pg)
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


def test_every_friend_and_scene_comes_alive(page):
    """모든 보기 그림과 색칠 장면을 가로와 세로에서 깨워 본다"""
    kinds = page.evaluate("async () => { const { draw } = (await import('./js/art.js')).ART; return [Object.keys(draw.models).length, Object.keys(draw.scenes).length] }")
    assert kinds == [11, 6]
    for side in range(2):
        turn(page)
        for mode, n in zip(('copy', 'paint'), kinds):
            for _ in range(-(-n // 2)):
                begin(page, mode)
                for i in range(2):
                    ready(page); mark_done(page); at = paper(page)
                    stroke(page, [at(.1, .5), at(.5, .52), at(.9, .5)], 1); stroke(page, [at(.5, .1), at(.52, .9)], 1); tap(page, *role(page, 'done')); alive(page)
                    assert ask(page, "return L.querySelectorAll('[data-alive]').length") >= (1 if mode == 'copy' else 6)
                    if i == 0: until(page, '() => {' + LAYER + "return L && L.id !== 'done'}")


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


def test_paint_stays_in_the_cell_that_was_touched(page):
    """하늘에서 시작한 선은 끝까지 그어도 하늘 칸에만 남는다"""
    begin(page, 'paint'); at = paper(page)
    stroke(page, [at(.5, .02), at(.5, .5), at(.5, .98)], 1)
    cells = "return [...L.querySelectorAll('[data-role=sheet] g[clip-path*=cell]')].map(g => g.childNodes.length)"
    first = ask(page, cells); assert sum(first) == 1 and first[0] == 1
    stroke(page, [at(.03, .97), at(.4, .97)], 1)
    second = ask(page, cells); assert sum(second) == 2 and second[0] == 1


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


def test_drawings_are_not_kept_anywhere(page):
    before = page.evaluate("Object.keys(localStorage).sort()"); begin(page, 'free'); at = paper(page)
    stroke(page, [at(.3, .3), at(.6, .6)], 1)
    assert set(page.evaluate("Object.keys(localStorage)")) <= set(before) | {'calm-play', 'calm-play-day', 'calm-play-theme'}
    tap(page, 62, 62); until(page, "document.getElementById('stage').dataset.scene === 'home'")


def test_tools_are_big_enough(page):
    for _ in range(2):
        turn(page); begin(page, 'free')
        for w, h in ask(page, "return [...L.querySelectorAll('[data-crayon],[data-role=undo],[data-role=eraser],[data-role=done],[data-role^=size]')].map(n => { const r = n.getBoundingClientRect(); return [r.width, r.height] })"): assert w >= 44 and h >= 44
