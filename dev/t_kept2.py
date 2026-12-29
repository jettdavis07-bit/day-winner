"""Two tabs in one browser, and a page that opened without its private space."""
from t_lib import *
Q = 'now=2026-12-26T08:10'
KEEP = 'localStorage.setItem("mock.store", JSON.stringify(MOCK.store))'
TITLES = 'Core.day().tasks.map(t=>t.title)'
c = Check('unsaved changes, tabs and no space')
with Browser() as b:
    # two tabs, offline: one closing must not throw away what the other wrote
    p = b.page(1024, 768); p.open('data=lived&' + Q); p.wait(until='Core.saver.sure'); p.js(KEEP)
    q = b.page(1024, 768, like=p); q.open('data=kept&' + Q); q.wait(until='Core.saver.sure')
    p.js('MOCK.fail="unavailable"; Core.add("Written in tab one", Core.today()); Core.save()'); p.wait(.7); p.close(); q.wait(.3)
    q.js('MOCK.fail="unavailable"; Core.add("Written in tab two", Core.today()); Core.save()'); q.wait(.7)
    q.open('data=kept&' + Q); q.wait(until='Core.saver.sure'); q.wait(.9); q.saved(); t = q.js(TITLES)
    c.ok(t.count('Written in tab one') == 1 and t.count('Written in tab two') == 1, 'both tabs’ words are there next time', t); c.ok(q.js('localStorage.getItem("daywinner.pending")') is None, 'and nothing is left waiting', q.js('(localStorage.getItem("daywinner.pending")||"").slice(0,300)')); c.page(q, 'tabs'); q.close()
    # the private space is missing once (signed out, or it failed to load), then it's back
    r = b.page(390, 844, mobile=True); r.open('data=lived&' + Q); r.wait(until='Core.saver.sure'); r.js(KEEP)
    r.open('data=kept&claude=sample,tts&' + Q); r.wait(until='Core.saver.mode==="local"'); r.js('Core.add("Written without the space", Core.today(), {big:true}); Core.save()'); r.wait(.6)
    r.open('data=kept&claude=sample,tts&' + Q); r.wait(until='Core.saver.mode==="local"'); c.ok(r.js(TITLES) == ['Written without the space'], 'it is still there on the next visit without the space', r.js(TITLES))
    r.open('data=kept&' + Q); r.wait(until='Core.saver.sure'); r.wait(.9); r.saved(); t = r.js(TITLES)
    c.ok(t.count('Written without the space') == 1 and 'Outline the history paper' in t, 'and it joins their days when the space is back', t); c.ok(r.js('Core.day().tasks.filter(t=>t.big&&!t.gone).length') == 1, 'still one big thing'); c.page(r, 'no space')
c.done()
