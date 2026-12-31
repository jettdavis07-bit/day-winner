"""The backup file: out and in again, an old one over newer days, and files that are damaged, empty or somebody else's."""
from t_lib import *
Q = 'now=2026-12-26T08:10'
c = Check('backup')
FILE = '''window.GIVE = async text => { UI.close(true); UI.open("settings"); const toast = document.querySelector("#toast"); if (toast) { toast.classList.remove("on"); toast.replaceChildren(); } const dt = new DataTransfer(); dt.items.add(new File([text], "copy.json", {type:"application/json"})); const i = document.querySelector("#s-file"); i.files = dt.files; i.dispatchEvent(new Event("change", {bubbles:true})); const t0 = Date.now(); while (Date.now() - t0 < 4000 && UI.sheet === "settings" && !((document.querySelector("#toast") || {}).innerText || "")) await new Promise(r => setTimeout(r, 40)); return UI.sheet; };      // readFile is async: wait until it opens the copy or says it isn’t one
window.BIDS = () => { const n = {}; const put = (id, k) => (n[id] = n[id] || []).push(k); for (const k in Core.S.days) Core.S.days[k].tasks.forEach(t => put(t.id, k)); Core.S.main.parked.forEach(p => put(p.id, "later")); Core.S.main.projects.forEach(p => p.tasks.forEach(t => put(t.id, "project"))); return Object.entries(n).filter(x => x[1].length > 1); };'''
with Browser() as b:
    # the round trip, into an empty account
    p = b.page(1024, 768); p.open('data=lived&' + Q, settle=.3); p.wait(until='Core.saver.sure'); p.js(FILE)
    p.js('Core.addProject("Moving out"); Core.S.main.projects[0].tasks.push(Core.newTask("Pack the kitchen", {proj: Core.S.main.projects[0].id, note: "“Curly” & <b>bold</b>\\nline two"})); Ray.say("you", "Hello"); Core.S.main.set.why = "Because 🙂 ünïcode"; Core.save(true)'); p.saved()
    p.js('UI.open("settings")'); p.wait(.4); p.wait(until='App.canSave'); p.click('[data-a=backup]'); p.wait(.4); text = p.js('MOCK.files[0].data'); c.ok(json.loads(text)['app'] == 'day-winner', 'a file came out', text[:80])
    q = b.page(1024, 768); q.open('data=none&' + Q, settle=.3); q.wait(until='Core.saver.sure'); q.js(FILE); s = q.js('await GIVE(%s)' % json.dumps(text)); c.ok(s == 'putback', 'the file is recognised', s); q.wait(.5); q.click('[data-a=putback]'); q.wait(1.5); q.saved()
    a, z = json.loads(text)['data'], q.js('Core.whole()')
    strip = lambda d: json.loads(json.dumps(d), object_hook=lambda o: {k: v for k, v in o.items() if k != 'saved'})
    c.ok(strip(a) == strip(z), 'every field comes back as it was', [k for k in a if strip(a[k]) != strip(z.get(k))]); c.ok(q.js('Object.keys(MOCK.store).length') == len(a['days']) + 2, 'and all of it is saved'); c.page(q, 'round trip'); q.close()
    # an old copy over newer days: things have moved since
    p.js('''const t = Core.today(); Core.S.main.projects[0].tasks.push(Core.newTask("From the project", {id: "pj1"})); Core.S.main.lastCopy = 1; window.OLDCOPY = App.backup();
      Core.move("now2", Core.plus(t, 4)); Core.move("now3", "later"); Core.move("pk1", Core.plus(t, 5)); Core.move("pj1", Core.plus(t, 5)); Core.S.days[Core.plus(t, 5)].tasks.forEach(x => { if (x.id === "pj1") x.note = "Written since"; });
      Ray.say("you", "Newest words"); Core.save(true)'''); p.saved(); p.js('SKIP(3600000); Ray.say("you", "Even newer words"); Core.save(true)')
    c.ok(p.js('BIDS()') == [], 'nothing is in two places to begin with', p.js('BIDS()')); p.js('await GIVE(OLDCOPY)'); p.wait(.5); p.click('[data-a=putback]'); p.wait(1); p.saved()
    c.ok(p.js('BIDS()') == [], 'after bringing back an old copy no task is in two places', p.js('BIDS()')); c.ok(p.js('(Core.find("pj1")||{t:{}}).t.note') == 'Written since', 'and the newer words are kept', p.js('Core.find("pj1")'))
    c.ok(p.js('Core.S.main.parked.some(x=>x.id==="now3")') and p.js('Core.find("now2") && Core.find("now2").k') == '2026-12-30', 'what was moved stays where it went', p.js('[Core.find("now2"), Core.find("now3")].map(x=>x&&x.k)'))
    m = p.js('Core.S.coach.msgs.map(x=>x.text)'); c.ok(m[-1] == 'Even newer words', 'the newest talk is still the newest', m); c.page(p, 'old over new')
    # somebody else's file, an empty one, a broken one: said so, nothing changes
    was = p.js('JSON.stringify(Core.whole())')
    for name, t in [('empty', ''), ('not json', 'hello'), ('cut off', text[:len(text) // 2]), ('null', 'null'), ('a list', '[1,2]'), ('another app', '{"app":"other","items":[1]}'), ('no days', '{"app":"day-winner","data":{"days":{}}}'), ('days as a list', '{"data":{"days":[1,2]}}'), ('days as words', '{"data":{"days":"2026-12-26"}}'), ('odd dates', '{"days":{"tomorrow":{}}}'), ('data null', '{"data":null}')]:
        s = p.js('await GIVE(%s)' % json.dumps(t)); c.ok(s == 'settings' and 'isn’t a Day winner copy' in (p.text('#toast') or ''), 'refused: ' + name, [s, p.text('#toast')])
    c.ok(p.js('JSON.stringify(Core.whole())') == was, 'and nothing changed'); c.page(p, 'refused')
c.done()
