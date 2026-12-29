from t_lib import *
c = Check('dates and nights')
stop = "p.wait(until='UI.sheet===\"time\"'); p.calm().wait(.7); p.click('[data-a=tnote]'); p.wait(.3); p.click('[data-a=tskip]'); p.wait(.6)"
with Browser() as b:
    p = b.page(390, 844, mobile=True)
    p.open('data=lived&now=2026-12-27T03:57', settle=1); c.ok(p.js('Core.today()') == '2026-12-26', 'before four it is still yesterday'); p.js('SKIP(4*60000)'); p.wait(2.2); c.ok(p.js('Core.today()') == '2026-12-27' and 'Biology flashcards' in p.text('#hero'), 'at four the page turns to the new day by itself', p.text('#hero')[:120])
    p.open('data=lived&now=2026-12-27T03:58', settle=1); p.click('[data-a=startthis]'); p.wait(1.3); p.js('SKIP(5*60000+2000)'); exec(stop); c.ok(p.js('Core.S.days["2026-12-26"].blocks.map(b=>b.mins)') == [5], 'a session across four counts for the night it began', p.js('[Core.S.days["2026-12-26"].blocks, Core.S.days["2026-12-27"].blocks]'))
    p.open('data=lived&now=2026-12-26T08:10', settle=1); p.click('.b.main'); p.wait(1.2); p.open('data=kept&now=2026-12-26T08:13', settle=1.2); e = p.js('Core.S.main.timer ? Core.elapsed(Core.S.main.timer)/60000 : -1'); c.ok(2.9 < e < 3.2 and p.js('document.body.dataset.st') == 'run', 'closing the page in the middle: the timer is still right', [e, p.js('document.body.dataset.st')]); c.page(p, 'nights')
    # the clocks change
    p.open('data=lived&now=2027-03-14T01:57:30', settle=1); p.js('UI.sheet && UI.close(); App.start(Core.pick() || Core.add("Night thing", Core.today(), {big:true}), 5)'); p.wait(.6); p.js('SKIP(5*60000+2000)'); exec(stop); c.ok(p.js('Core.S.days["2027-03-13"].blocks.map(b=>b.mins)') == [5], 'five minutes stay five when the clock jumps forward', p.js('Object.keys(Core.S.days).slice(-2)'))
    for now, mon in (('2027-03-16T10:00', '2027-03-15'), ('2027-11-07T12:00', '2027-11-01'), ('2028-02-29T12:00', '2028-02-28'), ('2026-12-31T12:00', '2026-12-28')):
        p.open('data=none&now=' + now, settle=.5); w = p.js('Core.week().days.map(d=>d.k)'); c.ok(w[0] == mon and len(set(w)) == 7, 'the week is seven different days: ' + now, w)
    c.ok(p.js('[Core.between("2027-03-01","2027-04-01"), Core.plus("2027-11-06",2), Core.plus("2027-03-13",1), Core.plus("2026-12-31",1)]') == [31, '2027-11-08', '2027-03-14', '2027-01-01'], 'counting days across the change'); c.page(p, 'clocks')
c.done()
