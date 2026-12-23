"""한붓그리기: 그림, 갈림길, 글자"""
import pytest
from play import *


@pytest.mark.parametrize('mode', ['hangul', 'number'])
def test_write_letters_to_the_end(page, mode):
    fast(page); enter(page, 'trace', mode=mode); seen = []
    for i in range(4):
        ready(page); mark_done(page); seen.append(ask(page, 'return L.letter')); trace(page)
        if i < 3: until(page, '() => {' + LAYER + "return L && L.id !== 'done'}")
    until(page, "document.getElementById('stage').dataset.scene === 'home'")
    assert len(set(seen)) == 4 and all(c.isdigit() == (mode == 'number') for c in seen)


def test_every_letter_can_be_followed(page):
    """모든 글자의 모든 획: 길을 따라가면 끝까지 가고, 첫 자리에서 끝으로 건너뛸 수는 없다"""
    r = page.evaluate("""async () => { const { follower } = await import('./js/games/trace.js'); const { ART } = await import('./js/art.js'); const bad = [], T = ART.trace;
      const check = (n, pts) => {
        const w = follower(pts, () => {}); w.grab(pts[0]); for (const p of pts) w.to({ x: p.x + 9, y: p.y - 9 }); w.to(pts.at(-1)); if (!w.done) bad.push(n + ' 못 끝남 ' + w.at + '/' + pts.length);
        const j = follower(pts, () => {}); j.grab(pts[0]); j.to(pts.at(-1)); if (j.at > pts.length * 0.5) bad.push(n + ' 건너뜀');
      };
      for (const [n, ds] of Object.entries(T.strokes)) ds.forEach((d) => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'path'); s.setAttribute('d', d); const L = s.getTotalLength(), k = Math.max(12, Math.round(L / 2)); check(n, Array.from({ length: k + 1 }, (_, i) => { const q = s.getPointAtLength(L * i / k); return { x: q.x * 4, y: q.y * 4 }; })); });
      for (const [n, { path }] of Object.entries(T.pictures)) { const pts = Array.from({ length: path.length / 2 }, (_, i) => ({ x: path[i * 2], y: path[i * 2 + 1] })); check(n, [...pts, pts[0]]); }
      return { bad, letters: Object.keys(T.strokes).length, samples: Object.keys(T.samples).length, counts: Object.fromEntries(Object.entries(T.strokes).map(([k, v]) => [k, v.length])) }; }""")
    assert r['bad'] == [] and r['letters'] == 34 and r['samples'] == 24
    assert ''.join(str(r['counts'][c]) for c in 'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ') == '112334212323432323232311'


def test_pictures_fit_the_stage(page):
    r = page.evaluate("async () => Object.entries((await import('./js/art.js')).ART.trace.pictures).map(([n, { path }]) => { const x = path.filter((_, i) => i % 2 === 0), y = path.filter((_, i) => i % 2); return [n, Math.min(...x), Math.max(...x), Math.min(...y), Math.max(...y)]; })")
    assert len(r) == 23 and all(120 < a and b < 1010 and 120 < c and d < 610 for _, a, b, c, d in r), r


def test_shapes_are_solvable_from_every_start(page):
    for n, s in page.evaluate("async () => (await import('./js/art.js')).ART.trace.shapes").items():
        for v in s['start']: assert one_line(s['edges'], v), (n, v)
        assert set(''.join(s['edges'])) == set(s['points']), n


def test_lifting_the_finger_keeps_the_line(page):
    configure(page, trace=20); enter(page, 'trace'); ready(page)
    w = ask(page, 'return L.way().map(p=>[p.x,p.y])')
    drawn = lambda: ask(page, "return Math.max(...[...L.querySelectorAll('path')].filter(p=>p.getAttribute('stroke-width')==='24').map(p=>p.getTotalLength?.()??0))")
    stroke(page, w[:120]); a = drawn(); assert a > 300
    page.mouse.move(w[250][0], w[250][1]); page.mouse.down(); page.mouse.move(*w[290], steps=5); page.mouse.up()
    assert drawn() == a  # 멀리서 시작하면 그어지지 않는다
    stroke(page, w[118:200]); assert drawn() > a + 150


def test_dead_end_can_be_undone(page):
    fast(page); configure(page, trace=30); enter(page, 'trace'); ready(page)
    z = ask(page, 'return L.puzzle'); at = lambda v: (z['points'][v]['x'], z['points'][v]['y'])
    e = next(e for e in z['edges'] if z['first'] in e); to = e.replace(z['first'], '')
    lit = lambda: ask(page, "return [...L.querySelectorAll('path')].filter(p=>p.getAttribute('stroke-width')==='24')[0].getTotalLength()")
    tap(page, *at(to)); assert lit() > 100
    tap(page, 1030, 690); assert lit() == 0
    trace(page); until(page, '() => {' + LAYER + 'return !L.puzzle || L.puzzle.first !== undefined && !L.querySelector("[data-role=undo]")}')
