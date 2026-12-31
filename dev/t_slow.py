"""Saves that hang, a page opened with no connection, and a year of busy days."""
from t_lib import *
Q = 'now=2026-12-26T08:10'
KEEP = 'localStorage.setItem("mock.store", JSON.stringify(MOCK.store))'
c = Check('slow saves and big histories')
YEAR = 'for(let i=1;i<370;i++){const x=dk(-i),T=[];for(let j=0;j<12;j++)T.push(task("o"+i+"_"+j,"Old task number "+j+" of a long day "+i,{big:!j,done:j%3?1:null,note:"Some words about it, a sentence or two of them.",first:"Open the thing and read the first line"}));store["day-"+x]={tasks:T,blocks:T.slice(0,8).map((t,j)=>Object.assign(block(-i,t.id,t.title,25,8+j),{id:"b"+i+"_"+j})),logs:[],result:"won",closed:1}}'
with Browser() as b:
    # a save that never answers
    p = b.page(390, 844, mobile=True); p.open('data=lived&' + Q); p.wait(until='Core.saver.sure'); p.wait(.4)
    p.js('window.STUCK = []; const db = await claude.use("db"); const col = db.collection; db.collection = path => { const x = col(path); return x; }; window.HOLD = true; const was = Array.prototype.push;')
    p.js('''const realTimeout = window.setTimeout; window.setTimeout = (f, ms, ...a) => { if (window.HOLD && ms === 60) { STUCK.push(f); return 0; } return realTimeout(f, ms, ...a); }''')
    p.js('Core.park("Said while the save hangs"); Core.save()'); p.wait(1); c.ok(p.js('STUCK.length') == 1, 'the save is on its way and gets no answer', p.js('STUCK.length')); p.settle('/Not saved yet/.test(document.querySelector("#notice").innerText)', 13)
    c.ok('Not saved yet' in (p.text('#notice') or ''), 'after a while it says so', p.text('#notice')); p.js('Core.park("And another"); Core.save()'); p.wait(.6); c.ok('And another' in (p.js('localStorage.getItem("daywinner.pending")') or ''), 'what comes after is kept in the browser')
    p.js('HOLD = false; STUCK.splice(0).forEach(f => f())'); p.wait(1.5); p.saved(); c.ok(p.js('MOCK.store.main.parked.map(x=>x.text).slice(-2)') == ['Said while the save hangs', 'And another'], 'and all of it is saved once it answers', p.js('MOCK.store.main.parked.map(x=>x.text)')); c.ok('Not saved yet' not in (p.text('#notice') or ''), 'and the line goes away', p.text('#notice')); c.page(p, 'hang'); p.close()
    # a year
    p = b.page(1024, 768); p.open('data=lived&' + Q + '&patch=' + YEAR, settle=1); p.wait(until='Core.saver.sure'); c.ok(p.js('Object.keys(Core.S.days).length') > 360, 'a year of days is there')
    ms = p.js('(()=>{ let best = 1e9; for (let i=0;i<8;i++) { Core.day().tasks[0].note += "x"; const t = performance.now(); Core.save(); best = Math.min(best, performance.now()-t); } return best; })()'); print('  a year: one keystroke costs %.1f ms' % ms); c.ok(ms < 16, 'typing a note stays quick after a year', ms); p.wait(1); p.saved(); c.ok(p.js('[...new Set(MOCK.writes)]') == ['day-2026-12-26'], 'and only that day is written', p.js('[...new Set(MOCK.writes)]'))
    ms = p.js('(()=>{ const t = performance.now(); MOCK.fire(); return performance.now()-t; })()'); print('  a year: news from the store takes %.0f ms' % ms); ms = p.js('(()=>{ const t = performance.now(), u = Core.undo(Core.snapshot()); u(); return performance.now()-t; })()'); print('  a year: one undo takes %.0f ms' % ms)
    # bring a year back, and close the page before it's all saved
    text = p.js('App.backup()'); print('  a year is %.1f MB' % (len(text) / 1e6)); q = b.page(1024, 768); q.open('data=none&' + Q); q.wait(until='Core.saver.sure'); q.js(f'window.TEXT = {json.dumps(text)}'); q.js(KEEP); q.js('Core.bringBack(JSON.parse(TEXT).data); Core.save(true)'); q.wait(1.5); n = q.js('MOCK.writes.length'); q.open('data=kept&' + Q); q.wait(until='Core.saver.sure'); q.wait(.5); print('  written before closing:', n, 'pending', q.js('(localStorage.getItem("daywinner.pending")||"").length')); c.ok(q.js('Object.keys(Core.S.days).length') > 360, 'closed halfway through bringing a year back: the rest is still there', [n, q.js('Object.keys(Core.S.days).length')]); c.page(q, 'year')
c.done()
