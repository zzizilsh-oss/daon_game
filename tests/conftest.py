import functools, http.server, os, pathlib, threading
import pytest
from playwright.sync_api import sync_playwright
from play import until

SITE = pathlib.Path(__file__).resolve().parent.parent / 'docs'


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class Server:
    def __init__(self, site=SITE):
        self.httpd = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(site)))
        self.url = f'http://127.0.0.1:{self.httpd.server_port}/'
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
    def stop(self): self.httpd.shutdown(); self.httpd.server_close()


@pytest.fixture(scope='session')
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'))
        yield b
        b.close()


@pytest.fixture
def server():
    s = Server(); yield s; s.stop()


@pytest.fixture
def context(browser):
    c = browser.new_context(viewport={'width': 1133, 'height': 744}, has_touch=True, locale='ko-KR')
    yield c
    c.close()


@pytest.fixture
def page(context, server):
    pg = context.new_page()
    pg.problems = []
    pg.on('pageerror', lambda e: pg.problems.append(str(e)))
    pg.on('console', lambda m: pg.problems.append(m.text) if m.type == 'error' else None)
    pg.goto(server.url)
    until(pg, 'Boolean(window.testing)')
    yield pg
    assert pg.problems == []
