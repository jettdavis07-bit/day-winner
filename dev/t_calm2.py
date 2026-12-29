from t_lib import *
c = Check('no motion, keyboard')
with Browser() as b:
    q = b.page(390, 844, mobile=True, reduced=True); q.open('data=lived&now=2026-12-26T08:10', settle=1.4); q.click('.b.main'); q.wait(.6); q.js('SKIP(120000)'); q.click('[data-a=did]'); q.wait(1); c.ok('You won today' in q.text('#hero') and q.js('document.querySelector("#sparks").hidden'), 'less motion: straight to the result, no sparks', q.text('#hero')[:60]); c.page(q, 'less motion')
    k = b.page(1280, 800); k.open('data=lived&now=2026-12-26T08:10', settle=1.4); n = 0
    while n < 12 and not k.js('document.activeElement && document.activeElement.matches(".b.main")'): k.key('Tab'); n += 1
    c.ok(n <= 5, f'keyboard: {n} tabs to the start button'); k.shot('keys'); k.key('Enter'); k.wait(1.4); c.ok(k.js('document.body.dataset.st') == 'run' and k.js('document.activeElement.id') == 'h1', 'keyboard: starts, and focus lands on the task'); k.js('SKIP(301000)'); k.wait(until='UI.sheet==="time"'); k.calm().wait(.7); c.ok(k.js('document.activeElement.dataset.a') == 'tmore', 'keyboard: the bell puts focus on keep going', k.js('document.activeElement.outerHTML.slice(0,80)')); k.key('Escape'); k.wait(.3); c.ok(k.js('UI.sheet') == 'time', 'keyboard: Escape cannot lose the session'); k.key('Tab'); k.key('Tab'); k.key('Enter'); k.wait(.5); k.type('Next bit'); k.key('Tab'); 
    while not k.js('document.activeElement.dataset.a === "tstop"') and n < 30: k.key('Tab'); n += 1
    k.key('Enter'); k.wait(1.4); c.ok(k.js('Core.day().blocks.length') == 1 and k.js('Core.day().blocks[0].next') == 'Next bit', 'keyboard: a whole session without a mouse', k.js('Core.day().blocks.map(b=>[b.mins,b.next])')); k.js('ACT.settings()'); k.wait(.4); k.key('Escape'); k.wait(.3); c.ok(k.js('UI.sheet') == '', 'keyboard: Escape closes a pop-up'); c.page(k, 'keyboard')
c.done()
