import io
f='app/core.js'; s=io.open(f,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:100]); s=s.replace(a,b)
rep("const KEY = 'daywinner.v1', PENDING = 'daywinner.pending';","const KEY = 'daywinner.v1', PENDING = 'daywinner.pending', APART = 'daywinner.apart';")
rep("""      for (const [id, was, mine] of p.docs) if (known(id)) setDoc(id, clone(merge(fill(id, was), fill(id, mine), docOf(id) || blank(id))));
    } catch (e) { /* nothing to bring back */ }
  }
  function keepLocal() { try { localStorage.setItem(KEY, JSON.stringify(whole())); saver.trouble = ''; } catch (e) { saver.trouble = 'full'; } }""",
"""      for (const [id, was, mine] of p.docs) if (known(id)) {
        const theirs = docOf(id) || blank(id), newer = (theirs.saved || 0) > p.t;      // saved again since, from another device: that wins
        setDoc(id, clone(newer ? merge(fill(id, was), theirs, fill(id, mine)) : merge(fill(id, was), fill(id, mine), theirs)));
      }
    } catch (e) { /* nothing to bring back */ }
  }
  /** Work done while the store couldn't be reached is added to what's there, never over it. */
  function rejoin() {
    try {
      const all = JSON.parse(localStorage.getItem(APART) || 'null'); if (!isObj(all)) return;
      const add = (id, d) => { if (isObj(d)) setDoc(id, clone(merge(blank(id), docOf(id) || blank(id), fill(id, d)))); };
      const main = Object.assign({}, all); delete main.days; delete main.coach; add('main', main); add('coach', all.coach);
      for (const k in all.days || {}) if (isDate(k)) add('day-' + k, all.days[k]);
      localStorage.removeItem(APART);
    } catch (e) { /* leave it where it is */ }
  }
  let shelf = KEY;
  function keepLocal() { try { localStorage.setItem(shelf, JSON.stringify(whole())); if (saver.trouble === 'full') saver.trouble = ''; } catch (e) { saver.trouble = 'full'; } }""")
rep("for (const id of dirty()) { const body = clone(docOf(id)); await col.doc(id).set(body); base[id] = body; }",
    "for (const id of dirty()) { docOf(id).saved = now(); const body = clone(docOf(id)); await col.doc(id).set(body); base[id] = body; }")
rep("saver.sure = true; saver.slow = false; recall(); if (dirty().length) save(true);","saver.sure = true; saver.slow = false; recall(); rejoin(); if (dirty().length) save(true);")
rep("""    try { const raw = JSON.parse(localStorage.getItem(KEY) || 'null'); if (raw && !temp) load(raw); } catch (e) { saver.trouble = 'full'; }""",
    """    shelf = temp ? APART : KEY;
    try { const raw = JSON.parse(localStorage.getItem(shelf) || 'null'); if (raw) load(raw); } catch (e) { saver.trouble = 'full'; }""")
rep("if (e.key === KEY && e.newValue)","if (e.key === shelf && e.newValue)")
rep("const p = S.main.parked.splice(i, 1)[0]; return { t: newTask(p.text, { id: p.id }), k: '' };",
    "const p = S.main.parked.splice(i, 1)[0]; return { t: isObj(p.task) ? Object.assign(fillTask(p.task), { title: p.text, done: null }) : newTask(p.text, { id: p.id }), k: '' };")
rep("""  /** Is this timer from another day, or did its bell go hours ago? */
  const stale = t => !!t && t.kind !== 'rest' && (t.day !== today() || (t.target && t.run && elapsed(t) - t.target > 3 * HOUR));""",
"""  /** Paused on another day, or its bell went and nobody came back. */
  function stale(t) {
    if (!t || t.kind === 'rest') return false; const other = t.day !== today(); if (!t.run) return other;
    const over = elapsed(t) - (t.target || 90 * MIN); return over > 3 * HOUR || (other && over > 15 * MIN);
  }""")
io.open(f,'w',encoding='utf-8',newline='\n').write(s)
print('ok',len(s))
