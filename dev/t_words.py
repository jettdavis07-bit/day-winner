"""Words people see: nothing says “have to”, a loud instant answer keeps to 45 words, and “and then” starts a new item in a dump."""
from t_lib import *
c = Check('Ray words')
with Browser() as b:
    p = b.page(390, 844, mobile=True)

    p.open('data=lived&now=2026-12-26T08:10&dbwait=20000', settle=.3)
    p.wait(10.6)
    hero = p.text('#hero') or ''
    c.ok('slow to open' in hero, 'the slow-open line is showing', hero[:180])
    c.ok('have to' not in hero.lower(), 'slow open does not say “have to”', hero[:220])
    c.page(p, 'slow')

    p.open('data=lived&now=2026-12-26T20:10', settle=1)
    p.js('ACT.finish()'); p.wait(.4)
    ph = p.js('UI.$("#fmind") && UI.$("#fmind").placeholder') or ''
    c.ok(ph and 'have to' not in ph.lower(), 'the evening mind placeholder does not say “have to”', ph)
    c.page(p, 'finish')

    p.open('data=lived&now=2026-12-26T09:40', settle=1)
    n = p.js('Core.S.main.set.tone = "hype"; Ray.quick("big", Core.pick()).text.split(/\\s+/).filter(Boolean).length')
    text = p.js('Core.S.main.set.tone = "hype"; Ray.quick("big", Core.pick()).text')
    c.ok(n <= 45, 'a loud “too big” answer stays within 45 words', {'n': n, 'text': text})
    c.page(p, 'hype')

    p.open('data=lived&now=2026-12-26T09:40&claude=db', settle=1)
    bits = p.js('Ray.split("email Sam\\nbuy milk; call the bank, and then laundry")')
    c.ok(bits == ['Email Sam', 'Buy milk', 'Call the bank', 'Laundry'] or (bits[-1] == 'Laundry' and 'Then laundry' not in bits), '“, and then” starts a new item without a leftover Then', bits)
c.done()
