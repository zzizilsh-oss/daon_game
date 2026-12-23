"""손가락으로 하듯 화면을 눌러 게임을 끝까지 진행하는 도우미"""
import re, time


def until(pg, js, timeout=15):
    """보안 정책(CSP)을 켠 채로 조건을 기다린다. (playwright의 wait_for_function은 eval이 필요해 쓸 수 없다)"""
    end = time.time() + timeout
    while not pg.evaluate(js):
        assert time.time() < end, f'시간 초과: {js}'
        pg.wait_for_timeout(25)


def until_reloaded(pg, js, timeout=15):
    """화면이 스스로 다시 열리는 동안에도 조건을 기다린다"""
    from playwright.sync_api import Error
    end = time.time() + timeout
    while time.time() < end:
        try:
            if pg.evaluate(js): return
        except Error: pass  # 다시 여는 중
        pg.wait_for_timeout(50)
    raise AssertionError(f'시간 초과: {js}')


def scene(pg): return pg.evaluate("document.getElementById('stage').dataset.scene")
def fast(pg, v=30): pg.evaluate('v => testing.setSpeed(v)', v)
def configure(pg, **kw): pg.evaluate('kw => Object.assign(testing.settings, kw)', kw)
def tap(pg, x, y): pg.mouse.click(x, y)


def drag(pg, a, b):
    pg.mouse.move(*a); pg.mouse.down()
    pg.mouse.move((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, steps=3)
    pg.mouse.move(*b, steps=3); pg.mouse.up()


def enter(pg, game, story=False, mode='picture'):
    """게임을 연다. 시작 이야기는 건너뛰기 단추로 넘긴다."""
    pg.evaluate("g => testing.app.go(g)", game)
    if game == 'trace':
        until(pg, "document.querySelectorAll('#stage > g').length === 1 && Boolean(document.querySelector('[data-mode]'))")
        tap(pg, 240 + ['picture', 'hangul', 'number'].index(mode) * 326.5, 345)
    until(pg, "document.querySelectorAll('#stage > g').length === 1 && Boolean(document.querySelector('[data-role=skip]'))")
    if story: return
    tap(pg, 1030, 670)
    until(pg, "!document.querySelector('[data-story]')")


# 가장 위에 있는(지금 하는) 판만 본다
LAYER = "const L=[...document.querySelectorAll('#stage > g:last-child > g')].at(-1);"
def ask(pg, body): return pg.evaluate('() => {' + LAYER + body + '}')
def mark_done(pg): ask(pg, "L.id = 'done'")
def ready(pg): until(pg, '() => {' + LAYER + "return Boolean(L) && L.parentNode.children.length === 1 && L.id !== 'done'}")


def friends(pg):
    doors = dict(ask(pg, "return [...L.querySelectorAll('[data-door]')].map(d=>[d.dataset.door,[d.pos.x,d.pos.y]])"))
    for who, (x, y) in doors.items():
        px, py, k = ask(pg, f"const p=L.querySelector('[data-pet={who}]').pos; return [p.x,p.y,p.k]")
        drag(pg, (px, py - 45 * k), (x, y - 60))
        pg.wait_for_timeout(120)


def stones(pg):
    todo = ask(pg, """return [...L.querySelectorAll('g')].filter(n=>n.piece&&n.piece.answer).map((n,i)=>{n.id='pc'+i;return {id:n.id,turn:n.piece.turn,answer:n.piece.answer}})""")
    for q in todo:
        find = f"const p=document.getElementById('{q['id']}').pos; return [p.x,p.y]"
        for _ in range((4 - q['turn']) % 4):
            tap(pg, *ask(pg, find)); pg.wait_for_timeout(30)
        x, y = (1133 - 8 * 94) / 2 + 94 * q['answer'][0] + 47, 122 + 94 * q['answer'][1] + 47
        drag(pg, ask(pg, find), (x, y + 26)); pg.wait_for_timeout(60)


def mirror(pg):
    todo = ask(pg, "return [...L.querySelectorAll('[data-spot]')].map(g=>[g.spot.x,g.spot.y,g.spot.want])")
    for i, (x, y, want) in enumerate(todo):
        if i % 2: drag(pg, (322 + want * 122, 690), (x, y))
        else: tap(pg, 322 + want * 122, 690); tap(pg, x, y)
        pg.wait_for_timeout(60)


def cards(pg):
    pairs = ask(pg, "const m={};L.querySelectorAll('[data-card]').forEach(c=>(m[c.dataset.card]??=[]).push([c.pos.x,c.pos.y]));return Object.values(m)")
    for i, (a, b) in enumerate(pairs):  # 앞의 짝이 다 뒤집힌 뒤에 다음 짝을 누른다
        if i: until(pg, '() => {' + LAYER + f"return L.querySelectorAll('[stroke=\"#d9b86f\"]').length === {2 * i}}}")
        tap(pg, *a); tap(pg, *b)


def hidden(pg):
    for x, y in ask(pg, "return [...L.querySelectorAll('[data-item]')].map(n=>[n.pos.x,n.pos.y])"): tap(pg, x, y)


def market(pg):
    for name, n, x, y in ask(pg, "return [...L.querySelectorAll('[data-want]')].map(w=>{const c=L.querySelector(`[data-crate=${w.dataset.want}]`).pos;return [w.dataset.want,Number(w.dataset.n),c.x,c.y]})"):
        for _ in range(n): drag(pg, (x, y), (610, 540)); pg.wait_for_timeout(50)
    answer(pg, ask(pg, "return [...L.querySelectorAll('[data-want]')].reduce((a,w)=>a+Number(w.dataset.n),0)"))


CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
def sounds(pg):
    for word, x in ask(pg, "return [...L.querySelectorAll('[data-word]')].map(c=>[c.dataset.word,c.pos.x])"):
        four = ask(pg, "return L.querySelectorAll('[data-word]').length") == 4
        step = 74 if len(word) == 3 else 100 if four else 122
        for i, s in enumerate(word):
            ch = CHO[(ord(s) - 0xac00) // 588]
            drag(pg, ask(pg, f"const p=L.querySelector('[data-letter={ch}]').pos;return [p.x,p.y]"), (x + (i - (len(word) - 1) / 2) * step, 474))
            pg.wait_for_timeout(60)


def answer(pg, n):
    until(pg, '() => {' + LAYER + "return Boolean(L.querySelector('[data-num]'))}")
    tap(pg, *ask(pg, f"const p=L.querySelector(`[data-num='{n}']`).pos;return [p.x,p.y]"))


def numbers(pg):
    pair = ask(pg, "return [...L.querySelectorAll('[data-friend]')].map((f,i)=>{f.id='nf'+i;return Number(f.dataset.friend)})")
    for i in (0, 1):
        x, y = ask(pg, f"const p=document.getElementById('nf{i}').pos;return [p.x,p.y]")
        drag(pg, (x, y - 30), (566, 500))
        until(pg, '() => {' + LAYER + f"return L.querySelectorAll('[data-block]').length === {sum(pair[:i + 1])}}}"); pg.wait_for_timeout(150)
    answer(pg, sum(pair))


def blend(pg):
    for want, x, y in ask(pg, "return [...L.querySelectorAll('[data-hole]')].map(h=>[h.dataset.hole,Number(h.dataset.x),Number(h.dataset.y)])"):
        drag(pg, ask(pg, f"const p=L.querySelector('[data-letter={want}]').pos;return [p.x,p.y]"), (x, y)); pg.wait_for_timeout(60)


def one_line(edges, first):
    """모든 길을 한 번씩 지나는 차례를 찾는다"""
    def go(way, left):
        if not left: return way
        for e in sorted(left):
            if way[-1] in e:
                r = go(way + [e.replace(way[-1], '')], left - {e})
                if r: return r
    return go([first], frozenset(edges))


def stroke(pg, pts, every=3):
    """손가락을 떼지 않고 점들을 따라간다"""
    pg.mouse.move(*pts[0]); pg.mouse.down()
    for p in pts[1:-1:every] + [pts[-1]]: pg.mouse.move(*p)
    pg.mouse.up()


def trace(pg):
    puzzle = ask(pg, "return L.puzzle ?? null")
    if puzzle:
        P = [(puzzle['points'][v]['x'], puzzle['points'][v]['y']) for v in one_line(puzzle['edges'], puzzle['first'])]
        way = [P[0]] + [(a[0] + (b[0] - a[0]) * t / 8, a[1] + (b[1] - a[1]) * t / 8) for a, b in zip(P, P[1:]) for t in range(1, 9)]
        return stroke(pg, way, 1)
    count = ask(pg, "return L.letter ? L.querySelectorAll('[data-guide]').length : 1")
    for _ in range(count):
        stroke(pg, ask(pg, "return L.way().map(p=>[p.x,p.y])")); pg.wait_for_timeout(30)


PLAY = dict(friends=friends, stones=stones, mirror=mirror, cards=cards, hidden=hidden, numbers=numbers, market=market, blend=blend, sounds=sounds, trace=trace)
ROUNDS = dict(friends=3, stones=3, mirror=3, cards=2, hidden=2, numbers=4, market=3, blend=4, sounds=3, trace=3)


def solve_quiz(pg):
    a, b = map(int, re.findall(r'\d+', pg.inner_text('.sum'))[:2])
    for d in str(a + b): pg.click(f'[data-n="{d}"]')
    pg.click('.ok')
