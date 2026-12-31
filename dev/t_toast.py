"""While the word at the bottom is up, can you still press what it sits on, and Undo? python dev/t_toast.py 390x844"""
from t_floors import *
w, h = size(sys.argv[1]); c = Check('toast lets presses through ' + sys.argv[1])
HITAT = '''(sel => { const e = document.querySelector(sel); if (!e) return 'missing ' + sel; e.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = e.getBoundingClientRect(), t = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return { hit: !!(t && (e.contains(t) || t.contains(e) || (t.closest && t.closest('button') === e))), top: t ? (t.id || t.className || t.tagName) : '', toast: document.querySelector('#toast').classList.contains('on') }; })'''
def under(p, sel, what):
    r = p.js(f'{HITAT}({json.dumps(sel)})'); c.ok(r and r.get('toast') and r.get('hit'), what, r)
with Browser() as b:
    p = b.page(w, h, mobile=w < 700); p.open(DAY, settle=.9)
    p.js('UI.toast("Moved to tomorrow.", {run(){}})'); p.wait(.4)
    under(p, '#today [data-a=task][data-x=now2]', 'a task under the word can still be pressed')
    under(p, '#toast button', 'Undo can still be pressed')
    p.click('#toast button'); p.wait(.3)
    p.js('UI.open("settings")'); p.wait(.4); p.js('UI.toast("Moved to tomorrow.", {run(){}})'); p.wait(.4)
    p.js('document.querySelector("#sheet [data-a=setlen][data-x=\\"25\\"]").scrollIntoView({block:"center"})'); p.wait(.2)
    under(p, '#sheet [data-a=setlen][data-x="25"]', 'a settings chip under the word can still be pressed')
    under(p, '#toast button', 'Undo on a pop-up can still be pressed')
    p.js('scrollTo(0, document.body.scrollHeight)'); p.wait(.2)
    p.js('UI.close(true)'); p.js('UI.toast("Parked in Later.", {run(){}})'); p.wait(.3)
    p.js('document.querySelector("#later-in").scrollIntoView({block:"center"})'); p.wait(.2)
    under(p, '#later-in', 'the Later field can still be pressed with the word up')
    c.page(p, 'toast')
c.done()
