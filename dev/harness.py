"""Builds dev/harness.html: the real page with a pretend claude.ai around it. Never published.

python dev/harness.py             use the made-up days in dev/example.js, or dev/fixture.js if you have one
python dev/harness.py --example   use the made-up days even if you have your own
python dev/harness.py saved.txt   make dev/fixture.js from saved days, one JSON document per line. Private: git ignores it.
"""
import io, json, sys, os
here = os.path.dirname(os.path.abspath(__file__))
src = io.open(os.path.join(here, '..', 'app', 'index.html'), encoding='utf-8').read()
args = [a for a in sys.argv[1:] if a != '--example']
if args:
    docs = {}
    for line in io.open(args[0], encoding='utf-8'):
        line = line.strip()
        i = line.find('{"')
        if i < 0: continue
        try: o = json.loads(line[i:])
        except Exception:
            o = None
            for j in [k for k in range(len(line)) if line.startswith('{"', k)]:
                try: o = json.loads(line[j:]); break
                except Exception: pass
        if o and 'id' in o and 'data' in o: docs[o['id']] = o['data']
    io.open(os.path.join(here, 'fixture.js'), 'w', encoding='utf-8').write('window.FIXTURE = ' + json.dumps(docs, ensure_ascii=False) + ';\n')
    print('docs', sorted(docs))
mine = '--example' not in sys.argv and os.path.exists(os.path.join(here, 'fixture.js'))
mock = '<script src="../dev/%s.js"></script>\n<script src="../dev/mock.js"></script>\n' % ('fixture' if mine else 'example')
out = src.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="../app/">', 1).replace('<script src="scene.js"></script>', mock + '<script src="scene.js"></script>', 1)
assert out != src
io.open(os.path.join(here, 'harness.html'), 'w', encoding='utf-8').write(out)
print('harness ok, with ' + ('your own saved days' if mine else 'the made-up days'))
