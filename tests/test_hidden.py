"""숨은그림: 판의 배치, 확대와 옮기기, 이어 찾기, 도움"""
import math, pytest
from play import *

BOARDS = """async () => { const { SCENES, THINGS, ORDER, board } = await import('./js/boards.js'), all = Object.fromEntries(await Promise.all(SCENES.map(async n => [n, await (await fetch(`./boards/${n}.json`)).json()])));
  return [SCENES, THINGS, ORDER, ORDER.map((_, no) => board(no)), all] }"""
place = lambda pg, no: pg.evaluate("no => import('./js/boards.js').then(m => m.board(no))", no)
after = lambda pg, no: pg.evaluate("no => import('./js/boards.js').then(({ ORDER }) => ORDER[(ORDER.indexOf(no) + 1) % ORDER.length])", no)
state = lambda pg: ask(pg, "const q=L.seek();return [q.no,q.zoom,q.left.length]")


@pytest.fixture(params=['wide', 'tall'])
def side(page, request):
    if request.param == 'tall': turn(page)
    return page


def play(pg, **kw): configure(pg, **kw); enter(pg, 'hidden'); ready(pg); seek_ready(pg); pg.wait_for_timeout(450)


def test_there_are_many_different_boards(page):
    scenes, things, order, places, boards = page.evaluate(BOARDS); n = len(scenes)
    assert n == 30 and len(order) == n * 25 and sorted(order) == list(range(n * 25)) and order[0] == 0
    seen = [places[k][0] for k in order]; assert all(len(set((seen + seen)[k:k + n])) == n for k in range(len(seen)))  # 모든 그림이 한 번씩 나온 뒤에 다시 나온다
    assert places[:100] == [[s, i] for i in range(25) for s in ('shop', 'toys', 'green', 'harbor')]  # 먼저 나간 판의 번호는 진행 기록이라 그대로다
    assert sorted(map(tuple, places)) == sorted((s, i) for s in scenes for i in range(25))
    for scene in scenes:
        before = set(); assert len(boards[scene]) == 25
        for no, items in enumerate(boards[scene]):
            kinds = [i[0] for i in items]; assert len(items) == 48 and all(len(set(kinds[k:k + 3])) == 1 for k in range(0, 48, 3)) and len(set(kinds)) == 16
            for j, (kind, x, y, size, *_) in enumerate(items):
                assert size / 2 < x < 2496 - size / 2 and size / 2 < y < 1664 - size / 2 and 30 <= size <= 100
                assert all(math.dist((x, y), q[1:3]) > 73 for q in items[:j]), (scene, no, j)
                assert all(math.dist((x, y), q[1:3]) > 250 for q in items[j - j % 3:j]), (scene, no, j)  # 같은 물건 셋은 서로 멀리 있다
            now = {tuple(i[:3]) for i in items}; assert not now & before, (scene, no); before = now  # 바로 앞 판과 같은 물건이 같은 자리에 있지 않다
            assert {i[8] for i in items} <= set('slphnwab')
    names = [w for s in scenes for w in things[s]]; assert set(things) == set(scenes) and len(names) == len(set(names)) == 600  # 그림마다 숨는 물건 스무 가지가 모두 다르다


def test_every_picture_can_be_loaded(page):
    bad = page.evaluate("""async () => { const { SCENES } = await import('./js/boards.js'), bad = [];
      for (const [src, w] of [...SCENES.flatMap(n => [[`scenes/${n}.webp`, 2496], [`scenes/${n}-small.webp`, 1133]]), ...SCENES.flatMap(n => [[`things/${n}.webp`, 780], [`things/${n}-card.webp`, 950]])]) { const i = new Image(); i.src = src; try { await i.decode(); if (w && i.width !== w) bad.push(src); } catch { bad.push(src); } } return bad }""")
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
    play(page); assert state(page)[0] == after(page, 0)  # 다 찾으면 다음 판


PIXELS = "() => { const c = document.querySelector('.world canvas'); window.kept = [...(window.kept ?? []), c.getContext('2d').getImageData(0, 0, c.width, c.height).data]; }"
APART = "([a, b]) => { let most = 0, many = 0; const p = kept[a], q = kept[b]; for (let i = 0; i < p.length; i++) { const d = Math.abs(p[i] - q[i]); if (d > most) most = d; if (d > 40) many++; } return [most, many]; }"


def test_found_things_leave_the_picture(side):
    """찾은 물건은 떠올랐다가 사라지고, 그림에도 남지 않는다. 다시 열어도, 다 찾아도 자국이 없다"""
    pg = side; play(pg, seek=48); pg.evaluate(PIXELS)
    for _ in range(9): find(pg, ask(pg, "return L.seek().left")[0])
    assert ask(pg, "return L.querySelectorAll('[data-name]').length") >= 1
    until(pg, '() => {' + LAYER + "return !L.querySelector('[data-name]')}"); pg.evaluate(PIXELS)
    changed = pg.evaluate("""async () => { const { board } = await import('./js/boards.js'), [n, k] = board(0), items = (await (await fetch(`./boards/${n}.json`)).json())[k], q = JSON.parse(localStorage.getItem('calm-play-quest')), [a, b] = kept;
      return items.map(([, x, y], i) => { let n = 0; [x, y] = [x, y].map((v) => Math.round(v * 1.5)); for (let v = y - 20; v < y + 20; v++) for (let u = x - 20; u < x + 20; u++) { const p = (v * 3744 + u) * 4; if (Math.abs(a[p] - b[p]) + Math.abs(a[p + 1] - b[p + 1]) + Math.abs(a[p + 2] - b[p + 2]) > 30) n++; } return [q.done.includes(i), n]; }) }""")
    assert sum(f for f, _ in changed) == 9 and all(n > 150 if f else n == 0 for f, n in changed), changed  # 찾은 자리만 바뀐다
    pg.evaluate("testing.app.go('home')"); until(pg, "!document.querySelector('.field')")
    pg.evaluate("testing.app.go('hidden')"); ready(pg); seek_ready(pg); assert state(pg)[2] == 39
    pg.evaluate(PIXELS); assert pg.evaluate(APART, [1, 2])[0] <= 4  # 지우고 남은 그림이 처음부터 그 물건 없이 그린 그림과 같다
    while len(left := ask(pg, "return L.seek().left")) > 1: find(pg, left[0])
    find(pg, left[0]); pg.evaluate(PIXELS)
    pg.evaluate("""async () => { const { board } = await import('./js/boards.js'), i = new Image(), c = document.createElement('canvas'); i.src = `./scenes/${board(0)[0]}.webp`; await i.decode(); c.width = 3744; c.height = 2496; const x = c.getContext('2d'); x.drawImage(i, 0, 0, 3744, 2496); kept.push(x.getImageData(0, 0, 3744, 2496).data) }""")
    assert pg.evaluate(APART, [3, 4])[0] <= 4  # 다 찾으면 원래 그림만 남는다


def test_after_the_last_board_comes_the_first(page):
    last = page.evaluate("import('./js/boards.js').then(m => m.ORDER.at(-1))"); page.evaluate("no => localStorage.setItem('calm-play-quest', JSON.stringify({ no, done: [] }))", last); fast(page); play(page, seek=15)
    assert state(page)[0] == last; hidden(page); until(page, "document.getElementById('stage').dataset.scene === 'home'"); play(page); assert state(page)[0] == 0


def test_progress_from_the_first_hundred_goes_on(page):
    """그림이 넷이던 때에 하던 판은 그 판에서 이어진다. 물건 자리가 달라졌으니 찾은 것은 처음부터 세고, 그다음부터 모든 그림이 돌아가며 나온다"""
    page.evaluate("localStorage.setItem('calm-play-quest', JSON.stringify({ no: 41, done: [0, 5] }))"); page.evaluate("testing.app.go('hidden')"); ready(page); seek_ready(page); assert state(page)[0] == 41 and state(page)[2] == 36
    fast(page); hidden(page); until(page, "document.getElementById('stage').dataset.scene === 'home'"); play(page)
    assert place(page, state(page)[0]) == ['undersea', 10] and after(page, 41) == state(page)[0]


@pytest.mark.parametrize('saved', ['{"no":900,"done":"x"}', '{"no":-3}', 'broken', '{"no":2,"done":[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,47]}'])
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
    page.evaluate("localStorage.setItem('calm-play-quest', JSON.stringify({ no: 41, done: [] }))"); tap(page, 1070, 62); solve_quiz(page); assert '750판 중 309판째' in page.inner_text('.rows')
