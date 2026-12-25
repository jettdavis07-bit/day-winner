"""Opening and closing a pop-up must not move the page behind it, and it must stay where it was scrolled to. python dev/t_jump.py [WxH]
Found on the live page: the scrollbar went away with every pop-up and everything slid sideways."""
from t_lib import *
w, h = map(int, (sys.argv[1] if len(sys.argv) > 1 else '1280x631').split('x')); c = Check(f'no jump {w}x{h}')
WHERE = '''[...document.querySelectorAll('.top, h1, .act .b, #today, #ray, #suns, #scene')].map(n => { const r = n.getBoundingClientRect(); return [n.id || n.tagName, Math.round(r.left), Math.round(r.top), Math.round(r.width)] })'''
with Browser() as b:
    p = b.page(w, h, mobile=w < 700); p.open('data=lived&now=2026-12-26T09:10', settle=2)
    bar = p.js('innerWidth - document.documentElement.clientWidth'); print('   scrollbar', bar, 'px')
    for y in (0, 180):
        p.js(f'scrollTo(0, {y})'); p.wait(.3); was = p.js(WHERE)
        for name in ('settings', 'coach', 'suns', 'finish'):
            p.js({'coach': 'ACT.stuck()', 'finish': 'ACT.finish()'}.get(name, f'UI.open("{name}")')); p.wait(.6); on = p.js(WHERE); p.js('UI.close(true)'); p.wait(.4); off = p.js(WHERE)
            c.ok(on == was, f'{name} opens over a still page, scrolled {y}', [(a, z) for a, z in zip(was, on) if a != z][:3]); c.ok(off == was, f'{name} closes and nothing moved', [(a, z) for a, z in zip(was, off) if a != z][:3])
    c.page(p, 'jump')
c.done()
