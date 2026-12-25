"""Is the picture where it belongs in every state? Laying out again must change nothing. python dev/t_fit.py 390x844"""
from t_lib import *
w, h = map(int, sys.argv[1].split('x')); c = Check('picture fits ' + sys.argv[1])
V = '(()=>{const g=k=>parseFloat(document.documentElement.style.getPropertyValue(k))||0;return [g("--hero"),g("--tilt"),g("--words"),+(App.view().state.lift||0).toFixed(3)]})()'
def still(p):
    """The sun may still be gliding to its place on a slow computer. Give it up to 8 more seconds."""
    was = None
    for _ in range(20):
        now = p.js(V)
        if now == was: return
        was = now; p.wait(.4)
def fit(p, where):
    p.wait(1.6); still(p); a = p.js(V); p.js('App.fit()'); p.wait(1.6); still(p); b = p.js(V); c.ok(all(abs(x - y) <= (.02 if i == 3 else 3) for i, (x, y) in enumerate(zip(a, b))), where, [a, b])
with Browser() as b:
    p = b.page(w, h, mobile=w < 700)
    p.open('data=lived&now=2026-12-29T08:10', settle=1); fit(p, 'before starting'); p.click('.b.main'); p.wait(1); fit(p, 'working'); p.js('SKIP(120000)'); p.wait(.4)
    p.click('[data-a=did]'); p.wait(1); p.wait(until='!document.body.classList.contains("moment")', timeout=12); fit(p, 'won')
    p.js('ACT.finish()'); p.wait(.5); p.js('ACT.fnextstep()'); p.wait(.4); p.js('ACT.closeday()'); p.wait(1); p.wait(until='!document.body.classList.contains("moment")', timeout=12); fit(p, 'closed')
    p.open('data=lived&now=2026-12-29T08:10', settle=1); p.click('.b.main'); p.wait(1); p.js('SKIP(90000)'); p.js('App.stop({})'); p.wait(1.5); fit(p, 'stopped early')
c.done()
