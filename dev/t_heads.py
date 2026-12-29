"""By keyboard, can you see focus on the heading a pop-up or a start lands on?
python dev/t_heads.py"""
from t_floors import *
c = Check('heading focus')
RING = '''(() => { const e = document.activeElement; if (!e) return null; const s = getComputedStyle(e); return { tag: e.tagName, id: e.id, text: (e.innerText || '').trim().slice(0, 40), outline: s.outlineStyle, width: parseFloat(s.outlineWidth) || 0, fv: e.matches(':focus-visible') }; })()'''
with Browser() as b:
    p = b.page(1280, 800); p.open(DAY, settle=.9)
    p.js('document.querySelector("[data-a=settings]").focus()'); p.key('Enter'); p.wait(.6)
    r = p.js(RING); c.ok(r and r['id'] == 'sheet-h' and r['fv'] and r['width'] >= 2 and r['outline'] != 'none', 'Settings opens with a visible ring on its title', r)
    p.key('Escape'); p.wait(.4)
    p.js('document.querySelector("#hero .b.main").focus()'); p.key('Enter'); p.wait(.8)
    r = p.js(RING); c.ok(r and r['id'] == 'h1' and r['fv'] and r['width'] >= 2 and r['outline'] != 'none', 'starting by keyboard leaves a visible ring on the title', r)
    p.js('document.querySelector("[data-a=settings]").click()'); p.wait(.5)
    r = p.js(RING); c.ok(r and r['id'] == 'sheet-h', 'a mouse press still lands on the title', r)
    c.page(p, 'heads')
c.done()
