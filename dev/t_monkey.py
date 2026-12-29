"""python dev/t_monkey.py seed ...   Presses random things for ~45 s per seed and checks the page still makes sense after every step."""
import random, time
from t_lib import *
CHECK = r'''(()=>{ const bad=[], S=Core.S, vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=="hidden"&&s.display!=="none"};
 const t=document.body.innerText; const m=/undefined|NaN|\[object|&(amp|lt|gt|quot|#39);|Invalid Date|\bnull\b/.exec(t); if(m) bad.push("odd text: "+t.slice(Math.max(0,m.index-60),m.index+60).replace(/\n/g," / "));
 if(document.documentElement.scrollWidth>innerWidth+1) bad.push("sideways scroll "+document.documentElement.scrollWidth+" > "+innerWidth);
 for(const k in S.days){ const l=S.days[k].tasks.filter(t=>!t.gone); if(l.filter(t=>t.big).length>1) bad.push("two big tasks on "+k); if(l.some(t=>!t.title.trim())) bad.push("empty title on "+k); for(const b of S.days[k].blocks) if(!(b.mins>=0&&b.mins<=600)) bad.push("block of "+b.mins+" min on "+k); }
 const ids={}; for(const k in S.days) S.days[k].tasks.filter(t=>!t.gone).forEach(t=>{ if(ids[t.id]) bad.push("task twice: "+t.title.slice(0,30)+" on "+ids[t.id]+" and "+k); ids[t.id]=k; }); S.main.parked.forEach(p=>{ if(ids[p.id]) bad.push("task on "+ids[p.id]+" and in Later: "+p.text.slice(0,30)); });
 const d=document.querySelector("#sheet"); if(d.open){ if(!UI.sheet) bad.push("a pop-up is open but nothing is in it"); if(!d.innerText.trim()) bad.push("empty pop-up "+UI.sheet); if(![...d.querySelectorAll("button,a,input,textarea")].some(e=>vis(e)&&!e.disabled)) bad.push("no way out of "+UI.sheet); if(!d.contains(document.activeElement)) bad.push("focus fell out of "+UI.sheet); } else if(UI.sheet) bad.push("sheet "+UI.sheet+" is set but closed");
 if(!document.body.classList.contains("moment")){ const h=document.querySelector("#hero"); if(h.innerText.trim().length<8) bad.push("empty top"); if(!d.open&&![...document.querySelectorAll("#hero button,#hero input")].some(vis)) bad.push("nothing to press up top: "+h.innerText.slice(0,80)); }
 const T=S.main.timer; if(T&&!(Core.elapsed(T)>=0)) bad.push("timer below zero"); return bad; })()'''
LIST = '''(()=>{ const root=document.querySelector("#sheet").open?document.querySelector("#sheet"):document.body; return [...root.querySelectorAll("button,summary,input,textarea,label.file")].map((e,i)=>{ e.dataset.mk=i; const r=e.getBoundingClientRect(), s=getComputedStyle(e); return r.width&&r.height&&!e.disabled&&s.visibility!=="hidden"&&e.type!=="file"&&!e.closest("claude-share")?[i,e.tagName,e.type||"",e.dataset.a||e.dataset.f||e.id||"",(e.innerText||e.getAttribute("aria-label")||"").slice(0,30)]:null }).filter(Boolean) })()'''
WORDS = ['Finish the lab report', 'a', 'x' * 180, '<b>hi</b> & "quotes" \' | || \\n', 'call mom; buy milk; the big essay is due friday', '🙂🙂 emoji task', 'ünïcödé 中文 العربية', '   ', '9', 'Email Sam: about (the) thing, please - now']
seeds = [int(x) for x in sys.argv[1:]]; wrong = 0
with Browser() as b:
    for seed in seeds:
        R = random.Random(seed); c = Check(f'robot {seed}'); phone = R.random() < .6; p = b.page(*( (R.choice([360, 390, 430]), R.choice([640, 780, 844]), True) if phone else (R.choice([700, 1024, 1366]), R.choice([650, 768]), False)))
        q = f"data={R.choice(['none','lived','lived','user'])}&now={R.choice(['2026-12-24T23:05','2026-12-25T09:20','2026-12-26T08:10','2026-12-26T18:57','2026-12-27T01:10','2026-12-31T23:50'])}&claude={R.choice(['full','full','db','off'])}&slow=60"; p.open(q, settle=1); log = []; end = time.time() + 44 / len(seeds) - 2
        while time.time() < end and len(c.bad) < 3:
            try:
                k = R.random(); L = p.js(LIST)
                if k < .07: m = R.choice([1, 5, 11, 26, 90, 400, 900]); p.js(f'SKIP({m}*60000+500)'); log.append(f'+{m} min'); p.wait(.35)
                elif k < .09: p.js('scrollTo(0, Math.random()*2000)'); log.append('scroll')
                elif k < .11: p.key('Escape'); log.append('Esc')
                elif k < .13: p.js('MOCK.fire()'); log.append('sync')
                elif L:
                    i, tag, typ, a, txt = R.choice(L); log.append(f'{a}[{txt}]')
                    if tag in ('INPUT', 'TEXTAREA') and typ not in ('checkbox', 'radio'):
                        v = {'time': R.choice(['06:15', '22:40', '']), 'date': R.choice(['2026-12-28', '2027-01-02', ''])}.get(typ) if typ in ('time', 'date') else R.choice(WORDS)
                        p.js(f'(()=>{{const e=document.querySelector("[data-mk=\'{i}\']"); if(!e) return; e.focus(); e.value={json.dumps(v)}; e.dispatchEvent(new Event("input",{{bubbles:true}})); e.dispatchEvent(new Event("change",{{bubbles:true}}))}})()')
                        if R.random() < .6 and typ == 'text' or (tag == 'INPUT' and R.random() < .5): p.key('Enter')
                    else: p.js(f'(()=>{{const e=document.querySelector("[data-mk=\'{i}\']"); if(e) e.click()}})()')
                p.wait(R.choice([.03, .08, .2]))
                if p.js('document.body.classList.contains("moment")') and R.random() < .8: p.wait(.6); p.at(20, 200) if not phone else p.at(20, 200)
                bad = p.js(CHECK)
                if bad: p.wait(.35); bad = [x for x in p.js(CHECK) if x in bad]
                if bad or p.errors: c.ok(False, f'{q} {p.w}x{p.h} after ' + ' > '.join(log[-7:]), bad + p.errors[:2]); p.errors.clear(); log.append('***')
            except (RuntimeError, LookupError) as e: c.ok(False, 'driver: ' + ' > '.join(log[-5:]), str(e)[:300])
        c.good = len(log); p.close(); print(f'robot {seed}: {len(log)} steps, {len(c.bad)} problems', flush=True); wrong += len(c.bad)
sys.exit(1 if wrong else 0)
