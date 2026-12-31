"""By keyboard, can you see focus on the heading a pop-up or a start lands on? And what does a screen reader hear in Ray’s chat?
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
    p.js('UI.close(true); ACT.stuck()'); p.wait(.4); p.click('#sheet [data-a=wall][data-x=big]'); p.wait(until='document.querySelectorAll("#talk .msg.ray:not(.live)").length >= 2'); p.wait(.3)
    said = p.js('[...document.querySelectorAll("#talk .msg")].map(m => [m.classList.contains("ray"), m.textContent.slice(0, 12)])'); c.ok(len(said) >= 2 and all(t.startswith('Ray said: ' if ray else 'You said: ') for ray, t in said), 'a screen reader hears who said each line', said)
    roles = [(n.get('role') or {}).get('value') for n in p.do('Accessibility.getFullAXTree')['nodes'] if not n.get('ignored')]; c.ok('dialog' in roles and not {'banner', 'contentinfo'} & set(roles), 'a pop-up’s top and bottom aren’t announced as the page’s own', sorted(set(filter(None, roles))))
    c.page(p, 'heads')
c.done()
