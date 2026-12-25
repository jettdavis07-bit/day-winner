import io,re
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/core.js',[
 # wall-clock minutes, right on the two days a year the clocks change
 ("  const minuteOf = (t, k) => { const d = noon(k); d.setHours(0, 0, 0, 0); return (t - d) / MIN; };","  const minuteOf = (t, k) => { const d = new Date(t); return between(k, ymd(d)) * 1440 + d.getHours() * 60 + d.getMinutes() + d.getSeconds() / 60; };"),
 # one document that can't be saved never holds up the others
 ("      for (const id of dirty()) { docOf(id).saved = now(); const body = clone(docOf(id)); await col.doc(id).set(body); base[id] = body; }\n      fails = 0;","""      let bad = null;
      for (const id of dirty()) {
        docOf(id).saved = now(); const body = clone(docOf(id));
        try { await col.doc(id).set(body); base[id] = body; } catch (e) { bad = e; if (!/invalid_argument|too_large/.test((e && e.code) || '')) break; }   // this one won't go in, the rest still can
      }
      if (bad) throw bad;
      fails = 0;"""),
 ("  function hold() { const t = S.main.timer; if (t && t.run) { t.segs.push([t.run, now()]); t.run = null; } }","  function hold(t) { t = t || S.main.timer; if (t && t.run) { t.segs.push([t.run, now()]); t.run = null; } }"),
 ("  /** Stop the timer and write down what happened. `count` caps the minutes when the bell went a while ago. */\n  function end(o) {\n    const t = S.main.timer; if (!t) return null; o = o || {};\n    hold(); S.main.timer = null;\n    let left = o.count == null ? Infinity : o.count * MIN;",
  """  /** Stop the timer and write down what happened. `count` caps the minutes when the bell went a while ago.
      A timer nobody came back to never counts for more than was planned, however long it sat there. */
  function end(o) {
    o = o || {}; const t = o.of || S.main.timer; if (!t) return null; const old = stale(t);
    hold(t); if (t === S.main.timer) S.main.timer = null;
    let left = o.count != null ? o.count * MIN : old ? t.target || 25 * MIN : Infinity;"""),
 ("  /** Paused on another day, or its bell went and nobody came back. */","  /** Set an old unanswered timer aside, so starting something new doesn't answer for it. */\n  function aside() { const t = S.main.timer; if (t && stale(t)) { hold(t); S.main.stray = t; S.main.timer = null; } }\n  /** Paused on another day, or its bell went and nobody came back. */"),
 ("  /** Put things back exactly as they were a moment ago. */\n  function restore(s) { S.main = clone(s.main); for (const k of Object.keys(S.days)) if (!(k in s.days)) S.days[k] = blankDay(); for (const k in s.days) S.days[k] = clone(s.days[k]); save(); }",
  """  /** Take back one change. Call this right after making it, with how things were before, and run the result to undo.
      Only that change is reversed: whatever happened since, here or on another device, stays. */
  function undo(before) {
    const after = snapshot();
    return () => {
      const out = clone(merge(after, before, { main: S.main, days: S.days })); S.main = out.main;
      for (const k of new Set([...Object.keys(S.days), ...Object.keys(out.days)])) S.days[k] = out.days[k] || blankDay();
      save();
    };
  }
  /** Bring a saved copy back. Its days replace the same days here; everything else is added to what's here. */
  function bringBack(all) {
    if (!isObj(all) || !isObj(all.days)) throw new Error('not a Day winner file');
    const main = Object.assign({}, all); delete main.days; delete main.coach; delete main.timer; delete main.stray;
    S.main = clone(merge(blankMain(), S.main, fill('main', main))); if (isObj(all.coach)) S.coach = clone(merge(blankCoach(), S.coach, fill('coach', all.coach)));
    for (const k in all.days) if (isDate(k) && isObj(all.days[k])) S.days[k] = fill('day-' + k, clone(all.days[k]));
  }"""),
 ("elapsed, begin, hold, resume, end, stale, totals, notes, snapshot, restore,","elapsed, begin, hold, resume, end, aside, stale, totals, notes, snapshot, undo, bringBack,"),
])
sub('app/coach.js',[
 ("if (S.coach.msgs.length > 80) S.coach.msgs.splice(0, S.coach.msgs.length - 80); return S.coach.msgs[S.coach.msgs.length - 1]; }","let size = 0, keep = 0; for (let i = S.coach.msgs.length - 1; i >= 0 && keep < 60 && size < 60000; i--) { size += S.coach.msgs[i].text.length; keep++; } S.coach.msgs.splice(0, S.coach.msgs.length - keep); return S.coach.msgs[S.coach.msgs.length - 1]; }   // the talk stays small enough to save"),
])
s=io.open('app/app.js',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
r("  async function win(before) {\n    st = 'won';","  const back = (before, ms) => { const f = C.undo(before); return { run: () => { f(); App.refresh(ms); } }; };\n  async function win(before) {\n    const undo = before && back(before, 1200); st = 'won';")
r("if (before) UI.toast('Done.', { run: () => { C.restore(before); App.refresh(1200); } }); opens();","if (undo) UI.toast('Done.', undo); opens();")
r("  async function sunset(before) {\n","  async function sunset(before) {\n    const undo = before && back(before, 1800);\n")
r("if (before) UI.toast('Day finished.', { run: () => { C.restore(before); App.refresh(1800); } });","if (undo) UI.toast('Day finished.', undo);")
r("UI.toast('Done.', { run: () => { C.restore(before); App.refresh(); } });","UI.toast('Done.', back(before));")
r("UI.toast(`Moved to ${C.near(to)}.`, { run: () => { C.restore(before); App.refresh(); } });","UI.toast(`Moved to ${C.near(to)}.`, back(before));")
r("UI.toast(to === 'later' ? 'Parked in Later.' : `Moved to ${C.near(to)}.`, { run: () => { C.restore(before); App.refresh(); } });","UI.toast(to === 'later' ? 'Parked in Later.' : `Moved to ${C.near(to)}.`, back(before));")
r("UI.toast('On today.', { run: () => { C.restore(before); refresh(); } });","UI.toast('On today.', back(before));")
r("C.load(a.data); C.save(true); UI.close(); had = null; heroKey = ''; refresh(1500); had = C.suns().length; UI.toast('Your days are back.', { run: () => { C.restore(before); refresh(); } });","C.bringBack(a.data); C.save(true); UI.close(); had = null; heroKey = ''; refresh(1500); had = C.suns().length; UI.toast('Your days are back.', back(before));")
r("    LINK, install: '',","    LINK, back, install: '',")
r("const k = C.today(), f = C.find(t.id); if (S.main.timer) C.end();","const k = C.today(), f = C.find(t.id); C.aside(); if (S.main.timer) C.end();")
r("    rest(mins) { if (S.main.timer) {","    rest(mins) { C.aside(); if (S.main.timer) {")
r("to = C.nextOpen(); if (S.main.timer) C.end();","to = C.nextOpen(); C.aside(); if (S.main.timer) C.end();")
r("const before = C.snapshot(), T = S.main.timer, k = C.today(); let f = C.find(id);","const before = C.snapshot(), T = S.main.timer, k = C.today(), had2 = C.level(C.day(k)) === 2; let f = C.find(id);")
r("if (f.t.big || C.level(d) === 2) return win(before);","if (!had2 && C.level(d) === 2) return win(before);                          // the big moment once a day, not for every small thing after it")
r("    const T = S.main.timer, tr = C.saver.trouble;\n    if (T && C.stale(T)) {","    const T = S.main.stray || S.main.timer, tr = C.saver.trouble;\n    if (T && (T === S.main.stray || C.stale(T))) {")
r("oldyes: el => { const T = S.main.timer; App.moved(T, true); C.end({ status: 'partly', count: +el.dataset.x }); C.save(true); refresh(); UI.toast('Counted.'); opens(); }, oldno: () => { S.main.timer = null; C.save(true); refresh(); },","oldyes: el => { const before = C.snapshot(), T = S.main.stray || S.main.timer; App.moved(T, true); C.end({ of: T, status: 'partly', count: +el.dataset.x }); S.main.stray = null; C.save(true); refresh(); UI.toast('Counted.', back(before)); opens(); }, oldno: () => { const before = C.snapshot(); if (S.main.stray) S.main.stray = null; else S.main.timer = null; C.save(true); refresh(); UI.toast('Left out.', back(before)); },")
io.open('app/app.js','w',encoding='utf-8',newline='\n').write(s)
s=io.open('app/sheets.js',encoding='utf-8').read()
r("UI.toast(k === C.today() ? 'That’s the one.' : `Set for ${C.near(k)}.`, { run: () => { C.restore(before); App.refresh(); } });","UI.toast(k === C.today() ? 'That’s the one.' : `Set for ${C.near(k)}.`, App.back(before));")
r("UI.toast('Today just got smaller.', { run: () => { C.restore(before); App.refresh(); } });","UI.toast('Today just got smaller.', App.back(before));")
r("UI.toast('Let go.', { run: () => { C.restore(before); App.refresh(); } });","UI.toast('Let go.', App.back(before));")
r("UI.toast('That’s the plan.', { run: () => { C.restore(before); App.refresh(); } });","UI.toast('That’s the plan.', App.back(before));")
r("const k = C.today(), d = C.edit(k), big = C.bigOf(d), before = C.snapshot(), rest = toPlace();","C.aside(); if (S.main.timer) C.end(); const k = C.today(), d = C.edit(k), big = C.bigOf(d), before = C.snapshot(), rest = toPlace();")
io.open('app/sheets.js','w',encoding='utf-8',newline='\n').write(s)
sub('app/core.js',[("  const blankMain = () => ({ v: 1, loops: [], parked: [], timer: null,","  const blankMain = () => ({ v: 1, loops: [], parked: [], timer: null, stray: null,")])
sub('app/core.js',[("      if (out.timer && !(isObj(out.timer) && Array.isArray(out.timer.segs))) out.timer = null;","      for (const k of ['timer', 'stray']) if (out[k] && !(isObj(out[k]) && Array.isArray(out[k].segs))) out[k] = null;")])
