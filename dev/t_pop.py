from t_lib import *
c = Check('one pop-up after another')
with Browser() as b:
    p = b.page(1024, 768); p.open('data=lived&now=2026-12-26T08:10', settle=1); p.click('.b.main'); p.wait(1.2); p.click('.bar [data-a=settings]'); p.wait(.4); p.js('SKIP(301000)'); p.wait(1.4); c.ok(p.js('UI.sheet') == 'settings', 'the bell waits while settings is open', p.js('UI.sheet'))
    p.js('window.N=0; const o=HTMLDialogElement.prototype.showModal; HTMLDialogElement.prototype.showModal=function(){N++; return o.call(this)}'); p.click('#sheet [data-a=close]'); p.wait(1.6); c.ok(p.js('UI.sheet') == 'time' and p.js('N') == 1, 'then it shows once and stays', [p.js('UI.sheet'), p.js('N')]); p.click('[data-a=tnote]'); p.wait(.3); p.click('[data-a=tskip]'); p.wait(.5)
    p.js('UI.open("suns"); UI.close(); ACT.finish()'); p.wait(.5); c.ok(p.js('UI.sheet') == 'finish' and p.js('document.querySelector("#sheet").open'), 'closing one and opening the next keeps the next', p.js('UI.sheet'))
    p.js('UI.$("#fmind").focus()'); p.type('suicide prevention essay sources'); p.click('[data-a=fnextstep]'); p.wait(.4); c.ok(p.js('UI.sheet') == 'safe', 'asks first'); p.click('[data-a=unsafe]'); p.wait(.5); c.ok(p.js('UI.sheet') == 'finish' and p.js('UI.args.step') == 2 and 'essay sources' in p.js('UI.args.mind'), 'and goes back to finishing the day with every word', [p.js('UI.sheet'), p.js('UI.args && UI.args.step')]); p.js('UI.close()')
    p.open('data=none&now=2026-12-26T09:10', settle=.8); p.js('App.rest(5)'); p.wait(.3); p.js('SKIP(301000)'); p.wait(until='UI.sheet==="rested"'); p.wait(.6); p.click('#sheet [data-a=restgo]'); p.wait(.5); c.ok(p.js('UI.sheet') == 'pick', 'after a break with nothing chosen, it asks what is next', p.js('UI.sheet')); c.page(p, 'pop-ups')
with Browser() as b:
    p = b.page(1024, 768); p.open('data=lived&now=2026-12-26T08:10', settle=1); p.click('.b.main'); p.wait(1); p.js('SKIP(301000)'); p.wait(until='UI.sheet==="time"'); p.calm().wait(.6)
    for n in (10, 5): p.click('#sheet [data-a=tlen][data-x="%d"]' % n); p.wait(.2); p.click('#sheet [data-a=tmore]'); p.wait(1.6); c.ok(p.js('UI.sheet') == '' and str(n) in p.text('#clock'), 'keep going for %d more closes it for good' % n, [p.js('UI.sheet'), p.text('#clock')]); p.js('SKIP(%d)' % (n * 60000 + 2000)); p.wait(until='UI.sheet==="time"'); p.calm().wait(.6)
    p.click('#sheet [data-a=tnote]'); p.wait(.3); p.click('#sheet [data-a=tskip]'); p.wait(1.2); c.ok(p.js('UI.sheet') == '' and not p.js('Core.S.main.timer'), 'stopping closes it for good', p.js('UI.sheet')); c.page(p, 'bell')
with Browser() as b:
    p = b.page(1024, 768)
    for way in ('the X', 'Escape', 'a click beside it'):
        p.open('data=lived&now=2026-12-26T19:30&w=%d' % len(way), settle=1); p.js('SKIP(100000)'); p.wait(until='UI.sheet==="nudge"', timeout=5); p.calm().wait(.7)
        if way == 'the X': p.click('#sheet [data-a=close]')
        elif way == 'Escape': p.key('Escape')
        else: p.at(20, 400)
        p.wait(.5); shut = p.js('UI.sheet'); p.js('SKIP(130000)'); p.wait(1.6); p.js('SKIP(600000)'); p.wait(1.6); c.ok(shut == '' and p.js('UI.sheet') == '', 'the evening pop-up stays closed after ' + way, [shut, p.js('UI.sheet')])
c.done()
