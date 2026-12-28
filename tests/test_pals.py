"""도감 친구들이 다른 놀이에도 나오는지. 그림은 여기서 만든 동그라미 친구이고 이름도 지어낸 것이다"""
import base64, io, json, math
import pytest
from PIL import Image, ImageDraw
from play import *
from test_dex import put_in, sample
from test_voice import SPY

NAMES = ['가나링', '다라링', '마바링', '사아링', '자차링', '카타링', '파하링', '거너링', '더러링', '머버링']


def pals_file(**change):
    def art(i, ink):
        im = Image.new('RGBA', (240, 300)); d = ImageDraw.Draw(im); fill = None if ink else (60 + i * 18, 150, 220 - i * 14, 255)
        d.ellipse((4, 4, 236, 296), fill=fill, outline=(75, 68, 61, 255), width=5); d.ellipse((70, 100, 96, 130), fill=(75, 68, 61, 255)); d.ellipse((144, 100, 170, 130), fill=(75, 68, 61, 255))
        f = io.BytesIO(); im.save(f, 'WEBP'); return 'data:image/webp;base64,' + base64.b64encode(f.getvalue()).decode()
    edge = [round(v, 4) for k in range(120) for v in (.4 + .387 * math.sin(k * math.pi / 60), .5 - .487 * math.cos(k * math.pi / 60))]
    old = sample(len(NAMES) + 1); voice = old['items'][0]['voice']  # 마지막 하나는 도감에만 있는 친구
    for i, (a, n) in enumerate(zip(old['items'], NAMES)): a.update(name=n, cut=art(i, False), line=art(i, True), edge=edge, ratio=.8, parts=[voice] * 3)
    old['items'][0].update(change)
    return {**old, 'version': 2, 'title': '동그라미 도감'}


def bring(pg, data=None):
    put_in(pg, data or pals_file()); until(pg, "document.querySelector('.dexbar span').textContent === '동그라미 도감 11'")


def close(pg): pg.click('#adult .close'); until(pg, "Boolean(document.querySelector('[data-game=dex]')) && document.querySelectorAll('#stage > g').length === 1")
# 판마다 어떤 도감 그림이 나왔는지 적어 둔다. 카드와 그림은 뒤집거나 다 이어야 나타난다. 여기 선 그림은 모두 똑같아 한 장으로 센다
WATCH = """() => new MutationObserver((all) => all.forEach((m) => m.addedNodes.forEach((n) => { if (n.nodeType !== 1) return;
  for (const i of [n, ...n.querySelectorAll('image')]) { if (!i.matches('image[href^="data:"]')) continue; const layer = i.closest('#stage > g > g'); if (layer) (layer.guests ??= new Set()).add(i.getAttribute('href')); } })))
  .observe(document.getElementById('stage'), { childList: true, subtree: true })"""
def guests(pg): return ask(pg, "return new Set([...L.querySelectorAll('image[href^=\"data:\"]')].map(n => n.getAttribute('href'))).size")


@pytest.mark.parametrize('side', ['wide', 'tall'])
@pytest.mark.parametrize('game,mode,seen', [('cards', None, [6, 0]), ('sounds', None, [2, 2, 2]), ('market', None, [3, 2, 1]), ('maze', None, [2, 2, 2]),
                                            ('mirror', None, [5, 5, 0]), ('fishing', None, [4, 4, 4]), ('trace', 'picture', [1, 0, 1]), ('draw', 'copy', [2, 2]), ('draw', 'paint', [3, 3])])
def test_guests_join_and_the_game_still_ends(page, side, game, mode, seen):
    if side == 'tall': turn(page)
    bring(page); close(page); fast(page); configure(page, cards=12); page.evaluate(WATCH)
    if game == 'draw':  # 고르는 칸이 하나 늘어 자리를 직접 찾는다
        page.evaluate("testing.app.go('draw')"); pick_mode(page, mode); pick_mode(page, 'pal'); skip(page)
    else: enter(page, game, mode=mode)
    for want in seen:
        ready(page); ask(page, "window.now = L"); PLAY[game](page); ask(page, "now.id = 'done'")
        until(page, '!now.isConnected', 30); assert page.evaluate('now.guests?.size ?? 0') == want
    until(page, "document.getElementById('stage').dataset.scene === 'home'", 40)


def pick_mode(pg, mode):
    until(pg, f"document.querySelectorAll('#stage > g').length === 1 && Boolean(document.querySelector('[data-mode={mode}]'))")
    b = pg.evaluate(f"(() => {{ const r = document.querySelector('[data-mode={mode}] rect').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2] }})()"); tap(pg, *b)


def skip(pg):
    until(pg, "Boolean(document.querySelector('[data-role=skip]'))"); tap(pg, *((372, 1030) if tall(pg) else (1030, 670))); until(pg, "!document.querySelector('[data-story]')")


@pytest.mark.parametrize('side', ['wide', 'tall'])
def test_five_choices_fit_without_touching(page, side):
    if side == 'tall': turn(page)
    bring(page); close(page); fast(page); page.evaluate("testing.app.go('draw')"); pick_mode(page, 'copy')
    until(page, "document.querySelectorAll('[data-mode]').length === 5")
    boxes = page.evaluate("[...document.querySelectorAll('[data-mode] rect:nth-child(2)')].map(b => { const r = b.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom] })"); w, h = page.evaluate('[innerWidth, innerHeight]')
    for i, a in enumerate(boxes):
        assert a[0] >= 0 and a[1] >= 100 and a[2] <= w and a[3] <= h
        assert all(a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1] for b in boxes[i + 1:])


def test_switch_off_brings_the_old_games_back(page):
    bring(page); assert page.is_visible('.dexbar .join'); page.click('[data-sw=pals]'); close(page); fast(page)
    for game, mode in [('cards', None), ('maze', None), ('market', None), ('trace', 'picture'), ('mirror', None), ('fishing', None), ('sounds', None)]:
        enter(page, game, mode=mode); ready(page); assert guests(page) == 0; page.evaluate("testing.app.go('home')"); until(page, "document.querySelectorAll('#stage > g').length === 1 && document.getElementById('stage').dataset.scene === 'home'")
    enter(page, 'draw', mode='copy')
    page.reload(); until(page, 'Boolean(window.testing)'); assert page.evaluate('testing.settings.pals') is False  # 다시 열어도 꺼져 있다


def test_a_book_without_game_pictures_changes_no_game(page):
    put_in(page, sample()); until(page, "document.querySelector('.dexbar span').textContent === '네모 도감 14'"); assert page.is_hidden('.dexbar .join')
    close(page); fast(page); enter(page, 'cards'); ready(page); assert guests(page) == 0


def test_a_name_is_read_by_its_own_voice(page):
    bring(page); close(page); fast(page); enter(page, 'sounds'); ready(page)
    spot = ask(page, f"return at([...L.querySelectorAll('[data-word]')].find(c => {json.dumps(NAMES)}.includes(c.dataset.word)))"); page.evaluate(SPY)
    tap(page, spot[0], spot[1] + 250); until(page, 'played.length === 1')


@pytest.mark.parametrize('change', [dict(cut='https://example.com/a.webp'), dict(line=None), dict(edge=[0.1] * 59), dict(edge=['0"/><script>'] * 80), dict(ratio=0), dict(parts=['x', 'y', 'z']), dict(parts=[])])
def test_a_wrong_part_is_refused(page, change):
    put_in(page, pals_file(**change)); until(page, "!['', '소스파일', '넣는 중이에요'].includes(document.querySelector('.dexbar span').textContent)")
    page.click('#adult .close'); assert page.locator('[data-game]').count() == 14


def test_a_kept_drawing_of_a_guest(page):
    """그리던 도감 친구는 이어 그릴 수 있고, 친구들을 끄면 이어 그리기 칸이 나오지 않는다"""
    bring(page); close(page); fast(page); page.evaluate("testing.app.go('draw')"); pick_mode(page, 'copy'); pick_mode(page, 'pal'); skip(page); ready(page)
    at = paper(page); stroke(page, [at(.3, .3), at(.6, .6)], 1); page.evaluate("testing.app.go('home')"); until(page, "document.getElementById('stage').dataset.scene === 'home'")
    page.reload(); until(page, 'Boolean(window.testing)'); fast(page); page.evaluate("testing.app.go('draw')"); until(page, "Boolean(document.querySelector('[data-mode=again]'))")
    pick_mode(page, 'again'); until(page, "!document.querySelector('[data-mode]')"); ready(page); assert lines_drawn(page) == 1 and guests(page) == 2
    page.evaluate("testing.app.go('home')"); until(page, "document.getElementById('stage').dataset.scene === 'home'"); configure(page, pals=False)
    page.evaluate("testing.app.go('draw')"); until(page, "Boolean(document.querySelector('[data-mode=copy]'))"); assert not page.locator('[data-mode=again]').count()
