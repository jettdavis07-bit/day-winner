import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/scene.js',[
 ("precision mediump float; uniform float STARS,CROSS; varying float B; varying vec3 K;","precision mediump float; uniform float STARS,CROSS,HZ; uniform vec2 R; uniform sampler2D LANDTEX; varying float B; varying vec3 K;"),
 ("k=mix(dot_,k,CROSS)*smoothstep(1.,.5,r);gl_FragColor","k=mix(dot_,k,CROSS)*smoothstep(1.,.5,r);\n    k*=1.-CROSS*texture2D(LANDTEX,vec2(gl_FragCoord.x/R.x,clamp((gl_FragCoord.y/R.y-HZ)/(1.-HZ),.001,.999))).a;      // stars go behind the land\n    gl_FragColor"),
 ("function points(list, size, strength, cross, twinkle) {","function points(list, size, strength, cross, twinkle, view) {"),
 ("put(sp, 'CROSS', cross); put(sp, 'TWINKLE', twinkle);","put(sp, 'CROSS', cross); put(sp, 'TWINKLE', twinkle); put(sp, 'LANDTEX', 1); put(sp, 'R', [view[0], view[1]]); put(sp, 'HZ', view[2]);"),
 ("Math.max(12, h * 0.062), pal.stars, 1, 0.16);","Math.max(12, h * 0.062), pal.stars, 1, 0.16, [w, h, s.horizon]);"),
 ("points(list, Math.max(5, h * 0.0135), 1, 0, 0.30);","points(list, Math.max(5, h * 0.0135), 1, 0, 0.30, [w, h, s.horizon]);"),
 ("who = visitorFor(s.date, s.place), tall","guest = visitorFor(s.date, s.place), who = s.night && guest && VISITORS[guest.id].y > 0.2 ? null : guest, tall"),
 ("own: [], lift: 1, moonY: 0.80,","own: [], night: 0, lift: 1, moonY: 0.80,"),
])
sub('app/app.js',[
 ("return [x, (innerWidth < 640 ? 0.42 : 0.46) + (innerWidth < 640 ? 0.17 : 0.24) * ((h >>> 10) % 991) / 991,","return [x, (innerWidth <= 1040 ? 0.50 : 0.54) + (innerWidth <= 1040 ? 0.16 : 0.26) * ((h >>> 10) % 991) / 991,"),
 ("own: st === 'closed' || st === 'off' ? stars() : [], place","own: st === 'closed' || st === 'off' ? stars() : [], night: st === 'closed' || (st === 'off' && evening()) ? 1 : 0, place"),
 ("scene.set({ own: stars(), home: 1 }); if (T < 1)","scene.set({ own: stars(), home: 1, night: 1 }); if (T < 1)"),
 ("moonY: Math.min(0.80, hz + (calmLine - (phone ? 146 : 100)) / H),","moonY: Math.min(0.80, hz + (calmLine - (phone && words ? Math.min(words + 46, calmLine - 60) : 100)) / H),      // on a phone the moon hangs just under the words\n     "),
])
s=io.open('dev/night.py',encoding='utf-8').read()
s=s.replace("name, size, date = sys.argv[1], [int(x) for x in sys.argv[2].split('x')], sys.argv[3]","name, size, date = sys.argv[1], [int(x) for x in sys.argv[2].split('x')], sys.argv[3]; place = sys.argv[4] if len(sys.argv) > 4 else ''")
s=s.replace("p.js('Core.day().tasks","if place: p.js('Core.S.main.set.place=\"%s\"; App.refresh()' % place); p.wait(1)\n    p.js('Core.day().tasks")
io.open('dev/night.py','w',encoding='utf-8',newline='\n').write(s)
