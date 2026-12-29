#!/usr/bin/env python3
"""사파리와 같은 계열의 엔진(WebKitGTK)에서 모든 게임을 해 본다.
준비: apt install webkit2gtk-driver xvfb && pip install selenium / 실행: xvfb-run -a python3 tests/webkit_check.py"""
import sys, time
from selenium import webdriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.mouse_button import MouseButton
from selenium.webdriver.common.by import By
from conftest import Server
from play import *


class Mouse:
    def __init__(self, d): self.d = d; self.at = (0, 0)
    def _run(self, f): b = ActionBuilder(self.d, duration=15); f(b.pointer_action); b.perform()
    def move(self, x, y, steps=1):
        a = self.at; self.at = (x, y)
        def f(p):
            for i in range(1, steps + 1): p.move_to_location(round(a[0] + (x - a[0]) * i / steps), round(a[1] + (y - a[1]) * i / steps))
        self._run(f)
    def down(self): self._run(lambda p: p.pointer_down(MouseButton.LEFT))
    def up(self): self._run(lambda p: p.pointer_up(MouseButton.LEFT))
    def click(self, x, y): self.move(x, y); self.down(); self.up()


class Page:
    """tests/play.py가 쓰는 만큼만 playwright의 page를 흉내 낸다"""
    def __init__(self, d): self.d = d; self.mouse = Mouse(d)
    def evaluate(self, js, *arg):
        js = js.strip()
        is_fn = js.startswith(('() =>', 'v =>', 'kw =>', 'g =>'))
        return self.d.execute_script(f'return ({js})(arguments[0])' if is_fn else f'return ({js})', *arg)
    def wait_for_timeout(self, ms): time.sleep(ms / 1000)
    def inner_text(self, q): return self.d.find_element(By.CSS_SELECTOR, q).text
    def click(self, q): self.d.find_element(By.CSS_SELECTOR, q).click()


def main(games):
    o = webdriver.WebKitGTKOptions(); o.binary_location = '/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser'; o.add_argument('--automation')
    d = webdriver.WebKitGTK(options=o, service=webdriver.WebKitGTKService('/usr/bin/WebKitWebDriver')); s = Server(); pg = Page(d)
    try:
        d.set_window_size(1180, 860); d.get(s.url); until(pg, 'Boolean(window.testing)')
        d.execute_script("window.bad=[];addEventListener('error',e=>bad.push(e.message));addEventListener('unhandledrejection',e=>bad.push(String(e.reason)))")
        print('엔진:', d.execute_script('return navigator.userAgent'), d.execute_script('return [innerWidth,innerHeight]'))
        fast(pg, 12)
        # 무대 좌표를 창 좌표로 바꾼다
        m = d.execute_script('const m=stage.getScreenCTM();return [m.a,m.e,m.f]'); mv = pg.mouse.move
        pg.mouse.move = lambda x, y, steps=1: mv(x * m[0] + m[1], y * m[0] + m[2], steps)
        # 사파리 계열에서도 음성이 풀리고 끝까지 들리는지: 다섯까지 세는 데 걸린 시간을 잰다
        pg.mouse.click(566, 175); d.set_script_timeout(20)
        ms = d.execute_async_script("const done=arguments[0];import('/js/core.js').then(async c=>{const t=performance.now();await c.say('하나','둘','셋','넷','다섯');done(performance.now()-t)}).catch(e=>done(String(e)))")
        print('다섯까지 세기', ms, 'ms'); assert isinstance(ms, (int, float)) and 2000 < ms < 9000
        for side, g, mode in [(side, g, mode) for side in ('가로', '세로') for g in games for mode in {'draw': MODES['draw'], 'trace': ['picture', 'number'], 'puzzle': MODES['puzzle']}.get(g, [None])]:
            t = time.time(); d.set_window_size(*((1180, 860) if side == '가로' else (800, 1330))); time.sleep(.3)
            m[:] = d.execute_script('const m=stage.getScreenCTM();return [m.a,m.e,m.f]'); assert tall(pg) == (side == '세로')
            pg.mouse.at = (60, 60)  # 앞 화면의 손가락 자리는 새 창 밖일 수 있다
            enter(pg, g, mode=mode)
            total = 4 if mode == 'number' else 2 if (g, mode) == ('puzzle', 'picture') else ROUNDS[g]
            for i in range(total):
                ready(pg); mark_done(pg); PLAY[g](pg)
                if i < total - 1: until(pg, '() => {' + LAYER + "return Boolean(L && L.id !== 'done')}", 25)
            until(pg, "document.getElementById('stage').dataset.scene === 'home'", 25)
            print(side, g, mode or '', '끝까지 완료', round(time.time() - t, 1), '초')
        tap(pg, 681 if tall(pg) else 1070, 62); solve_quiz(pg); print(pg.inner_text('h1')); d.save_screenshot(f'/tmp/wk_{games[0]}.png'); pg.click('.close')
        print('오류:', d.execute_script('return bad'))
        assert d.execute_script('return bad') == []
    finally: d.quit(); s.stop()


if __name__ == '__main__': main(sys.argv[1:] or list(PLAY))
