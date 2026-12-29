"""Does the darkening behind the words reach as far as the words do, in every state? --words is where layout() thinks the words end. python dev/x_words.py 844x390"""
from x_lib import *
w, h = size(sys.argv[1]); c = Check('darkening follows the words ' + sys.argv[1])
SEE = '(()=>{const t=document.querySelector(".top");return [parseFloat(document.documentElement.style.getPropertyValue("--words"))||0, t.offsetTop+t.offsetHeight, document.body.dataset.st, +(App.view().state.lift||0).toFixed(3)]})()'
def look(p, where): v = p.js(SEE); c.ok(abs(v[0] - v[1]) <= 2, where, v)
with Browser() as b:
    p = b.page(w, h, mobile=w < 700, reduced=True); p.open(DAY, settle=1); look(p, 'before starting'); p.click('.b.main'); p.wait(1.3); look(p, 'working'); p.js('SKIP(120000)'); p.wait(.4)
    p.click('[data-a=did]'); p.wait(1); p.wait(until='!document.body.classList.contains("moment")', timeout=12); p.wait(1.2); look(p, 'won'); p.later('2026-12-29T21:40'); p.wait(1.5); p.js('UI.close(true)'); p.wait(.6); look(p, 'won, evening')
    closed(p); p.wait(.8); look(p, 'closed'); c.page(p, 'words')
c.done()
