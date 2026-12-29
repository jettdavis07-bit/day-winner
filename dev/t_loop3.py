"""Typing when a pop-up opens by itself, half a thought when a session ends, a long list at night, and words that sound like danger."""
import sys; sys.path.append('../../dev'); from t_lib import *
c = Check('typed words'); ST = "document.body.dataset.st+'|'+UI.sheet"; LATER = 'Core.S.main.parked.map(x=>x.text)'
def go(p, q): (p.saved() if p.js('!!window.Core') else 0); p.open('data=lived&now=2026-12-26T' + q, settle=.8)
with Browser() as b:
    p = b.page(1024, 768)
    for key in (' ', 'Enter'):
        go(p, '14:00'); p.click('.b.main'); p.wait(.6); p.click('[data-a=note]'); p.wait(.3); p.type('Call Mom'); p.js('SKIP(297000)'); p.key('a'); p.wait(until='UI.sheet==="time"'); p.wait(.15); p.key(key); p.wait(.4); c.ok(p.js(ST) == 'run|time' and p.js('Core.S.main.timer.target') == 300000, 'typing on as the bell goes doesn’t press its button: ' + repr(key), p.js(ST))
        p.wait(1.7); p.key(key); p.wait(.5); c.ok(p.js(ST) == 'run|' and p.js('Core.S.main.timer.target') > 300000, 'a moment later the key works: ' + repr(key), p.js(ST)); c.ok(p.js('(UI.$("#parkit")||{}).value') == 'Call Mom', 'and their half a thought is still in the box', p.js('(UI.$("#parkit")||{}).value'))
    p.click('[data-a=did]'); p.wait(6.3); c.ok('Call Mom' in p.js(LATER) and p.js('document.body.dataset.st') == 'won', 'finishing puts it in Later', p.js(LATER))
    go(p, '14:00'); p.click('.b.main'); p.wait(1.1); p.click('[data-a=note]'); p.wait(.3); p.type('Call Dad'); p.click('[data-a=pause]'); p.wait(.4); c.ok(p.js(LATER).count('Call Dad') == 1 and p.js('document.body.dataset.st') == 'run', 'so does pressing something else', p.js(LATER)); p.click('[data-a=carry]'); p.wait(.6); p.click('[data-a=note]'); p.wait(.3); p.type('Never mind'); p.key('Escape'); p.wait(.3); c.ok('Never mind' not in p.js(LATER) and not p.js('!!UI.$("#parkit")'), 'Escape still throws it away', p.js(LATER))
    # a long list at night
    go(p, '20:30'); p.js('ACT.finish()'); p.wait(.3); p.js('UI.$("#fmind").focus()'); p.type('\n'.join('Errand number %d' % i for i in range(1, 26)) + '\n' + 'long ' * 60 + 'end'); p.js('ACT.fnextstep()'); p.wait(.2); p.js('ACT.closeday()'); p.wait(.9); p.at(300, 300); p.wait(1); l = p.js(LATER); c.ok(sum(x.startswith('Errand') for x in l) == 25 and any(x.endswith('long end') for x in l), 'every line on their mind is kept, however many', len(l))
    # danger, everywhere these pop-ups take words
    BAD = 'I want to kill myself'; KEPT = 'JSON.stringify(Core.whole()).includes("kill myself")'
    for name, steps in (('something new', "ACT.swap()|#pnew|key"), ('something else you did', "ACT.finish()|#also|key"), ('tomorrow’s one thing', "ACT.finish(); ACT.fnextstep()|#fother|ACT.closeday()"), ('next time', "ACT.finish(); UI.args.how='part'; UI.draw()|#fnext|ACT.fnextstep()"), ('another day', "UI.open('day',{k:'2026-12-27'})|#dadd|key"), ('a smaller piece', "ACT.shrink()|#piece|ACT.shrinkto()")):
        a, sel, z = steps.split('|'); go(p, '20:30'); p.js(a); p.wait(.35); p.js('UI.$("%s").focus()' % sel); p.type(BAD); p.key('Enter') if z == 'key' else p.js(z); p.wait(.4); c.ok(p.js('UI.sheet') == 'safe' and not p.js(KEPT), 'the safe screen comes first: ' + name, [p.js(ST), p.js(KEPT)]); p.js('ACT.unsafe()'); p.wait(.4); c.ok(p.js('UI.sheet') != 'safe', 'and lets them carry on: ' + name, p.js(ST)); p.js('UI.close()')
    c.page(p, 'typed')
c.done()
