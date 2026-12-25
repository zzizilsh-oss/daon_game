"""하루 놀이 시간, 자러 가기, 어른 설정, 오프라인"""
import hashlib, re, shutil
from play import *

def test_time_up_goes_to_sleep_then_end_and_stays(page):
    enter(page, 'cards'); page.evaluate("testing.session.used = testing.settings.minutes * 60 + 200")
    until(page, "document.getElementById('stage').dataset.scene === 'sleep'")
    fast(page); until(page, "document.getElementById('stage').dataset.scene === 'end'")
    page.reload(); until(page, 'Boolean(window.testing)')
    assert scene(page) == 'end'  # 새로 열어도 다시 시작되지 않는다
    page.mouse.click(566, 600); page.wait_for_timeout(200)
    assert scene(page) == 'end'

def test_running_round_can_finish_when_time_is_up(page):
    configure(page, cards=12); fast(page); enter(page, 'cards'); ready(page)
    page.evaluate("testing.session.used = testing.settings.minutes * 60")
    page.wait_for_timeout(1200); assert scene(page) == 'cards'
    cards(page); until(page, "['sleep', 'end'].includes(document.getElementById('stage').dataset.scene)")

def test_new_day_starts_fresh(page):
    page.evaluate("testing.session.ended = true; testing.session.used = 900; testing.session.day = '2000-1-1'; testing.app.go('end')")
    until(page, "document.getElementById('stage').dataset.scene === 'home'")
    assert page.evaluate('testing.session.used') == 0

def test_clock_counts_only_while_playing(page):
    page.wait_for_timeout(1300); assert page.evaluate('testing.session.used') == 0
    enter(page, 'cards'); page.wait_for_timeout(2300); used = page.evaluate('testing.session.used'); assert used >= 2
    tap(page, 1070, 62); page.wait_for_timeout(1500); assert page.evaluate('testing.session.used') <= used + 1

def test_quiz_guards_settings(page):
    tap(page, 1070, 62); page.wait_for_selector('.quiz')
    seen = set()
    for i in range(3):
        seen.add(page.inner_text('.sum')); page.click('[data-n="1"]'); page.click('.ok')
    assert page.is_hidden('#adult') and len(seen) == 3
    tap(page, 1070, 62); solve_quiz(page)
    assert page.inner_text('h1') == '어른 설정'

def test_settings_persist_and_restart_day(page):
    page.evaluate("testing.session.used = 9999; testing.session.ended = true; testing.app.go('end')")
    page.wait_for_timeout(600); tap(page, 1070, 62); solve_quiz(page)
    page.click('[data-set=cards][data-v="24"]'); page.click('.more'); page.click('[data-sw=voice]'); page.fill('#adult input', '하늘')
    page.click('.again'); until(page, "document.getElementById('stage').dataset.scene === 'home'")
    assert '하늘아, 뭐 하고 놀까?' in page.text_content('#stage')
    page.reload(); until(page, 'Boolean(window.testing)')
    s = page.evaluate('({ ...testing.settings })')
    assert (s['cards'], s['minutes'], s['voice'], s['name']) == (24, 15, False, '하늘')

def test_closing_without_changes_keeps_the_game(page):
    enter(page, 'cards'); tap(page, 1070, 62); solve_quiz(page); page.click('.close'); assert scene(page) == 'cards'

def test_works_offline_after_first_visit(context, page, server):
    until(page, 'Boolean(navigator.serviceWorker.controller)')
    server.stop()  # 비행기 모드와 같게 서버를 완전히 끈다
    page.goto(server.url); until(page, 'Boolean(window.testing)')
    assert page.evaluate("document.fonts.load('20px Jua', '가').then(f => f.length)") >= 1
    fast(page); configure(page, cards=12); enter(page, 'cards'); ready(page); mark_done(page); cards(page)
    tap(page, 1070, 62); solve_quiz(page); until(page, "document.querySelector('.off').textContent.includes('비행기 모드')")
    page.problems[:] = [p for p in page.problems if 'ERR_CONNECTION_REFUSED' not in p and 'sw.js' not in p]  # 새 버전 확인 실패는 정상

def test_everything_stays_on_this_device(context, server):
    urls = []; pg = context.new_page(); pg.on('request', lambda r: urls.append(r.url)); pg.goto(server.url); until(pg, 'Boolean(window.testing)')
    for g in PLAY: enter(pg, g)
    assert all(u.startswith((server.url, 'data:')) for u in urls)

def test_fits_other_ipad_sizes(page):
    for w, h in ((1133, 744), (744, 1133), (1158, 756), (1024, 768), (1366, 1024), (768, 1024), (1024, 1366), (390, 780)):
        page.set_viewport_size({'width': w, 'height': h}); page.wait_for_timeout(120)
        r = page.evaluate("(() => { const m = stage.getScreenCTM(); return [m.e, m.f, m.e + (innerHeight > innerWidth ? 744 : 1133) * m.a, m.f + (innerHeight > innerWidth ? 1133 : 744) * m.d] })()")
        assert r[0] >= -.5 and r[1] >= -.5 and r[2] <= w + .5 and r[3] <= h + .5
        wide = 1133 if w > h else 744; x, y = r[0] + (wide - 63) * (r[2] - r[0]) / wide, r[1] + 62 * (r[2] - r[0]) / wide
        page.mouse.click(x, y); page.wait_for_selector('.quiz')
        b = page.locator('.quiz').bounding_box(); assert b['x'] >= 0 and b['y'] >= 0 and b['x'] + b['width'] <= w and b['y'] + b['height'] <= h
        page.click('.close')

def test_more_minutes_after_the_end_continues_today(page):
    page.evaluate("testing.session.used = 700; testing.session.ended = true; testing.app.go('end')")
    page.wait_for_timeout(500); tap(page, 1070, 62); solve_quiz(page); page.click('.more'); page.click('.close')
    assert scene(page) == 'home' and page.evaluate('testing.session.used') == 700

def test_new_version_arrives_without_losing_settings_or_play(context, tmp_path):
    from conftest import Server, SITE
    site = tmp_path / 'docs'; shutil.copytree(SITE, site); s = Server(site)
    def publish(old, new, version):
        f = site / 'js/home.js'; f.write_text(f.read_text().replace(old, new)); mark = hashlib.sha256(f.read_bytes()).hexdigest()[:16]
        f = site / 'sw.js'; f.write_text(re.sub(r'("./js/home.js": ")\w+', rf'\g<1>{mark}', re.sub(r"calm-play-[0-9a-z]+'", f"calm-play-{version}'", f.read_text(), count=1)))
    pg = context.new_page(); pg.goto(s.url); until(pg, 'Boolean(window.testing && navigator.serviceWorker.controller)')
    pg.evaluate("async () => { const { settings, saveSettings } = await import('./js/core.js'); settings.cards = 24; settings.name = '하늘'; saveSettings(); }")
    publish('뭐 하고 놀까?', '무엇을 할까?', 'second')
    pg.goto(s.url); until_reloaded(pg, "document.getElementById('stage').textContent.includes('하늘아, 무엇을 할까?')")  # 열어 둔 첫 화면에서 스스로 바뀐다
    until_reloaded(pg, 'Boolean(window.testing)'); assert pg.evaluate('testing.settings.cards') == 24
    pg.wait_for_timeout(500); enter(pg, 'cards'); publish('무엇을 할까?', '어서 와!', 'third')
    pg.evaluate("async () => { await (await navigator.serviceWorker.ready).update(); }")
    until(pg, "caches.keys().then(k => k.join() === 'calm-play-third')"); pg.wait_for_timeout(500)
    assert scene(pg) == 'cards'  # 하던 놀이는 끊지 않는다
    tap(pg, 62, 62); until_reloaded(pg, "document.getElementById('stage').textContent.includes('하늘아, 어서 와!')")
    s.stop()

def test_a_broken_download_goes_on_from_where_it_stopped(context, tmp_path):
    """받다가 끊기면 다음에 남은 것만 받고, 새 버전에서는 바뀐 파일만 받는다"""
    from conftest import Quiet, Server, SITE
    site = tmp_path / 'docs'; shutil.copytree(SITE, site); s = Server(site); got = []; lost = site / 'scenes/toys.webp'; body = lost.read_bytes(); lost.unlink()
    s.httpd.RequestHandlerClass = lambda *a: type('H', (Quiet,), {'log_request': lambda self, code=0, size=0: got.append((self.path, int(code), self.headers.get('Sec-Fetch-Dest')))})(*a, directory=str(site))
    pictures = lambda: [p for p, code, dest in got if code == 200 and p.startswith('/scenes/')]
    pg = context.new_page(); pg.goto(s.url); until(pg, 'Boolean(window.testing)'); until(pg, "caches.keys().then(async k => k.length === 1 && (await (await caches.open(k[0])).keys()).length > 5)")
    for _ in range(100):
        if any(p == '/scenes/toys.webp' for p, *_ in got): break
        pg.wait_for_timeout(100)
    pg.wait_for_timeout(1500); first = pictures(); assert first and not pg.evaluate('Boolean(navigator.serviceWorker.controller)')
    lost.write_bytes(body); got.clear(); pg.evaluate("dispatchEvent(new Event('online'))"); until(pg, 'Boolean(navigator.serviceWorker.controller)', 30)
    assert '/scenes/toys.webp' in pictures() and not set(first) & set(pictures())  # 먼저 받은 그림은 다시 받지 않는다
    f = site / 'sw.js'; old = f.read_text(); g = site / 'js/lines.js'; g.write_text(g.read_text() + '// 고침\n')
    f.write_text(re.sub(r'("./js/lines.js": ")\w+', rf'\g<1>{hashlib.sha256(g.read_bytes()).hexdigest()[:16]}', re.sub(r"calm-play-[0-9a-z]+'", "calm-play-next'", old, count=1)))
    got.clear(); pg.evaluate("dispatchEvent(new Event('online'))"); until(pg, "caches.keys().then(k => k.join() === 'calm-play-next')", 30)
    assert {p for p, code, _ in got if code == 200} <= {'/sw.js', '/js/lines.js'}, got
    s.stop()
