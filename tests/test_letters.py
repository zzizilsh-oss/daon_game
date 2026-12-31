"""글자 친구의 그림: 넣으면 한글 놀이와 도감에 나오고, 없는 글자는 앱의 친구가 나온다. 그림은 여기서 만든 색칠 네모다"""
import base64, io
from PIL import Image
from play import *
from test_dex import put_in
import pytest


def pictures(letters):
    items = []
    for i, ch in enumerate(letters):
        f = io.BytesIO(); w, h = (120, 40) if ch in 'ㅗㅜㅡ' else (60, 90); Image.new('RGB', (w, h), (i * 11, 120, 90)).save(f, 'WEBP')
        items.append(dict(ch=ch, w=w, h=h, picture='data:image/webp;base64,' + base64.b64encode(f.getvalue()).decode()))
    return dict(kind='calm-play-letters', version=1, title='네모 글자', items=items)


SOME = 'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎㅏㅓㅗㅜㅡㅣ'
def give(page):
    put_in(page, pictures(SOME)); until(page, "document.querySelector('.dexbar span').textContent === '네모 글자 20'"); page.click('#adult .close')


@pytest.mark.parametrize('side', ['wide', 'tall'])
@pytest.mark.parametrize('game', ['sounds', 'blend'])
def test_pictures_stand_in_for_the_friends(page, game, side):
    give(page)
    if side == 'tall': turn(page)
    fast(page); enter(page, game); ready(page)
    for ch, look, words in ask(page, "return [...L.querySelectorAll('[data-letter]')].map(n => [n.dataset.letter, n.querySelector('[data-look]')?.dataset.look ?? null, n.querySelectorAll('text').length])"):
        assert (look, words) == ((ch, 0) if ch in SOME else (None, 1))
    mark_done(page); (sounds if game == 'sounds' else blend)(page); ready(page)  # 끝까지 할 수 있다


def test_written_letter_wakes_up(page):
    give(page); fast(page); enter(page, 'trace', mode='hangul'); ready(page)
    ch = ask(page, 'return L.letter'); fast(page, 3); trace(page)
    if ch in SOME: until(page, f"Boolean(document.querySelector('[data-look=\"{ch}\"]'))")


def test_book_shows_letters_and_reads_them(page):
    give(page); page.evaluate("testing.app.go('dex')"); until(page, "document.querySelectorAll('#dex .card').length === 20")
    page.click('#dex .card'); assert page.inner_text('#dex h2') == 'ㄱ' and '기역' in page.inner_text('#dex p')
    # 들려줄 말이 모두 앱의 소리에 있다
    assert page.evaluate("""async (all) => { const { glyphDone } = await import('./js/lines.js'), { LETTER_NAMES } = await import('./js/korean.js'), { VOICE } = await import('./js/voice.js');
      return [...all].flatMap((ch) => [LETTER_NAMES[ch], glyphDone(ch)[1]]).filter((s) => !VOICE[s]); }""", SOME) == []


@pytest.mark.parametrize('spoil', [lambda p: p.update(version=2), lambda p: p.update(items=[]), lambda p: p['items'][0].update(ch='가'), lambda p: p['items'][1].update(ch='ㄱ'), lambda p: p['items'][0].update(picture='https://a.b/c.png'), lambda p: p['items'][0].update(w=0)])
def test_wrong_files_change_nothing(page, spoil):
    p = pictures(SOME); spoil(p); put_in(page, p); page.wait_for_timeout(300)
    assert page.evaluate("localStorage.getItem('calm-play-letters')") is None


@pytest.mark.parametrize('level', [1, 2, 3])
def test_blend_is_all_letter_pictures(page, level):
    """다른 친구들이 함께 들어 있어도 글자 합치기에는 글자 친구만 나온다. 그림이 없는 글자는 앱의 글자 친구다"""
    from test_family import family_file, source
    put_in(page, source(family_file(), pictures(SOME))); until(page, "/네모 글자 20/.test(document.querySelector('.dexbar span').textContent)"); page.click('#adult .close')
    configure(page, blend=level); fast(page); enter(page, 'blend')
    for _ in range(4):
        ready(page)
        letters, cheers, others = ask(page, "const look=(n)=>n.querySelector('[data-look]')?.dataset.look??null;return [[...L.querySelectorAll('[data-letter],[data-hole]')].map(n=>[n.dataset.letter??n.dataset.hole,look(n)]),[...L.querySelectorAll('[data-role=cheer]')].map(look),L.querySelectorAll('image').length-L.querySelectorAll('[data-look]').length]")
        assert all(look == (ch if ch in SOME else None) for ch, look in letters) and len(set(cheers)) == 2 and None not in cheers and others == 0
        ask(page, 'window.now = L'); blend(page); until(page, '!now.isConnected', 30)
