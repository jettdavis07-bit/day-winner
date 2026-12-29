from t_lib import *
c = Check('working')
mins = 'Core.day().blocks.map(b=>[b.title.slice(0,12),b.mins,b.status])'
with Browser() as b:
    p = b.page(390, 844, mobile=True)
    # the old unsaved timer: start first, answer later
    p.open('data=user&now=2026-12-26T08:10', settle=1); p.click('.b.main'); p.wait(.6)
    tot = p.js('Core.totals().mins'); c.ok(tot == 0, 'starting does not count the old timer', tot); c.ok(p.js('Core.S.main.stray && Core.S.main.stray.day') == '2026-12-23', 'the old one is set aside')
    p.js('SKIP(6*60000)'); p.wait(until='UI.sheet==="time"'); p.calm().wait(.7); p.click('[data-a=tnote]'); p.wait(.3); p.click('[data-a=tskip]'); p.wait(.8); c.ok(p.js(mins) and p.js(mins)[0][1] == 6, 'six minutes on today', p.js(mins))
    c.ok('Did you do it' in p.text('#notice'), 'the old question is still there', p.text('#notice')); p.calm().wait(.5); p.click('[data-a=oldyes]'); p.wait(.5); p.settle('!Core.S.main.stray'); o = p.js('Core.S.days["2026-12-23"].blocks.map(b=>b.mins)'); c.ok(o == [10], 'yes counts ten minutes on Wednesday, not three days', o); c.ok(p.js('Core.suns().includes("2026-12-23")'), 'Wednesday gets its sun'); p.click('#toast button'); p.wait(.4); c.ok(p.js('!!Core.S.main.stray'), 'and that can be undone')
    # finish the same task while its old timer is unanswered
    p.open('data=user&now=2026-12-24T21:00', settle=1); p.click('#hero [data-a=tick]'); p.wait(6); m = p.js('Core.totals().mins'); c.ok(m <= 10, 'already did it: the old timer counts at most what was planned', m); c.page(p, 'old timer')
c.done()
