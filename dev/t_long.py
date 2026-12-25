from t_lib import *
c = Check('long words and long titles'); W = 'x' * 200; T = 'Rewrite the introduction, methods and discussion sections of the group chemistry report so that they match the new data and the professor’s comments from last Thursday'
with Browser() as b:
    for w, h, m in ((360, 640, True), (700, 650, False), (1280, 720, False)):
        for name, t in (('word', W), ('title', T)):
            p = b.page(w, h, m); p.open(f'data=lived&now=2026-12-26T09:40&patch=for(const k in store)(store[k].tasks||[]).forEach(t=>{{t.title="{t}";t.first="{t}";t.finish="{t}"}});store.main.parked.push({{id:"zz",text:"{t}",t:1}});store["day-"+dk(-1)]={{tasks:[task("ov","{t}")]}};store["day-"+dk(2)].fun="{t}"', settle=1); W_ = 'Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - innerWidth'
            c.ok(p.js(W_) <= 0, f'{name} {w}: page', p.js(W_)); wide = "[...document.querySelectorAll('#sheet *')].filter(e=>e.getBoundingClientRect().right>document.querySelector('#sheet').getBoundingClientRect().right+1&&getComputedStyle(e).position!=='absolute').map(e=>e.className||e.tagName).slice(0,4)"
            for s, a in (('finish', None), ('pick', {}), ('coach', {}), ('suns', {}), ('task', None), ('day', {'k': '2026-12-28'}), ('settings', {}), ('shrink', None)):
                p.js({'finish': 'ACT.finish(); UI.args.each=true; UI.draw()', 'task': 'UI.open("task",{id:Core.pick().id})', 'shrink': 'UI.open("shrink",{id:Core.pick().id})'}.get(s) or f'UI.open("{s}",{json.dumps(a)})'); r = p.js(wide); c.ok(not r, f'{name} {w}: {s}', r)
                if s == 'finish': p.js('ACT.fnextstep()'); r = p.js(wide); c.ok(not r, f'{name} {w}: finish 2', r)
            p.js('UI.close()'); 
            if name == 'title': p.shot(f'long{w}')
            p.js('App.start(Core.pick(),5)'); p.wait(.3); c.ok(p.js(W_) <= 0, f'{name} {w}: running', p.js(W_)); c.page(p, f'{name} {w}'); p.close()
    b.montage('m_long', ['long360', 'long700', 'long1280'], .7)
c.done()
