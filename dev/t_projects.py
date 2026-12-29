"""Projects, Later and undo: nothing hidden, nothing doubled, and undo shows in the pop-up that's open."""
from t_lib import *
c = Check('projects, later and undo'); O = 'data=lived&now=2026-12-26T08:10'
def put(p, sel, text): p.js(f'document.querySelector({json.dumps(sel)}).focus()'); p.type(text); p.key('Enter'); p.wait(.35)
with Browser() as b:
    p = b.page(1280, 800); p.open(O, settle=.5)
    # a long Later list: everything can be reached
    p.js('for (let i=1;i<=45;i++) Core.park("Thought "+i); const q=Core.addProject("Big one"); for (let i=1;i<=100;i++) q.tasks.push(Core.newTask("Piece "+i,{proj:q.id})); Core.save(); App.refresh()'); p.wait(.4)
    n = p.js('[...document.querySelectorAll("#later li [data-a=bring]")].length'); c.ok(n == 147, 'every parked thing and every project task is in Later', n)
    c.ok(p.js('document.querySelectorAll("#later > ul.later li").length') == 60 and '87 more things' in p.text('#later'), 'the first ones show, and it says how many more there are', p.text('#later')[-120:])
    if p.js('!!document.querySelector("#later-more")'):
        p.click('#later-more summary'); p.wait(.3); p.click('#later-more [data-a=bring][data-x=pk1]'); p.wait(.5); c.ok(p.js('!!Core.day().tasks.find(t=>t.id==="pk1") && document.querySelector("#later-more").open'), 'the oldest one can go on today, and the list stays open'); p.click('#toast button'); p.wait(.4); c.ok(p.js('Core.S.main.parked.filter(x=>x.id==="pk1").length') == 1, 'and back')
    p.js('Core.S.main.parked.length=30; Core.S.main.projects[0].tasks.length=30; App.refresh()'); c.ok(not p.js('!!document.querySelector("#later-more")'), 'nothing extra when it all fits')
    p.js('Core.S.main.projects[0].tasks.length=3; for (let i=1;i<=60;i++) Core.S.main.projects[0].tasks.push(Core.newTask("Did "+i,{done:1,proj:Core.S.main.projects[0].id})); ACT.project({dataset:{x:Core.S.main.projects[0].id}})'); p.wait(.3); c.ok('60 things done' in p.text('#pdone') and p.js('document.querySelectorAll("#pdone li").length') == 60, 'a project lists everything it says is done', p.js('document.querySelectorAll("#pdone li").length'))
    # undo inside an open pop-up
    p.js('UI.open("task",{id:"now1"})'); p.wait(.4); put(p, '#tsub', 'One'); put(p, '#tsub', 'Two'); p.click('#pane [data-a=subdrop]'); p.wait(.5); p.click('#toast button'); p.wait(.3); c.ok(p.js('document.querySelectorAll("#pane .steps li").length') == 2, 'a step that comes back shows at once', p.js('document.querySelectorAll("#pane .steps li").length'))
    p.js('ACT.project({dataset:{x:Core.S.main.projects[0].id}})'); p.wait(.4); p.click('#pane [data-a=putaway]'); p.wait(.6); p.click('#toast button'); p.wait(.3); t = p.text('#pane'); c.ok('Big one' in t and 'put away' not in t, 'so does a project', t)
    # a move, an edit, then undo: still one task
    R = lambda act, id, edit: p.js('(() => { const id=%s, before=Core.snapshot(); %s; const u=Core.undo(before); %s; u(); return [Core.S.main.projects.map(q=>q.tasks.filter(t=>t.id===id).length), Core.day().tasks.filter(t=>t.id===id).length, Core.S.main.parked.filter(t=>t.id===id).length, (Core.find(id)||{t:{}}).t.first]; })()' % (id, act, edit))
    T = 'Core.S.main.projects[0].tasks[%d].id'
    r = R('Core.move(id, Core.today())', T % 0, 'Core.find(id).t.first="edited since"'); c.ok(r == [[1], 0, 0, 'edited since'], 'project to today, edited, undone: back in the project once, with the edit', r)
    r = R('Core.move(id, "later")', T % 1, 'Core.S.main.parked.find(x=>x.id===id).text="edited"'); c.ok(r[:3] == [[1], 0, 0], 'project to Later, edited, undone', r)
    p.js('Core.addProject("Other")'); r = R('Core.assign(id, Core.S.main.projects[1].id)', T % 2, 'Core.find(id).t.first="x"'); c.ok(r == [[1, 0], 0, 0, 'x'], 'project to project, edited, undone', r)
    r = R('Core.S.main.projects[0].tasks.push(Object.assign(Core.clone(Core.find("now3").t),{first:"other copy"}))', '"now3"', 'Core.find("now1").t.first="z"'); c.ok(r[1] == 1, 'the one on the day is never lost', r)
    p.js('Core.S.main.projects[0].tasks.push(Core.clone(Core.find("now2").t))'); r = R('Core.park("Something else")', '"now2"', '0'); c.ok(r[0][0] == 1 and r[1] == 1, 'undoing something else leaves an old double alone', r)
    # taking a task out of a project can be undone
    p.js('UI.open("task",{id:Core.S.main.projects[0].tasks[0].id})'); p.wait(.3); k = p.js('UI.args.id'); p.click('#pane [data-a=tproj][data-x=""]'); p.wait(.5); c.ok(p.js('Core.S.main.parked.some(x=>x.id===%s)' % json.dumps(k)), 'out of the project, into Later'); c.ok(p.js('!!document.querySelector("#toast.on button")'), 'with a way back')
    if p.js('!!document.querySelector("#toast button")'): p.click('#toast button'); p.wait(.3); c.ok(p.js('Core.S.main.projects[0].tasks.some(x=>x.id===%s) && !Core.S.main.parked.some(x=>x.id===%s)' % (json.dumps(k), json.dumps(k))), 'that works')
    c.page(p, 'one'); p.close()
    # moved here while it was edited on another device
    p = b.page(1280, 800); p.open(O, settle=.3); p.js('const q=Core.addProject("Shared"); q.tasks.push(Core.newTask("Piece",{id:"sp",proj:q.id})); Core.save(true)'); p.saved(); p.wait(.4); p.js('Core.move("sp", Core.today()); MOCK.store.main.projects[0].tasks[0].first="edited on the phone"; MOCK.fire(); Core.save()'); p.wait(1.2)
    r = p.js('[Core.S.main.projects[0].tasks.filter(t=>t.id==="sp").length, Core.day().tasks.filter(t=>t.id==="sp").length]'); c.ok(r == [0, 1], 'moved here, edited there: one task, on the day', r)
    # a new name keeps what older days filed under the old one
    p.js('const q=Core.S.main.projects[0]; Core.find("now1").t.proj="Shared"; Core.edit("2026-12-24").blocks.push({id:"zz",taskId:"gone",title:"Old",mins:30,s:1,e:2,segs:[],proj:"Shared"}); Core.save(); UI.open("project",{id:q.id})'); p.wait(.3)
    S = '[Core.inProject(Core.S.main.projects[0]).length, Core.spent("0000-00-00").projects.find(x=>x.id===Core.S.main.projects[0].id)?.n]'; was = p.js(S); p.js('const i=document.querySelector("#prename"); i.focus(); i.select()'); p.type('Shared work'); p.key('Tab'); p.wait(.3); c.ok(p.js(S) == was == [2, 30], 'renaming keeps its tasks and its time', [was, p.js(S)])
    c.ok(p.text('#sheet-h') == 'Shared work', 'and the title follows', p.text('#sheet-h')); p.click('#pane [data-a=projects]'); p.wait(.4); c.ok(p.js('UI.sheet') == 'projects' and 'Shared work' in p.text('#pane'), 'then on to the list'); c.page(p, 'two')
c.done()
