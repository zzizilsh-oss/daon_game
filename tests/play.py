"""손가락으로 하듯 화면을 눌러 게임을 끝까지 진행하는 도우미"""
import re, time


def until(pg, js, timeout=15):
    """보안 정책(CSP)을 켠 채로 조건을 기다린다. (playwright의 wait_for_function은 eval이 필요해 쓸 수 없다)"""
    end = time.time() + timeout
    while not pg.evaluate(js):
        assert time.time() < end, f'시간 초과: {js}'
        pg.wait_for_timeout(25)


def scene(pg): return pg.evaluate("document.getElementById('stage').dataset.scene")
def fast(pg, v=30): pg.evaluate('v => testing.setSpeed(v)', v)
def configure(pg, **kw): pg.evaluate('kw => Object.assign(testing.settings, kw)', kw)
def tap(pg, x, y): pg.mouse.click(x, y)


def drag(pg, a, b):
    pg.mouse.move(*a); pg.mouse.down()
    pg.mouse.move((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, steps=3)
    pg.mouse.move(*b, steps=3); pg.mouse.up()


def enter(pg, game):
    pg.evaluate("g => testing.app.go(g)", game)
    until(pg, "document.querySelectorAll('#stage > g').length === 1")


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
    until(pg, '() => {' + LAYER + "return Boolean(L.querySelector('[data-num]'))}")
    tap(pg, *ask(pg, "const n=[...L.querySelectorAll('[data-want]')].reduce((a,w)=>a+Number(w.dataset.n),0);const p=L.querySelector(`[data-num='${n}']`).pos;return [p.x,p.y]"))


CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
def sounds(pg):
    for word, x in ask(pg, "return [...L.querySelectorAll('[data-word]')].map(c=>[c.dataset.word,c.pos.x])"):
        four = ask(pg, "return L.querySelectorAll('[data-word]').length") == 4
        step = 74 if len(word) == 3 else 100 if four else 122
        for i, s in enumerate(word):
            ch = CHO[(ord(s) - 0xac00) // 588]
            drag(pg, ask(pg, f"const p=L.querySelector('[data-letter={ch}]').pos;return [p.x,p.y]"), (x + (i - (len(word) - 1) / 2) * step, 474))
            pg.wait_for_timeout(60)


PLAY = dict(friends=friends, stones=stones, mirror=mirror, cards=cards, hidden=hidden, market=market, sounds=sounds)
ROUNDS = dict(friends=3, stones=3, mirror=3, cards=2, hidden=2, market=3, sounds=3)


def solve_quiz(pg):
    a, b = map(int, re.findall(r'\d+', pg.inner_text('.sum'))[:2])
    for d in str(a + b): pg.click(f'[data-n="{d}"]')
    pg.click('.ok')
