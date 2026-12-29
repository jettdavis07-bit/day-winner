"""A short window, or a phone on its side: while a session runs, is the main button on the screen without scrolling, and do the words stay clear of the settings button?
python dev/t_short.py            every short size          python dev/t_short.py 844x390 pics=tag     one size, with pictures"""
from t_floors import *
args = [a for a in sys.argv[1:] if '=' not in a]; opt = dict(a.split('=') for a in sys.argv[1:] if '=' in a); c = Check('short windows')
SIZES = [size(a) for a in args] or [(844, 390), (667, 375), (640, 360), (932, 430), (1280, 500), (640, 400), (1024, 540)]
SEE = '''(() => { const r = e => { const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)]; }, hit = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
  const main = document.querySelector('#hero .do .b.main'), gear = r(document.querySelector('.bar [data-a=settings]')), words = [...document.querySelectorAll('#hero .top > *')].flatMap(e => { const g = document.createRange(); g.selectNodeContents(e); return [...g.getClientRects()].map(q => [q.left, q.top, q.right, q.bottom]); });
  return { y: scrollY, h: innerHeight, main: main ? r(main) : null, under: words.filter(q => hit(q, gear)).length, row: [...document.querySelectorAll('#hero .do .b')].map(e => r(e)[3]) }; })()'''
shots = []
with Browser() as b:
    for w, h in SIZES:
        p = b.page(w, h, mobile=w < 700)
        for name, do in (('working', lambda: (p.click('.b.main'), p.wait(1.5))), ('paused', lambda: (p.js('ACT.pause()'), p.wait(.6))), ('on a break', lambda: (p.js('ACT.carry(); App.rest(5)'), p.wait(1.5)))):
            if name == 'working': p.open(DAY, settle=.9)
            do(); s = p.js(SEE); where = f'{w}x{h} {name}'
            c.ok(s['main'] and s['y'] == 0 and s['main'][1] >= 0 and s['main'][3] <= s['h'], where + ': the main button is on the screen', s)
            c.ok(not s['under'], where + ': no words under the settings button', s)
            if opt.get('pics'): n = f'sh_{opt["pics"]}_{w}x{h}_{name.replace(" ", "")}'; p.shot(n); shots.append(n)
        c.page(p, f'{w}x{h}'); p.close()
    if shots: b.montage('sh_' + opt['pics'], shots, float(opt.get('scale', .5)))
    # With motion reduced every style change takes .01 ms, and the picture is fitted to the words straight after the change. Fitting it again must find nothing to move.
    V = '(()=>{const g=k=>parseFloat(document.documentElement.style.getPropertyValue(k))||0;return [g("--hero"),g("--tilt"),g("--words"),+(App.view().state.lift||0).toFixed(3)]})()'
    def fit(p, where): p.wait(1.2); a = p.js(V); p.js('App.fit()'); p.wait(1.2); z = p.js(V); c.ok(all(abs(x - y) <= (.02 if i == 3 else 2) for i, (x, y) in enumerate(zip(a, z))), where + ': fitting the picture again moves nothing', [a, z])
    for w, h in SIZES[:3] if not args else SIZES:
        p = b.page(w, h, mobile=w < 700, reduced=True); p.open(DAY, settle=.9); p.click('.b.main'); p.wait(1); fit(p, f'{w}x{h} calm, working'); p.js('ACT.pause()'); fit(p, f'{w}x{h} calm, paused'); p.js('ACT.carry(); SKIP(120000)'); p.wait(.4)
        p.click('[data-a=did]'); p.wait(1); p.wait(until='!document.body.classList.contains("moment")', timeout=12); fit(p, f'{w}x{h} calm, won'); p.close()
c.done()
