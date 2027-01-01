"""내 도감: 파일을 넣고, 넘겨 보고, 다시 열어도 남고, 빼면 사라지는지. 그림은 여기서 만든 색칠 네모다"""
import base64, io, json, re
from PIL import Image
from play import *
from test_voice import SPY
import pytest


def sample(n=14):
    from conftest import SITE
    table = json.loads((SITE / 'js/voice.js').read_text().split('VOICE = ')[1].rstrip(';\n')); a, size = table['하나']
    voice = 'data:audio/mpeg;base64,' + base64.b64encode((SITE / 'voice.mp3').read_bytes()[a:a + size]).decode()
    def picture(i):
        f = io.BytesIO(); Image.new('RGB', (60, 60), (40 + i * 12, 120, 200 - i * 10)).save(f, 'JPEG')
        return 'data:image/jpeg;base64,' + base64.b64encode(f.getvalue()).decode()
    return dict(kind='calm-play-dex', version=1, title='네모 도감', tabs=True, groups=[dict(id='a', label='앞'), dict(id='b', label='뒤')],
                items=[dict(name=f'네모{i}', about='네모난 친구야. 색이 고와.', group='a' if i < 9 else 'b', picture=picture(i), voice=voice, aboutVoice=voice) for i in range(n)])


def put_in(page, data):
    tap(page, 681 if tall(page) else 1070, 62); page.wait_for_selector('.quiz'); solve_quiz(page)
    page.set_input_files('#adult [type=file]', dict(name='dex.json', mimeType='application/json', buffer=(data if isinstance(data, str) else json.dumps(data)).encode()))


def install(page):
    put_in(page, sample()); until(page, "document.querySelector('.dexbar span').textContent === '네모 14'")
    page.click('#adult .close'); until(page, "Boolean(document.querySelector('[data-game=dex]')) && document.querySelectorAll('#stage > g').length === 1")


def open_dex(page): page.evaluate("testing.app.go('dex')"); page.wait_for_selector('#dex .card')
def name(page): return page.inner_text('#dex h2')


@pytest.mark.parametrize('side', ['wide', 'tall'])
def test_put_in_browse_and_take_out(page, side):
    assert page.locator('[data-game]').count() == 14  # 넣기 전에는 아이에게 보이지 않는다
    if side == 'tall': turn(page)
    install(page)
    x, y = page.evaluate("(() => { const r = document.querySelector('[data-game=dex]').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()")
    page.evaluate(SPY); tap(page, x, y); page.wait_for_selector('#dex .card')
    assert page.locator('#dex .card').count() == 14
    page.click('#dex .tabs button:nth-child(3)'); assert page.locator('#dex .card').count() == 5
    page.click('#dex .card >> nth=0'); assert name(page) == '네모9'
    until(page, 'played.length === 2')  # 이름, 설명 차례로
    page.click('#dex .prev'); assert name(page) == '네모13'  # 고른 묶음 안에서 돈다
    r = page.locator('#dex .one img').bounding_box(); c = (r['x'] + r['width'] / 2, r['y'] + r['height'] / 2)
    drag(page, c, (c[0] - 150, c[1])); assert name(page) == '네모9'
    turn(page); assert name(page) == '네모9'; turn(page)
    page.click('#dex .all'); assert page.locator('#dex .card').count() == 5
    tap(page, 62, 62); until(page, "document.getElementById('stage').dataset.scene === 'home'"); assert page.is_hidden('#dex')
    page.reload(); until(page, 'Boolean(window.testing)'); assert page.locator('[data-game]').count() == 15  # 다시 열어도 남는다
    tap(page, 681 if tall(page) else 1070, 62); page.wait_for_selector('.quiz'); solve_quiz(page)
    page.click('.drop'); page.click('.drop'); until(page, "document.querySelector('.drop').hidden")
    page.click('#adult .close'); until(page, "document.querySelectorAll('[data-game]').length === 14")
    page.reload(); until(page, 'Boolean(window.testing)'); assert page.locator('[data-game]').count() == 14


def test_groups_gather_under_one_button(page):
    """tabs가 없는 파일은 묶음이 나뉘어 있어도 도감 이름의 단추 하나로 모인다"""
    from test_numbers import pictures
    data = sample(); del data['tabs']
    put_in(page, dict(kind='calm-play-source', version=1, parts=[data, pictures()])); until(page, "document.querySelector('.dexbar span').textContent === '네모 14, 네모 숫자 22'")
    page.click('#adult .close'); open_dex(page); assert page.locator('#dex .tabs button').all_inner_texts() == ['모두', '네모', '네모 숫자']
    page.click('#dex .tabs button >> nth=1'); assert page.locator('#dex .card').count() == 14
    page.click('#dex .card >> nth=8'); page.click('#dex .next'); assert name(page) == '네모9'  # 묶음이 바뀌는 곳도 이어서 넘어간다
    page.click('#dex .next >> nth=0'); page.click('#dex .all'); assert page.locator('#dex .card').count() == 14


def test_everything_fits_on_the_screen(page):
    install(page); open_dex(page)
    for _ in range(2):
        w, h = page.evaluate('[innerWidth, innerHeight]')
        assert page.evaluate("[...document.querySelectorAll('#dex .card span')].every(s => s.scrollWidth <= s.clientWidth)")
        page.click('#dex .card >> nth=0')
        for b in page.evaluate("[...document.querySelectorAll('#dex button, #dex .one img, #dex h2, #dex p')].map(b => { const r = b.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom] })"):
            assert b[0] >= 0 and b[1] >= 100 and b[2] <= w and b[3] <= h
        page.click('#dex .all'); turn(page)


@pytest.mark.parametrize('bad', ['그림이 아닌 글', '{}', 'null', '[]', 'script', 'remote', 'group'])
def test_a_wrong_file_changes_nothing(page, bad):
    data = sample(2)
    if bad == 'script': data['items'][1]['picture'] = 'data:image/svg+xml;base64,AAAA'
    if bad == 'remote': data['items'][1]['picture'] = 'https://example.com/a.jpg'
    if bad == 'group': data['items'][1]['group'] = 'x'
    put_in(page, data if bad in ('script', 'remote', 'group') else bad)
    until(page, "document.querySelector('.dexbar span').textContent === '" + {'script': '그림이 잘못됐어요', 'remote': '그림이 잘못됐어요', 'group': '그림이 잘못됐어요'}.get(bad, '소스파일이 아니에요') + "'")
    page.click('#adult .close'); assert page.locator('[data-game]').count() == 14


def test_names_are_text_not_markup(page):
    data = sample(1); data['items'][0]['name'] = '<b>x</b>'; data['title'] = '<i>t</i>'
    put_in(page, data); until(page, "document.querySelector('.dexbar span').textContent === '<i>t</i> 1'")
    page.click('#adult .close'); open_dex(page); assert page.inner_text('#dex .card') == '<b>x</b>'


def test_play_time_runs_and_ends_in_the_book(page):
    install(page); open_dex(page); a = page.evaluate('testing.session.used'); until(page, f'testing.session.used > {a}')
    page.evaluate('testing.session.used = testing.settings.minutes * 60 + 200'); until(page, "document.getElementById('stage').dataset.scene === 'sleep'")
    assert page.is_hidden('#dex')
    page.evaluate("testing.app.go('dex')"); assert scene(page) != 'dex'


def test_opens_offline(context, server):
    page = context.new_page(); page.goto(server.url); until(page, 'Boolean(window.testing)'); install(page)
    page.evaluate('navigator.serviceWorker.ready.then(() => true)'); server.stop(); context.set_offline(True)
    page.reload(); until(page, 'Boolean(window.testing)'); open_dex(page); assert page.locator('#dex .card').count() == 14


@pytest.mark.parametrize('side', ['wide', 'tall'])
def test_number_friends_are_in_the_book_too(page, side):
    """숫자 그림도 넣으면 도감의 묶음 하나로 나온다. 같은 숫자는 모양이 달라도 한 칸이고, 누르면 모든 모양이 함께 나온다"""
    from test_numbers import pictures
    if side == 'tall': turn(page)
    put_in(page, dict(kind='calm-play-source', version=1, parts=[sample(), pictures()])); until(page, "document.querySelector('.dexbar span').textContent === '네모 14, 네모 숫자 22'")
    page.click('#adult .close'); until(page, "Boolean(document.querySelector('[data-game=dex]')) && document.querySelectorAll('#stage > g').length === 1")
    assert '캐릭터 도감' in page.text_content('[data-game=dex]')
    open_dex(page); assert page.inner_text('#dex h1') == '캐릭터 도감' and page.locator('#dex .card').count() == 14 + 21
    top = page.evaluate("[...document.querySelectorAll('#dex .top > *, #dex .tabs button')].map(n => { const r = n.getBoundingClientRect(); return [r.left, r.right, n.scrollWidth <= n.clientWidth + 1] })")
    assert all(l >= 0 and r <= page.evaluate('innerWidth') and fits for l, r, fits in top) and top[0][1] <= top[1][0]
    page.click("#dex .tabs button:has-text('네모 숫자')"); assert page.locator('#dex .card').count() == 21
    page.evaluate(SPY); page.click('#dex .card >> nth=4'); assert name(page) == '4' and page.inner_text('#dex .side p').split('\n') == ['블록이 네 개야.', '변신! 모양이 달라져도 넷이야.']
    looks = page.evaluate("(() => { const p = document.querySelector('#dex .looks').getBoundingClientRect(); return [...document.querySelectorAll('#dex .look')].map(n => [n.offsetLeft, n.offsetLeft + n.offsetWidth, n.offsetTop, n.offsetTop + n.offsetHeight, n.closest('.looks').clientWidth, n.closest('.looks').clientHeight]) })()")
    assert len(looks) == 2 and looks[0][1] <= looks[1][0] and all(q[0] >= 0 and q[1] <= q[4] and q[2] >= 0 and q[3] <= q[5] for q in looks)
    until(page, 'played.length === 4')
    page.click('#dex .look >> nth=1'); assert name(page) == '4'
    page.click('#dex .next'); assert name(page) == '5' and page.locator('#dex .look').count() == 0 and page.inner_text('#dex .side p') == '블록이 다섯 개야.'
    page.click('#dex .prev'); assert name(page) == '4' and page.locator('#dex .look').count() == 2


def test_number_friends_alone_make_a_book(page):
    from test_numbers import pictures
    put_in(page, pictures()); until(page, "document.querySelector('.dexbar span').textContent === '네모 숫자 22'"); page.click('#adult .close')
    until(page, "document.querySelectorAll('[data-game]').length === 15"); open_dex(page); assert page.locator('#dex .card').count() == 21 and page.locator('#dex .tabs').count() == 0
    page.click('#dex .card >> nth=0'); assert page.inner_text('#dex .side p') == '블록이 하나도 없어.'


@pytest.mark.parametrize('side', ['wide', 'tall'])
def test_number_squads_stand_together(page, side):
    """무리는 숫자 뒤에 한 칸씩 나오고, 누르면 친구들이 칸 안에서 서로 겹치지 않게 모인다"""
    from test_numbers import pictures
    if side == 'tall': turn(page)
    p = pictures(); p['squads'] = [dict(name='네모 무리', about='함께 다니는 네모들이야.', items=[1, 2, 3, 4, 5, 6, 7, 8], sizes=[.3, .4, .5, .6, .7, .8, .9, 1])]
    put_in(page, dict(kind='calm-play-source', version=1, parts=[sample(), p])); until(page, "document.querySelector('.dexbar span').textContent === '네모 14, 네모 숫자 22'")
    page.click('#adult .close'); until(page, "Boolean(document.querySelector('[data-game=dex]')) && document.querySelectorAll('#stage > g').length === 1")
    open_dex(page); page.click("#dex .tabs button:has-text('네모 숫자')"); assert page.locator('#dex .card').count() == 22 and page.locator('#dex .card.team img').count() == 8
    page.click('#dex .card.team'); assert name(page) == '네모 무리' and page.inner_text('#dex .side p') == '함께 다니는 네모들이야.'
    boxes = page.evaluate("[...document.querySelectorAll('#dex .look')].map(n => [n.offsetLeft, n.offsetTop, n.offsetLeft + n.offsetWidth, n.offsetTop + n.offsetHeight])")
    w, h = page.evaluate("[document.querySelector('#dex .looks').clientWidth, document.querySelector('#dex .looks').clientHeight]")
    assert len(boxes) == 8 and all(a >= 0 and b >= 0 and c <= w and d <= h for a, b, c, d in boxes)
    assert boxes[0][3] - boxes[0][1] < boxes[1][3] - boxes[1][1]
    assert all(a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1] for i, a in enumerate(boxes) for b in boxes[i + 1:])


@pytest.mark.parametrize('bad', [dict(name='무리', about='말', items=[0, 999]), dict(name='', about='말', items=[0, 1]), dict(name='무리', about='말', items=[0]), dict(name='무리', about='말', items=[0, 1], sizes=[1])])
def test_a_broken_squad_is_refused(page, bad):
    from test_numbers import pictures
    assert page.evaluate("async (s) => { const m = await import('./js/blocks.js'); try { m.readNumbers(s); return false; } catch { return true; } }", __import__('json').dumps({**pictures(), 'squads': [bad]}))


@pytest.mark.parametrize('side', ['wide', 'tall'])
def test_many_groups_and_a_friend_with_many_looks(page, side):
    """묶음이 많아도 단추가 화면과 목록을 넘지 않고, 모습이 여럿인 친구는 한 화면에 함께 나온다"""
    from test_changers import friends
    from test_numbers import pictures as numbers
    if side == 'tall': turn(page)
    data = sample(); data['tabs'] = True; data['groups'] += [dict(id='c', label='옆 친구들'), dict(id='d', label='먼 친구들')]
    data['items'][0]['looks'] = friends()['items'][1]['looks'] * 2
    put_in(page, dict(kind='calm-play-source', version=1, parts=[data, friends(), numbers()])); page.wait_for_timeout(500)
    page.click('#adult .close'); open_dex(page)
    assert page.locator('#dex .tabs button').count() == 7
    assert page.evaluate("(() => { const top = document.querySelector('#dex .grid').getBoundingClientRect().top; return [...document.querySelectorAll('#dex .tabs button')].every((b) => { const r = b.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth && r.bottom <= top; }); })()")
    page.click('#dex .card >> nth=0'); assert page.locator('#dex .look').count() == 4


def test_wrong_looks_change_nothing(page):
    data = sample(2); data['items'][0]['looks'] = [dict(w=1, h=1, picture='https://example.com/a.png')] * 2
    put_in(page, data); until(page, "document.querySelector('.dexbar span').textContent === '그림이 잘못됐어요'")
