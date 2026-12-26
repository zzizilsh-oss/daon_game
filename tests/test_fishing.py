"""바다 낚시: 너그러운 조작, 부탁하지 않은 친구, 돌려도 남는 것, 막혔을 때의 도움"""
import pytest
from play import *

LEFT = "return [...L.querySelectorAll('[data-wish]:not([data-met])')].map(n=>n.dataset.wish)"


def test_every_sea_has_enough_friends(page):
    seas = page.evaluate("""async () => { const { ART } = await import('./js/art.js'), { LEVELS } = await import('./js/games/fishing.js'), { SAILORS } = await import('./js/stories.js');
      const { cast, seas } = ART.fishing, need = Math.max(...Object.values(LEVELS).map((v) => v.ask)) + 1;
      return Object.entries(seas).map(([n, s]) => [Boolean(SAILORS[n]), s.cast.length > need, new Set(s.cast).size === s.cast.length, s.cast.every((c) => cast[c]), s.cast.every((c) => cast[c].move !== 'hide' || s.den[c])]); }""")
    assert len(seas) == 3 and all(all(s) for s in seas)



def test_big_friends_are_big_and_small_ones_still_easy_to_see(page):
    """종류마다 크기가 다르되, 가장 작은 친구도 손끝(44)만큼은 되고 가장 큰 친구도 화면을 막지 않는다"""
    wide = page.evaluate("""async () => { const { ART } = await import('./js/art.js'); document.body.insertAdjacentHTML('beforeend', '<svg id=ruler><g></g></svg>'); const g = document.querySelector('#ruler g');
      return Object.fromEntries(Object.entries(ART.fishing.cast).map(([k, c]) => { g.innerHTML = c.art; const b = g.getBBox(); return [k, Math.max(b.width, b.height) * c.size]; })); }""")
    assert min(wide.values()) >= 44 and max(wide.values()) <= 280
    assert wide['whaleshark'] > wide['seabream'] * 1.8 and wide['seabream'] > wide['clown'] * 1.5
    print(sorted(wide.items(), key=lambda v: v[1]))


def test_hook_follows_even_a_still_finger(page):
    enter(page, 'fishing'); ready(page); before = role(page, 'hook')
    page.mouse.move(before[0] + 260, before[1] + 60); page.mouse.down(); page.wait_for_timeout(250)
    assert role(page, 'hook')[0] > before[0] + 80; page.mouse.up()



@pytest.mark.parametrize('level', [1, 2, 3])
def test_nobody_bites_at_the_start_of_any_sea(page, level):
    """판이 열릴 때 바다는 비어 있다. 손가락을 대고 있어도 1.5초 안에는, 손대지 않으면 그 뒤에도 물지 않는다"""
    configure(page, fishing=level)
    page.evaluate("""() => { window.seen = []; let layer = null, born = 0, first = null;
      const look = (now) => { const l = document.querySelector('[data-swim]')?.parentNode;
        if (l && l !== layer) { layer = l; born = now; first = { inside: 0, at: null }; seen.push(first); }
        if (l) { const wide = innerHeight > innerWidth ? 744 : 1133;
          if (now - born < 150) first.inside = Math.max(first.inside, [...l.querySelectorAll('[data-swim] > [data-fish]')].filter((n) => { const m = n.transform.baseVal.consolidate().matrix; return m.e > 0 && m.e < wide && !n.matches('[data-fish=clown],[data-fish=eel]'); }).length);
          if (first.at === null && l.querySelector(':scope > [data-fish]')) first.at = now - born; }
        requestAnimationFrame(look); }; requestAnimationFrame(look); }""")
    enter(page, 'fishing'); ready(page); page.wait_for_timeout(3500)
    assert page.evaluate('seen.length === 1 && seen[0].at === null'), '바늘을 움직이지 않았는데 매달림'
    for i in range(3): ready(page); fishing(page); until(page, f"() => seen.length > {i + 1} || document.getElementById('stage').dataset.scene === 'home'", 30)
    seen = page.evaluate('seen'); assert len(seen) == 3
    for s in seen: assert s['inside'] == 0 and s['at'] > 1400, seen


def test_friend_not_asked_for_goes_back_to_the_sea(page):
    configure(page, fishing=2); enter(page, 'fishing'); ready(page); before = ask(page, LEFT)
    find_other = "const n=[...L.querySelectorAll('[data-swim]>[data-fish]')].filter(n=>!('asked' in n.dataset));"
    count = ask(page, find_other + "return n.length"); assert count == 4 and len(before) == 7
    # 부탁한 친구를 치워 두고, 다른 친구에게만 바늘을 댄다
    page.mouse.move(560, 300); page.mouse.down(); end = time.time() + 40
    while not ask(page, "return Boolean(L.querySelector(':scope > [data-fish]:not([data-asked])'))"):
        assert time.time() < end
        x, y = ask(page, find_other + "return at(n[0])"); page.mouse.move(x, y + 8); page.wait_for_timeout(40)
    page.mouse.up(); until(page, '() => {' + LAYER + find_other + "return n.length === 4}", 12)
    got = ask(page, LEFT); assert set(got) <= set(before)
    assert ask(page, "return L.querySelectorAll('[data-home]:not([data-asked])').length") == 0


def test_turning_keeps_friends_in_the_tub(page):
    configure(page, fishing=3); enter(page, 'fishing'); ready(page); end = time.time() + 40
    page.mouse.move(566, 400); page.mouse.down()
    while len(ask(page, LEFT)) > 7:
        assert time.time() < end
        spots = ask(page, "return [...L.querySelectorAll('[data-swim]>[data-asked]')].map(at)"); page.mouse.move(spots[0][0], spots[0][1] + 8); page.wait_for_timeout(40)
    page.mouse.up(); before = ask(page, LEFT); turn(page)
    until(page, '() => {' + LAYER + "return !L.querySelector(':scope > [data-fish]:not([data-home])')}"); left = ask(page, LEFT)  # 지나가던 친구가 저절로 매달릴 수도 있다
    assert 0 < len(left) <= 7 and set(left) <= set(before) and len(ask(page, "return [...L.querySelectorAll('[data-home]')].map(at)")) == 9 - len(left)
    for x, y in ask(page, "return [...L.querySelectorAll('[data-home]')].map(at)"): assert 390 < x < 730 and 220 < y < 330
    for x, y in ask(page, "return [...L.querySelectorAll('[data-swim]>[data-fish]')].map(at)"): assert 0 < x < 744 and 292 < y < 1000


def test_stuck_child_sees_a_ring(page):
    configure(page, fishing=2); enter(page, 'fishing'); ready(page); ring = lambda: float(ask(page, "return L.querySelector('[data-role=ring]').getAttribute('opacity')"))
    page.wait_for_timeout(500); assert ring() == 0 or len(ask(page, LEFT)) < 7
    for _ in range(20):  # 지나가던 친구가 저절로 매달리면 처음부터 다시 센다
        ask(page, 'L.stuck()'); page.wait_for_timeout(120)
        if ring() > 0: return
        page.wait_for_timeout(300)
    pytest.fail('도움이 보이지 않음')
