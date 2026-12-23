"""열 게임을 모든 난이도에서 처음부터 끝까지 해 본다"""
from play import *
import pytest

LEVELS = [('friends', 'friends', v) for v in (4, 6, 8)] + [('stones', 'stones', v) for v in (4, 6, 8)] + [('mirror', 'mirror', v) for v in (2, 3, 4)] \
    + [('cards', 'cards', v) for v in (12, 16, 20, 24)] + [('hidden', 'hidden', v) for v in (8, 12, 16)] \
    + [('market', 'market', v) for v in (5, 10, 15)] + [('sounds', 'sounds', v) for v in (2, 3, 4)] \
    + [('numbers', 'numbers', v) for v in (5, 10, 20)] + [('blend', 'blend', v) for v in (1, 2, 3)] + [('trace', 'trace', v) for v in (10, 20, 30)]

@pytest.mark.parametrize('game,key,level', LEVELS)
def test_play_to_the_end(page, game, key, level):
    configure(page, **{key: level}); fast(page)
    enter(page, game)
    for i in range(ROUNDS[game]):
        ready(page); mark_done(page)
        PLAY[game](page)
        if i < ROUNDS[game] - 1: until(page, '() => {' + LAYER + "return L && L.id !== 'done'}")
    until(page, "document.getElementById('stage').dataset.scene === 'home'")

def test_wrong_home_sends_friend_back(page):
    enter(page, 'friends'); ready(page)
    who, home, wrong = ask(page, "const p=L.querySelector('[data-pet]'),w=p.dataset.pet,d=[...L.querySelectorAll('[data-door]')].find(d=>d.dataset.door!==w);return [w,[p.pos.x,p.pos.y],[d.pos.x,d.pos.y]]")
    drag(page, (home[0], home[1] - 40), (wrong[0], wrong[1] - 60)); page.wait_for_timeout(900)
    assert ask(page, f"const p=L.querySelector('[data-pet={who}]').pos;return [p.x,p.y]") == pytest.approx(home)

def test_mirror_mistake_can_be_fixed(page):
    configure(page, mirror=2); fast(page); enter(page, 'mirror'); ready(page)
    x, y, want = ask(page, "const s=L.querySelector('[data-spot]').spot;return [s.x,s.y,s.want]")
    tap(page, 322 + (want + 1) % 5 * 122, 690); tap(page, x, y)
    mirror(page)
    until(page, '() => {' + LAYER + "return L && L.dataset && ![...L.querySelectorAll('[data-spot]')].some(g=>g.spot.kind!==null)}")

def test_free_garden_has_no_right_answer(page):
    configure(page, mirror=0); fast(page); enter(page, 'mirror'); ready(page)
    spots = ask(page, "return [...L.querySelectorAll('[data-spot]')].map(g=>[g.spot.x,g.spot.y])")
    assert len(spots) == 24
    tap(page, 322, 690)
    for s in spots: tap(page, *s)
    page.wait_for_timeout(300)
    assert scene(page) == 'mirror'

def test_mismatched_cards_turn_back_and_third_tap_is_ignored(page):
    enter(page, 'cards'); ready(page)
    c = ask(page, "return [...L.querySelectorAll('[data-card]')].map(c=>[c.pos.x,c.pos.y,c.dataset.card])")
    a = c[0]; b = next(q for q in c if q[2] != a[2]); d = next(q for q in c if q not in (a, b))
    for q in (a, b, d): tap(page, q[0], q[1])
    page.wait_for_timeout(400)
    shown = lambda: ask(page, '''return [...L.querySelectorAll('[data-card]')].filter(c=>c.querySelector('rect[fill="#f1eadb"]')).length''')
    assert shown() == 2
    until(page, '() => {' + LAYER + '''return [...L.querySelectorAll('[data-card]')].every(c=>!c.querySelector('rect[fill="#f1eadb"]'))}''')

def test_second_finger_is_ignored(page):
    enter(page, 'friends'); ready(page)
    x, y = ask(page, "const p=L.querySelector('[data-pet]').pos;return [p.x,p.y]")
    page.mouse.move(x, y - 40); page.mouse.down(); page.mouse.move(500, 400, steps=4)
    page.evaluate("""() => { for (const t of ['pointerdown', 'pointermove', 'pointerup']) document.querySelector('[data-role=home]').dispatchEvent(new PointerEvent(t, { pointerId: 77, clientX: 62, clientY: 62, bubbles: true })) }""")
    assert scene(page) == 'friends'
    page.mouse.up()

def test_grabbing_a_wiggling_friend_does_not_snap_back(page):
    enter(page, 'friends'); ready(page)
    x, y = ask(page, "const p=L.querySelector('[data-pet]');p.id='pet';return [p.pos.x,p.pos.y]")
    tap(page, x, y - 40); page.wait_for_timeout(100)
    page.mouse.move(x, y - 40); page.mouse.down(); page.mouse.move(560, 300, steps=4); page.wait_for_timeout(900)
    pos = page.evaluate("({ ...document.getElementById('pet').pos })")
    page.mouse.up()
    assert (round(pos['x']), round(pos['y']), pos['rot']) == (560, 355, 0)

def test_tray_slots_are_big_enough_for_small_fingers(page):
    configure(page, stones=8); enter(page, 'stones'); ready(page)
    page.wait_for_timeout(500)
    for x, y in ask(page, "return [...L.querySelectorAll('g')].filter(n=>n.piece).map(n=>{const r=n.getBoundingClientRect();return [r.width,r.height]})"):
        assert x >= 44 and y >= 44

def test_interrupted_drag_returns_piece_to_tray(page):
    enter(page, 'stones'); ready(page)
    x, y = ask(page, "const n=[...L.querySelectorAll('g')].find(n=>n.piece);n.id='one';return [n.pos.x,n.pos.y]")
    page.mouse.move(x, y); page.mouse.down(); page.mouse.move(500, 300, steps=4)
    page.evaluate("async () => (await import('./js/core.js')).dropTouch()"); page.wait_for_timeout(600)
    assert page.evaluate("(() => { const p = document.getElementById('one').pos; return [p.x, p.y] })()") == pytest.approx([x, y])
    page.mouse.up()

def test_twin_garden_copies_without_flipping(page):
    fast(page); enter(page, 'mirror'); ready(page)
    spots = ask(page, "return [...L.querySelectorAll('[data-spot]')].map(g=>[g.spot.x-g.spot.twin.x,g.spot.y-g.spot.twin.y,g.spot.want-g.spot.twin.want])")
    assert len(spots) == 12 and all(s == [472, 0, 0] for s in spots)
