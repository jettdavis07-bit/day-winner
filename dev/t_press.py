"""Does Start always work, however soon after opening it's pressed? python dev/t_press.py [WxH]"""
from t_lib import *
w, h = map(int, (sys.argv[1] if len(sys.argv) > 1 else '390x844').split('x')); c = Check('pressing Start ' + f'{w}x{h}')
with Browser() as b:
    p = b.page(w, h, mobile=w < 700); lost = []
    for i in range(14):
        p.open('data=user&now=2026-12-26T08:10&n=%d' % i, settle=.05 + .11 * i)
        p.js('window.CL=[]; for(const t of ["pointerdown","pointerup","click"]) document.addEventListener(t,e=>CL.push([t,Math.round(performance.now()),e.target.outerHTML.slice(0,60)]),true); const R=App.refresh; App.refresh=function(...a){CL.push(["refresh",Math.round(performance.now())]);return R.apply(this,a)}')
        p.wait(until='!!document.querySelector(".b.main")', timeout=8); p.wait(.02 + .07 * i); p.click('.b.main', ready=False); p.wait(1.4)
        if not p.js('!!(Core.S.main.timer && document.body.dataset.st==="run")'): lost.append([i, p.js('CL'), p.js('[document.body.dataset.st, UI.sheet, performance.now()|0, (document.querySelector(".b.main")||{}).textContent, JSON.stringify(Core.S.main.timer).slice(0,90)]')])
    c.ok(not lost, 'every press starts', lost[:3]); print(len(lost), 'of 14 lost')
c.done()
