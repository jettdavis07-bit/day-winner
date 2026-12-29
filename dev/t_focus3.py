from t_lib import *
c = Check('working, awkward hours')
mins = 'Core.day().blocks.map(b=>[b.title.slice(0,12),b.mins,b.status])'
with Browser() as b:
    p = b.page(390, 844, mobile=True)
    # asleep through the bell, midnight, 4 am
    p.open('data=lived&now=2026-12-26T14:00', settle=1); p.click('.b.main'); p.js('SKIP(50*60000)'); p.wait(until='UI.sheet==="time"'); c.ok('ago' in p.text('#sheet'), 'asks when it comes back long after the bell', p.text('#sheet')[:60]); p.wait(.7); p.click('[data-a=tcount][data-x="5"]'); p.wait(.3); p.click('[data-a=tnote]'); p.wait(.3); p.js('UI.$("#tnext").focus()'); p.type('Second heading'); p.click('[data-a=tstop]'); p.wait(.6); c.ok(p.js(mins)[0][1] == 5, 'counts just the five', p.js(mins)); c.ok('second heading' in p.text('#hero').lower(), 'next start picks up at the note', p.text('#hero')[:160])
    p.open('data=lived&now=2026-12-26T23:58', settle=1); p.click('[data-a=startthis]'); p.js('SKIP(5*60000+1000)'); p.wait(until='UI.sheet==="time"'); p.calm().wait(.7); p.click('[data-a=tnote]'); p.wait(.3); p.click('[data-a=tskip]'); p.wait(.5); c.ok(p.js('Core.today()') == '2026-12-26' and p.js(mins)[0][1] == 5, 'past midnight still belongs to the evening before', [p.js('Core.today()'), p.js(mins)])
    c.page(p, 'late')
c.done()
