"""숫자 친구: 한 자리 수의 더하기와 빼기, 세기, 답 고르기, 어른이 넣은 그림. 그림은 여기서 만든 색칠 네모다"""
import base64, io, json
from PIL import Image
from conftest import SITE
from play import *
from test_dex import put_in, sample
import pytest


def pictures(skip=()):
    items = []
    for n in range(21):
        if n in skip: continue
        for k in range(2 if n == 4 else 1):
            f = io.BytesIO(); w, h = (90, 60) if k else (40, 120); Image.new('RGB', (w, h), (n * 12, 120, 90)).save(f, 'WEBP')
            items.append(dict(n=n, w=w, h=h, picture='data:image/webp;base64,' + base64.b64encode(f.getvalue()).decode()))
    return dict(kind='calm-play-numbers', version=1, title='네모 숫자', items=items)


def give(page, data, says):
    put_in(page, data); until(page, f"document.querySelector('.dexbar span').textContent === '{says}'"); page.click('#adult .close')


@pytest.mark.parametrize('cap', [5, 9])
def test_problems_stay_in_one_digit(page, cap):
    r = page.evaluate("""async (cap) => { const m = await import('./js/games/numbers.js'); return Array.from({ length: 1500 }, () => m.makeProblems(cap).map((q) => ({ ...q, picks: m.makeChoices(q.answer) }))); }""", cap)
    seen = set()
    for four in r:
        assert [q['op'] for q in four] == ['+', '-', '+', '-'] and len({(q['op'], q['a'], q['b']) for q in four}) == 4
        for q in four:
            assert q['answer'] == (q['a'] + q['b'] if q['op'] == '+' else q['a'] - q['b'])
            assert 1 <= q['a'] <= cap and 1 <= q['b'] <= cap and 0 <= q['answer'] <= cap
            assert len(set(q['picks'])) == 3 and q['answer'] in q['picks'] and all(0 <= n <= 9 for n in q['picks']) and q['picks'] == sorted(q['picks'])
            seen.add((q['op'], q['a'], q['b']))
    assert len(seen) == {5: 10 + 14, 9: 36 + 44}[cap]


@pytest.mark.parametrize('side', ['wide', 'tall'])
@pytest.mark.parametrize('own', [False, True])
def test_everything_fits_and_can_be_tapped(page, side, own):
    """큰 수에서도 카드 안에 다 들어가고, 손가락으로 누를 만큼 크다"""
    if own: give(page, pictures(), '네모 숫자 22')
    if side == 'tall': turn(page)
    hard = [('+', 1, 8), ('-', 9, 1), ('-', 9, 9), ('+', 6, 3), ('-', 6, 5)]
    plan = json.dumps([dict(op=op, a=a, b=b, answer=a + b if op == '+' else a - b) for op, a, b in hard])
    page.route('**/games/numbers.js', lambda route: route.fulfill(content_type='text/javascript', body=(SITE / 'js/games/numbers.js').read_text().replace('makeProblems(settings.numbers)', f'[{plan}[window.which]]')))
    page.reload(); until(page, 'Boolean(window.testing)')
    if own: until(page, "Boolean(document.querySelector('[data-game=numbers] image'))")
    for i, (op, a, b) in enumerate(hard):
        page.evaluate('i => { window.which = i; }', i)
        enter(page, 'numbers'); ready(page); page.wait_for_timeout(500); assert ask(page, 'return [L.sum.op, L.sum.a, L.sum.b]') == [op, a, b]
        w, h = page.evaluate('[innerWidth, innerHeight]')
        cards = ask(page, "return [...L.querySelectorAll('[data-face]')].map(n=>n.getBoundingClientRect()).filter(r=>r.width).map(r=>[r.left,r.top,r.right,r.bottom])")
        assert len(cards) == 5 and all(l >= 0 and t >= 90 and r <= w and b_ <= h for l, t, r, b_ in cards)
        for l, t, r, b_ in ask(page, "return [...L.querySelectorAll('[data-block],[data-buddy],[data-digit]')].map(n=>n.getBoundingClientRect()).map(r=>[r.left,r.top,r.right,r.bottom])"):
            assert any(l >= c[0] - 2 and t >= c[1] - 2 and r <= c[2] + 2 and b_ <= c[3] + 2 for c in cards), (op, a, b)
        # 더하기와 빼기 표시에 숫자나 친구가 가려지지 않는다
        x, y = (372, 440) if side == 'tall' else (566.5, 356)
        for l, t, r, b_ in ask(page, "return [...L.querySelectorAll('[data-buddy],[data-digit]')].map(n=>n.getBoundingClientRect()).map(r=>[r.left,r.top,r.right,r.bottom])"):
            assert (max(l - x, 0, x - r) ** 2 + max(t - y, 0, y - b_) ** 2) ** .5 >= 34, (op, a, b)
        for bw, bh in ask(page, "return [...L.querySelectorAll('[data-block]')].map(n=>n.getBoundingClientRect()).map(r=>[r.width,r.height])"): assert min(bw, bh) >= 44
        assert ask(page, "return L.querySelectorAll('[data-pick] image').length") == (3 if own else 0)


def test_wrong_answer_asks_to_count_and_nothing_is_lost(page):
    enter(page, 'numbers'); ready(page); q = ask(page, 'return L.sum')
    spots = ask(page, "return [...L.querySelectorAll('[data-block]')].map(at)"); tap(page, *spots[0]); tap(page, *spots[0]); page.wait_for_timeout(100)
    assert ask(page, "return L.querySelectorAll('[data-counted]').length") == 1  # 같은 블록을 두 번 세지 않는다
    bad = next(n for n in ask(page, "return [...L.querySelectorAll('[data-pick]')].map(n=>Number(n.dataset.pick))") if n != q['answer'])
    tap(page, *ask(page, f"return at(L.querySelector('[data-pick=\"{bad}\"]'))")); page.wait_for_timeout(300)
    assert ask(page, 'return L.textContent').count('세어 볼까') and ask(page, 'return L.sum') == q
    turn(page); assert ask(page, "return L.querySelectorAll('[data-counted]').length") == 1


def test_both_files_stay_together(page):
    """도감과 숫자 친구를 차례로 넣어도 서로 지우지 않고, 다시 열어도 남는다"""
    give(page, sample(), '네모 14'); give(page, pictures(), '네모 14, 네모 숫자 22')
    page.reload(); until(page, 'Boolean(window.testing)'); until(page, "document.querySelectorAll('[data-game]').length === 15")
    assert page.evaluate("document.querySelectorAll('[data-game=numbers] image').length") == 2
    tap(page, 1070, 62); page.wait_for_selector('.quiz'); solve_quiz(page); assert page.inner_text('.dexbar span') == '네모 14, 네모 숫자 22'
    page.click('.drop'); page.click('.drop'); until(page, "document.querySelector('.drop').hidden"); page.click('#adult .close')
    until(page, "document.querySelectorAll('[data-game]').length === 14 && !document.querySelector('[data-game=numbers] image')")


@pytest.mark.parametrize('bad', ['script', 'number', 'size', 'empty'])
def test_a_wrong_file_changes_nothing(page, bad):
    d = pictures(); a = d['items'][3]
    if bad == 'script': a['picture'] = 'data:image/svg+xml;base64,AAAA'
    if bad == 'number': a['n'] = 21
    if bad == 'size': a['w'] = '"><script>'
    if bad == 'empty': d['items'] = []
    put_in(page, d); until(page, "!['', '소스파일', '넣는 중이에요'].includes(document.querySelector('.dexbar span').textContent)")
    page.click('#adult .close'); assert not page.evaluate("Boolean(document.querySelector('image[href^=\"data:image/webp\"]'))")


def test_guests_and_written_numbers_use_the_pictures(page):
    give(page, pictures(), '네모 숫자 22'); enter(page, 'market'); ready(page); assert ask(page, "return L.querySelectorAll('image').length") >= 3
    fast(page, 12)
    page.evaluate("localStorage.setItem('calm-play-theme', JSON.stringify({ 'trace-number': ['4'] }))")
    enter(page, 'trace', mode='number'); ready(page); assert ask(page, 'return L.letter') == '4'
    fast(page, 1); trace(page); until(page, '() => {' + LAYER + "return L.querySelectorAll('[data-photo]').length === 2}")  # 다 쓰면 4의 두 모습이 옆에 함께
    assert ask(page, "return [...L.querySelectorAll('[data-photo]')].every(n => n.dataset.photo === '4')")


def test_a_number_without_a_picture_falls_back(page):
    give(page, pictures(skip=(3, 0)), '네모 숫자 20')
    assert page.evaluate("async () => { const m = await import('./js/blocks.js'); return [m.lookOf(3).startsWith('<image'), m.lookOf(0).startsWith('<image'), m.lookOf(5).startsWith('<image')]; }") == [False, False, True]


@pytest.mark.parametrize('side', ['wide', 'tall'])
def test_settings_do_not_overlap(page, side):
    """게임이 늘어도 어른 설정의 표, 파일 줄, 안내 글이 서로 겹치지 않는다"""
    if side == 'tall': turn(page)
    w, h = page.evaluate('[innerWidth, innerHeight]')
    tap(page, w - 63, 62); page.wait_for_selector('.quiz'); solve_quiz(page)
    at = lambda q: page.evaluate("q => { const all = [...document.querySelectorAll('#adult ' + q)].map((n) => n.getBoundingClientRect()); return [Math.min(...all.map((r) => r.top)), Math.max(...all.map((r) => r.bottom))]; }", q)
    parts = [at('.opt'), at('.rows'), at('.dexbar'), at('.note')]
    assert at('.row')[1] <= parts[1][1] and parts[-1][1] <= h
    assert all(a[1] <= b[0] + 1 for a, b in zip(parts, parts[1:])), parts


def test_numerals_are_friends_but_plain_in_trace(page):
    """숫자를 적던 자리(세는 블록, 답)에 넣은 그림이 나온다. 한붓그리기(획 순서, 숫자 기차, 점 잇기)는 그냥 숫자로 적고, 다 쓴 뒤에만 친구가 나온다"""
    fast(page, 12); enter(page, 'trace', mode='number'); ready(page); assert ask(page, "return L.querySelectorAll('image').length") == 0
    give(page, pictures(), '네모 숫자 22')
    enter(page, 'numbers'); ready(page); tap(page, *ask(page, "return at(L.querySelector('[data-block]'))")); page.wait_for_timeout(100)
    assert ask(page, "return [L.querySelectorAll('[data-counted] image').length, L.querySelectorAll('[data-pick] image').length, L.querySelectorAll('[data-pick] [data-digit]').length, L.querySelectorAll('[data-counted] text').length, L.querySelectorAll('[data-digit]').length]") == [1, 3, 3, 1, 5]  # 숫자 친구에서는 친구와 숫자를 함께 보여 준다
    enter(page, 'trace', mode='number')
    for i in range(3):
        ready(page); assert ask(page, "return L.querySelectorAll('image, [data-numeral]').length") == 0
        trace(page); mark_done(page)
    ready(page); assert ask(page, "return [Boolean(L.train), L.querySelectorAll('image, [data-numeral]').length]") == [True, 0]
    train(page)
    enter(page, 'trace', mode='picture'); ready(page); assert ask(page, "return L.querySelectorAll('[data-numeral]').length") == 0
