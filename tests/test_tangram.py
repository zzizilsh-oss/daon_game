"""칠교 놀이: 모양 자료, 난이도, 돌리기와 놓기, 돌려도 남는 것, 막혔을 때의 도움"""
import pytest
from play import *

PEEK = 'return L.peek()'
FACTS = "async () => { const { ART } = await import('./js/art.js'), t = ART.tangram; return [Object.fromEntries(Object.entries({ ...t.few, ...t.shapes }).map(([n, s]) => [n, s.slots.length])), Object.keys(t.pictures)]; }"


def piece(page, i): return next(p for p in ask(page, PEEK) if p['i'] == i)
def spot(page, i): return ask(page, f"return at(L.querySelector('[data-piece=\"{i}\"]'))")
def begin(page, level=2): configure(page, tangram=level); enter(page, 'tangram'); ready(page)


def test_every_shape_has_a_picture_and_most_use_few_pieces(page):
    sizes, pictures = page.evaluate(FACTS); count = list(sizes.values())
    assert set(sizes) == set(pictures)
    assert [count.count(n) for n in (2, 3, 4, 5, 6, 7)] == [8, 8, 8, 8, 8, 12]


@pytest.mark.parametrize('level', [1, 2, 3])
def test_nothing_is_solved_at_the_start(page, level):
    for _ in range(4):
        begin(page, level); page.wait_for_timeout(200); left = ask(page, PEEK)
        assert left and not any(p['done'] for p in left)
        assert all(p['taps'] == 0 for p in left)


def test_shapes_do_not_repeat_until_all_were_seen(page):
    page.evaluate("localStorage.removeItem('calm-play-theme')"); seen = []
    configure(page, tangram=1)
    for _ in range(8): enter(page, 'tangram'); ready(page); seen.append(ask(page, 'return L.dataset.tangram'))
    assert len(set(seen)) == 8


def test_wrong_angle_waits_and_a_tap_finishes_it(page):
    """자리는 맞고 방향만 다르면 그 자리에서 기다리고, 톡 눌러 돌리면 붙는다"""
    begin(page); p = ask(page, PEEK)[0]; tap(page, *spot(page, p['i'])); page.wait_for_timeout(500)
    drag(page, spot(page, p['i']), p['to']); page.wait_for_timeout(500)
    now = piece(page, p['i']); assert now['taps'] and not now['done'] and spot(page, p['i']) == pytest.approx(p['to'], abs=2)
    for _ in range(now['taps']): assert not piece(page, p['i'])['done']; tap(page, *spot(page, p['i'])); page.wait_for_timeout(600)
    assert piece(page, p['i'])['done']
    # 붙은 조각은 톡 눌러도 빠지지 않는다
    tap(page, *spot(page, p['i'])); page.wait_for_timeout(300); assert piece(page, p['i'])['done']


def test_swapped_twin_is_shown_instead_of_turning(page):
    """똑같이 생긴 조각끼리 자리가 바뀌면 돌리라는 화살표 대신 그 자리에 맞는 조각이 흔들리고, 끌기만 해도 완성된다"""
    page.evaluate("localStorage.setItem('calm-play-theme', JSON.stringify({ tangram2: ['리본'], tangram3: ['연'] }))"); begin(page)
    a, b = [p for p in ask(page, PEEK) if p['kind'] == 'L']; arrow = "return L.querySelectorAll('[stroke=\"#5f7f6c\"]').length"
    drag(page, spot(page, a['i']), b['to']); page.wait_for_timeout(200)
    assert not piece(page, a['i'])['done'] and ask(page, arrow) == 0
    for p in (a, b, *ask(page, PEEK)):
        if not piece(page, p['i'])['done']: drag(page, spot(page, p['i']), p['to']); page.wait_for_timeout(300)
    assert all(p['done'] for p in ask(page, PEEK))


def test_piece_dropped_outside_goes_back_to_the_tray(page):
    begin(page, 1); p = ask(page, PEEK)[0]; home = spot(page, p['i'])
    drag(page, home, (984, 690)); page.wait_for_timeout(700)
    assert spot(page, p['i']) == pytest.approx(home, abs=1) and not piece(page, p['i'])['done']


def test_turning_keeps_the_pieces(page):
    begin(page, 1); p = ask(page, PEEK)[0]
    drag(page, spot(page, p['i']), p['to']); page.wait_for_timeout(400); assert piece(page, p['i'])['done']
    turn(page); page.wait_for_timeout(100); q = piece(page, p['i'])
    assert q['done'] and spot(page, p['i']) == pytest.approx(q['to'], abs=1)
    for r in ask(page, PEEK): assert 20 < r['x'] < 724 and 110 < r['y'] < 1113
    fast(page); tangram(page)


@pytest.mark.parametrize('count', [2, 3, 4, 5, 6, 7])
def test_every_shape_can_be_finished(page, count):
    """모든 모양을 끝까지 맞추고, 완성 그림이 판 안에 나오는지 본다"""
    names = [n for n, k in page.evaluate(FACTS)[0].items() if k == count]; fast(page)
    # 셋째 판의 마지막 갈래가 7조각이고, 나머지는 난이도와 판의 첫 갈래에 있다
    level, at = {2: (1, 0), 3: (1, 1), 4: (2, 1), 5: (2, 2), 6: (3, 2), 7: (2, 2)}[count]; key = f'tangram{count}' if count < 7 else 'tangram'
    configure(page, tangram=level); r = 0.999 if count == 7 else 0
    for i, name in enumerate(names):
        if i % 2: turn(page)
        page.evaluate("([k, n, r]) => { localStorage.setItem('calm-play-theme', JSON.stringify({ [k]: [n], tangram2: k === 'tangram2' ? [n] : ['산'], tangram3: k === 'tangram3' ? [n] : ['연'] })); window.was ??= Math.random; window.force = r; }", [key, name, r])
        enter(page, 'tangram')
        for turn_no in range(at + 1):
            if turn_no: until(page, '() => {' + LAYER + "return L && L.id !== 'done'}")
            ready(page)
            if turn_no == at: break
            # 바라는 판이 정해지는 동안만 주사위를 묶어 둔다
            page.evaluate("([k, n]) => { const t = JSON.parse(localStorage.getItem('calm-play-theme')); t[k] = [n]; localStorage.setItem('calm-play-theme', JSON.stringify(t)); }", [key, name])
            mark_done(page); tangram(page)
            page.evaluate("() => { let n = 0; Math.random = () => (n++ ? window.was() : window.force); }")
        page.evaluate("() => { Math.random = window.was; }")
        assert ask(page, 'return L.dataset.tangram') == name
        assert all(p['taps'] == 0 for p in ask(page, PEEK)), f'{name}: 돌려야 하는 조각이 있음'
        mark_done(page); fast(page, 6); tangram(page)
        until(page, "Boolean(document.querySelector('#tg'))"); fast(page)


def test_stuck_child_sees_where_a_piece_goes(page):
    begin(page); ghost = "return L.querySelectorAll('[stroke-dasharray=\"14 12\"]').length"
    page.wait_for_timeout(300); assert ask(page, ghost) == 0
    ask(page, 'L.stuck()'); page.wait_for_timeout(150); assert ask(page, ghost) == 1
