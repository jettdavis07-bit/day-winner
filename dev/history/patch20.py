import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/core.js',[
 ("  const fillTask = t => { const o = Object.assign(clone(TASK), t); if (!o.id) o.id = uid(); o.mins = Math.max(1, +o.mins || 30); o.title = String(o.title || ''); return o; };",
  """  const text = v => (typeof v === 'string' ? v : v == null || typeof v === 'object' ? '' : String(v));
  /** One odd field never stops the page from opening. Ids made up here are the same every time, so nothing looks changed. */
  const fillTask = (t, i) => {
    const o = Object.assign(clone(TASK), t); for (const k in TASK) if (typeof TASK[k] === 'string') o[k] = text(o[k]); else if (Array.isArray(TASK[k]) && !Array.isArray(o[k])) o[k] = [];
    if (!o.id) o.id = 'x' + (+i || 0) + o.title.slice(0, 24); o.mins = Math.max(1, +o.mins || 30); return o;
  };"""),
 ("      out.parked = out.parked.filter(isObj);","      out.parked = out.parked.filter(isObj).map((p, i) => (typeof p.text === 'string' && p.id ? p : Object.assign({}, p, { text: text(p.text), id: p.id || 'x' + i + text(p.text).slice(0, 24) })));"),
 ("      const live_ = { main: S.main, days: S.days }, out = clone(merge(after, before, live_)),","""      const live_ = snapshot(); live_.main.saved = after.main.saved; for (const k in live_.days) if (after.days[k]) live_.days[k].saved = after.days[k].saved;      // being saved since isn't a change
      const out = clone(merge(after, before, live_)),"""),
])
