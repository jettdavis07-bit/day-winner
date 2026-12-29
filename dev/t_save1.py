from t_lib import *
c = Check('saving, two devices')
with Browser() as b:
    p = b.page(1024, 768); p.open('data=user&now=2026-12-26T08:10', settle=2.5)
    c.ok(p.js('MOCK.writes.length') == 0, 'opening the page writes nothing', p.js('MOCK.writes'))
    c.ok(p.js('Core.dirty().length') == 0, 'nothing counts as changed after opening', p.js('Core.dirty()'))
    p.js('window.OLD = JSON.parse(JSON.stringify(MOCK.store))')
    # change one thing on a day by hand
    p.click('#today [data-a=task]'); p.wait(.4); p.js('UI.$("#tn").focus()'); p.type(' and call Sam'); p.click('[data-a=close]'); p.wait(1); p.saved()
    w = p.js('[...new Set(MOCK.writes)]'); c.ok(w == ['day-2026-12-26'], 'only the changed day is written', w)
    r = p.js(DEEP + ' (()=>{ for(const id in OLD){ const o=JSON.parse(JSON.stringify(OLD[id])); if(id==="day-2026-12-26") o.tasks.forEach(t=>delete t.note); const x=inside(o,MOCK.store[id],id); if(x) return x; } return "" })()'); c.ok(not r, 'every old field is still there after a save', r)
    # another device edits the same day before ours is written
    p.js('''const d=MOCK.store["day-2026-12-26"]; Core.edit("2026-12-26").tasks[0].mins=77; Core.save(); const other=JSON.parse(JSON.stringify(d)); other.tasks[0].finish="From the phone"; other.tasks.push(Object.assign({},other.tasks[0],{id:"fromphone",title:"Added on the phone",big:false})); MOCK.store["day-2026-12-26"]=other; MOCK.fire()'''); p.wait(1.2); p.saved()
    s = p.js('JSON.parse(JSON.stringify(MOCK.store["day-2026-12-26"]))'); t = s['tasks'][0]
    c.ok(t['mins'] == 77 and t['finish'] == 'From the phone' and any(x['id'] == 'fromphone' for x in s['tasks']), 'both devices keep their change', [t['mins'], t['finish'], len(s['tasks'])])
    c.ok(p.js('Core.day("2026-12-26").tasks.length') == len(s['tasks']), 'screen and store agree')
    # undo only takes back its own change
    p.click('#today [data-a=tick]'); p.wait(6.2); c.ok(p.js('!!Core.day().tasks[0].done'), 'task is done')
    p.js('''const o=JSON.parse(JSON.stringify(MOCK.store["day-2026-12-26"])); o.tasks.push(Object.assign({},o.tasks[0],{id:"later1",title:"Came in during undo",big:false,done:null})); MOCK.store["day-2026-12-26"]=o; const m=JSON.parse(JSON.stringify(MOCK.store.main)); m.parked.push({id:"pp",text:"Parked on the phone",t:1}); MOCK.store.main=m; MOCK.fire()'''); p.wait(.4)
    p.click('#toast button'); p.wait(1.2); p.saved(); d = p.js('Core.day().tasks.map(t=>[t.id,!!t.done])')
    c.ok(not d[0][1] and any(x[0] == 'later1' for x in d), 'undo brings the task back and keeps what the phone added', d); c.ok(p.js('MOCK.store.main.parked.some(x=>x.id==="pp") && Core.S.main.parked.some(x=>x.id==="pp")'), 'undo keeps a thought parked elsewhere')
    c.ok(p.js('MOCK.store["day-2026-12-26"].tasks[0].done') in (None, False), 'the undo is saved')
    c.page(p, 'saving 1'); p.close()
    # years of days stay quick
    q = b.page(1024, 768); q.open('data=lived&now=2026-12-26T08:10&patch=' + 'for(let i=30;i<760;i++){const x=dk(-i);store["day-"+x]={tasks:[task("o"+i,"Old task "+i,{big:true,done:1}),task("p"+i,"Small "+i,{})],blocks:[block(-i,"o"+i,"Old",30)],logs:[],result:"won",closed:1}}', settle=2)
    ms = q.js('(()=>{ App.refresh(); const a=[]; for(let i=0;i<9;i++){const t=performance.now(); App.refresh(); a.push(performance.now()-t)} a.sort((x,y)=>x-y); return a[4]; })()'); n = q.js('Core.suns().length'); c.ok(n > 700 and ms < 160, f'two years of days: one redraw takes {ms:.0f} ms', [n, ms]); st = q.js('MARKS.filter(m=>/long/.test(m[0]))'); print('  two years: redraw %.0f ms, long tasks %s' % (ms, st))
    q.js('Core.edit().tasks[0].note="x"; Core.save()'); q.wait(1); q.saved(); c.ok(q.js('[...new Set(MOCK.writes)].length') == 1, 'one write even with two years of days'); c.page(q, 'two years')
c.done()
