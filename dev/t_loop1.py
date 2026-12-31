"""The rest of something made smaller, locks that hold, the reason that went with the last answer, late winders-down, and minutes that add up."""
import sys; sys.path.append('../../dev'); from t_lib import *
import cdp; _open = cdp.Page.open
def tidy(p, *a, **k):      # what one part of the test left unsaved must not turn up in the next
    if p.js('!!window.Core'): p.saved()
    return _open(p, *a, **k)
cdp.Page.open = tidy
c = Check('the rest of it'); ST = "document.body.dataset.st+'|'+UI.sheet"
WHERE = '''(t => Object.entries(Core.S.days).flatMap(([k,d])=>d.tasks.filter(x=>x.title===t&&!x.done&&!x.gone).map(x=>[k,x.big,x.proj,x.note,x.due])).concat(Core.S.main.parked.filter(x=>x.text===t).map(x=>["later",(x.task||{}).proj,(x.task||{}).note,(x.task||{}).due])))("Write the capstone essay")'''
def shut(p): p.js('ACT.closeday()'); p.wait(.9); p.at(200, 300); p.wait(1.1)
CUT = 'Core.find("now1").t.title="Write the capstone essay"; const q=Core.addProject("History"); Core.assign("now1", q.id); Core.find("now1").t.note="page 4"; App.shrink(Core.pick(),"Write the intro",15); window.Q=q.id;'
with Browser() as b:
    p = b.page(390, 844, mobile=True)
    # the piece gets finished in the evening pop-up
    p.open('data=lived&now=2026-12-26T19:30', settle=.8); p.js(CUT + 'ACT.finish()'); p.wait(.3); p.click('[data-a=fhow][data-x=done]'); p.wait(.2); c.ok('Write the capstone essay' in p.text('#pane'), 'the rest is among what’s still open', p.text('#pane')[-420:]); p.js('ACT.fnextstep()'); p.wait(.3); o = p.js('[...document.querySelectorAll("#pane .opt b")].map(x=>x.textContent)'); c.ok(o[0] == 'Write the capstone essay' and len(o) == len(set(o)), 'and first in line for tomorrow', o); shut(p)
    r = p.js(WHERE); c.ok(len(r) == 1 and r[0][0] == '2026-12-27' and r[0][2] == p.js('Q') and r[0][3] == 'page 4', 'closing the day keeps the rest, in one place, with its project and note', r); c.ok(p.js('Core.day().result') == 'won', 'and the piece still wins the day', p.js('Core.day().result'))
    # nobody said where it goes: the next day still knows
    p.open('data=lived&now=2026-12-26T14:00', settle=.8); p.js(CUT + 'App.complete("now1")'); p.wait(6.2); p.later('2026-12-27T08:00'); p.wait(1.6); c.ok('Write the capstone essay' in p.js('document.querySelector("#left").textContent'), 'left alone, it’s among the things still open the next day', p.js('Core.leftovers().map(x=>x.t.title)')); p.js('document.querySelector("#left").open=true; [...document.querySelectorAll("#left li")].find(l=>/capstone/.test(l.textContent)).querySelector("[data-a=bring]").click()'); p.wait(.5); r = p.js(WHERE); c.ok(len(r) == 1 and r[0][0] == '2026-12-27' and not p.js('Core.leftovers().some(x=>/capstone/.test(x.t.title))'), 'bringing it over makes it today’s, once', r)
    # the buttons right after winning
    for v, at in (('next', '2026-12-27'), ('later', 'later'), ('done', '')):
        p.open('data=lived&now=2026-12-26T14:00&v=' + v, settle=.8); p.js(CUT + 'App.complete("now1")'); p.wait(6.2); p.click('[data-a=restof][data-x$="|%s"]' % v); p.wait(.5); r = p.js(WHERE); c.ok((len(r) == 1 and r[0][0] == at and p.js('Q') in r[0] and any(str(x).startswith('2026-12-28') for x in r[0])) if at else r == [], 'the rest: ' + v, r); c.ok(p.js('Core.remains ? Core.remains(Core.day()).length : 0') == 0, 'settled for good: ' + v)
    c.page(p, 'rest')
c.done()
