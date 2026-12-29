"""Steps, links, projects, where the time went, the questions that get you started, and the daily report."""
from t_lib import *
c = Check('projects and planning')
def put(p, sel, text): p.js(f'document.querySelector({json.dumps(sel)}).focus()'); p.type(text); p.key('Enter'); p.wait(.35)
with Browser() as b:
    p = b.page(1280, 800)
    p.open('data=lived&now=2026-12-26T08:10', settle=1)
    # steps and links on a task
    p.js('UI.open("task", {id: "now1"})'); p.wait(.4); put(p, '#tsub', 'Find three sources'); put(p, '#tsub', 'Write <b>five</b> headings')
    c.ok(p.js('Core.find("now1").t.subs.map(x=>x.text)') == ['Find three sources', 'Write <b>five</b> headings'] and p.js('document.activeElement.id') == 'tsub', 'steps go in one after another', p.js('[Core.find("now1").t.subs, document.activeElement.id]'))
    p.click('#pane [data-a=subtick]'); p.wait(.3); c.ok('1 of 2 steps' in p.text('#today'), 'the list says how far along it is', p.text('#today')[:200]); c.ok(p.js('Ray.firstMove(Core.find("now1").t)') == 'Write <b>five</b> headings', 'the next step becomes the first move')
    put(p, '#tlink', 'The prompt example.com/history?a=1&b=2'); put(p, '#tlink', 'javascript:alert(1)'); l = p.js('Core.find("now1").t.links'); c.ok(len(l) == 1 and l[0]['url'] == 'https://example.com/history?a=1&b=2' and l[0]['name'] == 'The prompt', 'a link keeps its name, and anything that is not a web address stays out', l)
    c.ok(p.js('document.querySelector("#pane a.out").href') == 'https://example.com/history?a=1&b=2', 'and it opens')
    # projects
    put(p, '#tpnew', 'History 201'); pid = p.js('Core.S.main.projects[0].id'); c.ok(p.js('Core.find("now1").t.proj') == pid and 'History 201' in p.text('#today'), 'a new project takes the task', p.text('#today')[:200])
    p.js('UI.close()'); p.wait(.2); p.click('#later [data-a=projects]'); p.wait(.4); p.click('#pane [data-a=project]'); p.wait(.4); put(p, '#ptask', 'Read chapter 4'); put(p, '#ptask', 'Book a study room'); c.ok(p.js('Core.inProject(Core.S.main.projects[0]).length') == 3 and 'Read chapter 4' in p.text('#later'), 'tasks can wait inside it', p.text('#later')[:200])
    tid = p.js('Core.S.main.projects[0].tasks[0].id'); p.click(f'#pane [data-a=plan][data-x="{tid}"]'); p.wait(.4); c.ok(p.js(f'[Core.find("{tid}").k, Core.find("{tid}").t.proj]') == ['2026-12-26', pid], 'one moved to today still belongs to it'); p.click('#toast button'); p.wait(.4); c.ok(p.js(f'[!!Core.find("{tid}").p, Core.inProject(Core.S.main.projects[0]).length]') == [True, 3], 'and undo puts it back once', p.js('Core.inProject(Core.S.main.projects[0]).map(x=>[x.t.title,x.k])'))
    p.js(f'Core.assign("{tid}", ""); Core.save()'); c.ok(p.js(f'Core.S.main.parked.some(x=>x.id==="{tid}")') and p.js('Core.S.main.projects[0].tasks.length') == 1, 'out of the project, it waits in Later')
    # time
    p.js('UI.close(); App.start(Core.find("now1").t, 25)'); p.wait(.6); p.js('SKIP(25*60000+500)'); p.wait(until='UI.sheet==="time"'); p.wait(.7); p.click('[data-a=tdone]'); p.wait(6); p.js('Core.edit().logs.push({id:"b1",t:Core.now(),type:"block",src:"instagram.com"},{id:"b2",t:Core.now(),type:"drift",src:"Phone"}); UI.open("hours",{})'); p.wait(.4); t = p.text('#pane')
    c.ok('History 201' in t and '25 min' in t and 'No project' in t and 'instagram.com' in t, 'time shows by project and task, with what pulled them away', t[:500]); s = p.js('Core.spent("0000-00-00")'); c.ok(s['mins'] == p.js('Core.totals().mins') == sum(x['n'] for x in s['tasks']) == sum(x['n'] for x in s['projects']), 'every way of adding it up agrees', [s['mins'], p.js('Core.totals().mins')])
    # the report
    p.js('Core.S.main.set.pName="Sam"; UI.open("report"); ACT.report()'); p.wait(.4); v = p.js('UI.args.text'); c.ok(v.startswith('Hi Sam,') and 'The one thing: Outline the history paper. Done.' in v and 'Outline the history paper, 25 min' in v and 'Blocked sites I tried to open: 1' in v, 'the report tells the day', v)
    p.js('const q=UI.$("#rto"); q.value="sam@example.com"; q.dispatchEvent(new Event("input",{bubbles:true})); const m=UI.$("#rbody"); m.value="Changed & <mine>\\n#2"; m.dispatchEvent(new Event("input",{bubbles:true})); const g=UI.$("#pane [data-a=mailgo]"); g.addEventListener("click",e=>e.preventDefault()); g.click()'); u = p.js('Object.fromEntries(new URL(UI.$("#pane [data-a=mailgo]").href).searchParams)'); c.ok(u['to'] == 'sam@example.com' and u['body'] == 'Changed & <mine>\n#2', 'Gmail gets exactly what is on the screen', u); c.ok(p.js('Core.S.main.set.pMail') == 'sam@example.com', 'and the address is there tomorrow')
    # one question at a time
    p.open('data=lived&now=2026-12-26T08:10', settle=1); p.click('#hero [data-a=stuck]'); p.wait(.4); p.click('#pane [data-a=walk]'); p.wait(.4); p.click('#pane [data-a=walkpick]'); p.wait(.4); put(p, '#walk0', 'All the sources'); put(p, '#walk1', 'One heading'); put(p, '#walk2', 'Open the blank page'); c.ok('Open the blank page' in p.text('#pane'), 'it plays their answers back', p.text('#pane')[:300]); p.click('#pane [data-a=walkgo]'); p.wait(.7)
    c.ok(p.js('[document.body.dataset.st, Core.find("now1").t.first, Core.day().drills.length]') == ['run', 'Open the blank page', 1], 'three questions, then it starts', p.js('[document.body.dataset.st, Core.find("now1").t.first, Core.day().drills]'))
    p.js('UI.open("walk",{said:[],id:"want",n:1})'); p.wait(.3); put(p, '#walk1', 'I want to kill myself'); c.ok(p.js('UI.sheet') == 'safe', 'danger words open the safe screen here too', p.js('UI.sheet')); c.page(p, 'planning')
c.done()
