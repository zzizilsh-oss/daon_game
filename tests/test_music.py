"""배경음악: 게임마다 다르고, 크지 않고, 끌 수 있어야 한다"""
from play import *

def test_each_game_has_its_own_quiet_tune(page):
    r = page.evaluate("""async () => { const { TUNES, perform } = await import('./js/music.js'); const out = {};
      for (const [n, t] of Object.entries(TUNES)) {
        const beats = t.melody.split(' ').reduce((a, x) => a + Number(x.split(':')[1]), 0), bars = t.chords.split(' ').length;
        const ctx = new OfflineAudioContext(1, 22050 * 40, 22050), sec = perform(ctx, ctx.destination, n, 0);
        const d = (await ctx.startRendering()).getChannelData(0); let peak = 0, sum = 0; const end = Math.floor(sec * 22050);
        for (let i = 0; i < end; i++) { peak = Math.max(peak, Math.abs(d[i])); sum += d[i] * d[i]; }
        out[n] = { fits: beats === bars * t.beats, sec, peak, rms: Math.sqrt(sum / end), key: t.melody + t.root };
      } return out; }""")
    assert set(PLAY) <= set(r) and len({v['key'] for v in r.values()}) == len(r)
    for n, v in r.items():
        assert v['fits'], n
        assert 0.005 < v['rms'] < 0.08 and v['peak'] < 0.3, (n, v)

def test_music_follows_the_screen_and_can_be_turned_off(page):
    now = "async () => (await import('./js/music.js')).nowPlaying()"
    assert page.evaluate(now) is None  # 손가락이 닿기 전에는 소리를 내지 않는다
    tap(page, 256, 260); page.wait_for_timeout(500)
    assert scene(page) == page.evaluate(now) == 'friends'
    enter(page, 'cards'); assert page.evaluate(now) == 'cards'
    tap(page, 1070, 62); page.wait_for_selector('.quiz'); assert page.evaluate(now) is None
    solve_quiz(page); page.click('[data-sw=music]'); page.click('.close')
    assert scene(page) == 'cards' and page.evaluate(now) is None
    enter(page, 'mirror'); assert page.evaluate(now) is None
    page.evaluate("testing.settings.music = true; testing.app.go('end')"); assert page.evaluate(now) is None
