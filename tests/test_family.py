"""친구들 파일의 친구들이 도감 친구들과 섞여 놀이에 나오는지. 그림은 여기서 만든 동그라미이고 이름도 지어낸 것이다"""
import json
import pytest
from play import *
from test_dex import put_in
from test_numbers import pictures
from test_pals import NAMES, WATCH, close, guests, pals_file, pick_mode, skip

OURS = ['모루', '두부리', '나도리', '보미', '하루나', '모래']


def family_file(names=OURS, **change):
    old = pals_file()['items']; voice = old[0]['voice']
    items = [dict(name=n, cut=old[i]['cut'], voice=voice, parts=[voice] * len(n)) for i, n in enumerate(names)]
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
    assert words[1] in ('모루', '보미') and not set(words[:1] + words[2:]) & set(OURS)  # 받침이 없고 쉬운 모음만 쓴 두 글자 이름


BESIDE = "return [...L.querySelectorAll('[data-role=beside] image')].map(n => n.getAttribute('href'))"
KEPT = "JSON.parse(localStorage.getItem('calm-play-sketch'))"
def start_beside(pg, paper_kind):
    pg.evaluate("testing.app.go('draw')"); pick_mode(pg, 'free'); until(pg, "Boolean(document.querySelector('[data-mode=beside]'))"); pick_mode(pg, paper_kind); skip(pg); ready(pg)


@pytest.mark.parametrize('side', ['wide', 'tall'])
def test_draw_next_to_two_friends(page, side):
    if side == 'tall': turn(page)
    bring(page, family_file()); close_home(page, 13); fast(page); start_beside(page, 'beside')
    first = ask(page, BESIDE); assert len(set(first)) == 2
    ask(page, 'window.now = L'); draw(page); until(page, "now.querySelectorAll('[data-alive]').length > 0")
    assert page.evaluate("[...now.querySelectorAll('[data-role=beside]')].at(-1).querySelectorAll('image').length") == 2  # 다 그린 장면에도 친구가 그대로 서 있다
    until(page, '!now.isConnected', 30); ready(page); second = ask(page, BESIDE); assert len(set(second)) == 2 and not set(first) & set(second)
    ask(page, 'window.now = L'); draw(page); until(page, "document.getElementById('stage').dataset.scene === 'home'", 40)


def test_the_same_friends_wait_when_drawing_goes_on(page):
    bring(page, family_file()); close_home(page, 13); fast(page); start_beside(page, 'beside'); before = ask(page, BESIDE)
    at = paper(page); stroke(page, [at(.4, .2), at(.6, .3)], 1); tap(page, 62, 62); until(page, "document.getElementById('stage').dataset.scene === 'home' && document.querySelectorAll('#stage > g').length === 1")
    assert len(page.evaluate(KEPT)['beside']) == 2
    page.reload(); until(page, 'Boolean(window.testing)'); fast(page); page.evaluate("testing.app.go('draw')"); until(page, "document.querySelectorAll('#stage > g').length === 1 && Boolean(document.querySelector('[data-mode=again]'))")
    page.wait_for_timeout(100); tap(page, 566, 654); until(page, "!document.querySelector('[data-mode]')"); ready(page); assert ask(page, BESIDE) == before and lines_drawn(page) == 1


def test_blank_paper_has_no_friends(page):
    bring(page, family_file()); close_home(page, 13); fast(page); start_beside(page, 'blank'); assert ask(page, BESIDE) == []


def test_number_friends_come_too(page):
    """세 자료가 다 있으면 마트 손님 셋이 저마다 다른 자료에서 오고, 숨은그림의 남은 개수도 숫자 친구가 보여 준다"""
    bring(page, pals_file(), pictures(), family_file()); close(page); fast(page); enter(page, 'market'); ready(page)
    assert ask(page, "return L.querySelectorAll('image[href^=\"data:\"]').length") == 3
    page.evaluate("testing.app.go('home')"); until(page, "document.querySelectorAll('#stage > g').length === 1 && document.getElementById('stage').dataset.scene === 'home'")
    enter(page, 'hidden'); ready(page)
    cards = ask(page, "return [...L.querySelectorAll('[data-find]')].map(c => [c.dataset.left, c.querySelector('[data-numeral]')?.dataset.numeral, c.querySelectorAll('text').length])")
    assert cards and all(left == shown and not texts for left, shown, texts in cards)
