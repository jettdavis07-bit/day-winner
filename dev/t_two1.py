"""Two devices. Everything either of them wrote has to be in the store at the end, and once."""
from t_lib import *
Q = 'now=2026-12-26T08:10'
c = Check('two devices')
D = '"day-2026-12-26"'
OTHER = '''window.OTHER = f => { for (const k in MOCK.store) MOCK.store[k] = JSON.parse(JSON.stringify(MOCK.store[k])); f(MOCK.store); }'''
with Browser() as b:
    # offline for an hour, the laptop worked meanwhile, then back
    p = b.page(390, 844, mobile=True); p.open('data=lived&' + Q); p.wait(until='Core.saver.sure'); p.wait(.4); p.js(OTHER)
    p.js('MOCK.fail="unavailable"; Core.day().tasks[2].note="From the phone"; Core.save()'); p.wait(.8)
    p.js('OTHER(s => { const d = s[%s]; d.tasks[1].done = 5; d.tasks.push({id:"lap1", title:"From the laptop"}); d.blocks = [{id:"bl1", taskId:"now1", title:"x", s:1, e:2, mins:25}]; s.main.parked.push({id:"lp", text:"Parked on the laptop", t:3}); })' % D)
    p.later('2026-12-26T09:20'); p.js('MOCK.fail=""; Core.flush()'); p.wait(1.5); p.saved()
    s = p.js('JSON.parse(JSON.stringify(MOCK.store[%s]))' % D); c.ok(any(t['title'] == 'From the laptop' for t in s['tasks']) and len(s.get('blocks', [])) == 1 and s['tasks'][1].get('done') == 5, 'back online: the laptop’s work is still in the store', [[t['title'], t.get('done')] for t in s['tasks']])
    c.ok(any(t.get('note') == 'From the phone' for t in s['tasks']), 'and the phone’s too', [t.get('note') for t in s['tasks']]); c.page(p, 'offline'); p.close()
    # the phone slept, and they press something the moment it wakes, before it has heard the news
    p = b.page(390, 844, mobile=True); p.open('data=lived&' + Q); p.wait(until='Core.saver.sure'); p.wait(.4); p.js(OTHER)
    p.js('Object.defineProperty(document, "visibilityState", {configurable:true, get:()=>window.HID?"hidden":"visible"}); Object.defineProperty(document, "hidden", {configurable:true, get:()=>!!window.HID}); HID=1; document.dispatchEvent(new Event("visibilitychange"))'); p.wait(.3)
    p.js('OTHER(s => { const d = s[%s]; d.tasks[1].done = 5; d.blocks = [{id:"bl1", taskId:"now1", title:"x", s:1, e:2, mins:25}]; })' % D); p.later('2026-12-26T10:10')
    p.js('HID=0; document.dispatchEvent(new Event("visibilitychange")); Core.add("Added on waking", Core.today()); Core.save(true)'); p.wait(1.5); p.saved()
    s = p.js('JSON.parse(JSON.stringify(MOCK.store[%s]))' % D); c.ok(len(s.get('blocks', [])) == 1 and s['tasks'][1].get('done') == 5 and any(t['title'] == 'Added on waking' for t in s['tasks']), 'woken after an hour: both devices’ changes are in the store', [[t['title'], t.get('done')] for t in s['tasks']] + [len(s.get('blocks', []))]); c.page(p, 'asleep'); p.close()
    # they typed a note here while the task was moved to another day there
    p = b.page(390, 844, mobile=True); p.open('data=lived&' + Q); p.wait(until='Core.saver.sure'); p.wait(.4); p.js(OTHER)
    p.js('Core.day().tasks[2].note="A long note about the laundry"; Core.save(); OTHER(s => { const d = s[%s], t = d.tasks.splice(2, 1)[0]; s["day-2026-12-27"].tasks.push(Object.assign({}, t, {slips: 1})); }); MOCK.fire()' % D); p.wait(1.4); p.saved()
    at = p.js('Object.entries(MOCK.store).flatMap(([k,d])=>(d.tasks||[]).filter(t=>t.id==="now3").map(t=>[k,t.note,t.slips]))'); c.ok(at == [['day-2026-12-27', 'A long note about the laundry', 1]], 'moved there and written on here: one task, with the note', at); c.page(p, 'moved'); p.close()
    # the same, but the news of the move arrives in two halves
    p = b.page(390, 844, mobile=True); p.open('data=lived&' + Q); p.wait(until='Core.saver.sure'); p.wait(.4); p.js(OTHER)
    p.js('Core.day().tasks[2].note="Half and half"; Core.save(); OTHER(s => { const d = s[%s]; window.T3 = d.tasks.splice(2, 1)[0]; }); MOCK.fire(); OTHER(s => { s["day-2026-12-27"].tasks.push(Object.assign({}, T3, {slips: 1})); }); MOCK.fire()' % D); p.wait(1.4); p.saved()
    at = p.js('Object.entries(MOCK.store).flatMap(([k,d])=>(d.tasks||[]).filter(t=>t.id==="now3").map(t=>[k,t.note,t.slips]))'); c.ok(at == [['day-2026-12-27', 'Half and half', 1]], 'the same when the news comes in two halves', at); p.close()
    # the news arrives while a save of ours is on its way, and our own save is heard back before it's confirmed
    p = b.page(390, 844, mobile=True); p.open('data=lived&' + Q); p.wait(until='Core.saver.sure'); p.wait(.4); p.js(OTHER)
    p.js('Core.day().tasks[0].note="Mine"; Core.flush(); await new Promise(r=>setTimeout(r,5)); window.BODY = Core.clone(Core.S.days["2026-12-26"]); OTHER(s => { s[%s].tasks.push({id:"mid", title:"Arrived halfway"}); }); MOCK.fire(); await new Promise(r=>setTimeout(r,5)); MOCK.store[%s] = BODY; MOCK.fire()' % (D, D)); p.wait(1.6); p.saved()
    t = p.js('MOCK.store[%s].tasks.map(t=>t.title)' % D); c.ok('Arrived halfway' in t and p.js('MOCK.store[%s].tasks[0].note' % D) == 'Mine', 'news that lands during a save is kept', t); c.page(p, 'halfway')
c.done()
