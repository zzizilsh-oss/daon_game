"""마트 놀이와 초성 찾기: 문제의 범위, 틀렸을 때, 낱말과 글자"""
from play import *
import pytest

@pytest.mark.parametrize('cap', [5, 10, 15])
def test_orders_stay_in_range(page, cap):
    rounds = page.evaluate("async cap => { const { makeOrders } = await import('./js/games/market.js'); return Array.from({ length: 1000 }, () => makeOrders(cap)); }", cap)
    for r in rounds:
        assert len(r) == 3 and len({sum(o) for o in r}) == 3
        assert all(len(o) == {5: 2, 10: 3, 15: 4}[cap] and all(1 <= n <= 5 for n in o) and sum(o) <= cap for o in r)  # 한 물건은 다섯 개까지
    if cap == 15: assert all(sum(r[0]) <= 10 and sum(r[1]) > 10 and sum(r[2]) > 10 for r in rounds)

def test_number_sentence_reads_naturally(page):
    f = "async v => (await import('./js/lines.js')).adding(...v).join(' ')"
    assert page.evaluate(f, [4, 3]) == '사 더하기 삼은 칠!'
    assert page.evaluate(f, [6, 9]) == '육 더하기 구는 십오!'
    assert page.evaluate(f, [2, 3, 4]) == '이 더하기 삼 더하기 사는 구!'
    assert page.evaluate(f, [10, 10]) == '십 더하기 십은 이십!'

def basket(page): return ask(page, "return [...L.querySelectorAll('g')].filter(n=>n.pos&&n.pos.k===0.54).length")

def test_market_returns_unasked_and_extra_goods(page):
    enter(page, 'market'); ready(page)
    want = ask(page, "return [...L.querySelectorAll('[data-want]')].map(w=>[w.dataset.want,Number(w.dataset.n)])")
    crates = {n: (x, y) for n, x, y in ask(page, "return [...L.querySelectorAll('[data-crate]')].map(c=>[c.dataset.crate,c.pos.x,c.pos.y])")}
    other = next(n for n in crates if n not in dict(want))
    drag(page, crates[other], (610, 540)); page.wait_for_timeout(700); assert basket(page) == 0
    name, n = want[0]
    for _ in range(n + 2): drag(page, crates[name], (610, 540)); page.wait_for_timeout(500)
    assert basket(page) == n and not ask(page, "return Boolean(L.querySelector('[data-num]'))")

def test_market_wrong_sum_counts_together_and_can_be_retried(page):
    fast(page); enter(page, 'market'); ready(page); mark_done(page)
    total = ask(page, "return [...L.querySelectorAll('[data-want]')].reduce((a,w)=>a+Number(w.dataset.n),0)")
    page.evaluate("() => { window.keep = null }")
    for name, n, x, y in ask(page, "return [...L.querySelectorAll('[data-want]')].map(w=>{const c=L.querySelector(`[data-crate=${w.dataset.want}]`).pos;return [w.dataset.want,Number(w.dataset.n),c.x,c.y]})"):
        for _ in range(n): drag(page, (x, y), (610, 540)); page.wait_for_timeout(50)
    until(page, '() => {' + LAYER + "return Boolean(L.querySelector('[data-num]'))}")
    tap(page, *ask(page, "const p=L.querySelector(`[data-num='1']`).pos;return [p.x,p.y]"))
    until(page, '() => {' + LAYER + f"return L.querySelectorAll('circle[r=\"15\"][stroke]').length === {total}}}")
    assert ask(page, "return L.id") == 'done'
    tap(page, *ask(page, f"const p=L.querySelector(`[data-num='{total}']`).pos;return [p.x,p.y]"))
    until(page, '() => {' + LAYER + "return L && L.id !== 'done'}")

def test_wrong_letter_goes_home_and_right_letter_stays_available(page):
    enter(page, 'sounds'); ready(page)
    word, x = ask(page, "const c=L.querySelector('[data-word]');return [c.dataset.word,c.pos.x]")
    want = CHO[(ord(word[0]) - 0xac00) // 588]
    letters = {ch: (a, b) for ch, a, b in ask(page, "return [...L.querySelectorAll('[data-letter]')].map(c=>[c.dataset.letter,c.pos.x,c.pos.y])")}
    wrong = next(c for c in letters if c not in [CHO[(ord(s) - 0xac00) // 588] for s in word])
    holes = lambda: ask(page, "return L.querySelectorAll('[stroke-dasharray=\"2 12\"]').length")
    before = holes()
    for ch, left in ((wrong, before), (want, before - 1)):
        drag(page, letters[ch], (x - 61, 474)); page.wait_for_timeout(800)
        assert holes() == left
        assert ask(page, f"const p=L.querySelector('[data-letter={ch}]').pos;return [p.x,p.y]") == pytest.approx(letters[ch])

@pytest.mark.parametrize('count', [2, 3, 4])
def test_words_can_always_be_spelled(page, count):
    rounds = page.evaluate("async n => { const { makeRound } = await import('./js/games/sounds.js'); return Array.from({ length: 300 }, () => makeRound(n)); }", count)
    for r in rounds:
        assert len(set(r['words'])) == count and len(set(r['letters'])) == len(r['letters']) <= 12
        need = {CHO[(ord(s) - 0xac00) // 588] for w in r['words'] for s in w}
        assert need < set(r['letters']) and not set(r['letters']) & set('ㄲㄸㅃㅆㅉ')

def test_new_letters_and_numbers_are_big_enough(page):
    configure(page, sounds=4, market=15); enter(page, 'sounds'); ready(page); page.wait_for_timeout(500)
    for w, h in ask(page, "return [...L.querySelectorAll('[data-letter]')].map(n=>{const r=n.getBoundingClientRect();return [r.width,r.height]})"): assert w >= 44 and h >= 44

def test_every_customer_fits_under_the_bubble(page):
    for _ in range(9):
        enter(page, 'market'); ready(page)
        tops = ask(page, "return [...L.children].filter(n=>n.pos&&n.pos.y===524).map(n=>n.pos.y+n.getBBox().y*n.pos.k)")
        assert len(tops) == 3 and min(tops) >= 395

@pytest.mark.parametrize('cap', [5, 10, 20])
def test_number_friends_stay_in_range(page, cap):
    rounds = page.evaluate("async cap => { const { makeSums } = await import('./js/games/numbers.js'); return Array.from({ length: 1000 }, () => makeSums(cap)); }", cap)
    for r in rounds:
        assert len(r) == 4 and len({a + b for a, b in r}) == 4 and all(1 <= a <= 10 and 1 <= b <= 10 and a + b <= cap for a, b in r)
        if cap == 20: assert sum(r[0]) <= 10 and all(a + b > 10 for a, b in r[1:])

def test_number_friend_dropped_outside_goes_home_and_wrong_answer_can_be_retried(page):
    fast(page, 4); enter(page, 'numbers'); ready(page); mark_done(page)
    n, x, y = ask(page, "const f=L.querySelector('[data-friend]');f.id='f0';return [Number(f.dataset.friend),f.pos.x,f.pos.y]")
    drag(page, (x, y - 30), (200, 660)); page.wait_for_timeout(500)
    assert page.evaluate("(() => { const p = document.getElementById('f0').pos; return [p.x, p.y] })()") == pytest.approx([x, y])
    total = ask(page, "return [...L.querySelectorAll('[data-friend]')].reduce((a,f)=>a+Number(f.dataset.friend),0)")
    for i in (0, 1):
        x, y = ask(page, "const p=L.querySelector('[data-friend]').pos;return [p.x,p.y]"); drag(page, (x, y - 30), (566, 500)); page.wait_for_timeout(1500)
    answer(page, 1)
    until(page, '() => {' + LAYER + f"return L.querySelectorAll('circle[r=\"15\"][stroke]').length === {total}}}")
    assert ask(page, "return L.id") == 'done'
    answer(page, total)
    until(page, '() => {' + LAYER + "return L && L.id !== 'done'}")

@pytest.mark.parametrize('level', [1, 2, 3])
def test_blend_words_can_always_be_spelled(page, level):
    rounds = page.evaluate("async n => { const { makeWord } = await import('./js/games/blend.js'); return Array.from({ length: 200 }, () => makeWord(n)); }", level)
    for r in rounds:
        code = [ord(s) - 0xac00 for s in r['word']]
        assert len(code) == (3 if level == 3 else 2) and all(q % 28 == 0 for q in code)  # 받침 없음
        need = {'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'[q % 588 // 28] for q in code} | (set() if level == 1 else {CHO[q // 588] for q in code})
        assert need < set(r['letters']) and len(set(r['letters'])) == len(r['letters']) <= 11 and not set(r['letters']) & set('ㄲㄸㅃㅆㅉㅖㅘ')

def test_blend_wrong_letter_goes_home(page):
    enter(page, 'blend'); ready(page)
    x, y = ask(page, "const h=L.querySelector('[data-hole]');return [Number(h.dataset.x),Number(h.dataset.y)]")
    count = lambda: ask(page, "return L.querySelectorAll('[data-hole]').length")
    before = count()
    ch, hx, hy = ask(page, "const w=L.querySelector('[data-word]').dataset.word,c=0xac00,h=[...L.querySelectorAll('[data-hole]')].map(q=>q.dataset.hole),n=[...L.querySelectorAll('[data-letter]')].find(q=>!h.includes(q.dataset.letter));return [n.dataset.letter,n.pos.x,n.pos.y]")
    drag(page, (hx, hy), (x, y)); page.wait_for_timeout(800)
    assert count() == before and ask(page, f"const p=L.querySelector('[data-letter={ch}]').pos;return [p.x,p.y]") == pytest.approx([hx, hy])

@pytest.mark.parametrize('game', list(PLAY))
def test_every_story_plays_through_by_itself(page, game):
    fast(page, 12); enter(page, game, story=True)
    seen, end = set(), time.time() + 25
    while page.evaluate("Boolean(document.querySelector('[data-story]'))"):
        assert time.time() < end
        for t, x, w in page.evaluate("[...document.querySelectorAll('[data-story] text')].filter(t => t.getAttribute('font-size') === '31').map(t => { const b = t.getBBox(); return [t.textContent, b.x, b.width] })"):
            seen.add(t); assert x >= 160 and x + w <= 940, t  # 글이 상자를 넘지 않는다
        page.wait_for_timeout(20)
    assert len(seen) >= 4
    fast(page, 1); ready(page); assert scene(page) == game

def test_story_can_be_left_for_home(page):
    enter(page, 'mirror', story=True); page.wait_for_timeout(500); tap(page, 62, 62)
    until(page, "document.getElementById('stage').dataset.scene === 'home' && document.querySelectorAll('#stage > g').length === 1")
    page.wait_for_timeout(500); assert scene(page) == 'home'

def test_every_home_shows_who_lives_there(page):
    enter(page, 'friends'); ready(page)
    assert ask(page, "return [...L.querySelectorAll('[data-door]')].every(d => d.querySelector('[clip-path] *'))")

def test_only_a_small_piece_of_the_owner_shows(page):
    r = page.evaluate("""async () => { const { ART } = await import('./js/art.js'); const { lookInside } = await import('./js/stories.js'); const { put } = await import('./js/core.js');
      const g = put(document.getElementById('stage')), out = [];
      for (const h of Object.values(ART.homes)) for (const [who, c] of Object.entries(h.cast)) for (let i = 0; i < 4; i++) {
        const n = lookInside(g, who, c[4]), s = n.lastChild.firstChild, b = s.getBBox(), p = s.pos;
        const x0 = Math.max(-62, p.x + b.x * p.k), x1 = Math.min(62, p.x + (b.x + b.width) * p.k), y0 = Math.max(-132, p.y + b.y * p.k), y1 = Math.min(0, p.y + (b.y + b.height) * p.k);
        out.push([who, (x1 - x0) * (y1 - y0) / (b.width * b.height * p.k * p.k)]); n.remove();
      } g.remove(); return out; }""")
    assert len({w for w, _ in r}) == 24 and all(.1 < v < .25 for _, v in r), r
