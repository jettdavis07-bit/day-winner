"""Undo puts one thing back without breaking what came after. A day still has exactly one big thing. Found by robot 62."""
from t_lib import *
c = Check('undo')
BIGS = '(k => Core.day(k).tasks.filter(t => t.big && !t.gone).map(t => t.title))'
with Browser() as b:
    p = b.page(1024, 768); p.open('data=lived&now=2026-12-26T18:57', settle=1); K = '"2026-12-29"'
    was = p.js(BIGS + '(%s)' % K); c.ok(len(was) == 1, 'one big thing to begin with', was)
    p.js('UI.close(true); UI.open("day", {k: %s})' % K); p.wait(.5)
    p.click('#sheet [data-a=tick]'); p.wait(.9)
    c.ok(p.js(BIGS + '(%s)' % K) == [] or p.js('Core.bigOf(Core.day(%s))' % K) is None or p.js('!!Core.bigOf(Core.day(%s)).done' % K), 'finished early, so that day is free', p.js(BIGS + '(%s)' % K))
    p.js('window.PUTBACK = document.querySelector("#toast button")'); c.ok(p.js('!!PUTBACK'), 'an Undo is offered')
    p.js('Core.add("A different big thing", %s, {big: true, mins: 45}); Core.save()' % K); p.wait(.3)
    p.js('PUTBACK.click()'); p.wait(.6)
    now = p.js(BIGS + '(%s)' % K); all_ = p.js('Core.day(%s).tasks.filter(t => !t.gone).map(t => t.title)' % K)
    c.ok(now == was, 'after Undo it is the one thing again, and the only one', [was, now]); c.ok('A different big thing' in all_, 'what was added since is still there', all_)
c.done()
