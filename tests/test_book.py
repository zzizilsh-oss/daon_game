"""내 그림책: 넣기 전에는 보이지 않고, 넣으면 색칠하기에서 골라 칠하고, 이어 칠하고, 빼면 사라지는지. 그림은 여기서 만든 네모다"""
import base64, io, json

import pytest
from PIL import Image
from play import *
from test_draw import alive, go_home, pick_again
from test_voice import SPY


def sample(n=12):
    from conftest import SITE
    table = json.loads((SITE / 'js/voice.js').read_text().split('VOICE = ')[1].rstrip(';\n')); a, size = table['하나']
    voice = 'data:audio/mpeg;base64,' + base64.b64encode((SITE / 'voice.mp3').read_bytes()[a:a + size]).decode()
    def item(i):
        f = io.BytesIO(); w, h = (500, 700) if i % 2 else (560, 520); Image.new('RGB', (w, h), (40 + i * 12, 120, 200 - i * 10)).save(f, 'JPEG')
        ring = lambda a, b: f'M{a} {a}L{b[0]} {a}L{b[0]} {b[1]}L{a} {b[1]}Z'
        return dict(name=f'네모{i}', w=w, h=h, line=ring(50, (w - 50, h - 50)) + ring(60, (w - 60, h - 60)), edge=ring(40, (w - 40, h - 40)), place='sea' if i == 1 else 'snow',
                    paint='data:image/jpeg;base64,' + base64.b64encode(f.getvalue()).decode(), voice=dict(start=voice, done=voice))
    return dict(kind='calm-play-book', version=1, title='네모 책', items=[item(i) for i in range(n)])


def put_in(page, data=None): page.evaluate("async (s) => (await import('./js/book.js')).keepBook(s)", json.dumps(data or sample()))
def click(page, css):
    r = page.locator(css).last.bounding_box(); tap(page, r['x'] + r['width'] / 2, r['y'] + r['height'] / 2)
SHELF = "document.querySelectorAll('#stage > g').length === 1 && document.querySelector('[data-role=shelf]')?.parentNode.getAttribute('opacity') === '1'"


def choose(page):
    """색칠하기에서 그림책을 고르고 차례까지 간다"""
    fast(page); page.evaluate("testing.app.go('draw')")
    for mode in ('paint', 'book'): until(page, f"document.querySelectorAll('#stage > g').length === 1 && Boolean(document.querySelector('[data-mode={mode}]'))"); page.wait_for_timeout(60); click(page, f'[data-mode={mode}]')
    until(page, "Boolean(document.querySelector('[data-role=skip]'))"); tap(page, *((372, 1030) if tall(page) else (1030, 670))); until(page, SHELF)
def pick(page, name): click(page, f'[data-page="{name}"]'); until(page, '() => {' + LAYER + "return Boolean(L?.sheet) && !L.querySelector('[data-role=shelf]')}")


@pytest.mark.parametrize('side', ['wide', 'tall'])
def test_pick_paint_and_come_alive(page, side):
    if side == 'tall': turn(page)
    put_in(page); page.evaluate(SPY); choose(page)
    per = 9 if side == 'tall' else 10; assert page.locator('[data-page]').count() == per
    click(page, '[data-role=shelf] [data-role=next]'); assert page.locator('[data-page]').count() == 12 - per
    click(page, '[data-role=shelf] [data-role=prev]')
    for name in ('네모1', '네모2'):  # 바다와 눈밭
        until(page, SHELF); pick(page, name); at = paper(page)
        assert ask(page, "return Boolean(L.querySelector('[data-role=whole]'))") == (side == 'wide')
        stroke(page, [at(.3, .3), at(.7, .5), at(.3, .7)], 1); assert lines_drawn(page) == 1
        tap(page, *role(page, 'done')); alive(page); assert ask(page, "return L.querySelector('[data-role=painted]').childNodes.length") == 2
    until(page, "document.getElementById('stage').dataset.scene === 'home'")


def test_everything_fits_on_the_screen(page):
    put_in(page)
    for _ in range(2):
        choose(page); w, h = page.evaluate('[innerWidth, innerHeight]')
        for r in page.evaluate("[...document.querySelectorAll('[data-page]')].map(n => { const r = n.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom] })"): assert r[0] >= 0 and r[1] >= 130 and r[2] <= w and r[3] <= h
        turn(page); assert page.locator('[data-page]').count() == (9 if tall(page) else 10); turn(page)  # 고르는 중에 돌려도 된다
        pick(page, '네모1')
        for _ in range(2):  # 칠하는 중에 돌려도 종이와 완성 그림이 화면 안에 있다
            w, h = page.evaluate('[innerWidth, innerHeight]'); at = paper(page)
            for x, y in (at(0, 0), at(1, 1)): assert 0 <= x <= w and 0 <= y <= h
            assert ask(page, "return Boolean(L.querySelector('[data-role=whole], [data-role=peek]'))"); turn(page)
        turn(page)


@pytest.mark.parametrize('side', ['wide', 'tall'])
def test_painting_can_be_continued(page, side):
    if side == 'tall': turn(page)
    put_in(page); choose(page); pick(page, '네모3'); at = paper(page); stroke(page, [at(.3, .3), at(.7, .5)], 1); go_home(page)
    page.reload(); until(page, 'Boolean(window.testing)'); until(page, "async () => Boolean((await import('./js/book.js')).bookPack())"); fast(page)
    pick_again(page); assert lines_drawn(page) == 1 and ask(page, "return Boolean(L.querySelector('path[fill-rule=evenodd]'))")
    go_home(page); page.evaluate("async () => (await import('./js/book.js')).dropBook()")  # 그림책을 빼면 이어 칠할 것도, 고를 것도 없다
    page.evaluate("testing.app.go('draw')"); until(page, "document.querySelectorAll('#stage > g').length === 1 && Boolean(document.querySelector('[data-mode=paint]'))"); assert page.locator('[data-mode=again]').count() == 0
    page.wait_for_timeout(60); click(page, '[data-mode=paint]'); until(page, "Boolean(document.querySelector('[data-mode=dino]'))"); assert page.locator('[data-mode=book]').count() == 0


@pytest.mark.parametrize('bad', ['kind', 'line', 'paint', 'same', 'empty', 'voice'])
def test_a_wrong_book_is_refused(page, bad):
    d = sample(2)
    if bad == 'kind': d['kind'] = 'calm-play-dex'
    if bad == 'line': d['items'][0]['line'] = 'M0 0"/><script>1</script>'
    if bad == 'paint': d['items'][1]['paint'] = 'https://example.com/a.png'
    if bad == 'same': d['items'][1]['name'] = d['items'][0]['name']
    if bad == 'empty': d['items'] = []
    if bad == 'voice': d['items'][0]['voice']['start'] = 'data:text/html;base64,AAAA'
    assert page.evaluate("async (s) => { const m = await import('./js/book.js'); try { await m.keepBook(s); return 'kept' } catch { return m.bookPack() } }", json.dumps(d)) is None
