import io,re
f='app/ui.js'; s=io.open(f,encoding='utf-8').read()
# tidy numbers like 2.900 -> 2.9
s=re.sub(r'(?<![\w.])(-?\d*\.\d*?[1-9])0+(?=[^\d\w.])',r'\1',s)
s=s.replace("  window.UI = {","  window.ACT = {};    // what a press on [data-a] does\n  window.FORM = {};   // what submitting [data-f] does\n  window.UI = {")
io.open(f,'w',encoding='utf-8',newline='\n').write(s)
f='app/core.js'; s=io.open(f,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
rep("const bigOf = d => d.tasks.find(t => t.big) || null;\n  const openOf = d => d.tasks.filter(t => !t.done);",
    "const live = d => d.tasks.filter(t => !t.gone);                 // let go of, but never destroyed\n  const bigOf = d => live(d).find(t => t.big) || null;\n  const openOf = d => live(d).filter(t => !t.done);")
rep("if (d.result === 'won' || (b ? b.done : d.tasks.length && d.tasks.every(t => t.done))) return 2;",
    "const all = live(d); if (d.result === 'won' || (b ? b.done : all.length && all.every(t => t.done))) return 2;")
rep("|| d.tasks.some(t => t.done) ? 1 : 0;","|| all.some(t => t.done) ? 1 : 0;")
rep("const d = day(k), t = d.now && d.tasks.find(x => x.id === d.now && !x.done);\n    return t || d.tasks.find(x => x.big && !x.done) || openOf(d).sort(byTime)[0] || null;",
    "const list = openOf(day(k)), now_ = day(k).now;\n    return list.find(x => x.id === now_) || list.find(x => x.big) || list.sort(byTime)[0] || null;")
rep("for (const t of openOf(S.days[q])) if (!t.gone) out.push({ t, k: q });","for (const t of openOf(S.days[q])) out.push({ t, k: q });")
rep("S.days[k].tasks.length || S.days[k].off)).sort();","live(S.days[k]).length || S.days[k].off)).sort();")
rep("    day, edit, bigOf, openOf,","    day, edit, live, bigOf, openOf,")
rep("  const park = text =>","  /** Let go of something. It stays in the record, out of sight, and can come back with undo. */\n  function drop(id) { const f = find(id); if (f) { f.t.gone = now(); return true; } const i = S.main.parked.findIndex(p => p.id === id); if (i >= 0) { S.main.parked.splice(i, 1); return true; } return false; }\n  const park = text =>")
rep("move, lift, setBig, add, park,","move, lift, drop, setBig, add, park,")
io.open(f,'w',encoding='utf-8',newline='\n').write(s); print('ok')
