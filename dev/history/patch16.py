import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/app.js',[
 ("    UI.open(T.kind === 'rest' ? 'rested' : 'time'); UI.announce('Time’s up.');","    UI.open(T.kind === 'rest' ? 'rested' : 'time'); shield = performance.now() + 450; UI.announce('Time’s up.');"),
 ("    UI.open('nudge');\n","    UI.open('nudge'); shield = performance.now() + 450;\n"),
 ("  /** Time's up. If they came back","  let shield = 0;                                                            // a pop-up that opened by itself ignores a tap meant for what was under it\n  /** Time's up. If they came back"),
 ("    if (skip) { skip(); return; }\n","    if (skip) { skip(); return; } if (performance.now() < shield && e.detail) return;\n"),
 ("if (D.m === 'other') { const on = !!v.trim(); if (on) UI.args.pick = ''; $$('.ft .hold,.ft [data-a=\"closeday\"]').forEach(n => { n.disabled = !(on || UI.args.pick); }); if (e.type === 'change') { UI.args.first = null; UI.draw(); } } return; }","if (D.m === 'other') { const on = !!v.trim(), flip = on !== !!UI.args.typed; UI.args.typed = on; if (on) UI.args.pick = ''; if (flip || e.type === 'change') { UI.args.first = null; UI.draw(); } } return; }"),
])
sub('app/sheets.js',[
 ("      foot: `${b('fback', 'Back', { cls: 'link' })}<button type=\"button\" class=\"b go hold\" data-hold=\"closeday\" data-a=\"held\"${chosen || a.other ? '' : ' disabled'}>${icon('sun')}<span>Hold to set ${off ? esc(C.near(a.to)) + '’s' : 'tomorrow’s'} sun</span></button>${b('closeday', 'or just tap here', { cls: 'link', off: !(chosen || a.other) })}`,","      foot: b('fback', 'Back', { cls: 'link' }) + (chosen || a.other.trim() ? `<button type=\"button\" class=\"b go hold\" data-hold=\"closeday\" data-a=\"held\">${icon('sun')}<span>Hold to set ${off ? esc(C.near(a.to)) + '’s' : 'tomorrow’s'} sun</span></button>${b('closeday', 'or just tap here', { cls: 'link' })}` : b('closeday', 'Decide in the morning', { cls: 'go', icon: 'moon' })),"),
 ("  ACT.fpick = el => { const a = UI.args; a.pick = el.dataset.x;","  ACT.fpick = el => { const a = UI.args; a.pick = a.pick === el.dataset.x ? '' : el.dataset.x; a.typed = false;"),
 ("const a = UI.args; if (!a || a.shut || !(a.pick || a.other.trim())) return; a.shut = true;","const a = UI.args; if (!a || a.shut) return; a.shut = true;"),
 ("const t = a.other.trim() ? C.add(a.other.trim(), a.to, { big: true, mins: 45 }) : C.setBig(a.pick, a.to), to = C.edit(a.to);","const t = a.other.trim() ? C.add(a.other.trim(), a.to, { big: true, mins: 45 }) : a.pick ? C.setBig(a.pick, a.to) : null, to = C.edit(a.to);"),
 ("    to.plan = { cue: a.cue.trim(), len: { big: 2, want: 10 }[a.why] || 0 }; to.ready = C.now(); if","    if (t) { to.plan = { cue: a.cue.trim(), len: { big: 2, want: 10 }[a.why] || 0 }; to.ready = C.now(); } if"),
])
