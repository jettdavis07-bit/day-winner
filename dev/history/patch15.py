import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/core.js',[
 ("  // ---------------------------------------------------------------- saving\n","""  /** A day has one big thing. If two arrive from two places, the one already saved keeps its spot. */
  function oneBig(d, saved) {
    const l = isObj(d) && Array.isArray(d.tasks) ? d.tasks.filter(t => t.big && !t.gone) : []; if (l.length < 2) return d;
    const was = new Set(((saved && saved.tasks) || []).filter(t => t.big).map(t => t.id)), keep = l.find(t => was.has(t.id)) || l[0]; l.forEach(t => { t.big = t === keep; }); return d;
  }

  // ---------------------------------------------------------------- saving
"""),
 ("      setDoc(d.id, clone(merge(b, docOf(d.id) || blank(d.id), theirs))); base[d.id] = theirs;","      setDoc(d.id, oneBig(clone(merge(b, docOf(d.id) || blank(d.id), theirs)), theirs)); base[d.id] = theirs;"),
 ("setDoc(id, clone(newer ? merge(fill(id, was), theirs, fill(id, mine)) : merge(fill(id, was), fill(id, mine), theirs)));","setDoc(id, oneBig(clone(newer ? merge(fill(id, was), theirs, fill(id, mine)) : merge(fill(id, was), fill(id, mine), theirs)), theirs));"),
 ("if (isObj(d)) setDoc(id, clone(merge(blank(id), docOf(id) || blank(id), fill(id, d)))); };","if (isObj(d)) { const was = docOf(id) || blank(id); setDoc(id, oneBig(clone(merge(blank(id), was, fill(id, d))), was)); } };"),
])
sub('app/app.js',[
 ("    startany: () => { const t = C.add('One real thing', C.today(), { big: true }); App.start(t); },","    startany: () => { const t = C.add('One real thing', C.today(), { big: true }); App.start(t); S.main.timer.any = 1; },"),
 ("    await C.open(); Sound.set(S.main.set.sound);","    await C.open(); joinUp(); Sound.set(S.main.set.sound);"),
 ("  // ================================================================ opening\n","""  // ================================================================ opening
  /** They started before their days had loaded. Now that the days are here, the session belongs to the real task. */
  function joinUp() {
    const T = S.main.timer; if (!T || !T.any || !C.saver.sure) return; delete T.any;
    const l = C.openOf(C.day()).filter(t => t.id !== T.taskId), real = l.find(t => t.big) || l[0]; if (real) { C.lift(T.taskId); T.taskId = real.id; T.title = real.title; } C.save();
  }
"""),
 ("    C.onChange(why => { if (why === 'mine') return;","    C.onChange(why => { if (why === 'mine') return; if (why === 'theirs') joinUp();"),
])
