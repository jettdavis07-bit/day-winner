import io
s=io.open('app/scene.js',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
# --- shader: mark what the quick version leaves out, and let it fade in
r("    float up=smoothstep(.05,.55,e)*STARS;\n","    //<\n    float up=smoothstep(.05,.55,e)*STARS*RICH;\n")
r("*1.1*STARS*step(.62-RARE,h11(ti+SEED));","*1.1*STARS*RICH*step(.62-RARE,h11(ti+SEED));")
r("*.34*STARS*RARE;\n","*.34*STARS*RARE*RICH;\n    //>\n")
r("    float z=1./(y*1.55+.20);\n","    float cov=0.;\n    //<\n    float z=1./(y*1.55+.20);\n")
r("float n=fbm(k),cov=smoothstep(","float n=fbm(k); cov=smoothstep(")
r("    c=mix(c,cc,cov*.93);\n","    c=mix(c,cc,cov*.93);\n    //>\n")
r("    // birds cross once the sun is up\n    float gone=smoothstep(.70,.85,LIGHT)*(1.-below),","    //<\n    // birds cross once the sun is up\n    float gone=smoothstep(.70,.85,LIGHT)*(1.-below)*RICH,")
r("smoothstep(.085-.004*f,.01,length(g-o))*step(.60,h)*SNOWF*(.80-.13*f));}\n","smoothstep(.085-.004*f,.01,length(g-o))*step(.60,h)*SNOWF*(.80-.13*f));}\n    //>\n")
r("SMOKE,BOW,LEAF;","SMOKE,BOW,LEAF,RICH;")
r("  const GROUNDS = {","  // The same picture without clouds, stars, birds and falling snow. It's ready in less than half the time, so a brand-new visitor sees it first.\n  const QUICK = MAIN.replace(/\\/\\/<[\\s\\S]*?\\/\\/>/g, '');\n\n  const GROUNDS = {")
# --- mountains: one straight-line guess instead of five more looks
r("float best=-1.,z=1.,near=1.,far=1.,hit=0.;","float best=-1.,z=1.,near=1.,far=1.,hit=0.,was=-1.;")
r("if(t>0.){hit=1.;break;} near=far;}","if(t>0.){hit=1.;z=mix(near,far,clamp(was/(was-t),0.,1.));break;} near=far;was=t;}")
r("      if(hit>.5){for(int i=0;i<5;i++){z=(near+far)*.5; if(SHAPE.x+land(vec2(x*z,z),5.)/z>p.y)far=z;else near=z;} z=far;}\n","")
# --- engine
r("""    function mainFor(place) {
      return program('main:' + place.ground, VERT, MAIN.replace('GROUND', GROUNDS[place.ground]).replace('SEAOFCLOUD', place.ground === 'cloud' ? '1.' : '0.'));
    }
    function needs(place) {
      return [mainFor(place), program(""","""    function mainFor(place, quick) {
      return program((quick ? 'quick:' : 'main:') + place.ground, VERT, (quick ? QUICK : MAIN).replace('GROUND', GROUNDS[place.ground]).replace('SEAOFCLOUD', place.ground === 'cloud' ? '1.' : '0.'));
    }
    /** Is the full picture ready? Asked at most eight times a second, because every question waits for the graphics process. */
    function whole(place) {
      const pr = mainFor(place); if (pr.u || !par || sync) return done(pr);
      const now = performance.now(); if (now - asked < 120) return false; asked = now; return done(pr);
    }
    function needs(place, all) {
      const full = mainFor(place), quick = !(all || full.u || !par || sync || performance.now() - full.t < 150);      // only computers that haven't seen this page before need the quick one
      if (quick) whole(place);
      return [quick && !full.u ? mainFor(place, true) : full, program(""")
r("""    function prepared(place) {
      for (const pr of needs(place)) {""","""    function prepared(place, all) {
      for (const pr of needs(place, all)) {""")
r("return (programs[name] = { name, p, v, f, u: null });","return (programs[name] = { name, p, v, f, u: null, t: performance.now() });")
r("let anim = null, pulseTo = 0, homeTo = null, cost = 0, wait = null, pace = 1, paceTo = 1, soft = null;","let anim = null, pulseTo = 0, homeTo = null, cost = 0, wait = null, pace = 1, paceTo = 1, soft = null;\n    let rich = 1, asked = 0;                                        // how far the clouds, stars, birds and snow have faded in")
r("const pr = mainFor(place), asp = w / h, day = clamp(pal.light * 1.4, 0, 1), crop = !target && s.crop;","const full = target ? done(mainFor(place)) : whole(place), pr = mainFor(place, !full), asp = w / h, day = clamp(pal.light * 1.4, 0, 1), crop = !target && s.crop;\n      if (!target) rich = !full ? 0 : st.still ? 1 : rich; const extras = target ? 1 : rich;")
r("put(pr, 'CLOUD', kind.cloud * (0.62 + 0.38 * day));","put(pr, 'RICH', extras); put(pr, 'CLOUD', kind.cloud * (0.62 + 0.38 * day) * (0.4 + 0.6 * extras));")
r("put(pr, 'SNOWF', sea.falling);","put(pr, 'SNOWF', sea.falling * extras);")
r("paint('screen', null, st, canvas.width, canvas.height); reveal();\n","paint('screen', null, st, canvas.width, canvas.height); reveal();\n        if (rich < 1 && !wait && (st.still || !running || pace <= 0.03)) wait = setTimeout(() => { wait = null; draw(); }, 200);      // nothing is moving, so come back for the full picture\n")
r("    const busy = () => anim ||","    const filling = () => rich < 1 && mainFor(placeOf(st.place)).u;\n    const busy = () => anim || filling() ||")
r("      st.pulse = Math.abs(","      if (filling()) rich = Math.min(1, rich + dt / 1.8);\n      st.pulse = Math.abs(")
r("try { if (prepared(placeOf(place))) return r(); }","try { if (prepared(placeOf(place), true)) return r(); }")
io.open('app/scene.js','w',encoding='utf-8',newline='\n').write(s)
