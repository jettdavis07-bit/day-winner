"""python dev/x_keys.py 1280x800 "query" step ...   Walks the page by keyboard and prints where focus is after each step.
Steps: tab[N], back[N] (shift+tab), enter, space, esc, js:<code>, wait:<s>, where (only print). Each line: what has focus, and whether a ring or border shows it."""
import sys, json; sys.path.insert(0, 'dev'); from cdp import Browser
w, h = map(int, sys.argv[1].split('x'))
AT = r'''(() => { const e = document.activeElement; if (!e || e === document.body) return 'NOTHING (body)'; const s = getComputedStyle(e), box = e.closest('label.b, label.sw, .mix, .one, .say-row'), q = box && getComputedStyle(box), i = e.matches('.sw input') ? getComputedStyle(e.nextElementSibling) : null;
  const ring = (s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0) || (q && ((q.outlineStyle !== 'none' && parseFloat(q.outlineWidth) > 0) || /rgb\(255, 196, 77\)/.test(q.borderColor + q.boxShadow))) || (i && i.outlineStyle !== 'none' && parseFloat(i.outlineWidth) > 0);
  const r = e.getBoundingClientRect(), on = r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth;
  return (e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.dataset.a ? '[' + e.dataset.a + (e.dataset.x ? ' ' + e.dataset.x.slice(0, 12) : '') + ']' : '') + ' "' + (e.getAttribute('aria-label') || e.innerText || e.placeholder || '').trim().replace(/\s+/g, ' ').slice(0, 34) + '"') + (ring ? '' : '  NO RING') + (on ? '' : '  OFF SCREEN') + (e.closest('#sheet') ? '  (in pop-up)' : ''); })()'''
with Browser() as b:
    p = b.page(w, h, mobile=False); p.open(sys.argv[2], settle=.9)
    for s in sys.argv[3:]:
        k, _, v = s.partition(':')
        if k.startswith('tab') or k.startswith('back'):
            for _ in range(int(k.lstrip('tabck') or 1)): p.key('Tab', shift=k.startswith('back')); p.wait(.05); print(' ', p.js(AT))
            continue
        if k == 'enter': p.key('Enter')
        elif k == 'space': p.key(' ')
        elif k == 'esc': p.key('Escape')
        elif k == 'js': p.js(v)
        elif k == 'wait': p.wait(float(v)); continue
        elif k == 'type': p.type(v)
        p.wait(.7); print(f'{s[:40]:<12} ->', p.js(AT), '| sheet:', p.js('UI.sheet') or '-', '| st:', p.js('document.body.dataset.st'))
    if p.errors: print('ERRORS', p.errors[:3])
