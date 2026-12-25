import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/core.js',[
 ("  /** A day has one big thing. If two arrive","""  /** Where every task is: id to [[day or 'later', task], ...]. */
  function places(main, days) {
    const m = new Map(), put = (id, k, t) => { if (!m.has(id)) m.set(id, []); m.get(id).push([k, t]); };
    for (const k of Object.keys(days).sort()) days[k].tasks.forEach(t => put(t.id, k, t)); main.parked.forEach(p => put(p.id, 'later', p)); return m;
  }
  const without = (main, days, id, k) => { if (k === 'later') main.parked = main.parked.filter(p => p.id !== id); else days[k].tasks = days[k].tasks.filter(t => t.id !== id); };
  /** Moved here and edited there at the same moment can leave one task in two places. Keep the finished one, else the later day. */
  function onePlace(main, days) {
    for (const [id, l] of places(main, days)) if (l.length > 1) { const d = l.filter(x => x[0] !== 'later'), keep = d.find(x => x[1].done) || d[d.length - 1] || l[0]; l.forEach(x => { if (x !== keep) without(main, days, id, x[0]); }); }
  }
  /** A day has one big thing. If two arrive"""),
 ("    const seen = new Set();\n    for (const d of snap.docs) {","    const seen = new Set(); let mixed = false;\n    for (const d of snap.docs) {"),
 ("      if (base[d.id] && same(b, theirs)) continue;\n","      if (base[d.id] && same(b, theirs)) continue;\n      if (docOf(d.id) && !same(docOf(d.id), b)) mixed = true;       // changed here and elsewhere\n"),
 ("      if (!saver.sure) { saver.sure = true; saver.slow = false; recall(); rejoin(); if (dirty().length) save(true); }\n    }\n","      if (!saver.sure) { saver.sure = true; saver.slow = false; recall(); rejoin(); mixed = mixed || dirty().length > 0; if (mixed) onePlace(S.main, S.days); if (dirty().length) save(true); }\n      else if (mixed) { onePlace(S.main, S.days); if (dirty().length) save(); }\n    }\n"),
 ("      const out = clone(merge(after, before, { main: S.main, days: S.days })); S.main = out.main;\n","""      const live_ = { main: S.main, days: S.days }, out = clone(merge(after, before, live_)), was = places(before.main, before.days), then = places(after.main, after.days), at = places(live_.main, live_.days);
      for (const [id, l] of places(out.main, out.days)) if (l.length > 1 && was.has(id)) {                     // it goes back to where it was, with any edits made since
        const [k, t] = was.get(id)[0]; l.forEach(x => { if (x[0] !== k) without(out.main, out.days, id, x[0]); });
        const a = then.get(id), n = at.get(id), here = k !== 'later' && out.days[k].tasks.find(x => x.id === id); if (here && a && n && a[0][0] !== 'later' && n[0][0] !== 'later') Object.assign(here, clone(merge(a[0][1], t, n[0][1])));
      }
      S.main = out.main;
"""),
])
sub('app/app.css',[("h1, h2, h3, p, ul, ol, dl, dd { margin: 0; padding: 0; }","h1, h2, h3, p, ul, ol, dl, dd { margin: 0; padding: 0; }\nh1, h2, h3, p, b, small, li, dd, dt, a, label { overflow-wrap: anywhere; }                                   /* one endless word never widens the page */\n.b, .b *, .bar b { overflow-wrap: normal; }")])
