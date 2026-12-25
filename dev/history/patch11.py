import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/app.js',[
 ("const W = root.clientWidth, H = Math.max(480, innerHeight), focus = st === 'run' || st === 'rest',","const W = root.clientWidth, H = Math.max(480, innerHeight), focus = showing || st === 'run' || st === 'rest',"),
 ("if (scene && !(st === 'run' || st === 'rest')) scene.set({ crop:","if (scene && !(showing || st === 'run' || st === 'rest')) scene.set({ crop:"),
 ("  function sunSpot() { const s = scene.state, p = DayScene.paletteAt(s.T, 'apricot'),","  function sunSpot(T) { const s = scene.state, p = DayScene.paletteAt(T == null ? s.T : T, 'apricot'),"),
 ("  function refresh(ms) {\n","  function refresh(ms) {\n    if (showing) return;                                                       // a win or a sunset has the screen\n"),
 ("    if (!showing) hero();\n","    hero();\n"),
 ("if (m !== lastMin) { lastMin = m; if (!showing) refresh(); nudge(); }","if (m !== lastMin) { lastMin = m; refresh(); nudge(); }"),
 ("showing = true; UI.close(true); body.classList.add('moment'); scrollTo({ top: 0, behavior: App.still ? 'auto' : 'smooth' }); stir();","showing = true; UI.close(true); body.classList.add('moment'); body.dataset.st = 'show'; root.classList.add('focus'); scrollTo(0, 0); layout(); stir();"),
 ("skip = null; body.classList.remove('moment'); showing = false;","skip = null; showing = false; layout.k = ''; body.classList.remove('moment');"),
 ("setTimeout(() => { if (scene) UI.sparks(...sunSpot()); }, App.still ? 0 : 1100); await scene.go(to, App.still ? 0 : 3500, paint); await pause(App.still ? 0 : 500); });","setTimeout(() => { if (scene) UI.sparks(...sunSpot(to)); }, 2100); await scene.go(to, App.still ? 0 : 3400, paint); await pause(App.still ? 0 : 1100); });"),
])
