from t_lib import *
c = Check('saving, bad connections')
with Browser() as b:
    p = b.page(390, 844, mobile=True); Q = 'now=2026-12-26T08:10'
    p.open('data=lived&' + Q, settle=1); p.js('localStorage.setItem("mock.store", JSON.stringify(MOCK.store))')
    # saving fails for a while: said once, kept, recovered
    p.js('MOCK.fail="unavailable"; Core.park("Kept while offline"); Core.save()'); p.wait(1.2); p.settle('/Not saved yet/.test(document.querySelector("#notice").innerText)')
    c.ok('Not saved yet' in (p.text('#notice') or ''), 'says it is not saved yet', p.text('#notice')); c.ok('Kept while offline' in (p.js('localStorage.getItem("daywinner.pending")') or ''), 'unsaved change is kept in the browser')
    p.open('data=kept&' + Q, settle=1.5); p.saved(); c.ok(p.js('Core.S.main.parked.some(x=>x.text==="Kept while offline") && MOCK.store.main.parked.some(x=>x.text==="Kept while offline")'), 'reopening brings it back and saves it', p.js('Core.S.main.parked.map(x=>x.text)')); c.ok(p.js('localStorage.getItem("daywinner.pending")') is None, 'nothing left waiting')
    # closing the page right after a change
    p.js('Core.add("Typed and closed at once", Core.today()); Core.save()'); p.open('data=kept&' + Q, settle=1.5); c.ok(p.js('Core.day().tasks.filter(t=>t.title==="Typed and closed at once").length') == 1, 'a change made just before closing survives, once', p.js('Core.day().tasks.map(t=>t.title)'))
    # a cached copy first, the real one later
    p.open('data=kept&cached=1&dbwait=1500&' + Q, settle=.6); c.ok(p.js('Core.S.main.parked.length') > 0 and p.js('MOCK.writes.length') == 0, 'shows the cached days without writing'); p.wait(1.5); c.ok(p.js('MOCK.writes.length') == 0, 'still nothing written when the real copy arrives', p.js('MOCK.writes'))
    # store can't be reached at all: work, then it joins later
    p.open('data=kept&dbfail=unavailable&' + Q, settle=1); c.ok('can’t be reached' in (p.text('#notice') or ''), 'says the days can’t be reached', p.text('#notice'))
    p.js('Core.add("Made while cut off", Core.today()); Core.save()'); p.wait(.7); p.open('data=kept&' + Q, settle=1.5); L = p.js('Core.day().tasks.map(t=>t.title)'); c.ok(L.count('Made while cut off') == 1 and 'Outline the history paper' in L, 'joins the real days afterwards', L); c.ok(p.js('localStorage.getItem("daywinner.apart")') is None, 'the separate copy is cleared')
    p.open('data=kept&' + Q, settle=1); c.ok(p.js('Core.day().tasks.filter(t=>t.title==="Made while cut off").length') == 1, 'and is not added twice')
    c.page(p, 'bad connections')
c.done()
