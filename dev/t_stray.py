"""An old timer is still waiting to be answered. Does everything else behave as if it weren't there? Uses the private copy of real days."""
from t_lib import *
c = Check('an old timer in the way')
TM = '(()=>{const t=Core.S.main.timer,s=Core.S.main.stray;return {day:t&&t.day,title:t&&t.title.slice(0,14),mins:t&&Math.round(Core.elapsed(t)/60000),target:t&&Math.round(t.target/60000),run:!!(t&&t.run),stray:s&&s.day,strayMins:s&&Math.round(Core.elapsed(s)/60000),st:document.body.dataset.st}})()'
with Browser() as b:
    p = b.page(390, 844, mobile=True)
    p.open('data=user&now=2026-12-26T08:10', settle=1.2); p.click('#hero [data-a=stuck]'); p.wait(.9); a = p.js(TM); c.ok(p.js('UI.sheet') == 'coach' and a['st'] == 'ready', 'coach opens, page stays ready', a)
    p.click('#sheet [data-a=wall]'); p.wait(1.2)
    p.js('(()=>{const g=[...document.querySelectorAll("#sheet .bd button")].filter(e=>/start|minute/i.test(e.textContent)&&e.offsetParent); const x=g[g.length-1]; window.GO=x&&x.textContent; x&&x.click()})()'); p.wait(1.6); z = p.js(TM)
    c.ok(z['day'] == '2026-12-26' and z['st'] == 'run' and z['mins'] == 0 and z['stray'] == '2026-12-23', 'starting from the coach starts today’s thing', z)
    p.js('SKIP(6*60000)'); p.wait(until='UI.sheet==="time"', timeout=8); p.calm().wait(.6); p.click('#sheet [data-a=tnote]'); p.wait(.3); p.click('#sheet [data-a=tskip]'); p.wait(1.2); m = p.js('Core.day().blocks.map(b=>b.mins)'); c.ok(m and max(m) <= 7, 'only today’s minutes are counted', m)
    p.open('data=user&now=2026-12-26T08:10&n=2', settle=1.2); p.click('#hero [data-a=stuck]'); p.wait(1.4); p.click('#sheet [data-a=close]'); p.settle('!UI.sheet'); p.wait(.4); a = p.js(TM); c.ok(a['st'] == 'ready', 'closing the coach leaves the page ready', a); c.ok(p.js('document.querySelectorAll("#today [data-a=startthis], .t [data-a=startthis]").length') > 0, 'the list still has its play buttons'); p.click('[data-a=oldyes]'); p.wait(1); m = p.js('Object.entries(Core.S.days).flatMap(([k,d])=>d.blocks.map(b=>[k,b.mins]))'); c.ok(m == [['2026-12-23', 10]], 'answering yes counts ten minutes on the right day', m)
c.done()
