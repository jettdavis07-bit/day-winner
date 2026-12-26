"""People double-tap, most of all when a computer is slow. The second tap must never press whatever just appeared under the finger.
python dev/t_double.py [WxH] [seconds between the taps]"""
from t_lib import *
import time
w, h = map(int, (sys.argv[1] if len(sys.argv) > 1 else '390x844').split('x'))
c = Check(f'double taps {w}x{h}')
ST = '''(() => { const t = Core.S.main.timer, k = Core.day().tasks;
  return {st: document.body.dataset.st, sheet: UI.sheet, timer: !!t, run: !!(t && t.run), done: k.filter(x => x.done).length, closed: !!Core.day().closed, said: Core.S.coach.msgs.length} })()'''


def tap(p, x, y):
    """Send a tap without waiting for the page to deal with it, the way a finger does."""
    def say(method, **q): p.n += 1; p.ws.send(json.dumps({'id': p.n, 'method': method, 'params': q}))
    if p.touch: say('Input.dispatchTouchEvent', type='touchStart', touchPoints=[{'x': x, 'y': y}]); time.sleep(.02); say('Input.dispatchTouchEvent', type='touchEnd', touchPoints=[])
    else:
        for t in ('mousePressed', 'mouseReleased'): say('Input.dispatchMouseEvent', type=t, x=x, y=y, button='left', clickCount=1); time.sleep(.02)


class Slow(Exception): """The computer was too busy to send two taps close together, so it proves nothing."""


def twice(p, sel, gap, then=.9):
    p.js('window.DOWNS || (window.DOWNS = [], addEventListener("pointerdown", e => DOWNS.push(e.timeStamp), true)); DOWNS.length = 0')
    if p.js('!!window.NOGPU'): p.calm().wait(.5)      # the press before this one has to be over and done with
    r = p.box(sel); tap(p, r['x'], r['y']); time.sleep(max(0, gap - .04)); tap(p, r['x'], r['y']); p.wait(then)
    d = p.js('DOWNS'); s = p.js(ST)
    if len(d) != 2 or d[1] - d[0] > 440: raise Slow(d)
    return s


def one(p, gap, fresh, put):
    fresh(); s = twice(p, '.b.main', gap, 1.3); put(s['st'] == 'run' and s['run'] and not s['done'] and not s['sheet'], 'Start', s)
    p.js('SKIP(200000)'); p.wait(.3); s = twice(p, '#hero [data-a=pause]', gap); put(s['timer'] and not s['run'] and not s['sheet'] and not s['done'], 'Pause', s)
    s = twice(p, '#hero [data-a=carry]', gap); put(s['run'] and not s['done'] and not s['sheet'], 'Carry on', s)
    s = twice(p, '#hero [data-a=stuck]', gap); put(s['sheet'] == 'coach' and s['timer'] and not s['done'] and not s['said'], 'I’m stuck', s)
    s = twice(p, '#sheet [data-a=close]', gap); put(not s['sheet'] and s['run'] and not s['done'], 'closing', s)


def two(p, gap, fresh, put):
    fresh(); s = twice(p, '[data-a=settings]', gap); put(s['sheet'] == 'settings', 'Settings', s)
    s = twice(p, '#sheet [data-a=close]', gap); put(not s['sheet'] and s['st'] == 'ready' and not s['timer'], 'closing Settings', s)


def three(p, gap, fresh, put):
    fresh(); p.js('ACT.stuck()'); p.wait(.6); p.js('UI.$("#say").focus()'); p.type('Where do I start?'); p.wait(.2); was = p.js('Core.S.coach.msgs.length'); twice(p, '#sheet .send', gap, .3)
    p.settle('document.querySelectorAll("#talk .msg.ray:not(.live)").length >= 1', 10); p.wait(.3)
    put('chapter 3' in p.text('#talk') and p.js('Core.S.coach.msgs.length') == was + 2, 'Send, one message and one answer', p.js('Core.S.coach.msgs.map(m => m.who + ": " + m.text.slice(0, 60))'))


def four(p, gap, fresh, put):
    fresh(); p.js('document.querySelector("#today [data-a=tick]").scrollIntoView({block: "center"})'); p.wait(.3); p.js('[...document.querySelectorAll("#today [data-a=tick]")].slice(-1)[0].id = "LAST"')
    s = twice(p, '#LAST', gap, 1.2); put(s['done'] <= 1, 'ticking a task', s)


def five(p, gap, fresh, put):
    """The bell opens a pop-up by itself, right where they were about to press."""
    fresh(); p.click('.b.main'); p.wait(1.3); r = p.box('#hero [data-a=pause]'); p.js('SKIP(Core.S.main.timer.target - 300)'); p.settle('UI.sheet === "time"', 5)
    tap(p, r['x'], r['y']); p.wait(.7); s = p.js(ST); put(s['sheet'] == 'time' and s['timer'] and not s['done'], 'a press meant for what was there before the bell', s)


def six(p, gap, fresh, put):
    """Holding Enter down is one press, and so are two quick ones."""
    def enter(again): p.do('Input.dispatchKeyEvent', type='keyDown', key='Enter', code='Enter', windowsVirtualKeyCode=13, text='\r', autoRepeat=again)
    fresh(); p.js('document.querySelector(".b.main").focus()'); enter(False)
    for _ in range(12): enter(True); time.sleep(.03)
    p.do('Input.dispatchKeyEvent', type='keyUp', key='Enter', code='Enter', windowsVirtualKeyCode=13); p.wait(1.2); s = p.js(ST); put(s['run'] and not s['done'] and not s['sheet'], 'holding Enter on Start', s)
    p.js('SKIP(200000)'); p.wait(.3); p.js('document.querySelector("#hero [data-a=pause]").focus()'); enter(False)
    for _ in range(12): enter(True); time.sleep(.03)
    p.do('Input.dispatchKeyEvent', type='keyUp', key='Enter', code='Enter', windowsVirtualKeyCode=13); p.wait(.9); s = p.js(ST); put(s['timer'] and not s['run'] and not s['done'] and not s['sheet'], 'holding Enter on Pause', s)
    fresh(); p.js('document.querySelector(".b.main").focus()'); p.key('Enter'); p.wait(.2); p.key('Enter'); p.wait(1.2); s = p.js(ST); put(s['run'] and not s['done'] and not s['sheet'], 'Enter twice on Start', s)


with Browser() as b:
    p = b.page(w, h, mobile=w < 700); n = 0

    def fresh(now='2026-12-26T08:10'):
        global n; n += 1
        if n > 1: p.settle('Core.dirty().length === 0', 8)      # what wasn't saved yet would rightly turn up on the next page
        p.open('data=lived&now=%s&n=%d' % (now, n), settle=1)

    for gap in ([float(sys.argv[2])] if len(sys.argv) > 2 else (.08, .22, .36)):
        for part in (one, two, three, four) + ((five, six) if gap == .22 else ()):
            for go in range(5):
                got = []
                try: part(p, gap, fresh, lambda *a: got.append(a))
                except (Slow, LookupError) as e:
                    if isinstance(e, LookupError) and all(x[0] for x in got) and go < 4: continue
                    if isinstance(e, Slow) and all(x[0] for x in got):
                        if go == 4: print(f'   too slow to double tap here ({part.__name__}, {gap} s)', e)
                        continue
                break
            for cond, what, s in got: c.ok(cond, '%s, %.2f s apart' % (what, gap), s)
    c.page(p, 'double taps')
c.done()
