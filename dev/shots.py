"""python dev/shots.py name 390x844 "query" ["js to run before the picture"]   One picture of the page itself (phones under 700 wide)."""
import sys; sys.path.insert(0, 'dev'); from cdp import Browser
name, size, q = sys.argv[1:4]; w, h = map(int, size.split('x'))
with Browser() as b:
    p = b.page(w, h, mobile=w < 700); p.open(q, settle=1.6)
    for js in sys.argv[4:]:
        if js.startswith('@'): p.click(js[1:]); p.wait(1)
        elif js.replace('.', '', 1).isdigit(): p.wait(float(js))
        else: p.js(js); p.wait(.8)
    p.shot(name); print(name, 'wide' if p.js('document.documentElement.scrollWidth > innerWidth') else 'fits', p.errors[:3])
