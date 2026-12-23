"""말소리: 모든 말에 음성이 있고, 차례로 들리고, 끄면 조용한지"""
from play import *

SPY = """() => { const make = BaseAudioContext.prototype.createBufferSource; window.played = [];
  BaseAudioContext.prototype.createBufferSource = function () { const s = make.call(this), go = s.start.bind(s), halt = s.stop.bind(s);
    s.start = (at) => { played.push({ at, len: s.buffer.duration, cut: false, n: played.length }); s.no = played.length - 1; go(at); };
    s.stop = () => { played[s.no].cut = true; halt(); }; return s; }; }"""
SAY = "async v => { const c = await import('./js/core.js'); const t = performance.now(); await c.say(...v); return performance.now() - t; }"

def lines(page):
    return page.evaluate("async () => { const m = await import('./js/lines.js'), c = await import('./js/core.js'); const l = m.everyLine(c.el('g', {}, c.stage)); return [...l.story, ...l.clear]; }")

def test_every_line_has_a_voice_and_nothing_is_left_over(page):
    table = page.evaluate("async () => (await import('./js/voice.js')).VOICE")
    assert set(lines(page)) == set(table)
    size, at = page.evaluate("async () => (await (await fetch('./voice.mp3')).arrayBuffer()).byteLength"), 0
    for start, n in table.values(): assert start == at and n > 500; at += n
    assert at == size

def test_every_clip_can_be_played(page):
    page.mouse.click(5, 5)
    short = page.evaluate("""async () => { const { VOICE } = await import('./js/voice.js'), all = await (await fetch('./voice.mp3')).arrayBuffer(), ctx = new OfflineAudioContext(1, 24000, 24000), odd = [];
      for (const [k, [a, n]] of Object.entries(VOICE)) { const b = await ctx.decodeAudioData(all.slice(a, a + n)), d = b.getChannelData(0); let top = 0; for (const v of d) top = Math.max(top, Math.abs(v)); if (b.duration < 0.2 || b.duration > 14 || top < 0.1 || top > 1.2) odd.push([k, b.duration, top]); }
      return odd; }""")
    assert short == []

def test_lines_follow_each_other_and_a_new_line_cuts_the_old(page):
    page.mouse.click(5, 5); page.evaluate(SPY)
    took = page.evaluate(SAY, ['하나', '둘', '셋'])
    a, b, c = page.evaluate('() => played')
    assert a['at'] + a['len'] <= b['at'] < b['at'] + b['len'] <= c['at'] and not any(x['cut'] for x in (a, b, c))
    assert took > 1000 * (a['len'] + b['len'] + c['len'])
    # 말하는 중에 다른 말을 하면 앞의 말은 멈추고 약속도 풀린다
    page.evaluate("async () => { const c = await import('./js/core.js'); const first = c.say('하나', '둘', '셋'); await new Promise(r => setTimeout(r, 400)); c.say('넷'); await first; }")
    late = page.evaluate('() => played')[3:]
    assert [x['cut'] for x in late[:3]] == [True] * 3

def test_voice_can_be_turned_off(page):
    page.mouse.click(5, 5); page.evaluate(SPY)
    page.evaluate("() => { testing.settings.voice = false }")
    assert page.evaluate(SAY, ['하나']) < 200 and page.evaluate('() => played') == []
