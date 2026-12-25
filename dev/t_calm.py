from t_lib import *
c = Check('no 3D')
with Browser() as b:
    p = b.page(1024, 768); p.open('data=lived&now=2026-12-26T08:10&nogl=1', settle=1.2); p.shot('nogl1'); p.click('.b.main'); p.wait(1.3); p.js('SKIP(120000)'); p.click('[data-a=did]'); p.wait(6); c.ok('You won today' in p.text('#hero'), 'no 3D: the win still works', p.text('#hero')[:80]); p.js('ACT.suns()'); p.wait(.3); p.js('ACT.share()'); p.wait(1.5); c.ok(p.js('!!document.querySelector("#card-pic img")'), 'no 3D: the picture is still made'); p.js('UI.close(); ACT.finish()'); p.wait(.4); p.js('ACT.fnextstep()'); p.wait(.3); p.click('.ft [data-a=closeday]'); p.wait(6); c.ok(p.js('!!Core.day().closed') and 'Tomorrow' in p.text('#hero'), 'no 3D: the day closes'); p.shot('nogl2'); c.page(p, 'no 3D')
c.done()
