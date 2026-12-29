import sys, json; sys.path.insert(0, 'dev'); from cdp import Browser
class Check:
    def __init__(s, name): s.name, s.good, s.bad = name, 0, []
    def ok(s, cond, what, got=None):
        if cond: s.good += 1
        else: s.bad.append(what + (f'   got: {got!r}'[:500] if got is not None else '')); print('  FAIL', s.name, '|', s.bad[-1], flush=True)
    def page(s, p, where=''): s.ok(not p.errors, 'no page errors ' + where, p.errors[:3]); p.errors.clear()
    def done(s): print(f'{s.name}: {s.good} passed, {len(s.bad)} failed', flush=True); sys.exit(1 if s.bad else 0)
DEEP = '''const inside=(a,b,path="")=>{ if(a&&typeof a==="object"){ if(Array.isArray(a)){ for(const [i,x] of a.entries()){ const y=x&&x.id?(b||[]).find(q=>q&&q.id===x.id):(b||[])[i]; const r=inside(x,y,path+"["+(x&&x.id||i)+"]"); if(r) return r; } return ""; } for(const k in a){ const r=inside(a[k],b==null?undefined:b[k],path+"."+k); if(r) return r; } return ""; } return a===b||(a==null&&b==null)?"":path+": "+JSON.stringify(a)+" became "+JSON.stringify(b); };'''
