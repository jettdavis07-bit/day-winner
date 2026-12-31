/* Day winner: what gets saved, and what it adds up to. Nothing in this file draws anything.

   Saved as small documents in the viewer's own private space:
     main             settings, the running timer, things parked for later, projects
     day-2026-12-26   one per day: its tasks, the work done, how it ended
     coach            the talk with Ray
   Documents from the earlier version load as they are. Fields this version doesn't use are kept, never dropped. */
(function () {
  'use strict';

  const MIN = 60000, HOUR = 36e5, DAY = 864e5;
  const KEY = 'daywinner.v1', PENDING = 'daywinner.pending', APART = 'daywinner.apart';

  // ---------------------------------------------------------------- small helpers
  const now = () => (window.DAY_CLOCK ? window.DAY_CLOCK() : Date.now());
  const clone = v => (v === undefined ? v : JSON.parse(JSON.stringify(v)));
  const uid = () => 'm' + Math.floor(now()).toString(36) + Math.random().toString(36).slice(2, 7);
  const isObj = v => !!v && typeof v === 'object' && !Array.isArray(v);
  const pad = n => String(n).padStart(2, '0');
  /** The same text for the same content, whatever order the fields come back in. */
  const stable = v => Array.isArray(v) ? '[' + v.map(stable).join(',') + ']'
    : isObj(v) ? '{' + Object.keys(v).filter(k => v[k] !== undefined).sort().map(k => JSON.stringify(k) + ':' + stable(v[k])).join(',') + '}'
      : JSON.stringify(v === undefined ? null : v);
  /** Is it the same content? Stops at the first difference: this runs over every day there is, on every key pressed. */
  function same(a, b) {
    if (a === b) return true; const l = Array.isArray(a); if (!l && !isObj(a)) return stable(a) === stable(b);
    if (l) return Array.isArray(b) && a.length === b.length && a.every((x, i) => same(x, b[i]));
    if (!isObj(b)) return false; let n = 0; for (const k in a) if (a[k] !== undefined) { if (b[k] === undefined || !same(a[k], b[k])) return false; n++; }
    for (const k in b) if (b[k] !== undefined) n--; return !n;
  }

  // ---------------------------------------------------------------- dates, always local
  const ymd = d => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
  const noon = k => { const [y, m, d] = k.split('-').map(Number); return new Date(y, m - 1, d, 12); };
  const plus = (k, n) => { const d = noon(k); d.setDate(d.getDate() + n); return ymd(d); };
  const between = (a, b) => Math.round((noon(b) - noon(a)) / DAY);
  const isDate = k => /^\d{4}-\d{2}-\d{2}$/.test(k || '');
  /** A day runs until 4 in the morning (or whatever they set), so a late night still belongs to the day it started. */
  const today = () => ymd(new Date(now() - S.main.set.roll * HOUR));
  const minuteOf = (t, k) => { const d = new Date(t); return between(k, ymd(d)) * 1440 + d.getHours() * 60 + d.getMinutes() + d.getSeconds() / 60; };
  const hm = s => { const m = /^(\d{1,2}):(\d{2})/.exec(s || ''); return m ? m[1] * 60 + +m[2] : null; };
  const clock = t => new Date(t).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
  const hmText = s => { const m = hm(s); return m == null ? '' : clock(new Date(2026, 0, 5, 0, m)); };
  const setting = name => { let m = hm(S.main.set[name]); if (m == null) m = hm(SET[name]); return (name === 'bed' && m < 720) || (name === 'wind' && m < S.main.set.roll * 60) ? m + 1440 : m; };      // winding down at half past midnight is the end of the day, not the start
  const fmt = (k, o) => noon(k).toLocaleDateString([], o);
  const longDay = k => fmt(k, { weekday: 'long', month: 'long', day: 'numeric' });
  function near(k, caps) {
    const n = between(today(), k);
    const s = n === 0 ? 'today' : n === 1 ? 'tomorrow' : n === -1 ? 'yesterday' : Math.abs(n) < 7 ? fmt(k, { weekday: 'long' }) : fmt(k, { weekday: 'short', month: 'short', day: 'numeric' });
    return caps ? s[0].toUpperCase() + s.slice(1) : s;
  }
  const dur = m => { m = Math.max(0, Math.round(m)); const h = Math.floor(m / 60), r = m % 60; return h ? h + ' h' + (r ? ' ' + r + ' min' : '') : r + ' min'; };
  const many = (n, one, more) => n + ' ' + (n === 1 ? one : more || one + 's');

  // ---------------------------------------------------------------- blank documents
  const SET = {
    wake: '07:30', dipA: '13:00', dipB: '15:00', wind: '19:00', bed: '23:00', roll: 4, sound: true, style: '',
    spots: ['Desk at home', 'Library'], checks: {}, theme: '', line: '', pName: '', pMail: '', block: true,
    sites: ['instagram.com', 'tiktok.com', 'youtube.com', 'x.com', 'reddit.com', 'netflix.com', 'twitch.tv'],
    // new in this version
    len: 5, tone: 'warm', speak: false, voice: '', calm: false, hum: '', why: '', place: 'lake', cue: '',
    // who they are to Ray: what to call them, the lines they live by (the first one greets them every day), how fast Ray talks. lock: '', 'soft' or 'hard', for every session
    me: '', pace: 1, lock: '', lines: ['I’m the type of person who destroys my tasks.', 'I’m the type of person who starts before I feel ready.', 'I do what I said I’d do.', 'I finish what I pick.'],
  };
  const TASK = { title: '', finish: '', first: '', place: '', at: '', mins: 30, kind: 'make', type: 'mover', big: false, done: null, due: '', note: '', setup: [], links: [], subs: [], proj: '', clar: null, slips: 0 };      // subs: its steps, { id, text, done }. proj: the id of its project
  const newTask = (title, o) => Object.assign({ id: uid() }, clone(TASK), { title }, o);
  const blankDay = () => ({ tasks: [], logs: [], blocks: [], energy: [], rests: [], drills: [], setup: {}, checks: {}, review: null, closed: null, result: '', ready: null, off: false, fun: '', fix: null, skipped: false });
  const blankMain = () => ({ v: 1, loops: [], parked: [], timer: null, stray: null, strays: [], run: { start: '', len: 7 }, starter: '', tool: {}, projects: [], reports: [], once: [], set: clone(SET) });
  const blankCoach = () => ({ v: 1, msgs: [], helped: {}, about: [] });      // about: what they've told Ray that's worth remembering
  const blank = id => id === 'main' ? blankMain() : id === 'coach' ? blankCoach() : blankDay();
  const known = id => id === 'main' || id === 'coach' || (id.startsWith('day-') && isDate(id.slice(4)));

  /** Fill in anything missing. Keeps every field that's already there, including ones it doesn't recognise. */
  function fill(id, doc) {
    const base = blank(id), out = Object.assign({}, base, isObj(doc) ? doc : {});
    for (const k in base) if (Array.isArray(base[k]) && !Array.isArray(out[k])) out[k] = base[k];
    if (id === 'main') {
      out.set = Object.assign(clone(SET), isObj(out.set) ? out.set : {});
      for (const k of ['spots', 'sites', 'lines']) if (!Array.isArray(out.set[k])) out.set[k] = clone(SET[k]);
      for (const k of ['sites', 'lines']) out.set[k] = out.set[k].filter(x => typeof x === 'string' && x.trim()); out.set.pace = Math.min(1.5, Math.max(0.7, +out.set.pace || 1));
      out.set.roll = Math.min(12, Math.max(0, +out.set.roll || 0));
      out.set.len = Math.min(180, Math.max(1, +out.set.len || 5));
      if (!isObj(out.run)) out.run = base.run;
      for (const k of ['timer', 'stray']) if (out[k] && !(isObj(out[k]) && Array.isArray(out[k].segs))) out[k] = null;
      out.strays = out.strays.filter(x => isObj(x) && Array.isArray(x.segs)); inLine(out);
      out.projects = out.projects.filter(isObj).map(p => Object.assign({ id: uid(), name: '', archived: false }, p, { tasks: (Array.isArray(p.tasks) ? p.tasks : []).filter(isObj).map(fillTask) }));
      out.parked = out.parked.filter(isObj).map((p, i) => (typeof p.text === 'string' && p.id ? p : Object.assign({}, p, { text: text(p.text), id: p.id || 'x' + i + text(p.text).slice(0, 24) }))).map((p, i) => (isObj(p.task) ? Object.assign({}, p, { task: fillTask(Object.assign({}, p.task, p.task.id ? {} : { id: p.id }), i) }) : p));
    } else if (id !== 'coach') {
      out.tasks = out.tasks.filter(isObj).map(fillTask);
      out.blocks = out.blocks.filter(isObj); out.logs = out.logs.filter(Boolean);
    } else { out.msgs = out.msgs.filter(m => isObj(m) && typeof m.text === 'string').map(m => (!m.acts || (Array.isArray(m.acts) && m.acts.every(isObj)) ? m : Object.assign({}, m, { acts: [] }))); out.about = out.about.filter(m => isObj(m) && m.id && typeof m.text === 'string'); if (!isObj(out.helped)) out.helped = {}; }
    return out;
  }
  /** Whoever is first in line gets asked about. A tab still on the earlier version answers for one session and doesn't know there's another behind it. */
  const inLine = m => { if (!m.stray && m.strays.length) { m.stray = m.strays[0]; m.strays = m.strays.slice(1); } return m; };
  const text = v => (typeof v === 'string' ? v : v == null || typeof v === 'object' ? '' : String(v));
  /** One odd field never stops the page from opening. Ids made up here are the same every time, so nothing looks changed. */
  const fillTask = (t, i) => {
    const o = Object.assign(clone(TASK), t); for (const k in TASK) if (typeof TASK[k] === 'string') o[k] = text(o[k]); else if (Array.isArray(TASK[k]) && !Array.isArray(o[k])) o[k] = [];
    o.subs = o.subs.filter(x => isObj(x) && x.id && typeof x.text === 'string'); o.links = o.links.filter(Boolean); if ('whole' in o) o.whole = text(o.whole);
    o.id = text(o.id) || 'x' + (+i || 0) + o.title.slice(0, 24); o.mins = Math.max(1, +o.mins || 30); return o;
  };

  // ---------------------------------------------------------------- the state
  const S = { main: blankMain(), days: {}, coach: blankCoach() };
  const docOf = id => id === 'main' ? S.main : id === 'coach' ? S.coach : S.days[id.slice(4)];
  const setDoc = (id, v) => { if (id === 'main') S.main = inLine(v); else if (id === 'coach') S.coach = v; else S.days[id.slice(4)] = v; };
  const ids = () => ['main', 'coach', ...Object.keys(S.days).map(k => 'day-' + k)];

  /** Three-way merge: keep what changed here, take what changed elsewhere. Lists of things with ids merge one by one, and so do lists of words. */
  const hasIds = v => Array.isArray(v) && v.every(x => isObj(x) && x.id != null), plain = v => Array.isArray(v) && v.every(x => typeof x === 'string');
  function merge(base, mine, theirs) {
    if (same(mine, theirs) || same(base, mine)) return theirs;
    if (same(base, theirs)) return mine;
    if (isObj(mine) && isObj(theirs)) {
      if (+mine.t0 && +theirs.t0 && mine.t0 !== theirs.t0) return mine.t0 > theirs.t0 ? mine : theirs;      // two different sessions: the one started last, whole, never half of each
      const out = {}, b0 = isObj(base) ? base : {};
      for (const k of new Set(Object.keys(theirs).concat(Object.keys(mine)))) {
        if (!(k in mine)) { if (!(k in b0) || !same(b0[k], theirs[k])) out[k] = theirs[k]; }
        else if (!(k in theirs)) { if (!(k in b0) || !same(b0[k], mine[k])) out[k] = mine[k]; }
        else out[k] = merge(b0[k], mine[k], theirs[k]);
      }
      return +mine.raw && +theirs.raw && Array.isArray(mine.segs) && Array.isArray(theirs.segs) && +mine.raw !== +theirs.raw && +mine.raw !== +b0.raw && +theirs.raw !== +b0.raw ? longer(out, mine, theirs) : out;
    }
    if (hasIds(mine) && hasIds(theirs)) {
      const by = l => new Map((hasIds(l) ? l : []).map(x => [x.id, x])), B = by(base), M = by(mine), T = by(theirs), out = [];
      for (const m of mine) { const t = T.get(m.id), b = B.get(m.id); if (t) out.push(merge(b, m, t)); else if (!b || !same(b, m)) out.push(m); }
      for (const t of theirs) if (!M.has(t.id) && (!B.has(t.id) || !same(B.get(t.id), t))) out.push(t);
      return out;
    }
    if (plain(mine) && plain(theirs)) { const b = plain(base) ? base : []; return mine.filter(x => theirs.includes(x) || !b.includes(x)).concat(theirs.filter(x => !mine.includes(x) && !b.includes(x))); }      // their lines, the sites
    return mine;
  }

  /** Two devices each wrote down the same session. The longer count stands, whole, and nothing said about it on the other one is lost. */
  function longer(out, mine, theirs) {
    const [l, o] = +mine.raw > +theirs.raw ? [mine, theirs] : [theirs, mine]; for (const k of ['s', 'e', 'segs', 'raw', 'mins', 'planned']) if (k in l) out[k] = l[k];
    for (const k in out) if (out[k] === '' || out[k] == null) out[k] = l[k] || o[k] || out[k];
    if (l.next) out.next = l.next; if (mine.status === 'done' || theirs.status === 'done') out.status = 'done'; return out;
  }

  /** Where every task is: id to [[day, 'later' or 'in:' and its project, task], ...]. */
  function places(main, days) {
    const m = new Map(), put = (id, k, t) => { if (!m.has(id)) m.set(id, []); m.get(id).push([k, t]); };
    for (const k of Object.keys(days).sort()) days[k].tasks.forEach(t => put(t.id, k, t)); main.parked.forEach(p => put(p.id, 'later', p)); main.projects.forEach(p => p.tasks.forEach(t => put(t.id, 'in:' + p.id, t))); return m;
  }
  const homeOf = (main, days, k) => days[k] || main.projects.find(p => 'in:' + p.id === k);
  const without = (main, days, id, k) => { if (k === 'later') main.parked = main.parked.filter(p => p.id !== id); else { const h = homeOf(main, days, k); h.tasks = h.tasks.filter(t => t.id !== id); } };
  /** Each task as the store last had it, and where, so that when one turns up in two places it's clear what was written and which way it moved. */
  const asSaved = new Map(), learn = (id, d) => { (d.tasks || []).forEach(t => asSaved.set(t.id, [id.slice(4), t])); (d.parked || []).forEach(p => asSaved.set(p.id, ['later', p.task])); (d.projects || []).forEach(p => p.tasks.forEach(t => asSaved.set(t.id, ['in:' + p.id, t]))); };
  const WORDS = ['title', 'first', 'finish', 'note', 'place', 'at', 'due', 'mins', 'proj', 'links', 'subs'];
  /** Moved here and edited there at the same moment can leave one task in two places. Keep the finished one, else the one that moved, else the later day, and bring along what was written on the other. */
  function onePlace(main, days) {
    const all = places(main, days), of = x => (x[0] === 'later' ? x[1].task : x[1]);
    for (const [id, l] of all) if (l.length > 1) {
      const [from, t0] = asSaved.get(id) || [], b = isObj(t0) ? t0 : TASK, went = l.filter(x => x[0] !== from), c = went.length ? went : l, keep = l.find(x => days[x[0]] && x[1].done) || c.filter(x => days[x[0]]).pop() || c[0], k = of(keep);
      l.forEach(x => { if (x === keep) return; const t = of(x); if (isObj(k) && isObj(t)) for (const f of WORDS) if (f in t) k[f] = clone(merge(b[f], k[f], t[f])); without(main, days, id, x[0]); });
      if (keep[0] === 'later' && isObj(k)) keep[1].text = k.title;
    }
  }
  /** A day has one big thing. If two arrive from two places, the one already saved keeps its spot. */
  function oneBig(d, saved) {
    const l = isObj(d) && Array.isArray(d.tasks) ? d.tasks.filter(t => t.big && !t.gone) : []; if (l.length < 2) return d;
    const was = new Set(((saved && saved.tasks) || []).filter(t => t.big).map(t => t.id)), keep = l.find(t => was.has(t.id)) || l[0]; l.forEach(t => { t.big = t === keep; }); return d;
  }

  // ---------------------------------------------------------------- saving
  const saver = { mode: 'opening', sure: false, slow: false, trouble: '' };   // mode: opening, cloud, local
  const base = {};                                                            // each document as the store last confirmed it
  const ears = new Set();
  let col = null, who = '', timer = 0, writing = false, again = false, fails = 0, sent = null, behind = false, hid = 0, opened;      // sent: the save on its way. behind: other devices may have saved things this page hasn't heard about
  const opening = new Promise(r => { opened = r; });
  const tell = why => ears.forEach(f => f(why));
  const dirty = () => ids().filter(id => docOf(id) && !same(docOf(id), base[id] || blank(id)));

  /** Call after changing anything. Shows it at once, writes it in a moment. */
  function save(soon) { tell('mine'); remember(); clearTimeout(timer); timer = setTimeout(flush, soon ? 0 : 450); }

  /** A copy of unsaved changes in this browser, so closing the page at the wrong moment loses nothing. Each entry says which visit wrote it: [id, before, after, when, visit].
      What another tab left, or an earlier visit that never got through, stays until it has joined the days here. */
  const VISIT = uid(), joined = new Set(), early = new Map(), key = e => e[4] + '|' + e[3] + '|' + e[0];
  const left = () => { try { const p = JSON.parse(localStorage.getItem(PENDING) || 'null'); return p && Array.isArray(p.docs) && !(p.who && who && p.who !== who) ? { who: p.who, docs: p.docs.filter(Array.isArray).map(e => [e[0], e[1], e[2], e[3] || p.t || 0, e[4] || '']).filter(e => e[4] !== VISIT && !joined.has(key(e))) } : { docs: [] }; } catch (e) { return { docs: [] }; } };
  function stash(mine) {
    const p = left(), docs = p.docs.concat(mine); if (!docs.length) return localStorage.removeItem(PENDING);
    localStorage.setItem(PENDING, JSON.stringify({ who: who || p.who || '', t: now(), docs }));
  }
  function remember() {
    if (saver.mode === 'local') { keepLocal(); return; }
    try { stash(dirty().map(id => [id, base[id] || blank(id), docOf(id), now(), VISIT])); } catch (e) { /* private window or storage off: the normal save still runs */ }
  }
  function recall() {
    for (const e of left().docs) if (known(e[0])) try {
      const [id, , , t] = e, was = fill(id, e[1]), mine = fill(id, e[2]), theirs = docOf(id) || blank(id), newer = (theirs.saved || 0) > t; joined.add(key(e)); learn(id, was);      // newer: saved again since, from another device, so that wins
      if (!saver.sure && !base[id]) { base[id] = was; setDoc(id, oneBig(clone(merge(blank(id), theirs, mine)), theirs)); }      // the browser's own copy lacks this one, which says nothing about the store. What it had when this was written is the best there is until it answers
      else setDoc(id, oneBig(clone(newer ? merge(was, theirs, mine) : merge(was, mine, theirs)), theirs)); if (!saver.sure) early.set(id, [t, clone(docOf(id))]);
    } catch (x) { /* this one can't be read, the others can */ }
  }
  /** Work done while the store couldn't be reached is added to what's there, never over it. */
  function rejoin() {
    try { const all = JSON.parse(localStorage.getItem(APART) || 'null'); if (!isObj(all)) return; join(all); localStorage.removeItem(APART); } catch (e) { /* leave it where it is */ }
  }
  function join(all) {
    const add = (id, d) => { if (isObj(d)) { const was = docOf(id) || blank(id); setDoc(id, oneBig(clone(merge(blank(id), was, fill(id, d))), was)); } };
    const main = Object.assign({}, all); delete main.days; delete main.coach; add('main', main); add('coach', all.coach);
    for (const k in all.days || {}) if (isDate(k)) add('day-' + k, all.days[k]);
  }
  let shelf = KEY;
  function keepLocal() { try { localStorage.setItem(shelf, JSON.stringify(whole())); if (saver.trouble === 'full') saver.trouble = ''; } catch (e) { saver.trouble = 'full'; } }

  async function flush() {
    clearTimeout(timer);
    if (saver.mode === 'local') return keepLocal();
    if (saver.mode !== 'cloud' || !saver.sure) { if (saver.mode === 'cloud' && saver.slow) waiting(); return; }              // never write before the store has answered once
    if (writing) { again = true; return; }
    writing = true;
    try {
      let bad = null; if (behind && dirty().length) await look();
      for (const id of dirty()) {
        docOf(id).saved = now(); const body = clone(docOf(id)), slow = setTimeout(waiting, 10000); sent = { id, body };
        try { await col.doc(id).set(body); base[id] = body; } catch (e) { bad = e; if (!/invalid_argument|too_large/.test((e && e.code) || '')) break; } finally { clearTimeout(slow); sent = null; }   // this one won't go in, the rest still can
      }
      if (bad) throw bad;
      fails = 0; if (saver.trouble) { saver.trouble = ''; tell('saved'); }
      remember();
    } catch (e) {
      fails++; behind = true; const code = e && e.code;
      saver.trouble = code === 'quota_exceeded' ? 'full' : /invalid_argument|not_granted|revoked|capability/.test(code || '') ? 'closed' : 'offline';
      tell('trouble');
      timer = setTimeout(flush, Math.min(60000, 1500 * Math.pow(2, Math.min(fails, 6))) * (0.8 + Math.random() * 0.4));
    } finally { writing = false; if (again) { again = false; save(true); } }
  }
  /** Say it isn't saved yet, if there's something to save. The next save that gets through takes it back. */
  function waiting() { if (!saver.trouble && dirty().length) { saver.trouble = 'offline'; tell('trouble'); } }
  /** A save replaces the whole document. After a bad connection or a long sleep, hear the latest first, so nothing another device saved gets covered. If no answer comes, save anyway. */
  const look = () => new Promise(done => {
    let off = null, over = false; const end = () => { over = true; clearTimeout(wait); if (off) off(); done(); }, wait = setTimeout(end, 5000);
    try { off = col.onSnapshot(snap => { if (!over && !(snap.metadata && snap.metadata.fromCache)) { take(snap); end(); } }, end); if (over && off) off(); } catch (e) { end(); }
  });

  function take(snap) {
    const cached = !!(snap.metadata && snap.metadata.fromCache);
    if (cached && (saver.sure || !snap.docs.length)) return;        // a saved copy proves nothing about what's missing
    const seen = new Set(); let mixed = false, news = false; if (!cached) behind = false;
    const had = Object.assign({}, base); let learnt = false;
    for (const d of snap.docs) {
      if (!known(d.id)) continue;
      seen.add(d.id);
      if (d.metadata && d.metadata.hasPendingWrites) continue;      // our own write on its way
      const theirs = fill(d.id, clone(d.data())), b = base[d.id] || blank(d.id);
      if (base[d.id] && same(b, theirs)) continue;
      if (sent && sent.id === d.id && same(fill(d.id, sent.body), theirs)) { base[d.id] = theirs; continue; }      // our own save, heard back before it was confirmed
      const mine = docOf(d.id) || blank(d.id), was = early.get(d.id), newer = was && (theirs.saved || 0) > was[0] && same(mine, was[1]);      // newer: as in recall()
      if (docOf(d.id) && !same(mine, b)) mixed = true;       // changed here and elsewhere
      if (!learnt) { learnt = true; for (const id in had) learn(id, had[id]); } news = true; setDoc(d.id, oneBig(clone(newer ? merge(b, theirs, mine) : merge(b, mine, theirs)), theirs)); base[d.id] = theirs;
    }
    if (cached) { recall(); if (dirty().length) onePlace(S.main, S.days); }
    if (!cached) {
      for (const id of Object.keys(base)) if (!seen.has(id) && id.startsWith('day-')) { if (docOf(id) && same(docOf(id), base[id])) delete S.days[id.slice(4)]; delete base[id]; }
      if (!saver.sure) { saver.sure = true; saver.slow = false; early.clear(); recall(); rejoin(); mixed = mixed || dirty().length > 0; if (mixed) onePlace(S.main, S.days); if (dirty().length) save(true); else saver.trouble = ''; }
      else if (mixed || (news && dirty().length)) { onePlace(S.main, S.days); if (dirty().length) save(); }      // half of a move may have come in earlier
    }
    saver.mode = 'cloud'; opened(); tell('theirs');
  }

  async function open() {
    const claude = window.claude;
    const late = setTimeout(() => { if (!saver.sure && saver.mode !== 'local') { saver.slow = true; if (saver.mode === 'cloud') waiting(); tell('slow'); } }, 10000);
    try {
      if (!claude || !claude.use) throw 0;
      const [db, user] = await Promise.all([claude.use('db'), claude.use('user')]);
      who = db && user ? await user.id() : '';
      if (!who) throw 0;
      col = db.collection('data/users/' + who);
      col.onSnapshot(snap => { if (!snap.metadata || !snap.metadata.fromCache) clearTimeout(late); take(snap); }, e => {
        clearTimeout(late); saver.trouble = 'closed'; if (saver.mode === 'opening') goLocal(true); else tell('trouble');
      });
    } catch (e) { clearTimeout(late); goLocal(!!(claude && claude.use) && !ownDays()); }      // inside Claude the space may be back next time, so what's written now waits to join it
    return opening;
  }
  /** Does this browser already keep days of its own? Then those stay in use. */
  const ownDays = () => { try { const k = JSON.parse(localStorage.getItem(KEY) || 'null'); return !!k && (Object.keys(k.days || {}).length > 0 || (k.parked || []).length > 0); } catch (e) { return false; } };
  /** No private space here (signed out, or opened as a plain file): keep everything in this browser. */
  function goLocal(temp) {
    shelf = temp ? APART : KEY; const begun = dirty().length > 0;                 // they may have started before this was known
    try { const raw = JSON.parse(localStorage.getItem(shelf) || 'null'); if (raw) { if (begun) join(raw); else load(raw); } } catch (e) { saver.trouble = 'full'; }
    saver.mode = 'local'; saver.sure = true; saver.slow = false; if (begun) { keepLocal(); if (saver.trouble !== 'full') try { stash([]); } catch (e) { /* storage is off */ } } opened(); tell('theirs');
    window.addEventListener('storage', e => { if (e.key === shelf && e.newValue) { try { load(JSON.parse(e.newValue)); tell('theirs'); } catch (x) { /* ignore */ } } });
  }

  /** Everything in one piece, in the shape the earlier version used for its backup file. */
  const whole = () => Object.assign({}, clone(S.main), { days: clone(S.days), coach: clone(S.coach) });
  function load(all) {
    if (!isObj(all)) throw new Error('not a Day winner file');
    const main = Object.assign({}, all); delete main.days; delete main.coach;
    S.main = fill('main', main);
    if (isObj(all.coach)) S.coach = fill('coach', all.coach);
    if (isObj(all.days)) for (const k in all.days) if (isDate(k)) S.days[k] = fill('day-' + k, all.days[k]);
  }

  // ---------------------------------------------------------------- reading days
  const day = k => S.days[k || today()] || blankDay();
  const edit = k => { k = k || today(); return S.days[k] || (S.days[k] = blankDay()); };
  const live = d => d.tasks.filter(t => !t.gone);                 // let go of, but never destroyed
  const bigOf = d => live(d).find(t => t.big) || null;
  const openOf = d => live(d).filter(t => !t.done);
  const bigs = d => d.tasks.filter(t => t.big && (t.done || !t.gone));      // letting go of something finished doesn't undo it
  /** Something was made smaller, and the piece got done. This is the rest of it, until they say where it goes: moving it anywhere makes it a task of its own. `id`: count that one as done too. */
  const REST = '~rest', restOf = t => Object.assign(newTask(t.whole, clone({ finish: t.finish, due: t.due, note: t.note, links: t.links, proj: t.proj, subs: t.subs.filter(x => !x.done) })), { id: t.id + REST, big: t.big, mins: 45 });
  const remains = (d, id) => live(d).filter(t => (t.done || t.id === id) && t.whole && !t.sorted).map(restOf);
  const restFrom = id => /~rest$/.test(id) ? (find(id.slice(0, -REST.length)) || {}).t : null;
  const worked = (d, id) => d.blocks.reduce((n, b) => n + (!id || b.taskId === id ? +b.mins || 0 : 0), 0);
  const byTime = (a, b) => (hm(a.at) == null ? 9999 : hm(a.at)) - (hm(b.at) == null ? 9999 : hm(b.at));

  /** 2: the one big thing got done. 1: showed up at all. 0: neither. `slid`: the big thing left this day unfinished, so finishing the small ones isn't a win. */
  function level(d) {
    if (!d) return 0;
    const b = bigs(d);
    const all = live(d); if (d.result === 'won' || (b.length ? b.some(t => t.done) : !d.slid && all.length && all.every(t => t.done))) return 2;
    return d.up || d.blocks.some(x => (+x.mins || 0) >= 1) || d.tasks.some(t => t.done) ? 1 : 0;
  }
  const suns = () => Object.keys(S.days).filter(k => k <= today() && level(S.days[k])).sort();

  /** This week, Monday to Sunday. Two missed days a week are simply cloudy. Nothing before the first sun counts at all. */
  function week(k) {
    k = k || today(); const first = suns()[0] || k, monday = plus(k, -((noon(k).getDay() + 6) % 7)), days = []; let clouds = 2, up = 0;
    for (let i = 0; i < 7; i++) {
      const q = plus(monday, i), d = S.days[q], lv = q <= k ? level(d) : 0; let type;
      if (lv) { type = lv === 2 ? 'won' : 'up'; up++; } else if (d && d.off) type = 'off'; else if (q === k) type = 'now'; else if (q > k) type = 'next';
      else if (q < first) type = 'before'; else if (clouds) { clouds--; type = 'cloud'; } else type = 'quiet';
      days.push({ k: q, type });
    }
    return { days, clouds, up };
  }

  /** How many ordinary days went by since they last showed up. 0 if there was no gap, or no history, or they're back already (unless `anyway`). */
  function away(anyway) {
    const k = today(), last = suns().filter(x => x < k).pop(); if (!last || (!anyway && level(S.days[k]))) return 0;
    let n = 0; for (let q = plus(last, 1); q < k; q = plus(q, 1)) if (!(S.days[q] && S.days[q].off)) n++;
    return n;
  }

  /** What to show: the task they chose for right now, else the big one, else the next by time. */
  function pick(k) {
    const list = openOf(day(k)), now_ = day(k).now;
    return list.find(x => x.id === now_) || list.find(x => x.big) || list.sort(byTime)[0] || null;
  }
  function find(id) {
    for (const k of Object.keys(S.days)) { const t = S.days[k].tasks.find(x => x.id === id); if (t) return { t, k, list: S.days[k].tasks }; }
    for (const p of S.main.projects) { const t = p.tasks.find(x => x.id === id); if (t) return { t, p, list: p.tasks }; }
    return null;
  }
  const lastBlock = id => Object.keys(S.days).sort().reverse().map(k => S.days[k].blocks.filter(b => b.taskId === id).sort((a, b) => b.e - a.e)[0]).find(Boolean) || null;

  /** Unfinished things still sitting on a day that's gone, newest first, however long ago. `old` is more than two weeks, not counting time away: still here, but no longer the first thing to suggest. */
  function leftovers() {
    const k = today(), from = plus(k, -14 - away(true)), out = [];
    for (const q of Object.keys(S.days).sort().reverse()) if (q < k) for (const t of openOf(S.days[q]).concat(remains(S.days[q]))) out.push({ t, k: q, old: q < from });
    return out;
  }
  const projectTasks = () => S.main.projects.filter(p => !p.archived).flatMap(p => p.tasks.filter(t => !t.done && !t.gone).map(t => ({ t, p })));
  /** The project a task belongs to, or null. Older days may have saved its name instead of its id. */
  const projOf = t => (t && t.proj && S.main.projects.find(p => p.id === t.proj || p.name === t.proj)) || null;
  /** Everything in a project: what's waiting in it, what's on a day, and what's parked in Later. */
  function inProject(p) {
    const mine = t => projOf(t) === p, out = p.tasks.filter(t => !t.gone).map(t => ({ t, k: '' }));
    for (const k of Object.keys(S.days).sort()) live(S.days[k]).filter(mine).forEach(t => out.push({ t, k }));
    S.main.parked.filter(x => isObj(x.task) && mine(x.task)).forEach(x => out.push({ t: x.task, k: 'later' })); return out;
  }
  const ahead = () => Object.keys(S.days).filter(k => k > today() && (live(S.days[k]).length || S.days[k].off)).sort();
  const nextOpen = k => { let q = plus(k || today(), 1); for (let i = 0; i < 60 && S.days[q] && S.days[q].off; i++) q = plus(q, 1); return q; };

  function dueText(t) {
    if (!t || !isDate((t.due || '').slice(0, 10))) return '';
    const k = t.due.slice(0, 10), n = between(today(), k), at = t.due.slice(11, 16), time = at && at !== '23:59' && at !== '00:00' ? ' at ' + hmText(at) : '';
    return n < 0 ? 'Was due ' + near(k) : 'Due ' + near(k) + (n < 2 ? time : '');
  }
  const dueIn = t => isDate((t.due || '').slice(0, 10)) ? between(today(), t.due.slice(0, 10)) : 999;

  /** Things worth being "the one" on a given day, soonest deadline first. */
  function ideas(k, max) {
    const seen = new Set(), out = [];
    const put = (t, from, w) => { const key = t.title.trim().toLowerCase(); if (!key || seen.has(key)) return; seen.add(key); out.push({ t, from, w: w + Math.min(40, Math.max(-5, dueIn(t))) }); };
    openOf(day(k)).concat(remains(day(k))).forEach(t => put(t, k, t.big ? -100 : 0));
    if (k !== today()) openOf(day()).concat(remains(day())).forEach(t => put(t, today(), t.big ? 1 : 20));
    leftovers().forEach(x => put(x.t, x.k, x.old ? 47 : x.t.big ? 2 : 22));
    ahead().filter(q => q !== k).forEach(q => openOf(S.days[q]).forEach(t => put(t, q, dueIn(t) < 5 ? 8 : 60)));
    projectTasks().forEach(x => put(x.t, 'project', 45));
    S.main.parked.forEach(p => put({ id: p.id, title: p.text, due: '', first: '', mins: 30, parked: true }, 'later', 50));
    return out.sort((a, b) => a.w - b.w).slice(0, max || 4);
  }

  // ---------------------------------------------------------------- changing days
  /** Lift a task out of wherever it lives. Parked thoughts turn into tasks on the way. */
  function lift(id) {
    const f = find(id), r = restFrom(id); if (r) { r.sorted = 1; return { t: Object.assign(restOf(r), { id: uid() }), k: '' }; }
    if (f) { f.list.splice(f.list.indexOf(f.t), 1); if (f.p) f.t.proj = f.p.id; return { t: f.t, k: f.k || '' }; }
    const i = S.main.parked.findIndex(p => p.id === id); if (i < 0) return null;
    const p = S.main.parked.splice(i, 1)[0]; return { t: isObj(p.task) ? Object.assign(fillTask(p.task), { title: p.text, done: null }) : newTask(p.text, { id: p.id }), k: '' };
  }
  /** Once the day's one thing is done it stays done. Whatever they pick after that is extra, so a full sun never goes dim again. */
  const extra = (d, t) => { if (!bigs(d).some(q => q.done && q !== t)) return false; t.big = false; d.now = t.id; return true; };
  const slide = (k, t) => { if (k && k <= today() && t.big && !t.done) S.days[k].slid = 1; };
  function move(id, to, o) {
    const x = lift(id); if (!x) return null; const t = x.t; let big = !!(o && o.big); if (x.k !== to) slide(x.k, t);
    if (to === 'later') { S.main.parked.push({ id: t.id, text: t.title, t: now(), until: '', task: t }); return t; }
    if (x.k && to > x.k && !t.done) t.slips = (+t.slips || 0) + 1;
    const d = edit(to); if (big && extra(d, t)) big = false; if (big) d.tasks.forEach(q => { q.big = false; });
    t.big = big || (t.big && !bigs(d).length); if (d.off) d.off = false;
    d.tasks[t.big ? 'unshift' : 'push'](t); return t;
  }
  /** Make something the one thing for a day, wherever it comes from now. */
  function setBig(id, k) {
    k = k || today(); const d = edit(k), here = d.tasks.find(t => t.id === id);
    if (!here) return move(id, k, { big: true });
    if (extra(d, here)) return here; d.tasks.forEach(t => { t.big = t === here; }); d.now = ''; return here;
  }
  function add(title, k, o) { const t = newTask(title.trim().slice(0, 300), o), d = edit(k); if (t.big && !extra(d, t)) d.tasks.forEach(q => { q.big = false; }); if (d.off) d.off = false; d.tasks[t.big ? 'unshift' : 'push'](t); return t; }
  /** A step just got done, so the note about where to pick up is out of date. The next step takes over. */
  function stepped(t) { const b = lastBlock(t.id); if (b && b.next) b.next = ''; }
  function addProject(name) { const p = { id: uid(), name: name.trim().slice(0, 80), archived: false, tasks: [] }; S.main.projects.push(p); return p; }
  /** Older days may know a project only by its name. They get its id before the name changes, or they'd lose it. */
  function rename(p, name) {
    if (projOf({ proj: p.name }) === p) { const by = x => { if (isObj(x) && x.proj === p.name) x.proj = p.id; }; for (const k in S.days) { S.days[k].tasks.forEach(by); S.days[k].blocks.forEach(by); } S.main.projects.forEach(q => q.tasks.forEach(by)); S.main.parked.forEach(x => by(x.task)); }
    p.name = name;
  }
  /** Put a task in a project, or take it out with ''. One that was only waiting in a project waits in the new one, or in Later. */
  function assign(id, pid) {
    const f = find(id), to = S.main.projects.find(p => p.id === pid); if (!f) return; f.t.proj = to ? to.id : '';
    if (!f.p || f.p === to) return; f.list.splice(f.list.indexOf(f.t), 1);
    if (to) to.tasks.push(f.t); else S.main.parked.push({ id: f.t.id, text: f.t.title, t: now(), until: '', task: f.t });
  }
  /** Let go of something. It stays in the record, out of sight, and can come back with undo. */
  function drop(id) { const f = find(id), r = restFrom(id); if (r) { r.sorted = 1; return true; } if (f) { slide(f.k, f.t); f.t.gone = now(); return true; } const i = S.main.parked.findIndex(p => p.id === id); if (i >= 0) { S.main.parked.splice(i, 1); return true; } return false; }
  const park = text => { const p = { id: uid(), text: text.trim().slice(0, 500), t: now(), until: '' }; S.main.parked.push(p); return p; };

  // ---------------------------------------------------------------- the timer
  const elapsed = t => t.segs.reduce((n, s) => n + s[1] - s[0], 0) + (t.run ? Math.max(0, now() - t.run) : 0);
  function begin(task, mins, kind) {
    const t = { kind: kind || 'work', taskId: task ? task.id : '', title: task ? task.title : '', day: today(), target: mins * MIN, lock: kind ? '' : S.main.set.lock, place: '', t0: now(), segs: [], run: now(), rung: false };
    S.main.timer = t; if (!S.main.run.start) S.main.run.start = today(); return t;
  }
  function hold(t) { t = t || S.main.timer; if (t && t.run) { t.segs.push([t.run, now()]); t.run = null; } }
  function resume() { const t = S.main.timer; if (t && !t.run) t.run = now(); }
  /** One session has one name on every device, so two that both stop it count it once. */
  const named = t => (+t.t0 ? 'b' + Math.floor(t.t0).toString(36) : uid());
  /** Stop the timer and write down what happened. `count` caps the minutes when the bell went a while ago.
      A timer nobody came back to never counts for more than was planned, however long it sat there. */
  function end(o) {
    o = o || {}; const t = o.of || S.main.timer; if (!t) return null; const old = !!t.run && stale(t);      // stopped by hand before four in the morning turned the day over: they were there, so every minute counts
    hold(t); if (t === S.main.timer) S.main.timer = null;
    let left = o.count != null ? o.count * MIN : old ? t.target || 25 * MIN : Infinity;
    const segs = []; for (const [a, b] of t.segs) { if (left <= 0) break; const len = Math.min(b - a, left); segs.push([a, a + len]); left -= len; }
    const raw = segs.reduce((n, s) => n + s[1] - s[0], 0), last = segs.length ? segs[segs.length - 1][1] : now();
    if (t.kind === 'rest') { if (raw >= MIN) { const l = edit(t.day).rests, id = named(t); if (!l.some(x => x.id === id)) l.push({ id, s: t.t0, e: last }); } return null; }
    if (raw < 20000) return null;                                   // a mis-tap, not a session
    const b = { id: named(t), taskId: t.taskId, title: t.title, s: t.t0, e: last, segs, mins: Math.max(1, Math.round(raw / MIN)), raw, planned: Math.round((t.target || 0) / MIN), place: t.place || '', status: o.status || 'partly', got: '', stands: '', thinking: '', next: o.next || '', other: '', proj: ((find(t.taskId) || {}).t || {}).proj || '', type: '', broke: !!t.broke, logged: true, wall: t.wall || '' };
    const l = edit(t.day).blocks, was = l.find(x => x.id === b.id); if (!was) { l.push(b); return b; }
    return Object.assign(was, +was.raw >= raw ? {} : b, { status: was.status === 'done' ? 'done' : b.status, next: b.next || was.next || '' });      // stopped on another device already: the longer count stands
  }
  /** Set an old unanswered timer aside, so starting something new doesn't answer for it. If another one is still waiting to be asked about, this one gets in line. */
  function aside() { const t = S.main.timer; if (t && t.kind !== 'rest' && stale(t)) { hold(t); if (S.main.stray) S.main.strays.push(Object.assign(t, { id: named(t) })); else S.main.stray = t; S.main.timer = null; } }
  /** That one's answered. The next in line, if there is one. */
  const asked = () => { S.main.stray = S.main.strays.shift() || null; };
  /** Paused on another day, or its bell went and nobody came back. A break from last night is just over, there's nothing to ask about it.
      Stopping just after four holds the clock so they can leave a way back in: that pause is not "nobody came back". */
  function stale(t) {
    if (!t) return false; const other = t.day !== today();
    if (!t.run) { if (!other) return false; if (t.kind === 'rest') return true; const last = t.segs.length ? t.segs[t.segs.length - 1][1] : t.t0 || 0; return now() - last > 15 * MIN; }
    const over = elapsed(t) - (t.target || 90 * MIN); return over > 3 * HOUR || (other && over > 15 * MIN);
  }

  /** The timer they're in now. An old one still waiting for "did you do it?" isn't it. */
  function current() { const t = S.main.timer; return t && !stale(t) ? t : null; }

  /** 'soft' or 'hard' while this session is holding them to it. Once the bell goes, nothing does. */
  function locked() { const t = current(); return t && t.kind !== 'rest' && /^(soft|hard)$/.test(t.lock) && t.target && elapsed(t) < t.target ? t.lock : ''; }

  // ---------------------------------------------------------------- what it all adds up to
  /** Where the time went since a day: minutes by task and by project, and what pulled them away, most first. */
  function spent(from) {
    const tasks = new Map(), projects = new Map(), pulls = new Map(), more = (m, key, name, n, x) => { const o = m.get(key) || Object.assign({ name, n: 0 }, x); o.n += n; m.set(key, o); }, at = new Map(); let mins = 0;
    for (const k in S.days) S.days[k].tasks.forEach(t => at.set(t.id, t)); S.main.projects.forEach(p => p.tasks.forEach(t => at.set(t.id, t))); S.main.parked.forEach(x => { if (isObj(x.task)) at.set(x.id, x.task); });
    for (const k in S.days) if (k >= from && k <= today()) {
      for (const b of S.days[k].blocks) {
        const m = +b.mins || 0; if (!m) continue; const t = at.get(b.taskId), p = projOf(t || b); mins += m;
        more(tasks, b.taskId || b.title, (t && t.title) || b.title || 'One real thing', m, { proj: p ? p.name : '' }); more(projects, p ? p.id : '', p ? p.name : 'No project', m, { id: p ? p.id : '' });
      }
      for (const l of S.days[k].logs) if (/^(drift|block)$/.test(l.type)) { const site = l.type === 'block', src = text(l.src); more(pulls, l.type + src, src || 'Didn’t say', 1, { site }); }
    }
    const list = m => [...m.values()].sort((a, b) => b.n - a.n); return { mins, tasks: list(tasks), projects: list(projects), pulls: list(pulls) };
  }
  function totals() {
    const ks = Object.keys(S.days), all = ks.map(k => S.days[k]);
    return { suns: suns().length, won: ks.filter(k => k <= today() && level(S.days[k]) === 2).length, mins: all.reduce((n, d) => n + worked(d), 0), done: all.reduce((n, d) => n + d.tasks.filter(t => t.done).length, 0) };
  }
  /** Short, true sentences about how they work. Only says something once there's enough to say it. */
  function notes() {
    const out = [], k = today(), wk = []; for (let i = 0; i < 7; i++) { const d = S.days[plus(k, -i)]; if (d) wk.push(d); }
    const m = wk.reduce((n, d) => n + worked(d), 0); if (m >= 5) out.push(dur(m) + ' of focus in the last seven days.');
    const bl = Object.entries(S.days).flatMap(([q, d]) => d.blocks.filter(b => b.mins >= 1 && b.s).map(b => ({ at: minuteOf(b.s, q), m: +b.mins })));
    if (bl.length >= 5) {
      const parts = [['before noon', 0, 720], ['in the early afternoon', 720, 900], ['in the late afternoon', 900, 1080], ['in the evening', 1080, 3000]].map(([n, a, b]) => [n, bl.filter(x => x.at >= a && x.at < b).reduce((s, x) => s + x.m, 0)]).sort((a, b) => b[1] - a[1]);
      const all = bl.reduce((s, x) => s + x.m, 0); if (parts[0][1] / all > 0.45) out.push('Most of your focus happens ' + parts[0][0] + '.');
    }
    const est = Object.values(S.days).flatMap(d => d.tasks.filter(t => t.done).map(t => [+t.mins, worked(d, t.id)])).filter(x => x[1] >= 3);
    if (est.length >= 4) { const r = est.reduce((s, x) => s + x[1], 0) / est.reduce((s, x) => s + x[0], 0); if (r > 1.25) out.push('Things take you about ' + (Math.round(r * 10) / 10) + ' times what you plan for them.'); else if (r < 0.75) out.push('You usually finish faster than you plan for.'); }
    const pulls = {}; wk.forEach(d => d.logs.forEach(l => { if (/^(drift|block)$/.test(l.type) && l.src) pulls[l.src] = (pulls[l.src] || 0) + 1; }));
    const top = Object.entries(pulls).sort((a, b) => b[1] - a[1])[0]; if (top && top[1] >= 2) out.push(top[0] + ' pulled you away ' + top[1] + ' times this week.');
    return out;
  }

  const snapshot = () => clone({ main: S.main, days: S.days });
  /** Take back one change. Call this right after making it, with how things were before, and run the result to undo.
      Only that change is reversed: whatever happened since, here or on another device, stays. */
  function undo(before) {
    const after = snapshot();
    return () => {
      const live_ = snapshot(); live_.main.saved = after.main.saved; for (const k in live_.days) if (after.days[k]) live_.days[k].saved = after.days[k].saved;      // being saved since isn't a change
      const out = clone(merge(after, before, live_)), was = places(before.main, before.days), then = places(after.main, after.days), at = places(live_.main, live_.days);
      for (const [id, l] of places(out.main, out.days)) if (was.has(id) && l.length > was.get(id).length) {                     // it goes back to where it was, with any edits made since
        const [k, t] = was.get(id)[0]; l.forEach(x => { if (x[0] !== k) without(out.main, out.days, id, x[0]); });
        const a = then.get(id), n = at.get(id), here = k !== 'later' && homeOf(out.main, out.days, k).tasks.find(x => x.id === id); if (here && a && n && a[0][0] !== 'later' && n[0][0] !== 'later') Object.assign(here, clone(merge(a[0][1], t, n[0][1])));
      }
      S.main = out.main;
      for (const k in out.days) oneBig(out.days[k], before.days[k]);      // if the day got another big thing in the meantime, the one put back takes its spot again
      for (const k of new Set([...Object.keys(S.days), ...Object.keys(out.days)])) S.days[k] = out.days[k] || blankDay();
      save();
    };
  }
  /** Bring a saved copy back. Its days replace the same days here; everything else is added to what's here. If the page can't be drawn with it, nothing changes. */
  function bringBack(all) {
    if (!isObj(all) || !isObj(all.days)) throw new Error('not a Day winner file');
    const was = clone(S);
    try { bringIn(all); tell('back'); } catch (e) { S.main = was.main; S.coach = was.coach; for (const k of Object.keys(S.days)) delete S.days[k]; Object.assign(S.days, was.days); try { tell('back'); } catch (x) { /* it will draw again in a moment */ } throw e; }
  }
  function bringIn(all) {
    const main = Object.assign({}, all), at = places(S.main, S.days), came = new Set(); delete main.days; delete main.coach; delete main.timer; delete main.stray; delete main.strays;
    S.main = clone(merge(blankMain(), S.main, fill('main', main))); if (isObj(all.coach)) S.coach = clone(merge(blankCoach(), S.coach, fill('coach', all.coach)));
    S.coach.msgs.sort((a, b) => (a.t || 0) - (b.t || 0));                         // old talk goes before new talk, and it's the oldest that gets cleared first
    for (const k in all.days) if (isDate(k) && isObj(all.days[k])) { S.days[k] = fill('day-' + k, clone(all.days[k])); came.add(k); }
    // a task that has moved since the copy was made stays where it is now
    for (const [id, l] of places(S.main, S.days)) if (l.length > 1) { const was = (at.get(id) || [[]])[0][0], here = l.find(x => x[0] === was && !came.has(was)); if (here) l.forEach(x => { if (x !== here) without(S.main, S.days, id, x[0]); }); }
    onePlace(S.main, S.days);
  }

  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') { hid = now(); flush(); } else if (hid && now() - hid > MIN) behind = true; });
  window.addEventListener('online', () => { behind = true; if (fails) flush(); });
  window.addEventListener('pagehide', () => { remember(); flush(); });

  window.Core = {
    S, saver, SET, MIN, HOUR, DAY, now, clone, uid, isDate, ymd, noon, plus, between, today, minuteOf, hm, clock, hmText, setting, fmt, longDay, near, dur, many,
    open, save, flush, onChange: f => ears.add(f), whole, load, merge, fill, dirty,
    day, edit, live, bigOf, openOf, remains, REST, worked, byTime, level, suns, week, away, pick, find, lastBlock, leftovers, projectTasks, ahead, nextOpen, dueText, dueIn, ideas, projOf, inProject, addProject, rename, assign, stepped, locked, spent,
    move, lift, drop, setBig, add, park, newTask, elapsed, begin, hold, resume, end, aside, asked, stale, current, totals, notes, snapshot, undo, bringBack,
  };
})();
