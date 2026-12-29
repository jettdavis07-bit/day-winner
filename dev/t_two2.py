"""Two devices and the timer, lists of plain words, and Undo while a save is on its way."""
from t_lib import *
Q = 'now=2026-12-26T08:10'
c = Check('two devices, timer and undo')
D = '"day-2026-12-26"'
OTHER = 'window.OTHER = f => { for (const k in MOCK.store) MOCK.store[k] = JSON.parse(JSON.stringify(MOCK.store[k])); f(MOCK.store); }'
def start(b, q='data=lived&'):
    p = b.page(390, 844, mobile=True); p.open(q + Q); p.wait(until='Core.saver.sure'); p.wait(.4); p.js(OTHER); return p
with Browser() as b:
    # both ring, one of them answers
    p = start(b); p.js('App.start(Core.pick(), 5)'); p.wait(.6); p.saved(); p.js('SKIP(301000)'); p.settle('UI.sheet==="time"', 4); c.ok(p.js('UI.sheet') == 'time', 'the bell rings here'); p.saved()
    p.js('OTHER(s => { const T = s.main.timer; s.main.timer = null; s[%s].blocks = [{id:"b" + T.t0.toString(36), taskId:T.taskId, title:T.title, s:T.t0, e:T.t0+3e5, segs:[[T.t0,T.t0+3e5]], mins:5, raw:3e5, planned:5, status:"partly", next:""}]; }); MOCK.fire()' % D); p.wait(.8)
    c.ok(p.js('UI.sheet') == '' or (p.text('#sheet-h') or '').strip(), 'the other device stopped it: no empty box is left here', [p.js('UI.sheet'), p.text('#sheet')]); c.ok(p.js('document.body.dataset.st') != 'run', 'and this one is out of the session', p.js('document.body.dataset.st')); c.page(p, 'bell'); p.close()
    # both ring, and the other one keeps going. Then stopping early here, with news coming in while they write
    p = start(b); p.js('App.start(Core.pick(), 5)'); p.wait(.6); p.saved(); p.js('SKIP(301000)'); p.settle('UI.sheet==="time"', 4); p.saved(); p.js('OTHER(s => { const T = s.main.timer; T.rung = false; T.target += 6e5; }); MOCK.fire()'); p.wait(.8); c.ok(p.js('UI.sheet') == '' and p.js('document.body.dataset.st') == 'run', 'the other device kept going: so does this one', [p.js('UI.sheet'), p.js('document.body.dataset.st')])
    p.js('SKIP(61000); ACT.halt()'); p.wait(.3); p.js('const i = document.querySelector("#tnext"); i.focus(); document.execCommand("insertText", false, "the second page"); OTHER(s => { s[%s].tasks[2].note = "x"; }); MOCK.fire()' % D); p.wait(.8); c.ok(p.js('UI.sheet') == 'time' and p.js('document.querySelector("#tnext").value') == 'the second page', 'the way back in stays open while they write it', [p.js('UI.sheet'), p.text('#sheet')]); c.page(p, 'kept going'); p.close()
    # one was out of reach, so both counted the same session
    p = start(b); p.js('App.start(Core.pick(), 5)'); p.wait(.6); p.saved(); p.js('MOCK.fail="unavailable"; SKIP(300000); App.stop()'); p.wait(.4)
    n = p.js('Core.day().blocks[0].id'); p.js('OTHER(s => { const T = s.main.timer; s.main.timer = null; s[%s].blocks = [Object.assign({}, Core.day().blocks[0], {mins: 5})]; }); MOCK.fail=""; Core.flush()' % D); p.wait(1.4); p.saved()
    c.ok(n == p.js('"b" + Math.floor(Core.day().blocks[0].s).toString(36)'), 'a session has the same name on every device', n); c.ok(p.js('MOCK.store[%s].blocks.length' % D) == 1 and p.js('MOCK.store.main.timer') is None, 'so it is counted once', p.js('MOCK.store[%s].blocks.map(x=>[x.id,x.mins])' % D)); p.close()
    # their lines and the site list, changed in both places
    p = start(b); p.js('Core.S.main.set.lines.push("Written on the phone."); Core.S.main.set.sites = Core.S.main.set.sites.filter(x=>x!=="reddit.com"); Core.save(); OTHER(s => { s.main.set = Object.assign({}, Core.SET, s.main.set, {lines: Core.SET.lines.slice(1).concat("Written on the laptop."), sites: Core.SET.sites.concat("espn.com")}); }); MOCK.fire()'); p.wait(1.2); p.saved()
    l, s = p.js('MOCK.store.main.set.lines'), p.js('MOCK.store.main.set.sites'); c.ok('Written on the phone.' in l and 'Written on the laptop.' in l and len(l) == 5, 'lines added in both places are both kept, and one taken out stays out', l); c.ok('espn.com' in s and 'reddit.com' not in s and len(set(s)) == len(s), 'the same for the sites', s); p.close()
    # Undo while the save is on its way
    p = start(b); was = p.js('JSON.stringify(Core.day().tasks)'); p.js('App.complete("now2")'); p.wait(.05); p.js('document.querySelector("#toast button").click()'); p.wait(1.2); p.saved()
    c.ok(p.js('JSON.stringify(Core.day().tasks)') == was, 'Undo during a save puts it back', p.js('Core.day().tasks.map(t=>[t.id,t.done])')); c.ok(p.js('MOCK.store[%s].tasks.every(t=>!t.done)' % D), 'in the store too')
    # Undo of a finished step after the other device changed the day
    p.js('Core.day().tasks[0].subs=[{id:"s1",text:"One",done:null},{id:"s2",text:"Two",done:null}]; App.start(Core.day().tasks[0], 25)'); p.wait(.7); p.saved(); p.js('ACT.stepdone()'); p.wait(.7); p.saved(); p.js('OTHER(s => { s[%s].tasks[1].note = "from the laptop"; }); MOCK.fire()' % D); p.wait(.2); p.js('document.querySelector("#toast button").click()'); p.wait(1); p.saved()
    c.ok(p.js('MOCK.store[%s].tasks[0].subs.map(x=>!!x.done)' % D) == [False, False], 'Undo of a step works after news from the other device', p.js('MOCK.store[%s].tasks[0].subs' % D)); c.ok(p.js('MOCK.store[%s].tasks[1].note' % D) == 'from the laptop', 'and leaves the news alone'); c.page(p, 'undo')
c.done()
