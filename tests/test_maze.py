"""미로 빠져나가기: 언제나 풀리는 미로인지, 선이 벽을 넘지 않는지"""
import pytest
from play import *


@pytest.mark.parametrize('level', [1, 2, 3])
def test_mazes_are_always_solvable(page, level):
    r = page.evaluate("""async (level) => { const { makeMaze, route, SIZES } = await import('./js/games/maze.js'), out = [];
      for (let i = 0; i < 60; i++) { const [c, r] = SIZES[level], z = makeMaze(c, r); let doors = 0; z.links.forEach((n) => { doors += n.length; });
        out.push([route(z.links, z.enter, z.exit).length / (c * r), z.links.size - c * r, doors / 2 - z.links.size, z.links.get(z.enter.join()).length, z.links.get(z.exit.join()).length]); }
      return out; }""", level)
    assert all(0.25 < size < 0.65 for size, *_ in r)  # 너무 곧거나 너무 길지 않다
    assert all(rest == [2, -1, 1, 1] for _, *rest in r)  # 모든 칸이 한 길로만 이어지고 바깥 문은 둘


def test_line_never_crosses_a_wall(page):
    """손가락이 아무렇게나 움직여도 선은 열린 길로만 이어지고, 되돌아가면 지워진다"""
    bad = page.evaluate("""async () => { const { makeMaze, route, walker } = await import('./js/games/maze.js'), bad = [];
      for (let i = 0; i < 60; i++) {
        const z = makeMaze(11, 7), w = walker(z), linked = (a, b) => z.links.get(a.join()).some((n) => n.join() === b.join());
        let q = z.enter; w.grab(q);
        for (let s = 0; s < 200; s++) {
          const p = [Math.random() * 11 - .5, Math.random() * 7 - .5], cells = w.way.slice(0, -1); w.to(q, p); q = p;
          const now = w.way, tip = now.at(-1), last = now.at(-2);
          for (let k = 1; k < now.length - 1; k++) if (!linked(now[k - 1], now[k])) bad.push('끊긴 길');
          if (last && Math.min(Math.abs(tip[0] - last[0]), Math.abs(tip[1] - last[1])) > 1e-9) bad.push('비스듬한 선');
          if (w.done) break;
        }
        const v = walker(z), way = route(z.links, z.enter, z.exit); v.grab(z.enter);
        for (let k = 1; k < 6; k++) v.to(way[k - 1], way[k]);
        const long = v.way.length; for (let k = 5; k > 2; k--) v.to(way[k], way[k - 1]);
        if (!(v.way.length < long)) bad.push('안 지워짐');
        for (let k = 3; k < way.length; k++) v.to(way[k - 1], way[k]);
        if (!v.done) bad.push('못 나감');
      }
      return bad; }""")
    assert bad == []


def test_lifting_keeps_the_line_and_starting_far_away_does_nothing(page):
    enter(page, 'maze'); ready(page); way = ask(page, 'return L.maze().way'); head = lambda: ask(page, 'return L.maze().head')
    stroke(page, way[:6], 1); before = head(); assert before[0] >= 0
    far = max(way, key=lambda p: abs(p[0] - way[5][0]) + abs(p[1] - way[5][1]))
    stroke(page, [far, (far[0] - 8, far[1] - 14)], 1); assert head() == before
    stroke(page, way[5:9], 1); assert head() != before


def test_turning_keeps_the_line(page):
    enter(page, 'maze'); ready(page); way = ask(page, 'return L.maze().way')
    stroke(page, way[:6], 1); before = ask(page, 'return L.maze()'); turn(page)
    after = ask(page, 'return L.maze()'); assert after['head'] == before['head'] == ask(page, 'return L.maze().head') and len(after['way']) == len(before['way']) < len(way)


def test_stuck_child_sees_the_way(page):
    enter(page, 'maze'); ready(page); page.wait_for_timeout(300)
    stars = lambda: ask(page, "return L.querySelectorAll('path[fill=\"#f3b94e\"]').length")
    assert stars() == 0
    ask(page, 'L.stuck()'); page.wait_for_timeout(200); assert stars() == 3
    stroke(page, ask(page, 'return L.maze().way')[:3], 1); assert stars() == 0  # 다시 나아가면 사라진다


def test_stars_lead_out_of_a_dead_end(page):
    """막다른 길로 들어갔으면 별이 되돌아가는 쪽을 가리키고, 그 별을 따라가면 끝까지 나갈 수 있다"""
    fast(page, 20); enter(page, 'maze'); ready(page); ask(page, 'L.stuck()'); page.wait_for_timeout(200)
    where = lambda: ask(page, "return [...L.querySelectorAll('path[fill=\"#f3b94e\"]')].map(at)")
    assert where()[0] == pytest.approx(ask(page, 'return L.maze().way')[1], abs=1); mark_done(page)
    maze(page); until(page, '() => {' + LAYER + "return L && L.id !== 'done'}")
