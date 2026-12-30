"""Can the words under the horizon and in every pop-up be read, at night and in the day page? Compares each word with the plain colour behind it (4.5:1, or 3:1 for big bold).
python dev/t_contrast.py night|day [skydate]     day forces the light page, as "Keep the page dark" off and the sun up does"""
from t_floors import *
mode = sys.argv[1]; date = sys.argv[2] if len(sys.argv) > 2 else '2026-12-29'; c = Check(f'contrast {mode} {date}')
Q = f'data=lived&now={date}T08:10&patch=store.main.set.theme="{"light" if mode == "day" else "dark"}";const t=store["day-"+dk(0)].tasks[0];t.subs=[{{id:"s1",text:"Find the prompt",done:null}},{{id:"s2",text:"Copy it",done:1}}];t.links=[{{url:"https://example.com/c",name:"Course page"}}];store.coach.about=[{{id:"a1",text:"Works best after a walk",t:1}}]'
def look(p, where):
    if p.js('!!document.querySelector("#sheet[open] #pane")'): p.wait(until='getComputedStyle(document.querySelector("#sheet[open] #pane")).opacity === "1"', timeout=4)
    if p.js('!!document.querySelector("#toast.on")'): p.wait(until='getComputedStyle(document.querySelector("#toast")).opacity === "1"', timeout=4)
    bad = p.js(CONTRAST); c.ok(not bad, where, bad[:5])
with Browser() as b:
    p = b.page(1280, 800); p.open(Q, settle=1.2); p.wait(1.8)      # the page's colours take 1.6 s to turn
    c.ok(p.js('document.documentElement.dataset.light') == mode, 'the page is in ' + mode + ' colours', p.js('document.documentElement.dataset.light')); look(p, 'the cards')
    p.js('document.querySelector("#left").open=true'); look(p, 'still open from before'); p.js('UI.toast("Moved to tomorrow.", {run(){}})'); p.wait(until='getComputedStyle(document.querySelector("#toast")).opacity === "1"', timeout=4); look(p, 'the word at the bottom')
    for name, js in POPS.items(): p.js('UI.close(true)'); p.js(js); p.wait(1.2 if name in ('coach2', 'share') else .4); look(p, name)
    p.js('UI.close(true)'); p.js('ACT.finish(); ACT.fhow({dataset:{x:"not"}}); ACT.fwhy({dataset:{x:"big"}})'); p.wait(.4); look(p, 'finish, not today')
    p.js('UI.close(true)'); p.js('UI.open("walk",{said:[]}); ACT.walkpick({dataset:{x:"big"}})'); p.wait(.4); look(p, 'walk, a question')
    p.js('UI.close(true)'); p.click('.b.main'); p.wait(1); p.js('SKIP(301000)'); p.wait(until='UI.sheet==="time"', timeout=6); p.wait(.5); look(p, 'the bell'); p.js('ACT.tnote()'); p.wait(.4); look(p, 'the bell: a way back in'); c.page(p, 'contrast')
c.done()
