"""세로 화면: 열 게임을 끝까지 해 보고, 놀이 도중에 기기를 돌려도 그대로 이어지는지 본다"""
from play import *
import pytest
from test_games import LEVELS


@pytest.fixture
def upright(page): turn(page); return page


@pytest.mark.parametrize('game,key,level', LEVELS)
def test_play_to_the_end_upright(upright, game, key, level):
    pg = upright; configure(pg, **{key: level}); fast(pg); enter(pg, game)
    for i in range(ROUNDS[game]):
        ready(pg); mark_done(pg); inside(pg); PLAY[game](pg)
        if i < ROUNDS[game] - 1: until(pg, '() => {' + LAYER + "return L && L.id !== 'done'}")
    until(pg, "document.getElementById('stage').dataset.scene === 'home'")


def inside(pg):
    """아이가 만지는 것이 모두 화면 안에 있다"""
    w, h = pg.viewport_size['width'], pg.viewport_size['height']
    for x, y in ask(pg, "return [...L.querySelectorAll('[data-door],[data-pet],[data-spot],[data-card],[data-item],[data-crate],[data-friend],[data-letter],[data-hole],[data-num]')].map(at)"):
        assert 0 < x < w and 0 < y <= h


@pytest.mark.parametrize('mode', ['hangul', 'number'])
def test_write_letters_upright(upright, mode):
    pg = upright; fast(pg); enter(pg, 'trace', mode=mode)
    for i in range(4):
        ready(pg); mark_done(pg); trace(pg)
        if i < 3: until(pg, '() => {' + LAYER + "return L && L.id !== 'done'}")
    until(pg, "document.getElementById('stage').dataset.scene === 'home'")


@pytest.mark.parametrize('game', list(PLAY))
def test_every_story_fits_upright(upright, game):
    pg = upright; fast(pg, 12); enter(pg, game, story=True)
    seen, end = set(), time.time() + 25
    while pg.evaluate("Boolean(document.querySelector('[data-story]'))"):
        assert time.time() < end
        for t, x, y, r, b in pg.evaluate("[...document.querySelectorAll('[data-story] text')].filter(t => t.getAttribute('font-size') === '46').map(t => { const q = t.getBoundingClientRect(); return [t.textContent, q.left, q.top, q.right, q.bottom] })"):
            seen.add(t); assert x >= 20 and r <= 724 and b < 975, t  # 글이 화면과 건너뛰기 단추를 침범하지 않는다
        pg.wait_for_timeout(20)
    assert len(seen) >= 4
    fast(pg, 1); ready(pg); assert scene(pg) == game


@pytest.mark.parametrize('game,start', [(g, s) for g in PLAY for s in ('wide', 'tall')])
def test_turning_between_and_during_rounds(page, game, start):
    """판마다, 그리고 한 판 도중에도 돌린다. 놀이는 끝까지 이어진다."""
    if start == 'tall': turn(page)
    fast(page); enter(page, game)
    for i in range(ROUNDS[game]):
        ready(page); mark_done(page); turn(page); page.wait_for_timeout(60); inside(page); PLAY[game](page)
        if i < ROUNDS[game] - 1: until(page, '() => {' + LAYER + "return L && L.id !== 'done'}")
    until(page, "document.getElementById('stage').dataset.scene === 'home'")


def test_turning_keeps_what_is_done(page):
    """뒤집은 카드, 찾은 물건, 심은 꽃, 놓은 돌, 그은 선이 돌린 뒤에도 남아 있다"""
    fast(page)
    enter(page, 'cards'); ready(page)
    c = ask(page, "return [...L.querySelectorAll('[data-card]')].map(c=>[...at(c),c.dataset.card])")
    a = c[0]; b = next(q for q in c[1:] if q[2] == a[2]); tap(page, *a[:2]); tap(page, *b[:2]); page.wait_for_timeout(300)
    d = next(q for q in c if q not in (a, b)); tap(page, *d[:2]); page.wait_for_timeout(200)
    opened = lambda: ask(page, "return [...L.querySelectorAll('[data-card]')].map(c=>c.innerHTML.includes('#f1eadb'))")
    before = opened(); assert sum(before) == 3
    turn(page); assert opened() == before and ask(page, "return L.querySelectorAll('[stroke=\"#d9b86f\"]').length") == 2
    turn(page); assert opened() == before

    enter(page, 'hidden'); ready(page)
    spots = ask(page, "return [...L.querySelectorAll('[data-item]')].map(at)")
    for s in spots[:3]: tap(page, *s)
    left = lambda: ask(page, "return L.querySelectorAll('[data-find]').length")
    page.wait_for_timeout(200); n = left(); assert n <= len(spots) - 3  # 찾은 물건은 목록에서 사라진다
    turn(page); assert left() == n
    for x, y in ask(page, "return [...L.querySelectorAll('[data-item]')].map(at)")[3:6]: tap(page, x, y)
    page.wait_for_timeout(200); assert left() == n - 3
    turn(page)

    enter(page, 'mirror'); ready(page)
    spots = ask(page, "return [...L.querySelectorAll('[data-spot]')].map(g=>[...at(g),g.plot.want])")
    for x, y, want in spots[:4]: tap(page, *packet(page, want)); tap(page, x, y)
    planted = lambda: ask(page, "return [...L.querySelectorAll('[data-spot]')].map(g=>g.plot.kind)")
    before = planted(); assert sum(k is not None for k in before) >= 4
    turn(page); assert planted() == before; turn(page)

    enter(page, 'trace'); ready(page)
    w = ask(page, 'return L.way().map(p=>[p.x,p.y])'); stroke(page, w[:120])
    drawn = lambda: ask(page, "return Math.max(...[...L.querySelectorAll('path')].filter(p=>p.getAttribute('stroke-width')==='24').map(p=>p.getTotalLength?.()??0))")
    a = drawn(); assert a > 300
    turn(page); assert drawn() == a
    stroke(page, ask(page, 'return L.way().map(p=>[p.x,p.y])')[118:200]); assert drawn() > a + 150


def test_turning_while_dragging_puts_the_piece_back(page):
    enter(page, 'stones'); ready(page)
    x, y = ask(page, "const n=[...L.querySelectorAll('g')].find(n=>n.piece);n.id='one';return at(n)")
    page.mouse.move(x, y); page.mouse.down(); page.mouse.move(500, 300, steps=4)
    turn(page); page.wait_for_timeout(700); page.mouse.up()
    u, v = ask(page, "return at(document.getElementById('one'))"); assert 0 < u < 744 and 936 < v < 1133


def test_placed_stones_stay_on_their_cells(page):
    fast(page); configure(page, stones=6); enter(page, 'stones'); ready(page)
    q = ask(page, "const n=[...L.querySelectorAll('g')].find(n=>n.piece&&n.piece.answer);n.id='one';return {turn:n.piece.turn,answer:n.piece.answer}")
    here = lambda: ask(page, "return at(document.getElementById('one'))")
    for _ in range((4 - q['turn']) % 4): tap(page, *here()); page.wait_for_timeout(30)
    x, y = stone_at(page, *q['answer']); drag(page, here(), (x, y + 26)); page.wait_for_timeout(200)
    assert here() == pytest.approx([x, y], abs=1)
    turn(page); assert here() == pytest.approx(list(stone_at(page, *q['answer'])), abs=1)


def test_story_starts_again_when_garden_turns(page):
    """쌍둥이 꽃밭의 이야기는 왼쪽·오른쪽, 위쪽·아래쪽이 화면과 맞아야 한다"""
    enter(page, 'mirror', story=True); turn(page)
    until(page, "Boolean(document.querySelector('[data-role=skip]'))")
    fast(page, 12); texts, end = set(), time.time() + 20
    while page.evaluate("Boolean(document.querySelector('[data-story]'))"):
        assert time.time() < end
        texts |= set(page.evaluate("[...document.querySelectorAll('[data-story] text')].map(t=>t.textContent)")); page.wait_for_timeout(20)
    assert '위쪽' in ' '.join(texts) and '왼쪽' not in ' '.join(texts)


def test_bedtime_and_settings_work_after_turning(page):
    page.evaluate("testing.app.go('sleep')"); page.wait_for_timeout(500); turn(page); page.wait_for_timeout(500); fast(page)
    until(page, "document.getElementById('stage').dataset.scene === 'end'", 30)
    tap(page, 681, 62); page.wait_for_selector('.quiz'); solve_quiz(page)
    page.wait_for_selector('.rows'); turn(page); assert page.locator('.rows').is_visible()
    boxes = page.evaluate("[...document.querySelectorAll('#adult button, #adult input')].map(b => { const r = b.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom] })")
    assert all(a >= 0 and b >= 0 and c <= 1133 and d <= 744 for a, b, c, d in boxes)
    turn(page)
    boxes = page.evaluate("[...document.querySelectorAll('#adult button, #adult input')].map(b => { const r = b.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom] })")
    assert all(a >= 0 and b >= 0 and c <= 744 and d <= 1133 for a, b, c, d in boxes)


@pytest.mark.parametrize('game', list(PLAY))
def test_turning_in_the_middle_of_animations(page, game):
    """마지막 손길 뒤의 마무리 움직임 중에 여러 번 돌려도 멈추지 않고 다음 판으로 간다"""
    fast(page, 8); enter(page, game)
    for i in range(2):
        ready(page); mark_done(page); page.wait_for_timeout(150); PLAY[game](page)
        for _ in range(4): turn(page); page.wait_for_timeout(35)
        until(page, '() => {' + LAYER + "return !L || L.id !== 'done'}")
    turn(page); page.wait_for_timeout(100)


def test_turning_while_a_friend_walks_back(page):
    configure(page, friends=6); enter(page, 'friends'); ready(page); page.wait_for_timeout(300)
    x, y = ask(page, "const p=L.querySelector('[data-pet]');p.id='pet';return at(p)")
    drag(page, (x, y - 40), (500, 640)); turn(page); page.wait_for_timeout(900)
    u, v = ask(page, "return at(document.getElementById('pet'))"); assert 0 < u < 744 and v > 900
