"""막혔을 때의 도움, 끝나기 전 예고, 찾은 물건의 이름, 칸을 벗어나지 않는 그림"""
import pytest
from play import *


@pytest.fixture(params=['wide', 'tall'])
def side(page, request):
    if request.param == 'tall': turn(page)
    return page


@pytest.mark.parametrize('game', ['sounds', 'blend'])
def test_two_misses_give_the_sound_and_four_show_the_letter(side, game):
    pg = side; enter(pg, game); ready(pg); pg.wait_for_timeout(500)
    want, x, y = ask(pg, "const h=L.querySelector('[data-hole]');return [h.dataset.hole,...at(h)]")
    ch = ask(pg, f"const holes=[...L.querySelectorAll('[data-hole]')].map(h=>h.dataset.hole),v=/[ㅏ-ㅣ]/;return [...L.querySelectorAll('[data-letter]')].map(n=>n.dataset.letter).find(c=>!holes.includes(c)&&v.test(c)===v.test('{want}'))")
    glow = lambda: ask(pg, "return L.querySelectorAll('[data-hole] [fill=\"#f3d58c\"]').length")
    turned = f"return document.querySelector('[data-letter={want}]').getAttribute('transform')"
    for i in range(1, 5):
        still = ask(pg, turned); drag(pg, ask(pg, f"return at(L.querySelector('[data-letter={ch}]'))"), (x, y)); pg.wait_for_timeout(250)
        assert glow() == (i >= 2) and (ask(pg, turned) != still) == (i == 4); pg.wait_for_timeout(700)
    drag(pg, ask(pg, f"return at(L.querySelector('[data-letter={want}]'))"), (x, y)); pg.wait_for_timeout(300); assert glow() == 0


def test_last_round_is_announced_once(side):
    pg = side; fast(pg); enter(pg, 'cards'); ready(pg); there = lambda: pg.evaluate("document.querySelectorAll('[data-role=last]').length")
    assert there() == 0
    fast(pg, 1); pg.evaluate("testing.session.used = testing.settings.minutes * 60"); until(pg, "document.querySelectorAll('[data-role=last]').length === 1")
    a, b, c, d = pg.evaluate("(() => { const r = document.querySelector('[data-role=last]').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom] })()"); assert a > 104 and b > 0 and c < pg.viewport_size['width'] - 104 and d < 104
    fast(pg, 60); until(pg, "!document.querySelector('[data-role=last]')"); pg.wait_for_timeout(1500); assert there() == 0
    cards(pg); until(pg, "document.getElementById('stage').dataset.scene === 'sleep'")  # 하던 판을 마치면 자러 간다


def test_announcement_waits_for_the_story(page):
    enter(page, 'cards', story=True); page.evaluate("testing.session.used = testing.settings.minutes * 60"); page.wait_for_timeout(1500)
    assert not page.evaluate("Boolean(document.querySelector('[data-role=last]'))")
    tap(page, 1030, 670); until(page, "Boolean(document.querySelector('[data-role=last]'))")


def test_found_things_show_their_names(side):
    pg = side; configure(pg, seek=48); enter(pg, 'hidden'); ready(pg); seek_ready(pg); w, h = pg.viewport_size['width'], pg.viewport_size['height']
    for _ in range(15):
        label = find(pg, ask(pg, "return L.seek().left")[0]); pg.wait_for_timeout(600)  # 다 떠오른 뒤. 물건 그림은 칸만 잘라 보여 주므로 둘레의 동그라미와 이름표로 잰다
        a, b, c, d = ask(pg, f"const r=[...[...L.querySelectorAll('[data-name={label}]')].at(-1).querySelectorAll('circle, rect')].map((n) => n.getBoundingClientRect()), side = (f, k) => Math[f](...r.map((b) => b[k]));return [side('min', 'left'), side('min', 'top'), side('max', 'right'), side('max', 'bottom')]")
        assert a >= 0 and c <= w and b >= 60 and d <= h


def test_word_pictures_stay_in_their_boxes(side):
    pg = side
    for count in (2, 3, 4):
        bad = pg.evaluate("""async (count) => { const { ART } = await import('./js/art.js'), { fitted } = await import('./js/ui.js'), { put, stage } = await import('./js/core.js'), { words, longWords } = ART.learn, bad = [];
          for (const [w, art] of [...Object.entries(words), ...Object.entries(longWords)]) { const n = put(stage, art), fit = fitted(n), b = n.getBBox();
            for (const [x, y, k, bw, bh] of [[0, 258, count === 4 ? 1.75 : 2.1, count === 4 ? 196 : 252, 232], [-187, 0, { 2: 2.1, 3: 1.7, 4: 1.3 }[count], 250, { 2: 270, 3: 194, 4: 140 }[count]]]) {
              const [px, py, s] = fit([x, y, k], bw, bh); if (px + b.x * s < x - bw / 2 - .1 || px + (b.x + b.width) * s > x + bw / 2 + .1 || py + b.y * s < y - bh / 2 - .1 || py + (b.y + b.height) * s > y + bh / 2 + .1) bad.push(w); }
            n.remove(); } return bad; }""", count)
        assert bad == []


def test_card_pictures_stay_on_the_card(page):
    """가장 작은 카드(24장)에서도 그림이 카드 밖으로 나가지 않는다"""
    bad = page.evaluate("""async () => { const { ART } = await import('./js/art.js'), { put, stage } = await import('./js/core.js'), bad = [], cw = (872 - 14 * 5) / 6, ch = (572 - 14 * 3) / 4;
      for (const [deck, { faces }] of Object.entries(ART.decks)) faces.forEach((f, i) => { const k = Math.min((ch - 24) / 112, (cw - 18) / 118, 1.25), n = put(stage, `<g>${f}</g>`), b = n.getBBox(); n.remove();
        if (b.x * k < -cw / 2 + 3 || (b.x + b.width) * k > cw / 2 - 3 || b.y * k < -ch / 2 + 3 || (b.y + b.height) * k > ch / 2 - 3) bad.push([deck, i, b.x * k, (b.x + b.width) * k, b.y * k, (b.y + b.height) * k, cw / 2, ch / 2]); });
      return bad; }""")
    assert bad == []
