"""문제 만들기와 규칙: 언제나 풀 수 있는지, 정답이 하나로 정해지는지"""
import re
from play import *
import pytest

def test_quiz_is_two_digit_carrying_addition(page):
    qs = page.evaluate("async () => { const { makeQuiz } = await import('./js/adult.js'); return Array.from({ length: 2000 }, makeQuiz); }")
    for a, b in qs:
        assert 11 <= a <= 99 and 11 <= b <= 99 and a + b <= 99 and a % 10 + b % 10 >= 10
    assert len({tuple(q) for q in qs}) > 300

def test_themes_rotate_without_repeats(page):
    names = page.evaluate("""async () => { const { nextTheme } = await import('./js/core.js'); const { ART } = await import('./js/art.js');
      return Array.from({ length: 60 }, () => nextTheme('cards', ART.decks)); }""")
    assert all(a != b for a, b in zip(names, names[1:]))
    assert all(len(set(names[i:i + 5])) == 5 for i in range(0, 60, 5))

def test_every_theme_has_enough_unique_content(page):
    r = page.evaluate("""async () => { const { ART } = await import('./js/art.js'); return {
      decks: Object.values(ART.decks).map(d => new Set(d.faces).size),
      casts: Object.values(ART.homes).map(h => [Object.keys(h.cast).length, new Set(Object.values(h.cast).map(c => c[2])).size, new Set(Object.values(h.cast).map(c => c[3])).size]),
      kinds: Object.values(ART.mirror).map(m => [m.kinds.length, m.packets.length]),
    } }""")
    assert all(n == 12 for n in r['decks'])
    assert all(c == [8, 8, 8] for c in r['casts'])  # 단서 하나만 보여도 집이 하나로 정해진다
    assert all(k == [5, 5] for k in r['kinds'])

def test_name_calling_particle(page):
    f = "async n => { const { calling, settings } = await import('./js/core.js'); settings.name = n; return calling(); }"
    assert page.evaluate(f, '하늘') == '하늘아'
    assert page.evaluate(f, '나무') == '나무야'
    assert page.evaluate(f, '') == ''
