"""Changes that never reached the store: do they survive the next visits, whatever those are like?"""
from t_lib import *
Q = 'now=2026-12-26T08:10'
KEEP = 'localStorage.setItem("mock.store", JSON.stringify(MOCK.store))'
TITLES = 'Core.day().tasks.map(t=>t.title)'
c = Check('unsaved changes, next visits')
with Browser() as b:
    def offline_edit(p, title):
        p.open('data=lived&' + Q, settle=.3); p.wait(until='Core.saver.sure'); p.js(KEEP); p.js('localStorage.removeItem("daywinner.pending")')
        p.js('MOCK.fail="unavailable"; Core.add(%s, Core.today()); Core.save()' % json.dumps(title)); p.wait(.9); c.ok(title in (p.js('localStorage.getItem("daywinner.pending")') or ''), 'kept in the browser: ' + title)
    # A: next visit is closed before the store answers
    p = b.page(390, 844, mobile=True); offline_edit(p, 'Written offline A')
    p.open('data=kept&dbwait=20000&' + Q); p.wait(.6)
    p.open('data=kept&' + Q); p.wait(until='Core.saver.sure'); p.wait(.9)
    c.ok(p.js(TITLES).count('Written offline A') == 1, 'A: a visit that never connected does not throw it away', p.js(TITLES)); p.saved(); c.ok(p.js('MOCK.store["day-2026-12-26"].tasks.filter(t=>t.title==="Written offline A").length') == 1, 'A: and it reaches the store')
    # B: the same with a cached copy on screen
    offline_edit(p, 'Written offline B')
    p.open('data=kept&cached=1&dbwait=20000&' + Q); p.wait(until='Core.saver.mode==="cloud"'); p.wait(.5)
    c.ok(p.js(TITLES).count('Written offline B') == 1, 'B: still offline, and what they wrote is on the screen', p.js(TITLES)); c.ok(p.js('MOCK.writes.length') == 0, 'B: nothing written from a cached copy')
    p.open('data=kept&' + Q); p.wait(until='Core.saver.sure'); p.wait(.9)
    c.ok(p.js(TITLES).count('Written offline B') == 1, 'B: and it is there when the connection is', p.js(TITLES)); c.page(p, 'B')
    # C: next visit starts working before the days arrive
    offline_edit(p, 'Written offline C')
    p.open('data=kept&dbwait=3500&' + Q); p.wait(.4); p.js('ACT.startany()'); p.wait(.4)
    p.wait(until='Core.saver.sure'); p.wait(1); t = p.js(TITLES)
    c.ok(t.count('Written offline C') == 1, 'C: starting while it loads does not cost the older change', t); c.ok(p.js('!!(Core.S.main.timer && Core.S.main.timer.run)') and p.js('Core.S.main.timer.title') == 'Outline the history paper', 'C: and the session is still running', p.js('Core.S.main.timer')); c.page(p, 'C')
    # D: a later change to the same thing, on a cached copy, wins over the older one
    p.open('data=lived&' + Q); p.wait(until='Core.saver.sure'); p.js(KEEP); p.js('localStorage.removeItem("daywinner.pending")')
    p.js('MOCK.fail="unavailable"; Core.day().tasks[0].note="first try"; Core.save()'); p.wait(.7)
    p.open('data=kept&cached=1&dbwait=2500&' + Q); p.wait(until='Core.saver.mode==="cloud"'); p.js('Core.day().tasks[0].note="second try"; Core.save()'); p.wait(until='Core.saver.sure'); p.wait(.8); p.saved()
    c.ok(p.js('[Core.day().tasks[0].note, MOCK.store["day-2026-12-26"].tasks[0].note]') == ['second try', 'second try'], 'D: the newest words win', p.js('[Core.day().tasks[0].note, MOCK.store["day-2026-12-26"].tasks[0].note]'))
    c.ok(p.js('localStorage.getItem("daywinner.pending")') is None, 'D: nothing left waiting', p.js('(localStorage.getItem("daywinner.pending")||"").slice(0,300)')); c.page(p, 'D')
c.done()
