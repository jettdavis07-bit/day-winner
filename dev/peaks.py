"""Try mountain settings side by side: python dev/peaks.py out place 620x349 T "SHAPE/LOOK/DROP" ...   (numbers with commas; the place's mount layers are replaced by the ones given, + between layers)"""
import sys, json, re; sys.path.insert(0, 'dev'); from cdp import Browser
out, place, size, T = sys.argv[1:5]; w, h = map(int, size.split('x')); vs = sys.argv[5:]; cols = max(1, 1880 // (w + 8)); phone = w < h
with Browser() as b:
    p = b.page((w + 8) * min(cols, len(vs)) + 8, (h + 8) * -(-len(vs) // cols) + 8); src = open('app/scene.js', encoding='utf-8').read()
    p.open('T=1&w=8&h=8', page='scene.html'); p.wait(.3); p.js('document.body.innerHTML="<div id=g style=\\"display:grid;grid-template-columns:repeat(%d,%dpx);gap:8px;padding:8px\\"></div>"' % (cols, w))
    i = src.index("{ id: '%s'" % place); j = src.index("    ] },", i); block = src[i:j]
    for n, v in enumerate(vs):
        ls = [l for l in block.split('\n') if "['mount'" not in l]; mk = ["      ['mount', { SHAPE: [%s], LOOK: [%s], DROP: [%s] }]," % tuple(x.split('/')) for x in v.split('+')]; q = src[:i] + '\n'.join(ls[:1] + mk + ls[1:]) + src[j:]
        p.js('(async()=>{(0,eval)(' + json.dumps(q) + '); const c=document.createElement("canvas"); c.width=c.height=8; const s=DayScene.create(c,{}).at(12); const k=await s.snap({date:"2026-12-27",place:"%s",T:%s,home:1,horizon:%s,sunAt:%s,cabin:%s,fade:0,calm:1},%d,%d); const f=document.createElement("figure"),t=document.createElement("figcaption"); t.textContent="%s"; f.append(k,t); g.append(f); s.destroy()})()' % (place, T, .46 if phone else .34, .70 if phone else .72, .24 if phone else .58, w, h, v)); p.wait(until='document.querySelectorAll("figure").length>=%d' % (n + 1), timeout=30)
    p.wait(.2); p.shot(out); print(out, p.errors[:3])
