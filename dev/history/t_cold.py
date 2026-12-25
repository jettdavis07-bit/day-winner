import sys, time; sys.path.insert(0,'dev'); from cdp import Browser
with Browser(alone=True) as b:
    for w,h,m,d in ((1280,800,False,1.5),(390,844,True,3)):
        for q in ('cold=1','warm=1'):
            p=b.page(w,h,m,d); p.open(f'data=user&now=2026-12-26T08:10&{q}'); seen=[]
            for i in range(9): seen.append((round(p.js('performance.now()')), p.js('(()=>{const n=document.querySelector(".in");return n?+getComputedStyle(n.querySelector(".top")||n).opacity:-1})()'), p.js('+getComputedStyle(document.querySelector("#scene")).opacity'))); time.sleep(.35)
            print(w,q,[x for x in p.js('MARKS')]); print('   text/scene opacity over time', [(a,round(o,2),round(s,2)) for a,o,s in seen], p.errors[:2]); p.close()
