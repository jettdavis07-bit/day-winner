from t_lib import *
c = Check('working, whole session')
mins = 'Core.day().blocks.map(b=>[b.title.slice(0,12),b.mins,b.status])'
with Browser() as b:
    p = b.page(390, 844, mobile=True)
    # a whole session: pause, carry on, bell, more, finish
    p.open('data=lived&now=2026-12-26T08:10', settle=1); p.click('.b.main'); p.wait(1.4); p.js('SKIP(120000)'); p.wait(.2); p.click('[data-a=pause]'); p.js('SKIP(3600000)'); p.wait(.3); c.ok('Paused' in p.text('#hero'), 'paused', p.text('#hero')[:60]); p.click('[data-a=carry]'); p.js('SKIP(181000)'); p.wait(until='UI.sheet==="time"'); c.ok('5 min' in p.text('#sheet') or 'Five minutes' in p.text('#sheet'), 'bell after five minutes of work, not counting the pause', p.text('#sheet')[:80])
    p.wait(.7); p.click('[data-a=tmore]'); p.wait(1.4); c.ok(p.js('UI.sheet') == '' and p.text('#clock').startswith('10'), 'ten more', p.text('#clock')); p.js('SKIP(200000)'); p.wait(.3); p.click('[data-a=did]'); p.wait(7); B = p.js(mins); c.ok(len(B) == 1 and B[0][1] in (8, 9) and B[0][2] == 'done', 'one session of 8 to 9 minutes, done', B); c.ok('You won today' in p.text('#hero'), 'won', p.text('#hero')[:80])
    # a small thing afterwards doesn't replay the win
    p.js('document.querySelector("#today .t:not(.ok) .tick").click()'); p.wait(.5); c.ok(not p.js('document.body.classList.contains("moment")'), 'ticking a small thing after winning is quiet')
    c.page(p, 'session'); 
c.done()
