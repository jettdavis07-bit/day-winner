"""A page left open overnight, with yesterday's pop-up still on it."""
from t_lib import *
c = Check('left open overnight')
pane = 'document.querySelector("#pane").innerText'
with Browser() as b:
    p = b.page(390, 844, mobile=True); p.open('data=lived&greet=1&now=2026-12-26T08:10'); p.wait(until='UI.sheet==="morning"'); p.later('2026-12-27T07:40'); p.wait(2.5); t = p.js(pane)
    c.ok(p.js('UI.sheet') == 'morning' and 'Biology flashcards' in t and 'glad you’re back' in t, 'the morning pop-up is today’s', t[:420]); c.ok(p.js('MOCK.writes.length') == 0, 'nothing saved by itself', p.js('MOCK.writes'))
    p.calm(); p.wait(.6); p.click('#sheet .go'); p.wait(.6); c.ok(p.js('Core.S.main.timer.title').startswith('Biology flashcards'), 'and starts today’s thing', p.js('Core.S.main.timer.title')); p.saved(); c.ok(p.js('!!MOCK.store["day-2026-12-27"].greeted && !MOCK.store["day-2026-12-26"].greeted'), 'today is greeted'); c.page(p); p.close()
    p = b.page(390, 844, mobile=True); p.open('data=lived&greet=1&now=2026-12-26T20:30'); p.wait(until='document.body.dataset.st!=="opening"'); p.wait(5); p.js('SKIP(61000)'); p.wait(until='UI.sheet==="nudge"'); p.later('2026-12-27T07:40'); p.wait(2.5)
    c.ok(p.js('UI.sheet') == 'morning', 'the evening question makes way for the morning', p.js('UI.sheet')); c.ok(not p.js('(Core.S.days["2026-12-27"]||{}).nudged'), 'and tonight still gets asked', p.js('(Core.S.days["2026-12-27"]||{}).nudged'))
    p.calm(); p.wait(.6); p.click('#sheet [data-a=close]'); p.wait(.5); p.later('2026-12-27T19:30'); p.wait(6); p.js('SKIP(61000)'); p.settle('UI.sheet==="nudge"', 4); c.ok(p.js('UI.sheet') == 'nudge', 'it does at 7:30', p.js('UI.sheet')); c.page(p); p.close()
    # a day off next: no greeting, and yesterday's is gone
    p = b.page(390, 844, mobile=True); p.open('data=lived&greet=1&now=2026-12-26T08:10'); p.wait(until='UI.sheet==="morning"'); p.later('2026-12-28T07:40'); p.wait(2.5); c.ok(p.js('[document.body.dataset.st,UI.sheet]') == ['off', ''], 'a day off starts quietly', p.js('[document.body.dataset.st,UI.sheet]')); c.page(p); p.close()
    # the bell, and a day half closed
    p = b.page(390, 844, mobile=True); p.open('data=lived&greet=1&now=2026-12-26T21:00'); p.wait(until='document.body.dataset.st==="ready"'); p.wait(1); p.click('[data-a=startthis]'); p.wait(1.2); p.js('SKIP(301000)'); p.wait(until='UI.sheet==="time"'); p.later('2026-12-27T07:40'); p.wait(2.5)
    c.ok(p.js('UI.sheet') == 'morning', 'last night’s bell makes way too', p.js('UI.sheet')); c.ok('5 min on' in p.js('document.querySelector("#notice").innerText'), 'and the page asks about those five minutes', p.js('document.querySelector("#notice").innerText'))
    p.calm(); p.wait(.6); p.click('#sheet .go'); p.wait(.6); c.ok(p.js('[Core.S.main.timer.day, Core.elapsed(Core.S.main.timer) < 60000]') == ['2026-12-27', True], 'today starts at nothing', p.js('[Core.S.main.timer.day, Core.elapsed(Core.S.main.timer)]')); c.page(p); p.close()
    for typed in (False, True):
        p = b.page(390, 844, mobile=True); p.open('data=lived&greet=1&now=2026-12-26T20:30'); p.wait(until='document.body.dataset.st==="ready"'); p.wait(1); p.click('.do [data-a=finish]'); p.wait(.6)
        if typed: p.click('#fmind'); p.type('call the bank'); p.wait(.2)
        p.later('2026-12-27T07:40'); p.wait(2.5); c.ok(p.js('UI.sheet') == 'morning', 'a day half closed doesn’t cover the morning' + (', not even with something typed in it (t_night2 checks where that goes)' if typed else ''), p.js('UI.sheet')); c.page(p); p.close()
c.done()
