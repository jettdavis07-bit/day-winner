"""Words people see: nothing says “have to”, what Ray says at once keeps to 45 words, and “and then” starts a new item in a dump."""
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
    one = p.js('Ray.parse("Open it.\\n[[go 1 | Open the folder]]")'); c.ok(one and one['acts'] and one['acts'][0]['mins'] == 1, 'a one-minute start stays one minute', one)
    c.page(p, 'hype')

    p.open('data=lived&now=2026-12-26T09:40&claude=db', settle=1)
    bits = p.js('Ray.split("email Sam\\nbuy milk; call the bank, and then laundry")')
    c.ok(bits == ['Email Sam', 'Buy milk', 'Call the bank', 'Laundry'] or (bits[-1] == 'Laundry' and 'Then laundry' not in bits), '“, and then” starts a new item without a leftover Then', bits)

    # Ray says 45 words at most: every voice, every wall, every turn, and the short version when Claude can't be reached
    LONG = r"""(() => { const nw = s => String(s).trim().split(/\s+/).length, out = [], C = Core, S = C.S, t = C.pick();
      for (const tone of ['warm', 'straight', 'hype', 'hard']) { S.main.set.tone = tone;
        for (const w of Ray.WALLS) for (let turn = 0; turn < 4; turn++) { const was = S.coach.msgs.slice(); for (let i = 0; i < turn; i++) S.coach.msgs.push({ id: 'x' + i, who: 'you', wall: w.id, text: 'x', t: C.now() }); const q = Ray.quick(w.id, t); if (nw(q.text) > 45) out.push([tone, w.id, turn, nw(q.text), q.text]); S.coach.msgs = was; }
        for (const text of ['give me a push', 'I need motivation', 'so tired', 'my phone', 'no idea how', 'scared to fail', 'so behind', 'too much', 'dont want to', 'the thing']) { const q = Ray.offline(text, t); if (nw(q.text) > 45) out.push([tone, text, nw(q.text), q.text]); } }
      return out; })()"""
    for name, q in (('a made-up day', 'data=lived&now=2026-12-26T09:40'), ('late', 'data=lived&now=2026-12-26T23:30'), ('long names', 'data=none&now=2026-12-26T09:40&patch=store.main={set:{me:"Bartholomew",why:"So my family never has to worry about money again, not once"}};store["day-"%2Bdk(0)]={tasks:[task("a","Write the first complete draft of the history paper introduction section",{big:true})]}')):
        p.open(q, settle=1); over = p.js(LONG); c.ok(not over, f'{name}: nothing Ray says at once is over 45 words', over[:4])
    for code in ('upstream_error', 'rate_limited'):
        p.open(f'data=lived&now=2026-12-26T09:40&samplefail={code}&slow=150', settle=.8); p.js('Core.S.main.set.tone = "hype"'); p.click('#hero [data-a=stuck]'); p.wait(.4); p.click('#sheet [data-a=wall][data-x=push]'); p.wait(1.2)
        said = p.js('Core.S.coach.msgs.filter(m => m.who === "ray").map(m => m.text)') or ['']; n = len(said[-1].split())
        c.ok('short version' in said[-1] and n <= 45 and said[-1].rstrip().endswith('Go.'), f'{code}: the apology and the push together stay within 45 words, and still end on the move', {'n': n, 'text': said[-1]})
    c.page(p, 'push')
c.done()
