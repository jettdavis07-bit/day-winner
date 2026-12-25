import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/app.js',[
 # the first words never fade in: they're readable and pressable from the first frame
 ("const el = $('#hero'), html = `<div class=\"in${key === heroKey ? '' : ' fresh'}\">","const el = $('#hero'), html = `<div class=\"in${key === heroKey || !settled ? '' : ' fresh'}\">"),
 ("const now_ = html.replace('class=\"in\"', 'class=\"in fresh\"'); if (hero.html !== now_) { put(el, html); } hero.html = now_;","const now_ = hero.html && hero.html.startsWith('<div class=\"in fresh\"') ? html.replace('class=\"in\"', 'class=\"in fresh\"') : html; if (hero.html !== now_) { put(el, html); } hero.html = now_;"),
 ("wokeAt = C.now(), opened = false;","wokeAt = C.now(), opened = false, settled = false;"),
 ("    size = [innerWidth, innerHeight]; lastDay = C.today(); lastMin = Math.floor(C.now() / C.MIN);\n    refresh();\n    try {\n      scene =","    size = [innerWidth, innerHeight]; lastDay = C.today(); lastMin = Math.floor(C.now() / C.MIN);\n    const dawn = DayScene.paletteAt(0.2, sky().mood), c = DayScene.css; $('#stage').style.backgroundImage = `linear-gradient(${c(dawn.zen)}, ${c(dawn.up)} 34%, ${c(dawn.low)} 56%, ${c(dawn.water)} 74%, transparent)`;   // today's colours, before the picture is ready\n    refresh();\n    // words first: the picture starts once they're on the screen\n    requestAnimationFrame(() => setTimeout(() => { try {\n      scene ="),
 ("scene = DayScene.create($('#scene'), { fps: 30 }); scene.set({ date: C.today(), T: 0.1, home: 0, still: App.still, fade: 0 }); layout(); scene.start(); paint(0.14); scene.go(aim(), App.still ? 0 : 1800, paint);","scene = DayScene.create($('#scene'), { fps: 30 }); scene.set({ date: C.today(), T: Math.min(0.14, aim()), home: 0, still: App.still, fade: 0 }); layout(); scene.start(); refresh(App.still ? 0 : 1800);"),
 ("catch (e) { console.warn('Day winner scene: ' + (e && e.message)); scene = null; paint(0.24); }\n","catch (e) { console.warn('Day winner scene: ' + (e && e.message)); scene = null; paint(aim()); } }, 0));\n"),
 ("had = C.suns().length; refresh(); if (data && data.y) scrollTo(0, data.y);","had = C.suns().length; refresh(); if (data && data.y) scrollTo(0, data.y); setTimeout(() => { settled = true; }, 600);"),
])
sub('app/app.css',[
 (".fresh .top { animation: rise .8s cubic-bezier(.2, .7, .2, 1) both; }",".fresh .top { animation: rise .55s cubic-bezier(.2, .7, .2, 1) both; }"),
 (".fresh .act { animation: rise .8s .1s cubic-bezier(.2, .7, .2, 1) both; }",".fresh .act { animation: rise .55s .06s cubic-bezier(.2, .7, .2, 1) both; }"),
 ("transition: opacity 1.4s, transform 1.1s cubic-bezier(.45, 0, .12, 1); }","transition: opacity .9s, transform 1.1s cubic-bezier(.45, 0, .12, 1); }"),
])
