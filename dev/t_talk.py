"""Ray answers: two quick questions, stop before any words, a reply that is only a button, one minute."""
from t_lib import *
c = Check('Ray talk')
with Browser() as b:
    p = b.page(390, 844, mobile=True)

    p.open('data=lived&now=2026-12-26T09:40&slow=800', settle=1)
    p.js('ACT.stuck()'); p.wait(.3)
    p.js('Sheets.talk("first question about starting")'); p.wait(.25)
    p.js('Sheets.talk("second question, I am tired")'); p.wait(2.1)
    msgs = p.js('Core.S.coach.msgs.map(m => [m.who, m.text])')
    you = [i for i, m in enumerate(msgs) if m[0] == 'you']
    answered = you and you[0] + 1 < len(msgs) and msgs[you[0] + 1][0] == 'ray'
    c.ok(answered, 'the first of two quick questions still gets an answer', msgs)
    c.ok(p.js('!!document.querySelector(".acts .b")'), 'and the talk still ends in a button', p.text('#talk')[-180:])
    c.page(p, 'two')

    p.open('data=lived&now=2026-12-26T09:40&slow=80', settle=1)
    p.js('ACT.stuck()'); p.wait(.3)
    p.js('Sheets.talk("hello there")'); p.wait(until='!!document.querySelector("#livemsg")')
    p.js('ACT.hush()'); p.wait(1.3)
    ray = p.js('Core.S.coach.msgs.filter(m => m.who === "ray").map(m => m.text)')
    c.ok(ray and p.js('!!document.querySelector(".acts .b")') and not p.js('document.querySelector("#livemsg")'), 'stop before any words still leaves an answer and a button', {'ray': ray, 'talk': p.text('#talk')})
    c.page(p, 'hush')

    p.open('data=lived&now=2026-12-26T09:40&slow=50&reply=' + '[[go 5 | Open the page]]', settle=1)
    p.js('ACT.stuck()'); p.wait(.3)
    p.js('Sheets.talk("help")'); p.wait(1.1)
    t = p.text('#talk') or ''
    c.ok('didn’t come through' not in t and 'didn\'t come through' not in t, 'a reply that is only a button is not treated as a failure', t[-220:])
    labels = p.js('[...document.querySelectorAll(".acts .b span")].map(n => n.textContent)')
    c.ok(labels and 'Start 5 minutes' in labels, 'and the button is the one in the reply', labels)
    c.ok('Open the page' in t or 'open the page' in t, 'the first move is shown', t[-220:])
    c.page(p, 'onlybtn')

    p.open('data=lived&now=2026-12-26T09:40&slow=50&reply=One minute.\n[[go 1 | Open it]]', settle=1)
    p.js('ACT.stuck()'); p.wait(.3); p.js('Sheets.talk("help")'); p.wait(1)
    labels = p.js('[...document.querySelectorAll(".acts .b span")].map(n => n.textContent)')
    c.ok(labels and 'Start 1 minutes' not in labels, 'a one-minute start is not labelled “1 minutes”', labels)
    c.page(p, 'go1')
c.done()
