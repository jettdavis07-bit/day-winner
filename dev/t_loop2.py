"""Locks that hold and don't grow, the reason that went with the last answer, winding down after midnight, and minutes that add up."""
import sys; sys.path.append('../../dev'); from t_lib import *
import cdp; _open = cdp.Page.open
def tidy(p, *a, **k):      # what one part of the test left unsaved must not turn up in the next
    if p.js('!!window.Core'): p.saved()
    return _open(p, *a, **k)
cdp.Page.open = tidy
c = Check('locks and sums'); ST = "document.body.dataset.st+'|'+UI.sheet"
def shut(p): p.js('ACT.closeday()'); p.wait(.9); p.at(200, 300); p.wait(1.1)
with Browser() as b:
    p = b.page(390, 844, mobile=True)
    # a hard lock with nothing left to do
    p.open('data=lived&now=2026-12-26T14:00', settle=.8); p.js('Core.drop("now2"); Core.drop("now3"); Core.S.main.set.lock="hard"; App.start(Core.pick(),25)'); p.wait(1.2); p.click('[data-a=did]'); p.wait(6.3)
    for i in (1, 2): p.js('SKIP(120000)'); p.wait(.3); p.click('[data-a=did]'); p.wait(1.3); c.ok(p.js('Core.locked()') == 'hard' and p.js(ST) == 'run|', 'finishing with nothing left doesn’t open the lock, %d' % i, [p.js(ST), p.js('Core.locked()')])
    p.js('SKIP(22*60000)'); p.settle('UI.sheet==="time"', 5); c.ok(p.js('Core.locked()') == '' and p.js('UI.sheet') == 'time', 'the bell does', [p.js(ST), p.text('#clock')]); p.calm().wait(.6); p.click('[data-a=tnote]'); p.wait(.4); p.click('[data-a=tskip]'); p.wait(.8); n = p.js('Core.day().blocks.reduce((n,b)=>n+b.mins,0)'); c.ok(24 <= n <= 27, 'and every minute of it counted once', p.js('Core.day().blocks.map(b=>[b.title,b.mins])'))
    # "Back to it" with a minute left
    # The lock runs in real time while the test presses, so it's held to the moment it ends, not to a number of seconds on the clock.
    ENDS = '(()=>{const T=Core.S.main.timer,left=T.target-Core.elapsed(T);return {target:T.target,end:DAY_CLOCK()+left,left:left/1000,clock:document.querySelector("#clock").innerText}})()'
    for lock in ('hard', 'soft', ''):
        p.open('data=lived&now=2026-12-26T14:00&l=' + lock, settle=.8); p.js('Core.S.main.set.lock="%s"; App.start(Core.pick(),25)' % lock); p.wait(.4); p.js('SKIP(24*60000-1500)'); p.wait(1.2); was = p.js(ENDS); p.js('ACT.stuck()'); p.wait(.3); p.js('Ray.say("ray","Just the next line.",{acts:[{do:"start",mins:5}]}); UI.draw()'); p.wait(.5); p.click('[data-a=ract]'); p.wait(.4); now = p.js(ENDS); n, unit = now['clock'].split()[:2]
        if lock: c.ok(now['target'] == was['target'] and abs(now['end'] - was['end']) < 1000 and p.js('Core.locked()') == lock and unit.startswith('second') and abs(int(n) - now['left']) <= 3, 'back from Ray, the lock is as long as it was: ' + lock, [was, now])
        else: c.ok(n == '5' and unit == 'minutes', 'back from Ray, no lock, so five more', [was, now])
    # changed their mind about how it went
    p.open('data=lived&now=2026-12-26T20:30', settle=.8); p.js('ACT.finish()'); p.wait(.4); p.click('[data-a=fhow][data-x=not]'); p.wait(.2); p.click('[data-a=fwhy][data-x=big]'); p.wait(.2); p.click('[data-a=fhow][data-x=done]'); p.wait(.2); p.js('ACT.fnextstep()'); p.wait(.2); shut(p); p.js('ACT.report()'); p.wait(.3); t = p.js('UI.args.text'); c.ok('got in the way' not in t and p.js('!Core.day().fix && Core.day("2026-12-27").plan.len === 0'), 'finished after all: no reason in the report or in tomorrow', t[:160])
    # winding down after midnight
    p.open('data=lived&now=2026-12-26T09:00', settle=.8); p.js('Core.S.main.set.wind="00:30"; Core.S.main.set.bed="02:00"; Core.save(); App.refresh()'); p.js('SKIP(61000)'); p.wait(5.4); c.ok(p.js('UI.sheet') == '' and p.js('document.querySelectorAll("#hero [data-a=finish]").length') == 0, 'nine in the morning is not the evening', p.js(ST)); p.later('2026-12-27T00:31'); p.settle('UI.sheet==="nudge"', 7); c.ok(p.js('UI.sheet') == 'nudge', 'half past midnight is', p.js(ST))
    # a whole week off
    p.open('data=lived&now=2026-12-26T20:30&patch=' + 'for(let i=1;i<=8;i++) store["day-"+dk(i)]={off:true,tasks:[]}', settle=.8); p.js('ACT.finish(); ACT.fnextstep()'); p.wait(.3); shut(p); p.later('2027-01-04T09:00'); p.wait(1.6); c.ok('Outline the history paper' in p.text('#hero') and 'last night' not in p.text('#hero') and 'You chose this on' in p.text('#hero'), 'after a week off it knows when it was chosen', p.text('#hero')[:200])
    # where the time went
    p.open('data=lived&now=2026-12-26T09:00&patch=' + 'for(let i=1;i<20;i++) store["day-"+dk(-1)].blocks.push(block(-1,"z"+i,"Thing "+i,3+i,9));', settle=.8); p.js('UI.open("hours",{r:"all"})'); p.wait(.4); s = p.js('''(() => { const m = t => { const h = /(\\d+) h/.exec(t), n = /(\\d+) min/.exec(t); return (h ? +h[1] * 60 : 0) + (n ? +n[1] : 0); }, l = [...document.querySelectorAll('#pane .bars li b')].map(x => m(x.textContent)); return [m(document.querySelector('#pane .big').textContent), l.reduce((a, b) => a + b, 0), Core.totals().mins, Object.values(Core.S.days).flatMap(d => d.blocks).reduce((n, b) => n + b.mins, 0)]; })()'''); c.ok(len(set(s)) == 1, 'the list adds up to the total and to the sessions', s); p.shot('hours')
    # a page without an account: after a break with nothing chosen
    p.open('data=none&claude=off&now=2026-12-26T09:10', settle=.8); p.js('App.rest(5)'); p.wait(.3); p.js('SKIP(301000)'); p.wait(until='UI.sheet==="rested"'); p.calm().wait(.6); p.click('#sheet [data-a=restgo]'); p.wait(.5); p.click('#sheet .hd [data-a=close]'); p.wait(.6); c.ok(p.js('document.body.dataset.st') != 'rest', 'the break is over behind the question too', p.js(ST))
    c.page(p, 'sums')
c.done()
