"""Hostile notes from the blocker's side and hostile answers from Claude: shown as words, stored as plain values, never run."""
from t_lib import *
Q = 'now=2026-12-26T08:10'
c = Check('hostile blocker and Ray')
SEND = 'window.TRY = d => document.dispatchEvent(new CustomEvent("daywinner:blocker", {detail: typeof d === "string" ? d : JSON.stringify(d)}))'
EVIL = '<img src=x onerror="window.PWNED=1"><script>window.PWNED=2</script>'
IN = '!!document.querySelector("img[src=x],#pane script,#hero script")'
with Browser() as b:
    p = b.page(1024, 768); p.open('data=lived&' + Q); p.wait(until='Core.saver.sure'); p.wait(.4); p.js(SEND); n = p.js('Core.day().logs.length')
    p.js('for (const x of ["", "{", "null", "7", "[]", "\\"x\\"", {tries: 5}, {tries: [null, 1, "x", [], {}]}, {hello: %s}]) TRY(x)' % json.dumps(EVIL)); c.ok(p.js('Core.day().logs.length') == n, 'nonsense adds nothing')
    p.js('const t = Core.now() - 1000; TRY({tries: [{id: "e1", t, site: %s}, {id: %s, t, site: "ok.com"}, {id: "e2", t}, {id: "e3", t, site: ["array.com"]}, {id: "e4", t: String(t), site: "text.com"}, {id: "e5", t: [t], site: "list.com"}, {id: "e6", t: t + 9e9, site: "later.com"}, {id: "e7", t: null, site: "never.com"}, {id: "e8", t, site: "fine.com"}]})' % (json.dumps(EVIL), json.dumps(EVIL)))
    l = p.js('Core.day().logs.slice(%d)' % n); c.ok(all(isinstance(x.get("src"), str) and isinstance(x.get("t"), (int, float)) for x in l) and 'fine.com' in [x['src'] for x in l] and len(l) <= 2, 'only a site and a time are ever kept', l)
    p.js('App.refresh(); UI.open("hours", {r: "all"})'); p.wait(.3); c.ok(not p.js(IN), 'the hours page shows them as words'); p.js('UI.close(true); UI.open("settings")'); p.wait(.3); c.ok(not p.js(IN), 'and Settings'); p.js('UI.close(true)'); c.ok(p.js('window.PWNED') is None, 'nothing ran'); c.page(p, 'blocker'); p.close()
    for name, reply in {'markup': EVIL + ' Hello [[go 5 | ' + EVIL + ']] [[smaller | ' + EVIL + ']] [[remember | ' + EVIL + ']]', 'link': '[click](javascript:window.PWNED=3) <a href="javascript:window.PWNED=3">x</a> [[go 99999 | x]]', 'broken': '[[go NaN | ]] [[ [[go 5 | half', 'numbers': 'Ok [[rest -5]] [[go 0]] [[rest 100000]]', 'long': 'W' * 1500 + ' ' + 'word ' * 40 + '[[go 5]]', 'safe': 'I hear you. [[safe]] [[go 5]]', 'safe spelled out': 'Please stay. [[SAFE]]'}.items():
        p = b.page(390, 844, mobile=True); p.open('data=lived&slow=50&' + Q + '&reply=' + reply, settle=.6); p.wait(until='Core.saver.sure'); p.js('Core.S.main.set.lock="hard"; App.start(Core.pick(), 25)'); p.wait(.5); p.js('UI.open("coach")'); p.wait(.3); p.js('const i = document.querySelector("#say"); i.value = "I cannot start this"; i.form.requestSubmit()')
        p.settle('UI.sheet === "safe" || (Core.S.coach.msgs.slice(-1)[0] || {}).who === "ray" && !document.querySelector("#sheet .live")', 9); p.wait(.5)
        if name.startswith('safe'): c.ok(p.js('UI.sheet') == 'safe' and not p.js('Core.locked()'), name + ': the safe screen, and the lock is off', [p.js('UI.sheet'), p.js('Core.locked()')])
        else:
            m = p.js('Core.S.coach.msgs.slice(-1)[0]'); c.ok(m['who'] == 'ray', name + ': an answer came', m); m.setdefault('acts', []); c.ok(not p.js(IN) and not p.js('!!document.querySelector("#pane a[href^=\\"javascript\\"]")'), name + ': only words on the page'); c.ok(all(x['do'] != 'start' or 1 <= x['mins'] <= 90 for x in m['acts']) and all(x['do'] != 'rest' or 5 <= x['mins'] <= 60 for x in m['acts']), name + ': only sensible buttons', m['acts'])
            p.js('App.refresh()'); p.wait(.2); c.ok(p.js('document.documentElement.scrollWidth <= innerWidth + 1'), name + ': nothing runs off the side')
        c.ok(p.js('window.PWNED') is None, name + ': nothing ran'); p.saved(); c.page(p, name); p.close()
c.done()
