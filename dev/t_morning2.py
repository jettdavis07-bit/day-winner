"""The morning pop-up: every way to close it, reopening, a name typed on the way, nothing picked, saving that fails, no services."""
from t_lib import *
c = Check('pop-up in and out')
A = 'data=lived&greet=1&now=2026-12-26T08:10'
def up(p, s=6): p.settle('UI.sheet==="morning"', s); return p.js('UI.sheet') == 'morning'
with Browser() as b:
    for how in ('x', 'Escape', 'outside', 'look'):
        p = b.page(1024, 768); p.open(A); c.ok(up(p), 'it comes'); p.calm(); p.wait(.6); w0 = p.js('MOCK.writes.length')
        if how == 'x': p.click('#sheet .hd [data-a=close]')
        elif how == 'Escape': p.key('Escape')
        elif how == 'outside': p.at(12, 400)
        else: p.click('#sheet .ft [data-a=close]')
        p.wait(.4); p.saved(); c.ok(w0 == 0 and p.js('UI.sheet') == '' and p.js('MOCK.writes') == ['day-2026-12-26'], how + ' closes it and only then saves', [w0, p.js('UI.sheet'), p.js('MOCK.writes')])
        p.open('data=kept&greet=1&now=2026-12-26T13:10'); p.wait(until='document.body.dataset.st!=="opening"'); p.wait(3); c.ok(p.js('UI.sheet') == '', how + ': not twice in a day', p.js('UI.sheet')); p.open('data=kept&greet=1&now=2026-12-27T08:10'); c.ok(up(p), how + ': but again tomorrow'); c.page(p, how); p.close()
    # by keyboard alone: Enter starts it
    p = b.page(1024, 768); p.open(A); up(p); p.calm(); p.wait(.6); c.ok(p.js('document.activeElement.dataset.a') == 'startthis', 'Start has the focus'); p.key('Enter'); p.wait(.5); c.ok(p.js('document.body.dataset.st') == 'run', 'Enter starts'); c.page(p); p.close()
    # a name typed and then Start
    p = b.page(390, 844, mobile=True); p.open(A); up(p); p.calm(); p.wait(.6); p.click('#callme'); p.type('Jo'); p.click('#sheet .go'); p.wait(.5); p.saved(); c.ok(p.js('[Core.S.main.set.me, document.body.dataset.st, MOCK.store.main.set.me]') == ['Jo', 'run', 'Jo'], 'the name is kept when Start is pressed', p.js('Core.S.main.set.me')); c.page(p); p.close()
    # nothing picked: pop-up, pick, start
    p = b.page(390, 844, mobile=True); p.open(A + '&patch=delete store["day-"+dk(0)]'); up(p); p.calm(); p.wait(.6); p.click('#sheet .go'); p.wait(.6); c.ok(p.js('UI.sheet') == 'pick', 'it goes to picking'); p.click('#sheet .opt'); p.wait(.7); c.ok(p.js('[document.body.dataset.st, UI.sheet]') == ['ready', ''], 'picked, and no second greeting', p.js('[document.body.dataset.st, UI.sheet]')); p.wait(1.5); p.click('.b.main'); p.wait(.4); c.ok(p.js('document.body.dataset.st') == 'run', 'and working'); c.page(p); p.close()
    # saving that fails: it still closes, starts, and catches up
    p = b.page(390, 844, mobile=True); p.open(A); up(p); p.js('MOCK.fail="unavailable"'); p.calm(); p.wait(.6); p.click('#sheet .go'); p.wait(1); c.ok(p.js('document.body.dataset.st') == 'run', 'starts while saving fails'); p.js('MOCK.fail=""'); p.saved(); c.ok(p.js('!!(MOCK.store.main.timer && MOCK.store["day-2026-12-26"].greeted)'), 'and catches up'); p.close()
    # no services at all, second day
    p = b.page(390, 844, mobile=True); p.open('claude=off&greet=1&now=2026-12-26T08:10'); p.wait(until='document.body.dataset.st==="welcome"'); p.wait(2.5); c.ok(p.js('UI.sheet') == '', 'nobody new is greeted with a pop-up'); p.click('#one'); p.type('Read my book'); p.key('Enter'); p.wait(.4); c.ok(p.js('document.body.dataset.st') == 'run', 'one line and working'); p.js('SKIP(120000)'); p.wait(.3); p.js('App.stop()'); p.wait(.5)
    p.open('claude=off&greet=1&now=2026-12-27T08:10'); c.ok(up(p), 'greeted the next day without any service'); t = p.js('document.querySelector("#pane").innerText'); c.ok('Yesterday you put in 2 min' in t and 'null' not in t and 'undefined' not in t, 'true words', t[:260]); c.page(p); p.close()
c.done()
