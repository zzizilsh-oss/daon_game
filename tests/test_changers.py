"""변신하는 친구: 넣으면 도감에 한 친구가 한 칸으로 나오고, 누르면 모든 모습이 함께 나온다. 그림은 여기서 만든 색칠 네모다"""
import base64, io
from PIL import Image
from play import *
from test_dex import put_in
import pytest


def friends(count=5):
    def look(i, w, h):
        f = io.BytesIO(); Image.new('RGB', (w, h), (i * 30, 120, 90)).save(f, 'WEBP')
        return dict(w=w, h=h, picture='data:image/webp;base64,' + base64.b64encode(f.getvalue()).decode())
    items = [dict(name=f'네모 {i}', looks=[look(i, 60, 90), look(i, 120, 50)][:1 + (i > 0)], **(dict(about='변신하면 길어져.') if i else {})) for i in range(count)]
    return dict(kind='calm-play-changers', version=1, title='변신 네모', items=items)


def give(page):
    put_in(page, friends()); until(page, "document.querySelector('.dexbar span').textContent === '변신 네모 5'"); page.click('#adult .close')
    page.evaluate("testing.app.go('dex')"); until(page, "document.querySelectorAll('#dex .card').length === 5")


@pytest.mark.parametrize('side', ['wide', 'tall'])
def test_every_look_comes_together(page, side):
    if side == 'tall': turn(page)
    give(page)
    page.click('#dex .card >> nth=1'); assert page.locator('#dex .look').count() == 2
    assert page.inner_text('#dex h2') == '네모 1' and '길어져' in page.inner_text('#dex p')
    page.wait_for_timeout(1200)  # 두 모습이 모두 판 안에 들어 있고 겹치지 않는다
    assert page.evaluate("""() => { const p = document.querySelector('#dex .looks').getBoundingClientRect(), [a, b] = [...document.querySelectorAll('#dex .look')].map((n) => n.getBoundingClientRect());
      return a.left >= p.left && a.right <= b.left && b.right <= p.right && Math.max(a.bottom, b.bottom) <= p.bottom; }""")
    page.click('#dex .prev'); assert page.inner_text('#dex h2') == '네모 0' and page.locator('#dex .look').count() == 0  # 모습이 하나뿐인 친구


def test_stays_after_reload_and_can_be_taken_out(page):
    give(page); page.reload(); until(page, 'window.testing')
    page.evaluate("testing.app.go('dex')"); until(page, "document.querySelectorAll('#dex .card').length === 5")
    page.evaluate("import('./js/changers.js').then((m) => m.dropChangers())"); until(page, "localStorage.getItem('calm-play-changers') === null")


@pytest.mark.parametrize('spoil', [lambda p: p.update(version=2), lambda p: p.update(items=[]), lambda p: p['items'][0].update(looks=[]), lambda p: p['items'][0].update(name=''), lambda p: p['items'][1]['looks'][1].update(picture='https://a.b/c.png'), lambda p: p['items'][1]['looks'][0].update(w=0), lambda p: p['items'][0].update(voice='https://a.b/c.mp3')])
def test_wrong_files_change_nothing(page, spoil):
    p = friends(); spoil(p); put_in(page, p); page.wait_for_timeout(300)
    assert page.evaluate("localStorage.getItem('calm-play-changers')") is None
