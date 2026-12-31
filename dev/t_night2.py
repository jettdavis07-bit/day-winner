"""Where the morning and the evening work meet: a day half closed and left open overnight, and Enter on the morning pop-up."""
from t_lib import *
c = Check('morning meets evening')
with Browser() as b:
    p = b.page(1024, 768); p.open('data=lived&now=2026-12-26T21:40', settle=1); p.js('ACT.finish()'); p.wait(.6)
    p.js('UI.$("#fmind").focus()'); p.type('ring the dentist about friday'); p.wait(.3); c.ok(p.js('UI.args.mind') == 'ring the dentist about friday', 'typed', p.js('UI.args.mind'))
    n = p.js('Core.S.main.parked.length'); p.later('2026-12-27T07:40'); p.wait(2.2)
    c.ok(p.js('Core.S.main.parked.some(x => /ring the dentist/i.test(x.text))'), 'what they typed is in Later', p.js('Core.S.main.parked.map(x => x.text)')); c.ok(p.js('Core.S.main.parked.length') == n + 1, 'once', [n, p.js('Core.S.main.parked.length')])
    c.ok(not p.js('!!Core.S.days["2026-12-27"] && !!Core.S.days["2026-12-27"].closed'), 'the new day is open'); c.ok(p.js('UI.sheet') != 'finish', 'last night’s pop-up is gone', p.js('UI.sheet')); c.page(p); p.close()
    for typed in (False, True):
        p = b.page(1024, 768); p.open('data=lived&now=2026-12-27T08:10'); p.calm()      # the hello waits until the page keeps up: the app only minds keys from 5 seconds before it opens to 1.5 seconds after
        if typed: p.js('UI.$("#add").focus()')
        p.js('window.DAY_HUSH = false')
        for _ in range(100):
            if typed: p.key('a')      # still typing when it opens, however long that takes
            if p.js('UI.sheet === "morning"'): break
            p.wait(.06)
        if not typed: p.wait(.9)
        p.key('Enter'); p.wait(.6)
        c.ok((p.js('document.body.dataset.st') == 'run') != typed, 'Enter right after typing is not an answer' if typed else 'Enter starts, seconds after opening', p.js('document.body.dataset.st')); c.page(p); p.close()
c.done()
