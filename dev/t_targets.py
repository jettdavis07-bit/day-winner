"""Is every button, link and field at least 44 by 44 px to press? Looks at the small remove buttons, the short text links and the links inside sentences, on the page and in the pop-ups that have them.
python dev/t_targets.py 390x844"""
from t_floors import *
w, h = size(sys.argv[1]); c = Check('targets 44 px ' + sys.argv[1])
MORE = '&patch=' + ';'.join(['const t=store["day-"+dk(0)].tasks[0]', 't.subs=[{id:"s1",text:"Find the prompt",done:null},{id:"s2",text:"Copy the question",done:null}]', 't.links=[{url:"https://example.com/course",name:"Course page"}]',
    'store.coach.about=[{id:"a1",text:"Works best after a walk",t:1}]', 'store["day-"+dk(1)].tasks[0].slips=3'])
def look(p, where): bad = p.js(HIT); c.ok(not bad, where, bad[:6])
with Browser() as b:
    p = b.page(w, h, mobile=w < 700); p.open(DAY + MORE, settle=.9); look(p, 'the page before starting')
    for name, js in (('Ray, after an answer', POPS['coach2']), ('finish, tomorrow’s one thing', POPS['finish2']), ('a task with steps and a link', POPS['task']), ('settings', POPS['settings']), ('one question at a time', 'UI.open("walk",{said:[]}); ACT.walkpick({dataset:{x:"big"}})'), ('walk, the end', 'UI.args.n=9; UI.draw()'), ('morning', POPS['morning']), ('suns', POPS['suns']), ('projects', POPS['projects']), ('day', POPS['day'])):
        if name != 'walk, the end': p.js('UI.close(true)')
        p.js(js); p.wait(1.1 if 'Ray' in name else .45); look(p, name)
    p.js('UI.close(true)'); p.click('.b.main'); p.wait(1.1); p.js('ACT.drift()'); p.wait(.4); look(p, 'working: what was it?')
    p.js('SKIP(301000)'); p.wait(until='UI.sheet==="time"', timeout=6); p.wait(.5); look(p, 'the bell'); p.js('ACT.tnote()'); p.wait(.4); look(p, 'the bell: a way back in'); c.page(p, 'targets')
    # a day whose quote has a link to where it was said
    p.open('data=lived&now=2026-12-29T08:10', settle=.6); day = p.js('(()=>{for(let i=0;i<40;i++){const d=new Date(2026,11,29+i),k=d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");if(Ray.quoteFor(k).url)return k}return ""})()')
    if day: p.open(f'data=lived&now={day}T08:10', settle=.8); p.js(POPS['morning2']); p.wait(.5); c.ok(p.js('!!document.querySelector(".quote a")'), 'that day’s quote has its link', day); look(p, 'morning, quote with a link')
    else: c.ok(False, 'found a day whose quote has a link')
c.done()
