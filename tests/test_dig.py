"""공룡 발굴: 매번 다른 자리, 곡괭이와 솔, 알, 돌려도 남는 것, 막혔을 때의 도움"""
import pytest
from play import *

ITEMS = "return L.peek()"
BONES = "return L.querySelectorAll('[data-part][data-on]').length"


def first(page, kind): return next(q for q in ask(page, ITEMS) if q['type'] == kind)
def crack(page, q, taps):
    for _ in range(taps): tap(page, q['x'], q['y']); page.wait_for_timeout(330)
def again(page, q): return next((p for p in ask(page, ITEMS) if abs(p['x'] - q['x']) + abs(p['y'] - q['y']) < 2), None)
def sweep(page, q): stroke(page, [(q['x'] + s * q['w'] * .55, q['y'] + (r / 6 - .5) * q['h'] * 1.1) for r in range(7) for s in ((-1, 0, 1) if r % 2 else (1, 0, -1))], 1)


def test_every_dinosaur_has_all_its_bones(page):
    r = page.evaluate("""async () => { const { ART } = await import('./js/art.js'), { dinos, groups, order, sites } = ART.dig, { LEVELS } = await import('./js/games/dig.js'), { DIGGERS } = await import('./js/stories.js');
      return [Object.keys(dinos).length, Object.values(dinos).every((d) => Object.entries(d.groups ?? groups).every(([n, g]) => { if (g.length !== { 1: 5, 2: 7, 3: 9 }[n] || !g.every((p) => p.some((b) => d.bones[b]))) return false; const all = g.flat(); return new Set(all).size === all.length && Object.keys(d.bones).every((b) => all.includes(b) && order.includes(b)); })),
        Object.entries(LEVELS).every(([n, l]) => groups[n].length + l.eggs + l.finds <= l.cols * l.rows), Object.keys(sites).every((s) => DIGGERS[s])]; }""")
    assert r == [15, True, True, True]


@pytest.mark.parametrize('level,bones,eggs', [(1, 5, 1), (2, 7, 2), (3, 9, 2)])
def test_each_level_hides_the_right_things(page, level, bones, eggs):
    configure(page, dig=level); places = []
    for _ in range(2):
        enter(page, 'dig'); ready(page); items = ask(page, ITEMS)
        assert [sum(q['type'] == k for q in items) for k in ('bone', 'egg')] == [bones, eggs]
        # 땅이 열리기 전에는 아무것도 보이지 않는다
        assert ask(page, "return [...L.querySelectorAll('[data-item]')].every(n=>n.getAttribute('visibility')==='hidden')")
        places.append([(round(q['x']), round(q['y'])) for q in items])
    assert places[0] != places[1]


def test_pick_opens_and_brush_uncovers_a_bone(page):
    configure(page, dig=2); enter(page, 'dig'); ready(page); q = first(page, 'bone')
    crack(page, q, 1); assert again(page, q)['slab']
    crack(page, q, 1); assert not again(page, q)['slab'] and ask(page, BONES) == 0
    # 가만히 한 번 누르는 것으로는 흙이 다 털리지 않는다
    crack(page, q, 1); assert not again(page, q)['done']
    for _ in range(6):
        if again(page, q) is None: break
        sweep(page, q); page.wait_for_timeout(60)
    assert again(page, q) is None; page.wait_for_timeout(1700); assert ask(page, BONES) >= 1


def test_holding_still_keeps_digging(page):
    configure(page, dig=3); enter(page, 'dig'); ready(page); q = first(page, 'bone')
    page.mouse.move(q['x'], q['y']); page.mouse.down(); page.wait_for_timeout(2000); page.mouse.up()
    assert not again(page, q)['slab']


def test_egg_needs_three_knocks_and_baby_answers(page):
    configure(page, dig=1); enter(page, 'dig'); ready(page); q = first(page, 'egg'); crack(page, q, 1)
    for _ in range(6):
        if again(page, q)['done']: break
        sweep(page, q); page.wait_for_timeout(60)
    crack(page, q, 2); assert again(page, q)
    crack(page, q, 1); assert again(page, q) is None
    until(page, '() => {' + LAYER + "return Boolean(L.querySelector('[data-baby]'))}")
    page.wait_for_timeout(100); x, y = ask(page, "return at(L.querySelector('[data-baby]'))"); tap(page, x, y - 40); page.wait_for_timeout(80)
    assert ask(page, "return L.querySelector('[data-baby]').hop") > 0


def test_turning_keeps_the_dig(page):
    configure(page, dig=1); enter(page, 'dig'); ready(page); q = first(page, 'bone'); crack(page, q, 1)
    for _ in range(6):
        if again(page, q) is None: break
        sweep(page, q); page.wait_for_timeout(60)
    page.wait_for_timeout(1700); opened = lambda: ask(page, "return [L.querySelectorAll('[data-slab]').length, L.querySelectorAll('[data-part][data-on]').length, L.peek().length]")
    before = opened(); assert before[0] == 11 and before[1] >= 1
    turn(page); assert opened() == before
    for p in ask(page, ITEMS): assert 26 < p['x'] < 718 and 118 < p['y'] < 762
    dig(page); until(page, '() => {' + LAYER + "return Boolean(L.querySelector('[data-role=show]'))}")
    # 다 찾은 뒤에도 집 단추를 누를 수 있다
    page.wait_for_timeout(1200); tap(page, 62, 62); until(page, "document.getElementById('stage').dataset.scene === 'home'")


@pytest.mark.parametrize('home', ['land', 'sea', 'sky'])
def test_every_friend_comes_alive(page, home):
    """모든 친구가 살아 있던 모습으로 바뀌어 떠난다. 바다 친구는 알에서 나오지 않는다"""
    fast(page); configure(page, dig=1)
    kinds = page.evaluate("async h => { const { ART } = await import('./js/art.js'); return Object.entries(ART.dig.dinos).filter(([, d]) => d.home === h).map(([n, d]) => [n, Boolean(d.baby)]); }", home)
    assert all(b == (home != 'sea') for _, b in kinds)
    for kind, _ in kinds:
        page.evaluate("([h, k]) => { localStorage.setItem('calm-play-theme', JSON.stringify({ [`dig-${h}`]: [k] })); window.was = Math.random; Math.random = () => 0.999; }", [home, kind])
        enter(page, 'dig'); page.evaluate('() => { Math.random = window.was; }')
        for _ in range(3):  # 땅, 바다, 하늘이 차례로 나온다. 바라는 친구가 나올 때까지 한다
            ready(page); now = ask(page, 'return L.dataset.dino'); mark_done(page); dig(page)
            if now == kind: break
            until(page, '() => {' + LAYER + "return L && L.id !== 'done'}")
        assert now == kind; until(page, '() => {' + LAYER + "return L && L.id !== 'done' || document.getElementById('stage').dataset.scene === 'home'}")


def test_stuck_child_sees_a_ring(page):
    enter(page, 'dig'); ready(page); ring = lambda: float(ask(page, "return L.querySelector('[data-role=ring]').getAttribute('opacity')"))
    page.wait_for_timeout(300); assert ring() == 0
    ask(page, 'L.stuck()'); page.wait_for_timeout(150); assert ring() > 0
