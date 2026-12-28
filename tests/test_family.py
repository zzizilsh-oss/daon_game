"""친구들 파일의 친구들이 도감 친구들과 섞여 놀이에 나오는지. 그림은 여기서 만든 동그라미이고 이름도 지어낸 것이다"""
import json
import pytest
from play import *
from test_dex import put_in
from test_pals import NAMES, WATCH, close, guests, pals_file, pick_mode, skip

OURS = ['모루', '두부리', '나도리', '보미', '하루나', '모래']


def family_file(names=OURS, **change):
    old = pals_file()['items']; voice = old[0]['voice']
    items = [dict(name=n, cut=old[i]['cut'].replace('base64,U', 'base64,U'), voice=voice, parts=[voice] * len(n)) for i, n in enumerate(names)]
    items[0].update(change)
    return dict(kind='calm-play-family', version=1, title='동네 친구들', items=items)


def source(*parts): return dict(kind='calm-play-source', version=1, parts=list(parts))
def bring(pg, *parts):
    put_in(pg, source(*parts)); until(pg, "document.querySelector('.dexbar span').textContent.includes('동네 친구들 6')")


@pytest.mark.parametrize('side', ['wide', 'tall'])
@pytest.mark.parametrize('game,seen', [('cards', [6, 0]), ('sounds', [2, 2, 2]), ('market', [3, 2, 1]), ('maze', [2, 2, 2]), ('mirror', [5, 5, 0]), ('fishing', [4, 4, 4]), ('blend', [2, 3, 2, 2])])
def test_only_the_family_joins(page, side, game, seen):
    if side == 'tall': turn(page)
    bring(page, family_file()); close_home(page, 13); fast(page); configure(page, cards=12); page.evaluate(WATCH); enter(page, game)
    for want in seen:
        ready(page); ask(page, "window.now = L"); PLAY[game](page); ask(page, "now.id = 'done'")
        until(page, '!now.isConnected', 30); assert page.evaluate('now.guests?.size ?? 0') == want
    until(page, "document.getElementById('stage').dataset.scene === 'home'", 40)


def close_home(pg, count):
    pg.click('#adult .close'); until(pg, f"document.querySelectorAll('[data-game]').length >= {count} && document.querySelectorAll('#stage > g').length === 1")


MIX = "import('./js/pals.js').then(m => Array.from({ length: 12 }, (_, i) => m.invite('mix', 2 + i % 5).map(a => a.own)))"
def test_both_files_mix_in_every_round(page):
    bring(page, pals_file(), family_file()); close(page)
    for some in page.evaluate(MIX): assert set(some) == {'own', 'family'} and abs(some.count('own') - some.count('family')) <= 1


def test_a_small_file_never_locks_the_game(page):
    bring(page, pals_file(), family_file()); close(page)
    assert page.evaluate("import('./js/pals.js').then(m => new Set(m.invite('many', 16).map(a => a.key)).size)") == 16


def test_an_easy_name_becomes_a_word(page):
    bring(page, family_file()); close_home(page, 13); fast(page); enter(page, 'blend'); words = []
    for _ in range(4):
        ready(page); words.append(ask(page, "return L.querySelector('[data-word]').dataset.word")); ask(page, 'window.now = L'); blend(page); until(page, '!now.isConnected', 30)
    assert words[1] in ('모루',) and not set(words[:1] + words[2:]) & set(OURS)  # '모래'는 어려운 모음, '보미'는 받침이 없지만 아래에서 따로 본다
