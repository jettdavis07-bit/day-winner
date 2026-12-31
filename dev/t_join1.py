"""One task, changed in two places. A cached copy that isn't complete, and a task moved here while it was changed there: every word is kept, and it ends up where they put it."""
from t_lib import *
c = Check('one task, two places'); Q = 'now=2026-12-26T08:10'; D, N = 'day-2026-12-26', 'day-2026-12-27'
KEEP = 'localStorage.setItem("mock.store", JSON.stringify(MOCK.store))'
OTHER = 'window.OTHER = f => { for (const k in MOCK.store) MOCK.store[k] = JSON.parse(JSON.stringify(MOCK.store[k])); f(MOCK.store); MOCK.fire(); }; window.C = Core; window.S = Core.S; 1'
WHERE = '(id => Object.entries(MOCK.store).flatMap(([k, d]) => (d.tasks || []).filter(t => t.id === id).map(t => [k, t.title, t.note, (t.subs || []).map(x => x.text), !!t.done])).concat(MOCK.store.main.parked.filter(x => x.id === id).map(x => ["later", x.text, x.task && x.task.note, [], false]), (MOCK.store.main.projects || []).flatMap(p => p.tasks.filter(t => t.id === id).map(t => ["in " + p.name, t.title, t.note, (t.subs || []).map(x => x.text), !!t.done]))))'
def ready(p, q='data=lived&' + Q): p.open(q); p.wait(until='Core.saver.sure'); p.wait(.3); p.js(OTHER)
with Browser() as b:
    # written offline, then opened with a cached copy that lacks that document. The laptop changed the same task meanwhile
    p = b.page(1024, 768)
    for name, doc, find, before, edit, other, extra in (
        ('a day', D, 'C.find("now3").t', '1', 'C.find("now3").t.note = "blue folder"', 'const t = lap.tasks[2]; t.title = "Laundry at the new place"; t.subs = [{id: "s1", text: "get quarters", done: null}]', ''),
        ('a day, and more written before the rest came', D, 'C.find("now3").t', '1', 'C.find("now3").t.note = "blue folder"', 'const t = lap.tasks[2]; t.title = "Laundry at the new place"; t.subs = [{id: "s1", text: "get quarters", done: null}]', 'C.add("Written meanwhile", C.today()); C.save()'),
        ('the main document', 'main', 'C.find("now3").t', 'const q = C.addProject("Flat"); q.tasks.push(C.newTask("Laundry", {id: "now3", proj: q.id})); C.day().tasks.pop(); C.save(true)', 'C.find("now3").t.note = "blue folder"', 'const t = lap.projects[0].tasks[0]; t.title = "Laundry at the new place"; t.subs = [{id: "s1", text: "get quarters", done: null}]', '')):
        ready(p); p.js('localStorage.removeItem("daywinner.pending")'); p.js(before); p.wait(.6); p.saved(); p.js(KEEP)
        p.js('MOCK.fail = "unavailable"; ' + edit + '; C.save(true)'); p.wait(.4); c.ok('blue folder' in (p.js('localStorage.getItem("daywinner.pending")') or ''), name + ': kept in the browser')
        p.open(f'data=kept&cached=1&dbwait=100000&now=2026-12-26T08:16&patch=window.lap=store["{doc}"]; delete store["{doc}"]; {other}; lap.saved=+new Date("2026-12-26T08:15")'); p.wait(until='Core.saver.mode==="cloud"'); p.js(OTHER)
        c.ok(p.js('!C.saver.sure && ' + find + '.note') == 'blue folder', name + ': the note shows at once', p.js('[C.saver.sure, C.day().tasks.map(t => [t.title, t.note])]')); c.ok(doc == 'main' or p.js('C.day().tasks.length') == 3, name + ': with the rest of that day', p.js('C.day().tasks.map(t => t.title)'))
        if extra: p.js(extra)
        p.js(f'MOCK.store["{doc}"] = lap; MOCK.fire()'); p.wait(until='Core.saver.sure'); p.wait(.9); p.saved(); at = p.js(WHERE + '("now3")')
        c.ok(len(at) == 1 and at[0][1:4] == ['Laundry at the new place', 'blue folder', ['get quarters']], name + ': the note, the new title and the step are all kept', at)
        if extra: c.ok(p.js(f'MOCK.store["{D}"].tasks.filter(t => t.title === "Written meanwhile").length') == 1, name + ': and what they wrote meanwhile')
        p.js('C.park("a second errand"); C.save(true)'); p.wait(.5); p.saved(); c.ok(p.js(WHERE + '("now3")[0][2]') == 'blue folder' and p.js('localStorage.getItem("daywinner.pending")') is None, name + ': still there after the next save', p.js(WHERE + '("now3")')); c.page(p, name)
    p.close()
    # moved on one device while the other writes on it. T is the task as the other device has it
    TO = {'today': 'C.move("nx1", "2026-12-26")', 'Later': 'C.move("nx1", "later")', 'a later day': 'C.move("nx1", "2026-12-29")'}
    THERE = {'today': f's["{D}"].tasks.push(T)', 'Later': 's.main.parked.push({id: T.id, text: T.title, t: 3, until: "", task: T})', 'a later day': 's["day-2026-12-29"].tasks.push(T)'}
    KEY = {'today': D, 'Later': 'later', 'a later day': 'day-2026-12-29'}
    p = b.page(1024, 768)
    for to in TO:
        ready(p); p.js(f'{TO[to]}; C.save(); OTHER(s => {{ s["{N}"].tasks[0].note = "Words from the laptop"; }})'); p.wait(1.1); p.saved(); at = p.js(WHERE + '("nx1")')
        c.ok([x[0::2][:2] for x in at] == [[KEY[to], 'Words from the laptop']], f'moved here to {to}, written on there', at)
        ready(p); p.js(f'C.find("nx1").t.note = "Words from the phone"; C.save(); OTHER(s => {{ const T = s["{N}"].tasks.shift(); T.big = false; {THERE[to]}; }})'); p.wait(1.1); p.saved(); at = p.js(WHERE + '("nx1")')
        c.ok([x[0::2][:2] for x in at] == [[KEY[to], 'Words from the phone']], f'moved there to {to}, written on here', at)
        for first in ('the new place', 'the old place'):      # a move is two saves, so its news comes in two halves
            ready(p); p.js('C.find("nx1").t.note = "An older note"; C.save(true)'); p.wait(.5); p.saved()
            take, put = f's => {{ window.T = s["{N}"].tasks.shift(); T.big = false; }}', f's => {{ {THERE[to]}; }}'
            if first == 'the new place': take, put = f's => {{ window.T = JSON.parse(JSON.stringify(s["{N}"].tasks[0])); T.big = false; {THERE[to]}; }}', f's => {{ s["{N}"].tasks.shift(); }}'
            p.js(f'C.find("nx1").t.note = "Words from the phone"; C.save(); OTHER({take}); await new Promise(r => setTimeout(r, 90)); OTHER({put})'); p.wait(1.2); p.saved(); at = p.js(WHERE + '("nx1")')
            c.ok([x[0::2][:2] for x in at] == [[KEY[to], 'Words from the phone']], f'moved there to {to}, {first} heard first', at)
    c.page(p, 'moves'); p.close()
c.done()
