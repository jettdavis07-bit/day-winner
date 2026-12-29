"""python dev/x_probe.py 390x844 "query" "js" ...   Runs page code and prints what it gives. '@sel' clicks, a number waits, 'shot:name' takes a picture."""
import sys, json; sys.path.insert(0, 'dev'); from cdp import Browser
w, h = map(int, sys.argv[1].split('x'))
with Browser() as b:
    p = b.page(w, h, mobile=w < 700); p.open(sys.argv[2], settle=.9)
    for js in sys.argv[3:]:
        if js.startswith('@'): p.click(js[1:]); p.wait(.6)
        elif js.replace('.', '', 1).isdigit(): p.wait(float(js))
        elif js.startswith('shot:'): print(p.shot(js[5:]))
        else: print(json.dumps(p.js(js), ensure_ascii=False)[:3000])
    if p.errors: print('ERRORS', p.errors[:3])
