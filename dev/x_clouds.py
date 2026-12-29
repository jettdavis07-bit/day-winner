"""Delay full shader readiness for a second on first visits. Run after harness.py --example."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from cdp import Browser

dev = Path(__file__).resolve().parent
scene = (dev.parent / 'app/scene.js').read_text(encoding='utf8')
# Instrument only the temporary page. Leave the quick sky and land alone.
scene = scene.replace('function done(pr) {', '''function done(pr) {
      if (pr.name.startsWith("main:") && staged && (!shown || performance.now() - since < 1000)) return false;''')
scene = scene.replace("put(pr, 'RICH', extras);", """
      if (!target && shown) (window.framesSeen ||= []).push([
        Math.round(since), Math.round(performance.now() - since), extras, !!anim, !!mainFor(place).u
      ]);
      put(pr, 'RICH', extras);""")
html = (dev / 'harness.html').read_text(encoding='utf8')
results = []
with TemporaryDirectory(dir=dev) as tmp, Browser(alone=True) as browser:
    page = Path(tmp) / 'harness.html'
    page.write_text(html.replace('../app/', '../../app/').replace(
        '<script src="scene.js"></script>', '<script>' + scene + '</script>'), encoding='utf8')
    print('first view (navigation), ready, first positive, full (ms from first view), largest step')
    for _ in range(4):
        p = browser.page(1280, 800)
        try:
            p.open('data=lived&now=2026-12-29T08:10', page=str(page))
            p.wait(until='window.framesSeen?.at(-1)[2] === 1 && framesSeen.at(-1)[1] >= 1000', timeout=8)
            frames = p.js('framesSeen')
            ready = next(f for f in frames if f[4])
            start = next(f for f in frames if f[2] > 0)
            steps = [b[2] - a[2] for a, b in zip(frames, frames[1:])]
            print(start[0], ready[1], start[1], frames[-1][1], round(max(steps), 3), flush=True)
            assert p.js('SCENE.gpu'), p.logs
            assert ready[1] >= 1000 and ready[3] and not p.errors, p.errors
            results.append(start[3] and start[1] - ready[1] < 250 and min(steps) >= 0 and max(steps) < .2)
        finally:
            p.close()
if '--measure' not in sys.argv:
    assert all(results), 'Expected a gradual fade starting during sunrise'
