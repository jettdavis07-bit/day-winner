from t_lib import *
exec(open('dev/t_even1.py', encoding='utf-8').read().split('with Browser()')[0].split('\n', 1)[1]); c = Check('evening, awkward days')
def close(p):
    p.click('[data-a=fnextstep]'); p.wait(.4); p.click('.ft [data-a=closeday]'); p.wait(.75); p.at(200, 300); p.wait(1.2)
with Browser() as b:
    p = b.page(390, 844, mobile=True)
    p.open('data=user&now=2026-12-24T23:05', settle=1); before = p.js('JSON.stringify(Core.snapshot())'); p.click('#hero [data-a=finish]'); p.wait(.5); p.click('[data-a=fhow][data-x=not]'); p.wait(.2); p.click('[data-a=fwhy][data-x=tired]'); p.wait(.2); close(p)
    c.ok(p.js('Core.day("2026-12-25").off && Core.day("2026-12-25").tasks.filter(t=>!t.gone).length===0'), 'the day off tomorrow stays empty', p.js('Core.day("2026-12-25").tasks.map(t=>t.title)')); c.ok(p.js('!!Core.bigOf(Core.day("2026-12-26"))'), 'the next working day has its one thing'); c.ok(p.js(ONCE) == [[], []], 'one place each', p.js(ONCE))
    p.click('#toast button'); p.wait(2); same = p.js('(()=>{const a=JSON.parse(%s),n=Core.snapshot(); const strip=o=>JSON.stringify(o,(k,v)=>k==="saved"||k==="stray"||k==="timer"?undefined:v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort()):v); return ["2026-12-24","2026-12-25","2026-12-26","2026-12-27"].filter(k=>strip(a.days[k])!==strip(n.days[k]))})()' % json.dumps(before)); c.ok(same == [], 'undo puts every day back exactly', same); c.page(p, 'user')
    # brand new person, nothing planned for tomorrow, no typing
    p.open('data=none&now=2026-12-26T20:00', settle=1); p.js('UI.$("#one").focus()'); p.type('Call the bank'); p.key('Enter'); p.wait(1.4); p.js('SKIP(301000)'); p.wait(until='UI.sheet==="time"'); p.calm().wait(.7); p.click('[data-a=tdone]'); p.wait(6.5); p.click('#hero [data-a=finish]'); p.wait(.4); p.click('[data-a=fnextstep]'); p.wait(.4); p.shot('e_none'); c.ok('Decide in the morning' in p.text('.ft'), 'can finish without choosing or typing', p.text('.ft')); p.click('[data-a=closeday]'); p.wait(.75); p.at(200, 300); p.wait(1.2); c.ok(p.js('Core.day().result') == 'won' and p.js('!!Core.day().closed'), 'closed as won'); p.shot('e_none2'); c.page(p, 'new person')
    # half past one at night
    p.open('data=lived&now=2026-12-27T01:30', settle=1); p.js('ACT.finish()'); p.wait(.4); close(p); c.ok(p.js('Core.S.days["2026-12-26"].closed && Core.today()==="2026-12-26" && !!Core.bigOf(Core.day("2026-12-27"))'), 'half past one still closes the evening before'); c.page(p, 'night')
    # reopen, close again
    p.click('[data-a=reopen]'); p.wait(1); c.ok(p.js('!Core.day().closed'), 'reopened'); p.js('ACT.finish()'); p.wait(.4); close(p); c.ok(p.js(ONCE) == [[], []] and p.js('!!Core.day().closed'), 'closing twice doubles nothing', p.js(ONCE)); c.page(p, 'twice')
c.done()
