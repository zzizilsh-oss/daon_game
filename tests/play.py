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
def tall(pg): return pg.evaluate('innerHeight > innerWidth')
def turn(pg):
    """기기를 돌린다"""
    size = pg.viewport_size
    pg.set_viewport_size({'width': size['height'], 'height': size['width']})
    until(pg, "(document.getElementById('stage').getAttribute('viewBox') === '0 0 744 1133') === (innerHeight > innerWidth)")


def drag(pg, a, b):
    pg.mouse.move(*a); pg.mouse.down()
    pg.mouse.move((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, steps=3)
    pg.mouse.move(*b, steps=3); pg.mouse.up()


def finger(pg, kind, n, x, y):
    """여러 손가락을 흉내 낸다. n은 손가락 번호"""
    pg.evaluate("""([kind, n, x, y]) => (document.elementFromPoint(x, y) ?? document.body).dispatchEvent(new PointerEvent('pointer' + kind, { pointerId: 100 + n, pointerType: 'touch', clientX: x, clientY: y, bubbles: true, cancelable: true }))""", [kind, n, x, y])


MODES = dict(trace=['picture', 'hangul', 'number'], draw=['free', 'copy', 'paint'], puzzle=['bones', 'picture'])


KINDS = ['dino', 'number', 'letter', 'animal']  # 보고 그리기와 색칠하기에서 고르는 묶음


def enter(pg, game, story=False, mode=None, kind='animal'):
    """게임을 연다. 시작 이야기는 건너뛰기 단추로 넘긴다."""
    pg.evaluate("g => testing.app.go(g)", game)
    if game in MODES:
        until(pg, "document.querySelectorAll('#stage > g').length === 1 && Boolean(document.querySelector('[data-mode]'))")
        at = MODES[game].index(mode or MODES[game][0]); two = len(MODES[game]) == 2
        tap(pg, *(((372, 400 + at * 380) if two else (372, 306 + at * 290)) if tall(pg) else (404 + at * 326, 345) if two else (240 + at * 326.5, 345)))
        if game == 'draw' and mode in ('copy', 'paint'):
            until(pg, f"document.querySelectorAll('#stage > g').length === 1 && Boolean(document.querySelector('[data-mode={kind}]'))")
            at = KINDS.index(kind); tap(pg, *((200 + at % 2 * 344, 390 + at // 2 * 380) if tall(pg) else (168 + at * 265.7, 355)))
    until(pg, "document.querySelectorAll('#stage > g').length === 1 && Boolean(document.querySelector('[data-role=skip]'))")
    if story: return
    tap(pg, *((372, 1030) if tall(pg) else (1030, 670)))
    until(pg, "!document.querySelector('[data-story]')")


CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
# 가장 위에 있는(지금 하는) 판만 본다
# at(그림)은 그 그림의 기준점이 놓인 무대 위의 자리다. 가로와 세로, 묶음 안팎에서 똑같이 쓴다.
LAYER = "const at=n=>{const m=n.getScreenCTM(),s=document.getElementById('stage').getScreenCTM();return [(m.e-s.e)/s.a,(m.f-s.f)/s.d]};const L=[...document.querySelectorAll('#stage > g:last-child > g')].at(-1);"
def ask(pg, body): return pg.evaluate('() => {' + LAYER + body + '}')
def mark_done(pg): ask(pg, "L.id = 'done'")
def ready(pg): until(pg, '() => {' + LAYER + "return Boolean(L) && L.parentNode.children.length === 1 && L.id !== 'done'}")


def puzzle(pg):
    """남은 조각을 하나씩 제자리로 끌어다 놓는다. 그림 퍼즐은 자리가 나면 다음 조각이 나온다"""
    end = time.time() + 60; ask(pg, "L.dataset.now = ''")
    while (left := ask(pg, "return L && 'now' in L.dataset ? L.peek() : []")):
        assert time.time() < end, f'퍼즐이 끝나지 않음: {left}'
        q = left[0]; drag(pg, (q['x'], q['y']), q['to'][:2]); pg.wait_for_timeout(50)


def packet(pg, i): return (112 + i * 130, 1050) if tall(pg) else (322 + i * 122, 690)


def maze(pg):
    """출구까지 이어진 길을 따라 선을 긋는다. 가운데에서 한 번 손을 뗀다"""
    way = ask(pg, "return L.maze().way"); half = len(way) // 2
    fine = lambda pts: [(a[0] + (b[0] - a[0]) * t / 3, a[1] + (b[1] - a[1]) * t / 3) for a, b in zip(pts, pts[1:]) for t in (0, 1, 2)] + [pts[-1]]
    stroke(pg, fine(way[:half + 1]), 1); stroke(pg, fine(way[half:]), 1)


def mirror(pg):
    todo = ask(pg, "return [...L.querySelectorAll('[data-spot]')].map(g=>[...at(g),g.plot.want])")
    for i, (x, y, want) in enumerate(todo):
        if i % 2: drag(pg, packet(pg, want), (x, y))
        else: tap(pg, *packet(pg, want)); tap(pg, x, y)
        pg.wait_for_timeout(60)


def cards(pg):
    pairs = ask(pg, "const m={};L.querySelectorAll('[data-card]').forEach(c=>(m[c.dataset.card]??=[]).push(at(c)));return Object.values(m)")
    for i, (a, b) in enumerate(pairs):  # 앞의 짝이 다 뒤집힌 뒤에 다음 짝을 누른다
        if i: until(pg, '() => {' + LAYER + f"return L.querySelectorAll('[stroke=\"#d9b86f\"]').length === {2 * i}}}")
        tap(pg, *a); tap(pg, *b)


def hidden(pg):
    """남은 물건을 모두 찾는다. 단추에 가렸거나 화면 밖에 있으면 그림을 끌어서 데려온다"""
    seek_ready(pg)
    while (left := ask(pg, "return L ? L.seek().left : []")): find(pg, left[0])


def seek_ready(pg): until(pg, '() => {' + LAYER + "return Boolean(L?.seek?.().ready)}")


def find(pg, item):
    """물건 하나를 화면 안으로 끌어와 누른다"""
    w, h = (744, 921) if tall(pg) else (1133, 632); name, x, y, label = item
    for _ in range(12):
        nx, ny = min(max(x, 60), w - 100), min(max(y, 130), h - 100)
        if (nx, ny) == (x, y): break
        dx, dy = [max(-300, min(300, d)) for d in (nx - x, ny - y)]; a = (w / 2 - dx / 2, h / 2 + 20 - dy / 2)
        drag(pg, a, (a[0] + dx + (20 if dx > 0 else -20 if dx else 0), a[1] + dy + (20 if dy > 0 else -20 if dy else 0)))
        now = ask(pg, "return L.seek().left")[0]
        if abs(now[1] - x) + abs(now[2] - y) < 1: break  # 그림의 끝이라 더 끌리지 않는다
        x, y = now[1:3]
    tap(pg, x, y)
    return label


def market(pg):
    x, y = ask(pg, "return at(L.querySelector('[data-role=basket]'))"); basket = (x, y - 26)
    for name, n, x, y in ask(pg, "return [...L.querySelectorAll('[data-want]')].map(w=>{return [w.dataset.want,Number(w.dataset.n),...at(L.querySelector(`[data-crate=${w.dataset.want}]`))]})"):
        for _ in range(n): drag(pg, (x, y), basket); pg.wait_for_timeout(50)


def role(pg, name): return ask(pg, f"return at(L.querySelector('[data-role={name}]'))")


def paper(pg):
    """종이의 비율(0~1)을 화면 자리로 바꾸는 함수"""
    s = ask(pg, "return L.sheet()")
    return lambda u, v: (s['x'] + s['w'] * s['k'] * u, s['y'] + s['h'] * s['k'] * v)


def lines_drawn(pg): return ask(pg, "return L.sheet().strokes")


def draw(pg):
    """색을 바꾸며 선 몇 개를 긋고, 지우고, 되돌리고, 초록 단추를 누른다"""
    at = paper(pg)
    for i, way in enumerate([[(.2, .2), (.35, .5), (.2, .6)], [(.5, .15), (.6, .2), (.55, .3)], [(.4, .75), (.6, .8), (.75, .7)]]):
        tap(pg, *ask(pg, f"return at(L.querySelector('[data-crayon=\"{i * 3}\"]'))"))
        stroke(pg, [at(*p) for p in way], 1)
    tap(pg, *at(.8, .3))
    assert lines_drawn(pg) == 4
    tap(pg, *role(pg, 'undo')); assert lines_drawn(pg) == 3
    tap(pg, *role(pg, 'done'))


def blend(pg):
    for want, x, y in ask(pg, "return [...L.querySelectorAll('[data-hole]')].map(h=>[h.dataset.hole,...at(h)])"):
        drag(pg, ask(pg, f"return at(L.querySelector('[data-letter={want}]'))"), (x, y)); pg.wait_for_timeout(60)


def sounds(pg): blend(pg)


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


def train(pg):
    for n in ask(pg, "return L.train()"):
        drag(pg, ask(pg, f"return at(L.querySelector('[data-number=\"{n}\"]'))"), ask(pg, f"return at(L.querySelector('[data-gap=\"{n}\"]'))")); pg.wait_for_timeout(60)


def trace(pg):
    if ask(pg, "return Boolean(L.train)"): return train(pg)
    puzzle = ask(pg, "return L.puzzle ?? null")
    if puzzle:
        P = [(puzzle['points'][v]['x'], puzzle['points'][v]['y']) for v in one_line(puzzle['edges'], puzzle['first'])]
        way = [P[0]] + [(a[0] + (b[0] - a[0]) * t / 8, a[1] + (b[1] - a[1]) * t / 8) for a, b in zip(P, P[1:]) for t in range(1, 9)]
        return stroke(pg, way, 1)
    count = ask(pg, "return L.letter ? L.querySelectorAll('[data-guide]').length : 1")
    for _ in range(count):
        stroke(pg, ask(pg, "return L.way().map(p=>[p.x,p.y])")); pg.wait_for_timeout(30)


def fishing(pg):
    """바늘을 가장 가까운 친구에게 끌고 간다. 매달려 올라오는 동안과 아직 화면 밖에 있는 친구는 기다린다"""
    look = """const h=at(L.querySelector('[data-role=hook]'));const left=L.querySelectorAll('[data-wish]:not([data-met])').length;
      const any=testing.settings.fishing===1;
      return {left, busy:Boolean(L.querySelector(':scope > [data-fish]:not([data-home])')), fish:[...L.querySelectorAll('[data-swim] > [data-fish]')].filter(n=>any||'asked' in n.dataset).map(n=>at(n)).filter(p=>p[0]>20&&p[0]<(innerHeight>innerWidth?724:1113)).sort((a,b)=>Math.hypot(a[0]-h[0],a[1]-h[1])-Math.hypot(b[0]-h[0],b[1]-h[1]))}"""
    pg.mouse.move(*((372, 600) if tall(pg) else (566, 400))); pg.mouse.down(); end = time.time() + 60
    while (s := ask(pg, look))['left']:
        assert time.time() < end, f'낚시가 끝나지 않음: {s}'
        if s['fish'] and not s['busy']: pg.mouse.move(s['fish'][0][0], s['fish'][0][1] + 8)
        pg.wait_for_timeout(40)
    pg.mouse.up()


def dig(pg):
    """땅을 깨고, 흙을 문질러 털고, 알을 두드린다. 뼈와 알을 다 찾아 마무리 장면이 나오면 멈춘다"""
    end = time.time() + 60; ask(pg, "L.dataset.now = ''")
    while (left := [q for q in ask(pg, "return L && 'now' in L.dataset && !L.querySelector('[data-role=show]') ? L.peek() : []") if not q['done'] or q['type'] == 'egg']):
        assert time.time() < end, f'발굴이 끝나지 않음: {left}'
        q = left[0]; x, y, w, h = q['x'], q['y'], q['w'], q['h']
        if q['slab'] or q['done']: tap(pg, x, y); pg.wait_for_timeout(110)
        else: stroke(pg, [(x + side * w * .55, y + (r / 6 - .5) * h * 1.1) for r in range(7) for side in ((-1, -.5, 0, .5, 1) if r % 2 else (1, .5, 0, -.5, -1))], 1)


def tangram(pg):
    """조각을 톡톡 눌러 돌린 다음 제자리로 끌어다 놓는다"""
    end = time.time() + 60; ask(pg, "L.dataset.now = ''")
    while (left := [q for q in ask(pg, "return L && 'now' in L.dataset ? L.peek() : []") if not q['done']]):
        assert time.time() < end, f'칠교가 끝나지 않음: {left}'
        q = left[0]; n = q['i']; spot = f"return at(L.querySelector('[data-piece=\"{n}\"]'))"
        while next(p for p in ask(pg, 'return L.peek()') if p['i'] == n)['taps']:  # 도는 동안 누른 것은 세지 않으므로 맞을 때까지 누른다
            assert time.time() < end, f'조각이 돌지 않음: {q}'
            tap(pg, *ask(pg, spot)); pg.wait_for_timeout(40)
        to = next(p for p in ask(pg, 'return L.peek()') if p['i'] == n)['to']
        drag(pg, ask(pg, spot), to); pg.wait_for_timeout(60)


def numbers(pg):
    """블록을 모두 세고 맞는 친구를 고른다"""
    q = ask(pg, "return L.sum")
    if q['op'] == '-': until(pg, '() => {' + LAYER + "return L.querySelectorAll('[data-gone]').length === %d}" % q['b'])
    for x, y in ask(pg, "return [...L.querySelectorAll('[data-block]')].map(at)"): tap(pg, x, y)
    assert ask(pg, "return Math.max(0, ...[...L.querySelectorAll('[data-counted]')].map(n => Number(n.dataset.counted)))") == q['answer']
    tap(pg, *ask(pg, f"return at(L.querySelector('[data-pick=\"{q['answer']}\"]'))"))


PLAY = dict(puzzle=puzzle, maze=maze, mirror=mirror, cards=cards, hidden=hidden, draw=draw, market=market, blend=blend, sounds=sounds, trace=trace, fishing=fishing, dig=dig, tangram=tangram, numbers=numbers)
ROUNDS = dict(puzzle=3, maze=3, mirror=3, cards=2, hidden=1, draw=2, market=3, blend=4, sounds=3, trace=3, fishing=3, dig=3, tangram=3, numbers=4)


def solve_quiz(pg):
    a, b = map(int, re.findall(r'\d+', pg.inner_text('.sum'))[:2])
    for d in str(a + b): pg.click(f'[data-n="{d}"]')
    pg.click('.ok')
