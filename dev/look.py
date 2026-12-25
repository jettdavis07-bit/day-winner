"""python dev/look.py out "place=lake&T=.24,1&date=2026-12-26&w=960&h=540&cols=2" ...   Pictures of the landscape alone, one file per query (out, out2, ...)."""
import sys; sys.path.insert(0, 'dev'); from cdp import Browser
out = sys.argv[1]
with Browser() as b:
    for n, q in enumerate(sys.argv[2:]):
        kv = dict(x.split('=', 1) for x in q.split('&')); w, h, c = int(kv.get('w', 640)), int(kv.get('h', 300)), int(kv.get('cols', 2)); k = len(kv.get('T', '1').split(',')) * len(kv.get('place', 'lake').split(',')) * len(kv.get('date', 'x').split(','))
        p = b.page((w + 8) * c + 8, (h + 8) * -(-k // c) + 8); p.open(q, page='scene.html'); p.wait(until='document.querySelectorAll("figure").length==%d' % k, timeout=60); p.wait(.3); p.shot(out + (str(n + 1) if n else '')); print(p.errors[:2], [l for l in p.logs if 'compile' in l]); p.close()
