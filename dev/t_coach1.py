from t_lib import *
c = Check('Ray')
with Browser() as b:
    p = b.page(390, 844, mobile=True); p.open('data=lived&now=2026-12-26T09:40', settle=1); p.click('#hero [data-a=stuck]'); p.wait(.5); c.ok(p.js('UI.sheet') == 'coach', 'opens')
    p.click('#sheet [data-a=wall][data-x=big]'); p.wait(.25); q = p.text('#talk'); c.ok('too big' in q.lower() and len(q) > 60, 'answers at once', q[:120]); p.wait(until='document.querySelectorAll("#talk .msg.ray:not(.live)").length>=2'); c.ok('open the course page' in p.text('.acts'), 'Claude’s answer brings a first move', p.text('.acts')); p.wait(.3); p.click('.acts .b.go'); p.wait(1.3); c.ok(p.js('Core.S.main.timer && Core.S.main.timer.wall') == 'big' and p.js('Core.pick().first') == 'Open the course page and find chapter 3', 'the button starts the timer with that move', p.js('Core.pick().first'))
    # stuck in the middle: the clock waits
    p.js('SKIP(60000)'); p.click('[data-a=stuck]'); p.js('SKIP(600000)'); p.wait(.4); c.ok(p.js('!Core.S.main.timer.run'), 'the timer waits while they talk'); p.click('#sheet [data-a=close]'); p.wait(.4); e = p.js('Core.elapsed(Core.S.main.timer)/60000'); c.ok(p.js('!!Core.S.main.timer.run') and 1 <= e < 1.3, 'and goes on afterwards', e); c.page(p, 'walls')
c.done()
