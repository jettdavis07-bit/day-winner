import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/app.css',[
 ("transition: opacity .5s, transform 1.1s cubic-bezier(.45, 0, .12, 1), max-height 0s; }","transition: opacity .5s, max-height 0s; }"),
 (".focus .ground { opacity: 0; transform: translateY(26vh); max-height: 0;",".focus .ground { opacity: 0; max-height: 0;"),
 ("transition: opacity .35s, transform 1.1s, max-height 0s .5s,","transition: opacity .4s, max-height 0s .5s,"),
 ("#sparks { position: fixed;","#live { top: 0; left: 0; }\n#sparks { position: fixed;"),
])
sub('app/app.js',[
 ("${d.closed || d.off ? '' : b('finish', 'Finish the day'","${d.closed || d.off || st === 'won' || evening() ? '' : b('finish', 'Finish the day'"),
 ("    if (st === 'won') return 'You did the one you said you’d do. Want to pick tomorrow’s while it feels easy?';","    if (st === 'won') { const to = C.nextOpen(), q = C.pick(to); return q ? `You did the one you said you’d do. ${C.near(to, true)}’s is already waiting: “${short(q.title)}”.` : `You did the one you said you’d do. Want to pick ${C.near(to)}’s while it feels easy?`; }"),
 ("${st === 'closed' || st === 'off' || !C.pick() ? `<div class=\"row\">${b(st === 'closed' ? 'dumplater' : 'dump', st === 'closed' ? 'Clear my head' : 'Tell Ray everything', { cls: 'soft', icon: 'talk' })}</div>`","${st === 'won' ? `<div class=\"row\">${b('pickfor', C.pick(C.nextOpen()) ? 'Change it' : 'Pick it now', { x: C.nextOpen(), cls: 'soft' })}</div>` : st === 'closed' || st === 'off' || !C.pick() ? `<div class=\"row\">${b(st === 'closed' ? 'dumplater' : 'dump', st === 'closed' ? 'Clear my head' : 'Tell Ray everything', { cls: 'soft', icon: 'talk' })}</div>`"),
])
sub('dev/mock.js',[("  const sleep = ms =>","  addEventListener('DOMContentLoaded', () => { const mk = DayScene.create; DayScene.create = (...a) => (window.SCENE = mk(...a)); }, { once: true });\n  const sleep = ms =>")])
