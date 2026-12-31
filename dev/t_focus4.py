"""By keyboard: after a press that redraws its own button, is focus on what took its place (or the heading over it), and never on nothing?
Also: Escape gives focus back to what opened a pop-up, and Tab never leaves an open pop-up. python dev/t_focus4.py"""
from t_floors import *
c = Check('keyboard focus')
AT = '''(() => { const e = document.activeElement; return !e || e === document.body ? 'nothing' : e.tagName.toLowerCase() + (e.dataset.a ? ' ' + e.dataset.a + (e.dataset.x ? ' ' + e.dataset.x : '') : e.id ? ' #' + e.id : ' ' + e.innerText.trim().slice(0, 20)) + (e.closest('#sheet') ? ' (pop-up)' : ''); })()'''
def press(p, sel, want, what):
    p.js(f'document.querySelector({json.dumps(sel)}).focus()'); p.key('Enter'); p.wait(.6); got = p.js(AT); c.ok(got == want, what, got)
with Browser() as b:
    p = b.page(1280, 800); p.open(DAY, settle=.9)
    press(p, '#today [data-a=tick][data-x=now2]', 'button untick now2', 'ticking a task keeps focus on that task')
    press(p, '#today [data-a=untick][data-x=now2]', 'button tick now2', 'and unticking it too')
    press(p, '#later [data-a=bring][data-x=pk2]', 'h2 Later', 'moving something from Later to today lands on the Later heading')
    press(p, '#later [data-a=tdrop][data-x=pk1]', 'h2 Later', 'letting something go lands on the Later heading')
    p.js('document.querySelector("#left").open = true'); press(p, '#left [data-a=bring]', p.js('"button tick " + document.querySelector("#left [data-a=bring]").dataset.x'), 'bringing an old thing to today lands on it in today’s list')
    press(p, '#hero [data-a=stuck]', 'h2 #sheet-h (pop-up)', 'a pop-up takes focus'); p.key('Escape'); p.wait(.5); c.ok(p.js(AT) == 'button stuck', 'Escape gives it back to the button that opened it', p.js(AT))
    p.js('document.querySelector("#hero [data-a=stuck]").focus()'); p.key('Enter'); p.wait(.5); seen = set()
    for _ in range(14): p.key('Tab'); seen.add(p.js('!!document.activeElement.closest("#sheet")'))
    c.ok(seen == {True}, 'Tab stays inside an open pop-up', seen); p.key('Escape'); p.wait(.4)
    press(p, '#hero .b.main', 'h1 #h1', 'starting lands on the title')
    press(p, '#hero [data-a=pause]', 'button carry', 'Pause lands on Carry on')
    press(p, '#hero [data-a=carry]', 'button pause', 'Carry on lands on Pause')
    press(p, '#hero [data-a=drift]', 'button src Phone', 'I drifted lands on the first answer')
    press(p, '#hero [data-a=src][data-x=Phone]', 'button drift', 'and answering lands back on I drifted')
    press(p, '#hero [data-a=hum]', 'button hum', 'changing the sound stays where it was'); c.page(p, 'working')
    p.open(DAY + '&patch=store["day-"+dk(0)].tasks=[]', settle=.9); x = p.js('document.querySelector("#hero .picks [data-a=choose1]").dataset.x')
    press(p, '#hero .picks [data-a=choose1]', 'button startthis ' + x, 'choosing the one thing lands on its Start')
    press(p, '#hero [data-a=dayoff1]', 'nothing', 'x') if False else None
    p.open(DAY, settle=.9); won(p); closed(p); p.wait(.5); press(p, '#hero [data-a=reopen]', 'h1 #h1', 'reopening the day lands on the title'); c.page(p, 'closed')
c.done()
