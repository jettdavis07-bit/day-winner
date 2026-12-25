from t_lib import *
Q = 'now=2026-12-26T08:10'
c = Check('slow to open')
with Browser() as b:
    # days slow to open: start anyway
    q = b.page(390, 844, mobile=True); q.open('data=lived&dbwait=13500&' + Q, settle=10.6); c.ok('slow to open' in (q.text('#hero') or ''), 'offers to start while days are slow', q.text('#hero')); q.click('.b.main'); q.wait(4); t = q.js('Core.day().tasks.map(t=>[t.title,t.big])'); c.ok(q.js('!!Core.S.main.timer && !!Core.S.main.timer.run') and len(t) == 3 and sum(1 for x in t if x[1]) == 1 and q.js('Core.S.main.timer.title') == 'Outline the history paper', 'the timer keeps running and now belongs to the real task', [t, q.js('Core.S.main.timer.title')]); c.page(q, 'slow'); q.close()
c.done()
