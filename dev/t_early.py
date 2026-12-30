"""Doing things before the days have arrived, and at the moment they do."""
from t_lib import *
c = Check('before the days are in'); T = '(()=>Core.live(Core.day()).map(t=>[t.title,t.big]))()'
A = 'data=lived&greet=1&now=2026-12-26T08:10'
with Browser() as b:
    p = b.page(390, 844, mobile=True); p.open(A + '&dbwait=10000'); c.ok('up there' not in p.js('document.querySelector("#today").innerText'), 'no pointing at a field that isn’t there', p.js('document.querySelector("#today").innerText')); p.click('#add'); p.type('Email Sam'); p.key('Enter'); p.wait(.3); print('while opening:', p.js(T), p.js('document.querySelector("#today").innerText.replace(/\\n+/g," / ")')); p.click('#add'); p.type('Buy mil'); p.wait(until='Core.saver.sure'); p.wait(.4)
    t = p.js(T); c.ok(['Outline the history paper', True] in t and ['Email Sam', False] in t and len(t) == 4, 'the day’s one thing stays the one thing', t); c.ok(p.js('document.querySelector("#add").value') == 'Buy mil', 'half-typed words survive', p.js('document.querySelector("#add").value')); p.wait(2.5); c.ok(p.js('UI.sheet') == '', 'and no pop-up over them while they type', p.js('UI.sheet'))
    p.type('k'); p.key('Enter'); p.settle('UI.sheet==="morning"', 4); c.ok(p.js('UI.sheet') == 'morning', 'it comes once they’re done', p.js('UI.sheet')); c.page(p); p.close()
    # same, on a day with nothing planned
    p = b.page(390, 844, mobile=True); p.open(A + '&dbwait=8000&patch=delete store["day-"+dk(0)]'); p.click('#add'); p.type('Email Sam'); p.key('Enter'); p.wait(until='Core.saver.sure'); p.wait(.4); t = p.js(T); c.ok(t == [['Email Sam', True]], 'alone it becomes the one thing', t); c.page(p); p.close()
    # services that take 12 seconds to answer: start early, then the days join
    p = b.page(390, 844, mobile=True); p.open(A + '&capwait=12500'); p.settle('Core.saver.slow', 11); p.wait(.4); p.shot('early1'); p.click('[data-a=startany]'); p.wait(.4); c.ok(p.js('document.body.dataset.st') == 'run', 'working without the days'); p.settle('Core.saver.sure', 8); p.wait(1.5); c.ok(p.js('[Core.S.main.timer.title, document.body.dataset.st, UI.sheet]') == ['Outline the history paper', 'run', ''], 'it joins up, and nothing covers the timer', p.js('[Core.S.main.timer.title, document.body.dataset.st, UI.sheet]')); p.shot('early2'); c.page(p); p.close()
    b.montage('early', ['early1', 'early2'], .6)
c.done()
