"""Pictures of the places the 44 px fix touches. python dev/x_tpics.py 390x844 tag"""
from x_lib import *
w, h = size(sys.argv[1]); tag = sys.argv[2]; MORE = '&patch=' + ';'.join(['const t=store["day-"+dk(0)].tasks[0]', 't.subs=[{id:"s1",text:"Find the prompt",done:null},{id:"s2",text:"Copy the question",done:null}]', 't.links=[{url:"https://example.com/course",name:"Course page"}]', 'store.coach.about=[{id:"a1",text:"Works best after a walk",t:1}]', 'store["day-"+dk(1)].tasks[0].slips=3'])
with Browser() as b:
    p = b.page(w, h, mobile=w < 700); p.open(DAY + MORE, settle=.9); names = []
    def shot(n): p.shot(f'tp_{tag}_{n}'); names.append(f'tp_{tag}_{n}')
    p.js('document.querySelector("#later").scrollIntoView({block:"center"})'); p.wait(.3); shot('later')
    p.js(POPS['coach2']); p.wait(1.4); shot('coach'); p.js('UI.close(true)'); p.js(POPS['finish2']); p.wait(.5); p.js('document.querySelector(".then").scrollIntoView({block:"center"})'); p.wait(.2); shot('finish')
    p.js('UI.close(true)'); p.js(POPS['task']); p.wait(.5); p.js('document.querySelector(".steps, .lines.own").scrollIntoView({block:"center"})'); p.wait(.2); shot('task')
    p.js('UI.close(true)'); p.js(POPS['settings']); p.wait(.5); p.js('document.querySelector(".lines.own").scrollIntoView({block:"start"})'); p.wait(.2); shot('set1'); p.js('document.querySelector(".tags").scrollIntoView({block:"center"})'); p.wait(.2); shot('set2')
    p.js('UI.close(true)'); p.click('.b.main'); p.wait(1.1); p.js('ACT.drift()'); p.wait(.4); shot('drift')
    b.montage(f'tp_{tag}', names, .6 if w < 700 else .45)
