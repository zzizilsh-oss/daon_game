"""퍼즐 맞추기: 공룡 뼈 맞추기와 그림 퍼즐"""
from play import *
import pytest
from test_dex import put_in, sample
from test_numbers import pictures
from test_source import close, shows, source

PEEK = 'return L.peek()'
SIZES = [(1133, 744), (744, 1133)]
at = lambda q: (q['x'], q['y'])
def begin(page, mode, level=2, size=SIZES[0], fast_too=True):
    page.set_viewport_size({'width': size[0], 'height': size[1]})
    configure(page, puzzle=level); fast(page, 30 if fast_too else 1); enter(page, 'puzzle', mode=mode); ready(page); page.wait_for_timeout(100)
def find(page, id): return next((q for q in ask(page, PEEK) if q['id'] == id), None)


@pytest.mark.parametrize('size', SIZES)
@pytest.mark.parametrize('mode,level', [('bones', 3), ('picture', 1), ('picture', 2), ('picture', 3)])
def test_play_two_rounds(page, mode, level, size):
    begin(page, mode, level, size)
    for i in range(2):
        ready(page); mark_done(page); puzzle(page)
        if not i: until(page, '() => {' + LAYER + "return L && L.id !== 'done'}")
    until(page, "document.getElementById('stage').dataset.scene === 'home'")


@pytest.mark.parametrize('size', SIZES)
@pytest.mark.parametrize('level', [1, 2])
def test_every_skeleton_fits_and_its_bones_do_not_overlap(page, size, level):
    page.set_viewport_size({'width': size[0], 'height': size[1]}); configure(page, puzzle=level); fast(page)
    homes = page.evaluate("async () => { const o = {}; for (const [k, d] of Object.entries((await import('./js/art.js')).ART.dig.dinos)) (o[d.home] ??= []).push(k); return o; }")
    for h, names in homes.items():
        for k in names:
            for _ in range(40):  # 땅, 바다, 하늘 가운데 무엇이 먼저 나올지는 그때그때 다르다
                page.evaluate("bags => localStorage.setItem('calm-play-theme', JSON.stringify(bags))", {f'bones-{q}': [k] if q == h else v for q, v in homes.items()})
                enter(page, 'puzzle', mode='bones'); ready(page)
                if ask(page, 'return L.dataset.dino') == k: break
            r = ask(page, "return [...L.querySelectorAll('[data-bone]')].map(n => { const b = n.lastChild.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom, n.dataset.bone] })")
            assert len(r) >= (5 if level == 1 else 8), (k, r)
            tray = (26, 742, 718, 1108) if size[1] > size[0] else (712, 112, 1104, 714)
            for i, a in enumerate(r):
                assert tray[0] <= a[0] and tray[1] <= a[1] and a[2] <= tray[2] and a[3] <= tray[3], (k, a)
                for b in r[i + 1:]: assert min(a[2], b[2]) - max(a[0], b[0]) < 1 or min(a[3], b[3]) - max(a[1], b[1]) < 1, (k, a, b)
            tos = [q['to'] for q in ask(page, PEEK)]
            easel = (26, 110, 718, 720) if size[1] > size[0] else (30, 112, 690, 714)
            assert all(easel[0] < x < easel[2] and easel[1] < y < easel[3] for x, y, _ in tos), (k, tos)


@pytest.mark.parametrize('mode', ['bones', 'picture'])
def test_wrong_spot_sends_the_piece_back_and_shows_where_it_goes(page, mode):
    begin(page, mode, 2, fast_too=False); a = ask(page, PEEK)[0]
    far = next(p for p in ([200, 260], [540, 260], [200, 560], [540, 560]) if abs(p[0] - a['to'][0]) + abs(p[1] - a['to'][1]) > 200)
    glow = "return [...L.querySelectorAll('[data-part]')].some(n => Number(n.getAttribute('opacity')) > .68) || Boolean(L.querySelector('path[stroke=\"#d9785f\"]'))"
    for i in range(2):
        assert not ask(page, glow)
        drag(page, at(a), far); page.wait_for_timeout(700)
        assert at(find(page, a['id'])) == pytest.approx(at(a))
    until(page, '() => {' + LAYER + glow + '}', 3)


@pytest.mark.parametrize('mode', ['bones', 'picture'])
def test_hint_when_stuck(page, mode):
    begin(page, mode, 2, fast_too=False); glow = "return [...L.querySelectorAll('[data-part]')].some(n => Number(n.getAttribute('opacity')) > .68) || Boolean(L.querySelector('path[stroke=\"#d9785f\"]'))"
    assert not ask(page, glow); ask(page, 'L.stuck()'); until(page, '() => {' + LAYER + glow + '}', 3)


@pytest.mark.parametrize('mode', ['bones', 'picture'])
def test_turning_the_device_keeps_the_puzzle(page, mode):
    begin(page, mode); a, b = ask(page, PEEK)[:2]
    drag(page, at(a), a['to'][:2]); page.wait_for_timeout(100)
    page.mouse.move(*at(b)); page.mouse.down(); page.mouse.move(400, 400, steps=4); turn(page); page.mouse.up(); page.wait_for_timeout(100)  # 끄는 중에 돌려도 조각이 제자리로 온다
    assert not find(page, a['id'])
    for q in ask(page, PEEK): assert 20 < q['x'] < 724 and 720 < q['y'] < 1113
    mark_done(page); puzzle(page); until(page, '() => {' + LAYER + "return L && L.id !== 'done'}")


def test_pieces_lock_together_and_cover_the_picture(page):
    """모든 조각을 합치면 그림과 넓이가 같고, 이웃한 조각끼리 겹치거나 비는 곳이 없다"""
    r = page.evaluate("""async () => { const { cutUp } = await import('./js/cut.js'), out = [], c = document.createElement('canvas').getContext('2d');
      for (const [a, b, w, h] of [[4, 3, 640, 480], [5, 4, 640, 480], [6, 5, 640, 480], [3, 4, 420, 560], [4, 5, 420, 560], [5, 6, 420, 560]]) {
        const paths = cutUp(a, b, w, h).map((p) => new Path2D(p.d)), hits = [0, 0, 0];
        for (let i = 0; i < 3000; i++) { const x = Math.random() * w, y = Math.random() * h, n = paths.filter((p) => c.isPointInPath(p, x, y)).length; hits[Math.min(n, 2)]++; }
        out.push([paths.length, a * b, hits]); }
      return out; }""")
    for n, want, hits in r: assert n == want and hits[0] <= 6 and hits[2] <= 6, r


def test_tapping_the_sample_shows_it_big_for_a_moment(page):
    begin(page, 'picture', 3, fast_too=False); k = ask(page, "return L.querySelector('[data-role=sample]').pos.k")
    tap(page, *ask(page, "return at(L.querySelector('[data-role=sample]'))")); page.wait_for_timeout(900)
    assert ask(page, "return L.querySelector('[data-role=sample]').pos.k") > k * 2
    page.wait_for_timeout(2600); assert ask(page, "return L.querySelector('[data-role=sample]').pos.k") == pytest.approx(k)


def test_second_finger_is_ignored(page):
    begin(page, 'bones', fast_too=False); a = ask(page, PEEK)[0]
    page.mouse.move(*at(a)); page.mouse.down(); page.mouse.move(500, 400, steps=4)
    page.evaluate("""() => { for (const t of ['pointerdown', 'pointermove', 'pointerup']) document.querySelector('[data-role=home]').dispatchEvent(new PointerEvent(t, { pointerId: 77, clientX: 62, clientY: 62, bubbles: true })) }""")
    assert scene(page) == 'puzzle'; page.mouse.up()


def test_grabbing_a_wiggling_piece_does_not_snap_back(page):
    begin(page, 'picture', fast_too=False); a = ask(page, PEEK)[0]
    tap(page, *at(a)); page.wait_for_timeout(100)
    page.mouse.move(*at(a)); page.mouse.down(); page.mouse.move(400, 300, steps=4); page.wait_for_timeout(900)
    q = find(page, a['id']); assert abs(q['x'] - 400) < 12 and abs(q['y'] - 300) < 12
    page.mouse.up()


def test_pictures_come_from_the_source_file_only_when_put_in(page):
    """넣기 전에는 앱의 동물이, 넣은 뒤에는 넣은 친구들이 그림에 나온다. '놀이에도'를 끄면 다시 앱의 동물이 나온다"""
    begin(page, 'picture'); assert ask(page, 'return L.dataset.kind') == 'animals'
    page.evaluate("testing.app.go('home')"); page.wait_for_timeout(300)
    put_in(page, source(sample(), pictures())); shows(page, '네모 14, 네모 숫자 22'); close(page)
    seen = set()
    for _ in range(2): begin(page, 'picture', 1); seen.add(ask(page, 'return L.dataset.kind'))
    assert 'numbers' in seen and seen <= {'numbers', 'own'}
    mark_done(page); puzzle(page); until(page, '() => {' + LAYER + "return L && L.id !== 'done'}")
    configure(page, pals=False); begin(page, 'picture', 1); assert ask(page, 'return L.dataset.kind') == 'animals'


@pytest.mark.parametrize('level', [1, 2, 3])
def test_every_bone_shows_faintly_where_it_goes(page, level):
    """어느 난이도에서나 뼈가 들어갈 자리에 그 뼈의 모양이 흐리게 보이고, 맞추면 또렷해진다"""
    begin(page, 'bones', level); shown = "return [...L.querySelectorAll('[data-part]')].map(n => [n.dataset.part, Number(n.getAttribute('opacity'))])"
    assert all(.3 < o < .68 for _, o in ask(page, shown))
    a = ask(page, PEEK)[0]; drag(page, at(a), a['to'][:2]); page.wait_for_timeout(200)
    assert [n for n, o in ask(page, shown) if o == 1] == sorted(a['id'].split(), key=[n for n, _ in ask(page, shown)].index)
