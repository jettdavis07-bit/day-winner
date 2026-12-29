"""Walks every state or every pop-up at one window size and lists whatever breaks a hard floor. A survey, not a pass-or-fail test.
python dev/x_survey.py 390x844 states [name ...]     python dev/x_survey.py 390x844 pops [name ...]     add zoom=2, text=2 (the browser's own text size doubled) or shots=1"""
from x_lib import *
args = [a for a in sys.argv[1:] if '=' not in a]; opt = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
(w, h), part, only = size(args[0]), args[1], args[2:]; zoom = float(opt.get('zoom', 1)); text = float(opt.get('text', 1)); tag = f'{w}x{h}' + (f'z{zoom:g}' if zoom != 1 else '') + (f't{text:g}' if text != 1 else ''); shots = []
def big(p):
    if text != 1: p.js(f'document.documentElement.style.fontSize = "{text * 100:g}%"; dispatchEvent(new Event("resize"))'); p.wait(.5)
def look(p, name):
    found = audit(p); print(f'{tag} {name}:', 'clean' if not found else ''); [print('   ', *f) for f in found]
    if p.errors: print('    PAGE ERRORS', p.errors[:2]); p.errors.clear()
    if opt.get('shots'): p.shot(f's_{tag}_{name}'); shots.append(f's_{tag}_{name}')
with Browser() as b:
    p = b.page(w, h, mobile=w < 700, zoom=zoom)
    if part == 'states':
        for name, (q, do) in STATES.items():
            if only and name not in only: continue
            p.open(q, settle=.9); big(p)
            if do: do(p)
            look(p, name)
            if name in ('ready', 'won', 'closed', 'welcome', 'off') and not only: p.js('scrollTo(0, document.body.scrollHeight)'); p.wait(.3); look(p, name + '-cards')
    else:
        p.open(DAY, settle=.9); big(p)
        for name, js in POPS.items():
            if only and name not in only: continue
            p.js('UI.close(true)'); p.js(js); p.wait(.9 if name in ('coach2', 'share') else .45); look(p, name)
        if not only or set(only) & set(RUNPOPS):
            p.js('UI.close(true)'); p.open(DAY + '&patch=store.main.set.lock="soft"', settle=.9); big(p); p.click('.b.main'); p.wait(1); p.js('ACT.quit()'); p.wait(.5); look(p, 'wait'); p.js('UI.close(true)')
            p.js('SKIP(301000)'); p.wait(until='UI.sheet==="time"', timeout=6); p.wait(.5); look(p, 'time'); p.js('ACT.tnote()'); p.wait(.4); look(p, 'timenote'); p.js('UI.close(true)')
            p.open(DAY, settle=.9); big(p); p.js('App.rest(5)'); p.wait(.4); p.js('SKIP(301000)'); p.wait(until='UI.sheet==="rested"', timeout=6); p.wait(.5); look(p, 'rested')
    if shots: b.montage(f'm_{tag}_{part}', shots, float(opt.get('scale', .5)))
