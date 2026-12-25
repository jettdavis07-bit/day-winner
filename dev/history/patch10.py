import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/index.html',[('  <div class="scrim"></div>\n','  <div class="scrim"></div>\n  <div class="mist"></div>\n')])
sub('app/app.css',[
 (".scrim { position: absolute; inset: 0; pointer-events: none; transition: opacity 1s; background:",".scrim, .mist { position: absolute; inset: 0; pointer-events: none; transition: opacity 1s; }\n.scrim { background:"),
 (".moment .scrim { opacity: 0; }",".mist { opacity: 0; background: linear-gradient(180deg, rgba(241, 249, 251, .4), rgba(241, 249, 251, 0) 118px), linear-gradient(90deg, rgba(241, 249, 251, .86), rgba(241, 249, 251, .62) 34%, rgba(241, 249, 251, 0) 68%); }\n[data-sky=\"bright\"] .scrim, .moment .scrim, .moment .mist { opacity: 0 !important; }\n[data-sky=\"bright\"] .mist { opacity: 1; }\n[data-sky=\"bright\"] .stage { color: #07262f; }\n[data-sky=\"bright\"] :is(.top, .act, .mark) { text-shadow: 0 0 18px rgba(255, 255, 255, .7); }"),
 ("transition: min-height 1.1s cubic-bezier(.45, 0, .12, 1); }\n#scene","transition: min-height 1.1s cubic-bezier(.45, 0, .12, 1), color .9s; }\n#scene"),
 (".msg.you { align-self: flex-end; background: color-mix(in srgb, var(--sun) 30%, var(--card)); border-bottom-right-radius: 7px; }",".msg.you { align-self: flex-end; background: var(--ink); color: var(--card); border-bottom-right-radius: 7px; }"),
 (".msg .ib { float: right; margin: 2px -10px -8px 6px; color: var(--soft); }",".msg:has(.ib) { padding-right: 46px; } .msg .ib { position: absolute; right: 3px; bottom: 3px; color: var(--soft); }"),
 (".two, .three { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; } .three { grid-template-columns: repeat(3, 1fr); }",".two, .three { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px 12px; } .three { grid-template-columns: repeat(auto-fit, minmax(132px, 1fr)); }"),
 ("  .sheet.coach > div { height: 100%; }","  .sheet.coach.full > div { height: 100%; }\n  .mist { background: linear-gradient(180deg, rgba(241, 249, 251, .74), rgba(241, 249, 251, .5) 30%, rgba(241, 249, 251, 0) 54%), linear-gradient(0deg, rgba(241, 249, 251, .66), rgba(241, 249, 251, 0) 34%); }"),
 ("@media (max-width: 380px) { .three { grid-template-columns: 1fr 1fr; } .wall { padding: 8px; } }","@media (max-width: 380px) { .wall { padding: 8px; } }"),
 (".place > li { padding: 12px 0;",".place + .b, .fld > p + .b { margin-top: 2px; }\n.place > li { padding: 12px 0;"),
])
sub('app/app.js',[
 ("const big = over ? '0' : sec <= 60 ? String(sec) : String(Math.ceil(sec / 60)), unit = over ? 'time' :","const big = over ? String(Math.max(1, Math.round((T.target || 0) / C.MIN))) : sec <= 60 ? String(sec) : String(Math.ceil(sec / 60)), unit = over ? (big === '1' ? 'minute done' : 'minutes done') :"),
 ("(d.off ? 'Day off. Nothing belongs here.' : 'Pick the one thing up there first. Smaller stuff can sit here beside it.')","(d.closed ? 'Everything’s put away.' : d.off ? 'Day off. Nothing belongs here.' : 'Pick the one thing up there first. Smaller stuff can sit here beside it.')") if False else ("${d.off ? 'Day off. Nothing belongs here.' : 'Pick the one thing up there first. Smaller stuff can sit here beside it.'}","${d.closed ? 'Everything’s put away.' : d.off ? 'Day off. Nothing belongs here.' : 'Pick the one thing up there first. Smaller stuff can sit here beside it.'}"),
 ("return [0.05 + 0.9 * (h % 997) / 997, 0.46 + 0.24 * ((h >>> 10) % 991) / 991, 0.65 + 0.35 * ((h >>> 20) % 97) / 97]; })).slice(-160);",
  "let x = 0.04 + 0.92 * (h % 997) / 997; const m = scene ? scene.state.moonAt : 0.86; if (Math.abs(x - m) < 0.13) x = m < 0.9 ? x - 0.3 : x - 0.34; return [x, 0.46 + 0.24 * ((h >>> 10) % 991) / 991, 0.65 + 0.35 * ((h >>> 20) % 97) / 97]; })).slice(-160);   // and never on top of the moon"),
])
sub('app/sheets.js',[
 ("cls: 'side coach', title: Ray.NAME","cls: 'side coach' + (list.length ? ' full' : ''), title: Ray.NAME"),
 ("`<button type=\"button\" class=\"link\" data-a=\"walls\">Something else is in the way</button>`","b('walls', 'Something else is in the way', { cls: 'link' })"),
 # evening: leftovers look after themselves
 ("  const toPlace = () => { const d = C.day(), big = C.bigOf(d), a = UI.args; return C.openOf(d).filter(t => !(a.how === 'done' && big && t.id === big.id)).map(t => ({ t, k: C.today() })).concat(C.leftovers().slice(0, 5)); };",
  "  /** Everything unfinished, and where it goes unless told otherwise: today's to the next day, older things to Later. */\n  const toPlace = () => { const d = C.day(), big = C.bigOf(d), a = UI.args; return C.openOf(d).filter(t => !(a.how === 'done' && big && t.id === big.id)).map(t => ({ t, k: C.today(), to: a.left[t.id] || 'next' })).concat(C.leftovers().map(x => ({ t: x.t, k: x.k, to: a.left[x.t.id] || (x.t.big && C.dueIn(x.t) < 7 ? 'next' : 'later') }))); };"),
 ("left: {}, mind: '', to: C.nextOpen(), pick: null, other: '', cue: S.main.set.cue || '', first: null, at: null });","left: {}, each: false, mind: '', to: C.nextOpen(), pick: null, other: '', piece: null, cue: S.main.set.cue || '', first: null });"),
 ("const done = d.tasks.filter(t => t.done), ask = big && !big.done, rest = toPlace(), f = facts(d);","const done = d.tasks.filter(t => t.done), ask = big && !big.done, all = toPlace(), rest = all.filter(x => !(ask && x.t.id === big.id)), f = facts(d), seg = (t, w) => `<div class=\"seg\" role=\"group\" aria-label=\"${esc(cut(t.title, 60))}\">${[['next', C.near(a.to, true)], ['later', 'Later'], ['drop', 'Let it go']].map(([v, l]) => b('fleft', esc(l), { x: t.id + '|' + v, on: v === w })).join('')}</div>`, one = l => `“${esc(short(l[0].t.title))}”${l.length > 1 ? ' and ' + (l.length - 1) + ' more' : ''}`, go = rest.filter(x => x.to === 'next'), wait = rest.filter(x => x.to === 'later');"),
 ("${a.why ? `<p class=\"then\">${esc(BECAUSE[a.why])}</p>` : ''}</div>` : ''}</div>` : ''}","${a.why ? `<p class=\"then\">${esc(BECAUSE[a.why])}</p>` : ''}</div>` : ''}\n            ${a.how === 'part' || a.how === 'not' ? `<div class=\"sub\">${seg(big, a.left[big.id] || 'next')}</div>` : ''}</div>` : ''}"),
 ("${rest.length ? `<div class=\"fld\"><span class=\"lab\">Still open</span><ul class=\"place\">${rest.map(({ t, k: q }) => { const w = a.left[t.id] || 'next'; return `<li>","${rest.length ? `<div class=\"fld\"><span class=\"lab\">Still open</span>${rest.length > 2 && !a.each ? `<p>${[go.length ? `${one(go)} ${go.length > 1 ? 'move' : 'moves'} to ${esc(when)}.` : '', wait.length ? `${one(wait)} ${wait.length > 1 ? 'wait' : 'waits'} in Later.` : ''].filter(Boolean).join(' ')}</p>${b('feach', 'Choose one by one', { cls: 'link' })}` : `<ul class=\"place\">${rest.map(({ t, k: q, to: w }) => `<li>"),
 ("<div class=\"seg\" role=\"group\" aria-label=\"${esc(cut(t.title, 60))}\">${[['next', C.near(a.to, true)], ['later', 'Later'], ['drop', 'Let it go']].map(([v, l]) => b('fleft', esc(l), { x: t.id + '|' + v, on: v === w })).join('')}</div></li>`; }).join('')}</ul></div>` : ''}","${seg(t, w)}</li>`).join('')}</ul>`}</div>` : ''}"),
 ("  ACT.fleft = el =>","  ACT.feach = el => set(el, 'each', true);\n  ACT.fleft = el =>"),
 ("${esc([C.dueText(t), q !== k ? 'from ' + C.near(q) : '', t.slips >= 2 ? `moved ${t.slips} times` : ''].filter(Boolean).join(', '))}","${esc([C.dueText(t), q !== k ? 'from ' + C.near(q) : '', t.slips >= 3 ? `moved ${t.slips} times` : ''].filter(Boolean).join(', '))}"),
 # something that keeps slipping gets smaller, not later
 ("        ${chosen || a.other ? `<div class=\"fld plan\">","        ${t && t.t.slips >= 2 && !t.t.whole ? `<div class=\"then\">That one has moved ${t.t.slips} times. A smaller piece of it might actually happen.${a.piece == null ? ' ' + b('fpiece', 'Pick a piece', { cls: 'link inl' }) : `<div class=\"mix\"><label class=\"vh\" for=\"fpiece\">Just this part of it</label><input id=\"fpiece\" data-m=\"piece\" maxlength=\"200\" value=\"${esc(a.piece)}\" placeholder=\"Just this part of it\" autocomplete=\"off\">${mic('fpiece')}</div>`}</div>` : ''}\n        ${chosen || a.other ? `<div class=\"fld plan\">"),
 ("  ACT.fcue = el =>","  ACT.fpiece = () => { set(null, 'piece', ''); const n = UI.$('#fpiece'); if (n) n.focus(); };\n  ACT.fcue = el =>"),
 ("ACT.fpick = el => { const a = UI.args; a.pick = el.dataset.x; a.first = null; a.other = ''; UI.draw(); };","ACT.fpick = el => { const a = UI.args; a.pick = el.dataset.x; a.first = null; a.other = ''; a.piece = null; UI.draw(); };"),
 ("for (const { t } of rest) { const w = a.left[t.id] || 'next'; if (t.id === a.pick) continue;","for (const { t, to: w } of rest) { if (t.id === a.pick) continue;"),
 ("else if (!t.first) t.first = Ray.guess(t.title); }","else if (!t.first) t.first = Ray.guess(t.title); if ((a.piece || '').trim() && !a.other.trim()) { t.whole = t.title; t.title = cut(a.piece, 200); t.mins = 15; t.first = Ray.guess(t.title); } }"),
])
print('ok')
