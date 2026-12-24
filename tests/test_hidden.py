"""숨은그림: 100판의 배치, 확대와 옮기기, 이어 찾기, 도움"""
import collections, math, pytest
from play import *

BOARDS = "async () => { const { SCENES, THINGS, BOARDS } = await import('./js/boards.js'); return [SCENES, THINGS, BOARDS] }"
state = lambda pg: ask(pg, "const q=L.seek();return [q.no,q.zoom,q.left.length]")


@pytest.fixture(params=['wide', 'tall'])
def side(page, request):
    if request.param == 'tall': turn(page)
    return page


def play(pg, **kw): configure(pg, **kw); enter(pg, 'hidden'); ready(pg); seek_ready(pg); pg.wait_for_timeout(450)


def test_there_are_a_hundred_different_boards(page):
    scenes, things, boards = page.evaluate(BOARDS); used = collections.defaultdict(list)
    assert len(boards) == 100 and all(a[0] != b[0] for a, b in zip(boards, boards[1:]))  # 이어지는 판은 다른 그림이다
    for no, (scene, items) in enumerate(boards):
        assert scene in scenes and len(items) == 48
        kinds = [i[0] for i in items]; assert all(len(set(kinds[k:k + 3])) == 1 for k in range(0, 48, 3)) and len(set(kinds)) == 16
        for j, (kind, x, y, size, *_) in enumerate(items):
            assert size / 2 < x < 2496 - size / 2 and size / 2 < y < 1664 - size / 2 and 30 <= size <= 62
            assert all(math.dist((x, y), q[1:3]) > 90 for q in items[:j]), (no, j)
            assert all(math.dist((x, y), q) > 60 for q in used[scene, kind]), (no, j)  # 같은 그림에서 같은 물건이 전에 있던 자리에 다시 나오지 않는다
        for kind, x, y, *_ in items: used[scene, kind].append((x, y))
        assert sum(len(i) > 6 for i in items) >= 10  # 앞 물건에 일부가 가려진 물건


def test_every_picture_can_be_loaded(page):
    bad = page.evaluate("""async () => { const { SCENES, THINGS } = await import('./js/boards.js'), bad = [];
      for (const [src, w] of [...SCENES.flatMap(n => [[`scenes/${n}.webp`, 2496], [`scenes/${n}-small.webp`, 1133]]), ...THINGS.flatMap(([n]) => [[`things/${n}.webp`], [`things/${n}-card.webp`]])]) { const i = new Image(); i.src = src; try { await i.decode(); if (w && i.width !== w) bad.push(src); } catch { bad.push(src); } } return bad }""")
    assert bad == []


def test_pinch_and_drag_never_count_as_a_tap(side):
    pg = side; play(pg); x, y = ask(pg, "return L.seek().left.map(q=>q.slice(1,3)).find(([x,y])=>x>200&&x<500&&y>220&&y<450)")
    f = lambda kind, n, px, py: finger(pg, kind, n, px, py)
    f('down', 1, x, y); f('down', 2, x + 60, y)
    for d in range(0, 121, 10): f('move', 1, x - d, y); f('move', 2, x + 60 + d, y)
    f('up', 1, x - 120, y); f('up', 2, x + 180, y)
    no, zoom, left = state(pg); assert zoom > 2.5 and left == 36
    a = ask(pg, "return L.seek().left[0]"); f('down', 1, 400, 300); f('move', 1, 370, 300); f('move', 1, 300, 260); f('up', 1, 300, 260)
    b = ask(pg, "return L.seek().left[0]"); assert (b[1] - a[1], b[2] - a[2]) == pytest.approx((-70, -40), abs=1.5) and state(pg)[2] == 36
    # 아무리 벌리고 오므려도 정해진 크기를 넘지 않는다
    for spread in (range(0, 200, 10), range(200, 0, -10), range(200, 0, -10), range(200, 0, -10)):
        s = list(spread); f('down', 1, 350 - s[0], 300); f('down', 2, 390 + s[0], 300)
        for d in s: f('move', 1, 350 - d, 300); f('move', 2, 390 + d, 300)
        f('up', 1, 0, 0); f('up', 2, 0, 0); assert .999 < state(pg)[1] < 3.21
    assert state(pg)[1:] == [pytest.approx(1), 36]


def test_a_resting_palm_does_not_block_a_tap(page):
    play(page); finger(page, 'down', 1, 900, 560); page.wait_for_timeout(800)
    x, y = ask(page, "return L.seek().left.map(q=>q.slice(1,3)).find(([x,y])=>x>200&&x<800&&y>150&&y<450)")
    finger(page, 'down', 2, x, y); finger(page, 'up', 2, x, y); assert state(page)[2] == 35
    finger(page, 'up', 1, 900, 560); assert state(page)[2] == 35


def test_every_corner_can_be_reached_past_the_buttons(side):
    pg = side; play(pg); w, h = (744, 921) if tall(pg) else (1133, 632)
    for sx, sy in ((1, 1), (-1, -1)):
        for _ in range(6): drag(pg, (w / 2, h / 2), (w / 2 + sx * 250, h / 2 + sy * 180))
        r = pg.evaluate("(() => { const r = document.querySelector('.world').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom] })()")
        assert (r[0] <= .5 and r[1] > 100) if sx > 0 else (r[2] >= w - .5 and r[3] < h - 100)


def test_zoom_button_and_buttons_over_the_picture(side):
    pg = side; play(pg); z = role(pg, 'zoom'); tap(pg, *z); pg.wait_for_timeout(900); assert state(pg)[1] == pytest.approx(2, abs=.02)
    tap(pg, *z); pg.wait_for_timeout(900); assert state(pg)[1:] == [pytest.approx(1), 36]
    tap(pg, *role(pg, 'home')); until(pg, "document.getElementById('stage').dataset.scene === 'home' && !document.querySelector('.field')")


def test_an_unfinished_board_goes_on_later(page, server):
    play(page)
    for _ in range(4): find(page, ask(page, "return L.seek().left")[0])
    left = [q[0] for q in ask(page, "return L.seek().left")]
    page.goto(server.url); until(page, 'Boolean(window.testing)')
    page.evaluate("testing.app.go('hidden')"); ready(page); seek_ready(page)  # 이야기 없이 바로 이어진다
    assert not page.evaluate("Boolean(document.querySelector('[data-story]'))") and [q[0] for q in ask(page, "return L.seek().left")] == left
    fast(page); page.wait_for_timeout(300); hidden(page); until(page, "document.getElementById('stage').dataset.scene === 'home'")
    play(page); assert state(page)[0] == 1  # 다 찾으면 다음 판


def test_after_the_last_board_comes_the_first(page):
    page.evaluate("localStorage.setItem('calm-play-quest', JSON.stringify({ no: 99, done: [] }))"); fast(page); play(page, seek=15)
    assert state(page)[0] == 99; hidden(page); until(page, "document.getElementById('stage').dataset.scene === 'home'"); play(page); assert state(page)[0] == 0


@pytest.mark.parametrize('saved', ['{"no":250,"done":"x"}', '{"no":-3}', 'broken', '{"no":2,"done":[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,47]}'])
def test_odd_saved_progress_is_harmless(page, saved):
    page.evaluate("s => localStorage.setItem('calm-play-quest', s)", saved); play(page, seek=15); assert state(page)[2] == 15


def test_wrong_taps_do_nothing_and_a_hint_comes_after_a_while(page):
    play(page)
    spots = ask(page, "return L.seek().left.map(q=>q.slice(1,3))")
    x, y = next((x, y) for x in range(300, 800, 20) for y in range(150, 500, 20) if all(math.dist((x, y), s) > 45 for s in spots)); tap(page, x, y); assert state(page)[2] == 36
    assert not page.evaluate("Boolean(document.querySelector('.glow'))")
    page.evaluate("() => { const now = Date.now; Date.now = () => now() + 61000 }"); until(page, "Boolean(document.querySelector('.glow'))", 4)
    glow = page.evaluate("(() => { const r = document.querySelector('.glow').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2] })()"); assert any(math.dist(glow, s) < 40 for s in spots)


def test_settings_show_which_board(page):
    page.evaluate("localStorage.setItem('calm-play-quest', JSON.stringify({ no: 41, done: [] }))"); tap(page, 1070, 62); solve_quiz(page); assert '100판 중 42판째' in page.inner_text('.rows')
