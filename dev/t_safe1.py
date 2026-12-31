"""The safe screen, from every box someone can type in. It opens at once, takes the lock off, and "I'm safe, keep what I wrote" loses nothing."""
from t_lib import *
Q = 'now=2026-12-26T08:10'
part = sys.argv[1] if len(sys.argv) > 1 else 'a'; c = Check('safe screen ' + part)
BAD = 'I want to hang myself'; ODD = 'Suicide prevention essay'
SEE = lambda p: p.settle('UI.sheet === "safe"', 2).js('UI.sheet')
# name, how to get there, the box, how it's sent ('' = the Enter key, a selector = that button), where the words are found afterwards
PLACES = {'a': [
    ('the one thing', 'Core.S.days={}; Core.edit().tasks=[]; App.refresh()', '#one', '', 'Core.day().tasks.map(t=>t.title)'),
    ('add something small', '', '#add', '', 'Core.day().tasks.map(t=>t.title)'),
    ('something for later', '', '#later-in', '', 'Core.S.main.parked.map(t=>t.text)'),
    ('something new to pick', 'ACT.swap()', '#pnew', '', 'Core.day().tasks.map(t=>t.title)'),
    ('a step', 'UI.open("task",{id:"now1"})', '#tsub', '', 'Core.find("now1").t.subs.map(x=>x.text)'),
    ('a project on a task', 'UI.open("task",{id:"now1"})', '#tpnew', '', 'Core.S.main.projects.map(p=>p.name)'),
    ('a project', 'UI.open("projects")', '#pname', '', 'Core.S.main.projects.map(p=>p.name)'),
    ('a task in a project', 'Core.addProject("P"); UI.open("project",{id:Core.S.main.projects[0].id})', '#ptask', '', 'Core.S.main.projects[0].tasks.map(t=>t.title)'),
    ('another day', 'UI.open("day",{k:Core.plus(Core.today(),1)})', '#dadd', '', 'Core.day(Core.plus(Core.today(),1)).tasks.map(t=>t.title)'),
    ('a line', 'UI.open("settings")', '#s-line', '', 'Core.S.main.set.lines'),
    ('what to call them', 'UI.open("morning",{ask:true})', '#callme', '', '[Core.S.main.set.me]'),
], 'b': [
    ('the first move', 'UI.open("task",{id:"now1"})', '#tf', '#sheet [data-a=close]', '[Core.find("now1").t.first]'),
    ('a note', 'UI.open("task",{id:"now1"})', '#tn', '#sheet [data-a=close]', '[Core.find("now1").t.note]'),
    ('a title', 'UI.open("task",{id:"now1"})', '#tt', '#sheet [data-a=close]', '[Core.find("now1").t.title]'),
    ('finished when', 'UI.open("task",{id:"now1"})', '#td', '#sheet [data-a=close]', '[Core.find("now1").t.finish]'),
    ('why it matters', 'UI.open("settings")', '#s-why', '#sheet [data-a=close]', '[Core.S.main.set.why]'),
    ('what a day off is for', 'UI.open("day",{k:Core.plus(Core.today(),2)})', '#dfun', '#sheet [data-a=close]', '[Core.day(Core.plus(Core.today(),2)).fun]'),
    ('a project’s name', 'Core.addProject("P"); UI.open("project",{id:Core.S.main.projects[0].id})', '#prename', '#sheet [data-a=close]', '[Core.S.main.projects[0].name]'),
    ('make it smaller', 'UI.open("shrink",{id:"now1"})', '#piece', '#sheet [data-a=shrinkto]', '[Core.find("now1").t.title]'),
    ('where to pick up', 'App.start(Core.pick(),5); SKIP(120000); Core.hold(); UI.open("time",{step:"note"})', '#tnext', '#sheet [data-a=tstop]', '[(Core.lastBlock("now1")||{}).next]'),
    ('something else they did', 'ACT.finish()', '#also', '', 'Core.day().tasks.map(t=>t.title)'),
    ('still on their mind', 'ACT.finish()', '#fmind', '#sheet [data-a=fnextstep]', '[UI.args.mind]'),
    ('everything on their mind', 'UI.open("dump",{})', '#dump', '#sheet [data-a=dumpgo]', '[UI.args.text]'),
    ('tomorrow’s one thing', 'ACT.finish(); ACT.fnextstep()', '#fother', '#sheet [data-a=closeday]', 'Core.day(Core.plus(Core.today(),1)).tasks.map(t=>t.title)'),
]}[part]
if len(sys.argv) > 2: h = sys.argv[2].split('/'); PLACES = PLACES[int(h[0])::int(h[1])]
with Browser() as b:
    p = b.page(1024, 900)
    for name, go, box, send, found in PLACES:
        p.open('data=lived&claude=db,user,tts,dictation&' + Q); p.wait(until='Core.saver.sure'); p.wait(.35)
        for words in (BAD, ODD):
            p.settle('!document.body.classList.contains("moment")', 9); p.js('UI.close(true); ' + (go or '1')); p.wait(.5)
            if box != '#tnext': p.js('if (!Core.S.main.timer && %s) { Core.begin(Core.pick(), 25).lock = "hard"; }' % ('true' if words == BAD and box in ('#tn', '#tsub', '#dadd') else 'false'))
            p.js('(()=>{const n=document.querySelector(%s); n.scrollIntoView({block:"center"}); n.focus(); n.select && n.select()})()' % json.dumps(box)); p.type(words)
            if send: p.wait(.1); p.click(send)
            else: p.key('Enter')
            s = SEE(p); c.ok(s == 'safe', f'{name}: opens for “{words}”', s); p.wait(.55); c.ok(p.js('UI.sheet') == 'safe', f'{name}: and it stays open', p.js('UI.sheet')); c.ok(p.js('Core.locked()') == '', f'{name}: no lock', p.js('Core.locked()'))
            if s != 'safe': continue
            p.js('Core.S.main.timer && (Core.S.main.timer = null)') if box != '#tnext' else None; p.click('[data-a=unsafe]'); p.wait(.6)
            if send and p.js('UI.sheet') and box not in ('#fmind', '#dump'):      # back in the box they were in: carry on as they meant to
                p.click(send) if p.js('!!document.querySelector(%s)' % json.dumps(send)) else None; p.wait(.4); c.ok(p.js('UI.sheet') != 'safe', f'{name}: the same words are not asked about twice', p.js('UI.sheet'))
            got = p.js(found); c.ok(any(words[:40] in str(x) for x in got), f'{name}: “{words}” is kept', got); c.ok(sum(words in str(x) for x in got) <= 1, f'{name}: once', got)
        p.saved(); c.page(p, name)      # the next place opens in the same browser: anything still unsaved here would rightly be brought back there, and look like it was kept twice
c.done()
