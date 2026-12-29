from t_lib import *
c = Check('evening')
ONCE = '(()=>{const n={}; const add=(id,w)=>{(n[id]=n[id]||[]).push(w)}; for(const k in Core.S.days) Core.S.days[k].tasks.filter(t=>!t.gone).forEach(t=>add(t.id,k)); Core.S.main.parked.forEach(p=>add(p.id,"later")); const twice=Object.entries(n).filter(x=>x[1].length>1), bigs=Object.entries(Core.S.days).filter(([k,d])=>d.tasks.filter(t=>t.big&&!t.gone).length>1).map(x=>x[0]); return [twice,bigs]})()'
with Browser() as b:
    p = b.page(390, 844, mobile=True); p.open('data=lived&now=2026-12-26T18:58:30', settle=5.2); c.ok(p.js('UI.sheet') == '', 'nothing pops up before the evening')
    p.js('SKIP(100000)'); p.wait(until='UI.sheet==="nudge"', timeout=4); p.shot('e_nudge'); p.wait(.6); p.click('[data-a=notyet]'); p.js('SKIP(1200000)'); p.wait(1.5); c.ok(p.js('UI.sheet') == '', 'not yet is respected')
    p.later('2026-12-26T22:45'); p.wait(until='UI.sheet==="nudge"', timeout=4); p.calm().wait(.6); c.ok(True, 'asks once more, late'); p.click('#sheet [data-a=finish]'); p.wait(.6)
    p.click('[data-a=fhow][data-x=part]'); p.wait(.3); p.js('UI.$("#fnext").focus()'); p.type('Open the outline at heading three'); p.shot('e_1'); p.click('[data-a=fnextstep]'); p.wait(.4); p.shot('e_2'); pick = p.js('Core.find(UI.args.pick).t.title'); p.click('[data-a=fcue][data-x=coffee]'); p.wait(.2); p.shot('e_2b')
    p.click('.hold'); p.wait(.4); c.ok(p.js('UI.sheet') == 'finish', 'a quick tap on hold does not close it'); p.click('.hold', hold=1.25); p.wait(1.2); c.ok(p.js('document.body.classList.contains("moment")'), 'holding starts the sunset'); p.wait(6); p.shot('e_closed')
    c.ok(p.js('!!Core.day().closed') and p.js('Core.day("2026-12-27").tasks.some(t=>t.big)'), 'closed, and tomorrow has its one thing'); c.ok(p.js(ONCE) == [[], []], 'every task is in exactly one place, one big a day', p.js(ONCE)); c.ok(p.js('Core.leftovers().length') == 0, 'nothing left behind')
    first = p.js('Core.pick("2026-12-27").title'); c.ok(first == pick, 'tomorrow is what was chosen', [first, pick]); w = p.js('MOCK.store["day-2026-12-26"].closed'); c.ok(bool(w), 'saved')
    p.later('2026-12-27T07:40'); p.wait(2.5); t = p.text('#hero'); c.ok(first in t and 'coffee' in t, 'the morning leads with it and the cue', t[:200]); p.shot('e_morning'); c.page(p, 'evening')
c.done(); 
