from t_lib import *
c = Check('Ray, when things go wrong')
def ask(p, text): p.js('UI.$("#say").focus()'); p.type(text); p.click('#sheet .send')
with Browser() as b:
    p = b.page(390, 844, mobile=True)
    for code in ('rate_limited', 'refused', 'upstream_error', 'not_granted', 'empty_completion'):
        p.open(f'data=lived&now=2026-12-26T09:40&samplefail={code}&slow=150', settle=.8); p.click('#hero [data-a=stuck]'); p.wait(.4); ask(p, 'I keep scrolling'); p.wait(.9); t = p.text('#talk'); c.ok('short version' in t or 'can’t help' in t, f'{code}: says so and still helps', t[-200:]); c.ok(p.js('!!document.querySelector(".acts .b.go")'), f'{code}: has a button')
    c.page(p, 'errors')
    p.open('data=lived&now=2026-12-26T09:40&claude=db', settle=.8); p.click('#hero [data-a=stuck]'); p.wait(.4); ask(p, 'i am so tired of this'); p.wait(.4); c.ok(p.js('!!document.querySelector(".acts .b")') and 'short list' in p.text('.fine'), 'works without Claude', p.text('#talk')[-160:])
    # stop mid-answer, close mid-answer
    p.open('data=lived&now=2026-12-26T09:40&slow=200&reply=' + 'one two three four five six seven ' * 30, settle=.8); p.click('#hero [data-a=stuck]'); p.wait(.4); ask(p, 'hello'); p.wait(1); p.click('[data-a=hush]'); p.wait(.5); c.ok(p.js('!document.querySelector("#livemsg")') and p.js('!!document.querySelector(".acts .b.go")'), 'stop keeps what was said and offers a button'); ask(p, 'again'); p.wait(.6); p.click('#sheet [data-a=close]'); p.wait(1.5); n = p.js('Core.S.coach.msgs.filter(m=>m.who==="ray").length'); p.click('#hero [data-a=stuck]'); p.wait(.4); c.ok(p.js('!document.querySelector("#livemsg")'), 'closing mid-answer leaves nothing hanging', n); c.page(p, 'stop')
    # nothing Claude or a task says can run as code
    evil = '<img src=x onerror=window.PWNED=1><script>window.PWNED=1</script> **bold** [[go 5 | <img src=x onerror=window.PWNED=1>]]'
    p.open('data=lived&now=2026-12-26T09:40&slow=100&reply=' + evil + '&patch=store["day-"+dk(0)].tasks.forEach(t=>{t.title="<img src=x onerror=window.PWNED=1>"+t.title;t.first="<b onmouseover=1>x</b>";t.links=["javascript:alert(1)","https://ok.example/"];t.due="2026-12-26T\\"><img src=x onerror=window.PWNED=1>"})', settle=1)
    p.click('#hero [data-a=stuck]'); p.wait(.4); ask(p, evil); p.wait(1.6); p.click('#sheet [data-a=close]'); p.wait(.3); p.click('#today [data-a=task]'); p.wait(.4); c.ok(p.js('window.PWNED') is None and p.js('document.querySelectorAll("#hero img,#talk img,#today img,#sheet img").length') == 0, 'text stays text'); c.ok(p.js('[...document.querySelectorAll("#sheet a.out")].map(a=>a.href)') == ['https://ok.example/'], 'only safe links', p.js('[...document.querySelectorAll("#sheet a.out")].map(a=>a.href)')); c.page(p, 'hostile')
    # speaking
    p.open('data=lived&now=2026-12-26T09:40&slow=100', settle=1); p.click('#hero [data-a=stuck]'); p.wait(.4); p.click('#sheet .say-row [data-a=mic]'); p.wait(.9); p.settle('/opening it/.test(UI.$("#say").value)', 3); c.ok('opening it' in p.js('UI.$("#say").value'), 'words appear while speaking', p.js('UI.$("#say").value')); p.wait(3.5); p.settle('Core.S.coach.msgs.some(m=>m.who==="you"&&/closing it again/.test(m.text))', 4); c.ok(p.js('Core.S.coach.msgs.some(m=>m.who==="you"&&/closing it again/.test(m.text))'), 'sent when they stop talking'); p.wait(1); p.settle('!!MOCK.spoken', 5); c.ok(bool(p.js('MOCK.spoken')), 'and Ray answers out loud'); c.page(p, 'voice')
c.done()
