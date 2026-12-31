"""One check per page load, so a failure never hides the next: a session answered late, stopped twice, or left while a pop-up was open."""
import sys; sys.path.append('../../dev'); from t_lib import *
c = Check('one by one'); ST = "document.body.dataset.st+'|'+UI.sheet"; MINS = 'Core.day("2026-12-26").blocks.map(b=>b.mins)'
def go(p, q): (p.saved() if p.js('!!window.Core') else 0); p.open('data=lived&' + q, settle=.8)
def part(name, f):
    try: f()
    except Exception as e: c.ok(False, name + ' (stopped)', str(e)[:120])
with Browser() as b:
    p = b.page(390, 844, mobile=True)
    def bell(): p.js('App.start(Core.pick(),5)'); p.wait(.4); p.js('SKIP(301000)'); p.wait(until='UI.sheet==="time"'); p.calm().wait(.6)
    def note():
        go(p, 'now=2026-12-26T21:00'); bell(); p.click('[data-a=tnote]'); p.wait(.4); p.js('UI.$("#tnext").focus()'); p.type('Heading three'); p.later('2026-12-27T08:00'); p.wait(2.3); c.ok(p.js('UI.sheet') == '' and p.js('Core.day("2026-12-26").blocks.map(b=>[b.mins,b.next])') == [[5, 'Heading three']], 'stopped, note half typed, left overnight', [p.js(ST), p.js(MINS)])
    def soft():
        go(p, 'now=2026-12-26T14:00'); p.js('Core.S.main.set.lock="soft"; App.start(Core.pick(),25)'); p.wait(.4); p.js('SKIP(24*60000-1500)'); p.wait(1.1); p.js('ACT.stuck(); Ray.say("ray","Next line.",{acts:[{do:"start",mins:5}]}); UI.draw(); ACT.ract({dataset:{x:"0"}})'); p.wait(.4); c.ok(p.js('Core.S.main.timer.target') == 25 * 60000, 'a soft lock is as long as it was after talking to Ray', p.js('Core.S.main.timer.target/60000'))
    def hours():
        go(p, 'now=2026-12-26T09:00&patch=' + 'for(let i=1;i<20;i++) store["day-"+dk(-1)].blocks.push(block(-1,"z"+i,"Thing "+i,3+i,9));'); p.js('UI.open("hours",{r:"all"})'); p.wait(.4); s = p.js('''(() => { const m = t => { const h = /(\\d+) h/.exec(t), n = /(\\d+) min/.exec(t); return (h ? +h[1] * 60 : 0) + (n ? +n[1] : 0); }; return [m(document.querySelector('#pane .big').textContent), [...document.querySelectorAll('#pane .bars li b')].reduce((a, x) => a + m(x.textContent), 0)]; })()'''); c.ok(s[0] == s[1], 'the list of tasks adds up to the total above it', s); p.js('UI.close()')
    def asked():
        go(p, 'now=2026-12-26T14:00'); p.js('App.start(Core.pick(),25)'); p.wait(.4); p.js('ACT.stuck(); Core.save(true)'); p.saved(); p.open('data=kept&now=2026-12-26T14:05', settle=1); p.click('[data-a=carry]'); p.wait(.7); p.click('[data-a=pause]'); p.wait(.7); p.js('ACT.stuck()'); p.wait(.3); p.js('UI.close()'); p.wait(.3); c.ok(not p.js('Core.S.main.timer.run'), 'paused by hand stays paused after talking to Ray', p.js('Core.S.main.timer.run'))
    def answered():
        go(p, 'now=2026-12-26T14:00'); bell(); p.js('SKIP(100*60000)'); p.wait(1.3); p.js('UI.draw()'); p.wait(.6); p.click('[data-a=tcount][data-x="5"]'); p.wait(.3); p.js('Core.save(true)'); p.saved(); p.open('data=kept&now=2026-12-26T16:00', settle=1); p.click('[data-a=halt]'); p.wait(.6)
        if p.js('!!UI.$("[data-a=tcount]")'): p.click('[data-a=tcount][data-x="5"]'); p.wait(.3)
        p.click('[data-a=tskip]'); p.wait(.5); c.ok(p.js(MINS) == [5], 'page closed after "just the 5", then "Stop here": still five', p.js(MINS))
    for f in (note, soft, hours, asked, answered): part(f.__name__, f)
    c.page(p, 'one by one')
c.done()
