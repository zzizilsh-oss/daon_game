"""소스파일: 여러 자료를 한 번에 넣고, 새 것으로 통째로 갈아 끼우고, 틀린 것이 섞이면 아무것도 바뀌지 않는지"""
import json, pathlib, subprocess, sys
from play import *
from test_dex import put_in, sample
from test_numbers import pictures
import pytest

BAR = "document.querySelector('.dexbar span').textContent"
def source(*parts): return dict(kind='calm-play-source', version=1, parts=list(parts))
def shows(page, says): until(page, f"{BAR} === '{says}'")
def close(page): page.click('#adult .close')


def test_one_file_puts_everything_in(page):
    put_in(page, source(sample(), pictures())); shows(page, '네모 14, 네모 숫자 22'); close(page)
    until(page, "document.querySelectorAll('[data-game]').length === 15")
    page.reload(); until(page, 'Boolean(window.testing)')
    assert page.locator('[data-game]').count() == 15 and page.locator('[data-game=numbers] image').count() == 2


def test_a_new_source_replaces_the_old_one(page):
    """먼저 따로 넣은 자료도 새 소스파일의 것으로 바뀌고, 겹쳐 남지 않는다"""
    old = sample(3); old['title'] = '옛 도감'
    put_in(page, old); shows(page, '옛 3'); close(page)
    put_in(page, source(sample(), pictures())); shows(page, '네모 14, 네모 숫자 22'); close(page)
    put_in(page, source(pictures(skip=(5,)))); shows(page, '네모 숫자 21'); close(page)  # 새 소스파일에 없는 것은 빠진다
    page.reload(); until(page, 'Boolean(window.testing)'); assert page.locator('[data-game]').count() == 15  # 숫자 그림만 있어도 도감은 있다


def test_a_wrong_part_changes_nothing(page):
    put_in(page, source(sample(), pictures())); shows(page, '네모 14, 네모 숫자 22'); close(page)
    bad = pictures(); bad['items'][2]['picture'] = 'https://example.com/a.png'
    put_in(page, source(sample(2), bad)); shows(page, '그림이 잘못됐어요'); close(page)
    page.reload(); until(page, 'Boolean(window.testing)')
    assert page.evaluate("async () => (await import('./js/source.js')).inside().map((p) => p.items.length)") == [14, 22]


@pytest.mark.parametrize('data', [source(), source(dict(kind='calm-play-later')), dict(kind='calm-play-source', version=2, parts=[]), source(sample(1), sample(2)), source(None)])
def test_nothing_to_put_in(page, data):
    put_in(page, data); until(page, f"['소스파일이 아니에요', '넣을 자료가 없어요'].includes({BAR})"); close(page)
    assert page.locator('[data-game]').count() == 14


def test_parts_for_a_newer_app_are_skipped_and_told(page):
    put_in(page, source(pictures(), dict(kind='calm-play-later', version=1))); shows(page, '앱을 새로 고친 뒤 다시 넣어 주세요'); close(page)
    until(page, "document.querySelectorAll('[data-game=numbers] image').length === 2")


def test_tool_joins_files_and_the_last_one_wins(tmp_path):
    new = sample(5)
    for name, d in dict(a=source(sample(2), pictures()), b=new).items(): (tmp_path / f'{name}.json').write_text(json.dumps(d))
    tool = pathlib.Path(__file__).parent.parent / 'tools/source_pack.py'
    subprocess.run([sys.executable, tool, tmp_path / 'out.json', tmp_path / 'a.json', tmp_path / 'b.json'], check=True, capture_output=True)
    assert json.loads((tmp_path / 'out.json').read_text()) == source(new, pictures())


def test_market_mixes_both_kinds_of_guests(page):
    """도감 친구와 숫자 친구가 다 있으면 손님으로 섞여 온다"""
    from test_pals import pals_file
    put_in(page, source(pals_file(), pictures())); shows(page, '동그라미 11, 네모 숫자 22'); close(page)
    page.evaluate("document.fonts.ready.then(() => 1)"); enter(page, 'market'); ready(page)
    art = ask(page, "return [...L.querySelectorAll('image')].map((n) => n.getAttribute('href'))")
    numbers = {a['picture'] for a in pictures()['items']}
    assert len(art) == 3 and 0 < len([a for a in art if a in numbers]) < 3
