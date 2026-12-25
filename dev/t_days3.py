from t_lib import *
c = Check('no account, careful words, undo')
put = lambda text: 'const i=document.querySelector("#s-file"), d=new DataTransfer(); d.items.add(new File([%s],"copy.json",{type:"application/json"})); i.files=d.files; i.dispatchEvent(new Event("change",{bubbles:true}))' % json.dumps(text)
with Browser() as b:
    q = b.page(390, 844, mobile=True)
    # this browser only, no Claude at all
    q.open('data=none&claude=off&now=2026-12-26T08:10', settle=1); q.js('localStorage.clear()'); q.open('data=none&claude=off&now=2026-12-26T08:10', settle=1); q.js('UI.$("#one").focus()'); q.type('Pay the phone bill'); q.key('Enter'); q.wait(1.2); q.open('data=none&claude=off&now=2026-12-26T08:12', settle=1); c.ok(q.js('document.body.dataset.st') == 'run' and 'Pay the phone bill' in q.text('#hero'), 'kept in this browser when there is no account', q.text('#hero')[:80]); c.page(q, 'no account')
    # a task that only sounds like danger
    q.open('data=lived&now=2026-12-26T09:10', settle=1); q.js('UI.$("#add").focus()'); q.type('Suicide prevention essay outline'); q.key('Enter'); q.wait(.5); c.ok(q.js('UI.sheet') == 'safe', 'asks first'); q.click('[data-a=unsafe]'); q.wait(.5); c.ok(q.js('Core.day().tasks.some(t=>/prevention essay/.test(t.title))') and q.js('UI.sheet') == '', 'then keeps the task'); c.page(q, 'essay'); q.wait(until='Core.dirty().length===0')      # or it would rightly turn up on the next page
    # undo when the change made a brand new day, after it has been saved
    q.open('data=none&now=2026-12-26T09:10', settle=1); q.js('ACT.dump()'); q.wait(.3); q.js('UI.$("#dump").focus()'); q.type('scholarship form, mom, tires'); q.click('[data-a=dumpgo]'); q.wait(until='!!document.querySelector("[data-a=dumpuse]")'); q.click('[data-a=dumpuse]'); q.wait(1.3); n = q.js('Core.day().tasks.length'); q.click('#toast button'); q.wait(.9); q.settle('Core.dirty().length===0'); c.ok(n == 3 and q.js('Core.day().tasks.length') == 0 and q.js('Core.S.main.parked.length') == 0 and q.js('(MOCK.store["day-2026-12-26"]||{tasks:[]}).tasks.length') == 0, 'undo takes back a whole plan on a new day', [n, q.js('Core.day().tasks.length'), q.js('Core.S.main.parked.length')]); c.page(q, 'undo')
c.done()
