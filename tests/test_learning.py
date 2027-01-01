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

def test_market_finishes_without_asking_for_a_sum(page):
    """마지막 물건을 담으면 바로 고맙다고 한다. 숫자판도 더하기 칠판도 나오지 않는다"""
    configure(page, market=15); fast(page, 6); enter(page, 'market'); ready(page); mark_done(page)
    market(page); end = time.time() + 15
    while ask(page, "return L && L.id === 'done'"):
        assert time.time() < end
        assert ask(page, "return ![...L.querySelectorAll('text')].some(t => /[+=]/.test(t.textContent)) && !L.querySelector('[data-num]')")
        page.wait_for_timeout(15)

def test_market_shows_how_many_with_pictures(page):
    """부탁한 수는 숫자가 아니라 그 수만큼의 그림으로 보인다. 그림끼리 겹치거나 말풍선을 넘지 않는다"""
    for level in (5, 10, 15):
        configure(page, market=level)
        for side in range(2):
            turn(page); enter(page, 'market'); ready(page)
            wants, digits, edge = ask(page, """const box=n=>{const r=n.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]},W=[...L.querySelectorAll('[data-want]')];
              return [W.map(w=>[Number(w.dataset.n),[...w.children].map(box)]),[...L.querySelectorAll('text')].length,innerHeight>innerWidth?[316,116,720,346]:[40,108,340,354]]""")
            assert digits == 0 and len(wants) == {5: 2, 10: 3, 15: 4}[level]
            for n, goods in wants:
                assert len(goods) == n
                mid = [((a + c) / 2, (b + d) / 2) for a, b, c, d in goods]
                assert all(abs(p[0] - q[0]) > 35 or abs(p[1] - q[1]) > 35 for i, p in enumerate(mid) for q in mid[:i])
                assert all(a >= edge[0] and b >= edge[1] and c <= edge[2] and d <= edge[3] for a, b, c, d in goods)

def test_nothing_asks_for_addition(page):
    """더하기와 빼기는 숫자 친구에만 있다"""
    r = page.evaluate("""async () => { const out = []; for (const g of ['puzzle', 'maze', 'mirror', 'cards', 'hidden', 'draw', 'market', 'blend', 'sounds', 'trace', 'train', 'fishing', 'dig', 'tangram']) { const s = await (await fetch(`js/games/${g}.js`)).text(); if (/adding|numberTray|makeSums/.test(s)) out.push(g); }
      const m = await import('./js/lines.js'), c = await import('./js/core.js'), l = m.everyLine(c.el('g', {}, c.stage)); return [out, [...l.story, ...l.clear].filter((s) => /더하기|모두 몇/.test(s) && s !== '모두 몇 개일까?' && !s.includes('둘이 만나면 모두'))]; }""")
    assert r == [[], []]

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

def test_letters_are_big_enough(page):
    configure(page, sounds=4, market=15); enter(page, 'sounds'); ready(page); page.wait_for_timeout(500)
    for w, h in ask(page, "return [...L.querySelectorAll('[data-letter]')].map(n=>{const r=n.getBoundingClientRect();return [r.width,r.height]})"): assert w >= 44 and h >= 44

def test_every_customer_fits_under_the_bubble(page):
    for _ in range(9):
        enter(page, 'market'); ready(page)
        tops = ask(page, "return [...L.children].filter(n=>n.pos&&n.pos.y===524).map(n=>n.pos.y+n.getBBox().y*n.pos.k)")
        assert len(tops) == 3 and min(tops) >= 395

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
    x, y = ask(page, "const h=L.querySelector('[data-hole]');return at(h)")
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

@pytest.mark.parametrize('side', ['wide', 'tall'])
def test_touching_anywhere_ends_the_story(page, side):
    """이야기 그림, 글, 빈 곳 어디를 눌러도 놀이가 시작되고, 말소리가 멈추고, 놀이의 물건은 눌리지 않는다"""
    if side == 'tall': turn(page)
    page.evaluate("async () => { window.core = await import('./js/core.js') }")
    spots = [(372, 340), (372, 766), (100, 900), (650, 640)] if side == 'tall' else [(566, 300), (550, 680), (60, 400), (1000, 500)]
    for i, game in enumerate(PLAY):
        fast(page, 1); enter(page, game, story=True); page.wait_for_timeout(750); x, y = spots[i % 4]
        if i % 3 == 2: drag(page, (x, y), (x + 60, y + 30))  # 누르다 조금 미끄러져도 된다
        else: tap(page, x, y)
        assert not page.evaluate("core.speaking()"); tap(page, x, y)  # 신나서 한 번 더 눌러도 놀이의 물건에 닿지 않는다
        until(page, "!document.querySelector('[data-story]')", 2); ready(page); assert scene(page) == game
        if game == 'draw': assert lines_drawn(page) == 0
        if game == 'cards': assert ask(page, "return L.querySelectorAll('[data-up]').length") == 0


def test_story_is_not_ended_by_the_touch_that_chose_the_game(page):
    enter(page, 'maze', story=True); tap(page, 500, 300); page.wait_for_timeout(500)
    assert page.evaluate("Boolean(document.querySelector('[data-story]'))")

@pytest.mark.parametrize('level', [1, 2, 3])
@pytest.mark.parametrize('side', ['wide', 'tall'])
def test_blend_holes_show_their_letter_and_read_it(page, level, side):
    if side == 'tall': turn(page)
    configure(page, blend=level); page.mouse.click(5, 5); fast(page); enter(page, 'blend'); ready(page); fast(page, 1); page.wait_for_timeout(300)
    page.evaluate("""async () => { const { VOICE } = await import('./js/voice.js'), slice = ArrayBuffer.prototype.slice, at = new Map(Object.entries(VOICE).map(([k, [a]]) => [a, k])); window.heard = [];
      ArrayBuffer.prototype.slice = function (a, b) { if (at.has(a)) heard.push(at.get(a)); return slice.call(this, a, b); }; }""")
    names = page.evaluate("async () => (await import('./js/korean.js')).LETTER_NAMES")
    holes = ask(page, "return [...L.querySelectorAll('[data-hole]')].map(h=>[h.dataset.hole,h.lastChild.textContent,...at(h)])")
    assert len(holes) == {1: 2, 2: 4, 3: 6}[level]
    for want, seen, x, y in holes:
        assert seen == want
        page.evaluate('heard.length = 0'); tap(page, x, y); until(page, f"heard.includes('{names[want]}') || Boolean(window.known?.has('{names[want]}'))")
        page.evaluate(f"(window.known ??= new Set()).add('{names[want]}')")
    assert len(ask(page, "return [...L.querySelectorAll('[data-hole]')]")) == len(holes)  # 눌러도 칸은 채워지지 않는다


@pytest.mark.parametrize('count', [2, 3, 4])
@pytest.mark.parametrize('side', ['wide', 'tall'])
def test_sounds_holes_read_the_consonant_and_pictures_read_the_word(page, count, side):
    if side == 'tall': turn(page)
    configure(page, sounds=count); page.mouse.click(5, 5); fast(page); enter(page, 'sounds'); ready(page); fast(page, 1); page.wait_for_timeout(300)
    names = page.evaluate("async () => (await import('./js/korean.js')).LETTER_NAMES")
    # 실제로 튼 소리마다 어느 말인지 적어 둔다
    page.evaluate("""async () => { const { VOICE } = await import('./js/voice.js'), slice = ArrayBuffer.prototype.slice, at = new Map(Object.entries(VOICE).map(([k, [a]]) => [a, k])), decode = BaseAudioContext.prototype.decodeAudioData, make = BaseAudioContext.prototype.createBufferSource, line = new WeakMap(), sound = new WeakMap(); window.heard = [];
      ArrayBuffer.prototype.slice = function (a, b) { const r = slice.call(this, a, b); if (at.has(a)) line.set(r, at.get(a)); return r; };
      BaseAudioContext.prototype.decodeAudioData = function (b, ok, no) { const k = line.get(b); return decode.call(this, b, (s) => { sound.set(s, k); ok(s); }, no); };
      BaseAudioContext.prototype.createBufferSource = function () { const s = make.call(this), go = s.start.bind(s); s.start = (...a) => { heard.push(sound.get(s.buffer)); go(...a); }; return s; }; }""")
    cards = ask(page, "return [...L.querySelectorAll('[data-word]')].map(c=>[c.dataset.word,...at(c.children[1]),[...c.querySelectorAll('[data-hole]')].map(h=>[h.dataset.hole,...at(h)])])")
    assert len(cards) == count
    for word, x, y, holes in cards:
        for want, hx, hy in holes:
            for dx in (0, 20): page.evaluate('heard.length = 0'); tap(page, hx + dx, hy); until(page, 'heard.length > 0'); assert page.evaluate('heard') == [names[want]]
        page.evaluate('heard.length = 0'); tap(page, x, y); until(page, 'heard.length > 0'); assert page.evaluate('heard') == [word]
