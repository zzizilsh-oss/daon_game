"""모든 게임을 모든 난이도에서 처음부터 끝까지 해 본다"""
from play import *
import pytest

LEVELS = [('puzzle', 'puzzle', v) for v in (1, 2)] + [('maze', 'maze', v) for v in (1, 2, 3)] + [('mirror', 'mirror', v) for v in (2, 3, 4)] \
    + [('cards', 'cards', v) for v in (12, 16, 20, 24)] + [('hidden', 'seek', v) for v in (15, 24, 36, 48)] \
    + [('market', 'market', v) for v in (5, 10, 15)] + [('sounds', 'sounds', v) for v in (2, 3, 4)] \
    + [('draw', 'draw', v) for v in (0, 1, 2)] + [('blend', 'blend', v) for v in (1, 2, 3)] + [('trace', 'trace', v) for v in (10, 20, 30)] + [('fishing', 'fishing', v) for v in (1, 2, 3)] + [('dig', 'dig', v) for v in (1, 2, 3)] + [('tangram', 'tangram', v) for v in (1, 2, 3)] + [('numbers', 'numbers', v) for v in (5, 9)]

@pytest.mark.parametrize('game,key,level', LEVELS)
def test_play_to_the_end(page, game, key, level):
    configure(page, **{key: level}); fast(page)
    enter(page, game)
    for i in range(ROUNDS[game]):
        ready(page); mark_done(page)
        PLAY[game](page)
        if i < ROUNDS[game] - 1: until(page, '() => {' + LAYER + "return L && L.id !== 'done'}")
    until(page, "document.getElementById('stage').dataset.scene === 'home'")

def test_mirror_mistake_can_be_fixed(page):
    configure(page, mirror=2); fast(page); enter(page, 'mirror'); ready(page)
    x, y, want = ask(page, "const s=L.querySelector('[data-spot]');return [...at(s),s.plot.want]")
    tap(page, 322 + (want + 1) % 5 * 122, 690); tap(page, x, y)
    mirror(page)
    until(page, '() => {' + LAYER + "return L && L.dataset && ![...L.querySelectorAll('[data-spot]')].some(g=>g.plot.kind!==null)}")

def test_free_garden_has_no_right_answer(page):
    configure(page, mirror=0); fast(page); enter(page, 'mirror'); ready(page)
    spots = ask(page, "return [...L.querySelectorAll('[data-spot]')].map(at)")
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

def test_interrupted_drag_returns_piece_to_tray(page):
    enter(page, 'blend'); ready(page)
    x, y = ask(page, "const n=L.querySelector('[data-letter]');n.id='one';return [n.pos.x,n.pos.y]")
    page.mouse.move(x, y); page.mouse.down(); page.mouse.move(500, 300, steps=4)
    page.evaluate("async () => (await import('./js/core.js')).dropTouch()"); page.wait_for_timeout(600)
    assert page.evaluate("(() => { const p = document.getElementById('one').pos; return [p.x, p.y] })()") == pytest.approx([x, y])
    page.mouse.up()

def test_twin_garden_copies_without_flipping(page):
    fast(page); enter(page, 'mirror'); ready(page)
    spots = ask(page, "return [...L.querySelectorAll('[data-spot]')].map(g=>{const [x,y]=at(g),[u,v]=at(g.plot.twin.g);return [x-u,y-v,g.plot.want-g.plot.twin.want]})")
    assert len(spots) == 12 and all(s == [472, 0, 0] for s in spots)
