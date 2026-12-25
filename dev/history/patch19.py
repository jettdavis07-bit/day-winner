import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/ui.js',[("  // ---------------------------------------------------------------- sparks off the water\n","  document.addEventListener('contextmenu', e => { if (e.target.closest && e.target.closest('[data-hold]')) e.preventDefault(); });      // a long press on a phone is the hold, not a menu\n\n  // ---------------------------------------------------------------- sparks off the water\n")])
sub('app/app.css',[("-webkit-touch-callout: none; }","-webkit-touch-callout: none; touch-action: none; }")])
sub('app/sheets.js',[
 ("  SHEETS.safe = () => ({","  /** `back` picks up where they were, for a task that only sounded like danger: nothing typed is lost. */\n  SHEETS.safe = a => ({"),
 ("${b('unsafe', 'I’m safe. I was venting', { cls: 'link' })}`,","${b('unsafe', a.back ? 'I’m safe. Keep what I wrote' : 'I’m safe. I was venting', { cls: 'link' })}`,"),
 ("  ACT.unsafe = () => { Ray.say(","  ACT.unsafe = () => { const f = UI.args && UI.args.back; if (f) { UI.close(); return f(); } Ray.say("),
 ("const a = UI.args; if (Ray.danger(a.mind)) return UI.open('safe'); a.step = 2;","const a = UI.args; if (!a.okay && Ray.danger(a.mind)) return UI.open('safe', { back: () => { a.okay = true; UI.open('finish', a); ACT.fnextstep(); } }); a.step = 2;"),
 ("    if (Ray.danger(text)) return UI.open('safe');\n    const plain","    if (!a.okay && Ray.danger(text)) return UI.open('safe', { back: () => { a.okay = true; UI.open('dump', a); ACT.dumpgo(); } });\n    const plain"),
])
sub('app/app.js',[
 ("  Object.assign(FORM, {\n","  /** Words that sound like danger get the safe screen first. If it was only a task, it carries on from there. */\n  const careful = (v, go) => (Ray.danger(v) ? UI.open('safe', { back: go }) : go());\n  Object.assign(FORM, {\n"),
 ("if (Ray.danger(v)) return UI.open('safe'); const t = C.add(v, C.today(), { big: true, mins: 45 }); if (st === 'welcome') App.start(t); else { C.save(); refresh(); } },","careful(v, () => { const t = C.add(v, C.today(), { big: true, mins: 45 }); if (st === 'welcome') App.start(t); else { C.save(); refresh(); } }); },"),
 ("if (!v) return i.focus(); i.value = ''; if (Ray.danger(v)) return UI.open('safe'); C.add(v, C.today(), C.bigOf(C.day()) ? { mins: 15, type: 'prep' } : { big: true, mins: 45 }); C.save(); refresh(); },","if (!v) return i.focus(); careful(v, () => { const n = $('#add'); if (n) n.value = ''; C.add(v, C.today(), C.bigOf(C.day()) ? { mins: 15, type: 'prep' } : { big: true, mins: 45 }); C.save(); refresh(); }); },"),
 ("noting = false; if (Ray.danger(v)) UI.open('safe'); else if (v) { C.park(v); C.save(); UI.toast('Parked. Back to it.'); } refresh(); hero(); },","noting = false; if (v) careful(v, () => { C.park(v); C.save(); UI.toast('Parked. Back to it.'); }); refresh(); hero(); },"),
 ("if (!v) return i.focus(); i.value = ''; if (Ray.danger(v)) return UI.open('safe'); C.park(v); C.save(); refresh(); },","if (!v) return i.focus(); careful(v, () => { const n = $('#later-in'); if (n) n.value = ''; C.park(v); C.save(); refresh(); }); },"),
])
