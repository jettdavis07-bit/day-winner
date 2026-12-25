import io
f='app/scene.js'; s=io.open(f,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1, 'missing: '+a[:90]
    s=s.replace(a,b) if n==0 else s.replace(a,b,n)

# --- framing: mirror the ranges so the best peaks stand left of the pass where the sun comes up
rep("uniform float CABIN,SUNX,PASS,LAYER;","uniform float CABIN,SUNX,PASS,LAYER,FLIP;")
rep("float lx(float x){return PASS>8.?x:x-SUNX+PASS;}","float lx(float x){return PASS>8.?x:FLIP>.5?PASS+.12*smoothstep(1.5,.8,asp())-(x-SUNX):x-SUNX+PASS;}")
rep("""      vec2 p=at(); float x=lx(p.x),dip=DROP.x*exp(-pow((p.x-SUNX)*DROP.y,2.));
      float h=peak(x)-dip,c=smoothstep(-px(),px(),h-p.y); if(c<=0.)discard;
      float v=max(h-p.y,0.),s=(peak(x+.012)-peak(x-.012))/.024;
      float o=x+clamp(s,-2.2,2.2)*v*.42; vec2 q=vec2(o*11.,v*4.6+x*2.);""",
"""      vec2 p=at(); float dip=DROP.x*exp(-pow((p.x-SUNX)*DROP.y,2.));
      float h=peak(lx(p.x))-dip,c=smoothstep(-px(),px(),h-p.y); if(c<=0.)discard;
      float v=max(h-p.y,0.),s=(peak(lx(p.x+.012))-peak(lx(p.x-.012)))/.024;
      float o=p.x+clamp(s,-2.2,2.2)*v*.42; vec2 q=vec2(o*11.+PASS*7.,v*4.6+p.x*2.);""")
rep("LOOK: [0.92, 0.115, 1, 4], PASS: 0.61, DROP: [0, 1]","LOOK: [0.92, 0.115, 1, 4], PASS: 1.95, FLIP: 1, DROP: [0, 1]")
rep("LOOK: [0.68, 0.150, 0.75, 9], PASS: 0.61, DROP: [0, 1]","LOOK: [0.68, 0.150, 0.75, 9], PASS: 1.95, FLIP: 1, DROP: [0.03, 3]")
rep("GATE: [-1, 0], DEP: 0.44, PASS: 0.61 }","GATE: [-1, 0], DEP: 0.44, PASS: 1.95, FLIP: 1 }")
rep("LOOK: [0.90, 0.17, 1, 2], PASS: 0.20, DROP: [0, 1]","LOOK: [0.90, 0.17, 1, 2], PASS: 1.62, FLIP: 1, DROP: [0.05, 2.4]")
rep("PASS: 0.35, DROP","PASS: 1.45, FLIP: 1, DROP",0)
# coast: trees only where there is land under them
rep("TREE: [0.050, 19, 0.95, 0], GATE: [0.32, 0], DEP: 0.05","TREE: [0.050, 19, 0, 1.25], GATE: [-1, 0], DEP: 0.05")
# every row of towers opens a little for the sun
rep("if(f<2.)mid*=1.-.62*exp(-pow((cx-SUNX)*9.,2.));","mid*=1.-(f<2.?.70:.55)*exp(-pow((cx-SUNX)*8.,2.));")
# ground a touch lighter than the trees on it (and it takes the snow)
rep("      vec2 p=at(); float c=smoothstep(-px(),px(),ground(p.x)-p.y);\n","      vec2 p=at(); float c=smoothstep(-px(),px(),ground(p.x)-p.y),bare=c;\n")
rep("put(DEP,.24+.36*n2(vec2(p.x*(170.-60.*DEP),p.y*(70.+60.*DEP))),0.,c);","float g=n2(vec2(p.x*(170.-60.*DEP),p.y*(70.+60.*DEP)));\n      put(DEP,mix(.20+.36*g,.34+.24*g,TREE.x>.0?bare*step(c,bare+.001):0.),0.,c);")

# --- a small sprite layer for visitors
rep("  // Everything that moves: sky, sun, moon,","""  // a visitor: red is light and dark, green is glow, alpha is the shape
  LAND.sprite = LANDLIB + `
    uniform sampler2D SPRITE; uniform vec4 BOX; uniform float DEP;
    void main(){
      vec2 q=(at()-BOX.xy)/BOX.zw+vec2(.5,0.); if(q.x<0.||q.x>1.||q.y<0.||q.y>1.)discard;
      vec4 t=texture2D(SPRITE,vec2(q.x,1.-q.y)); if(t.a<.01)discard;
      put(DEP,t.r/max(t.a,.01),t.g/max(t.a,.01),t.a);
    }`;

  // Everything that moves: sky, sun, moon,""")

# --- main shader: winter, smoke, rainbow
rep("CALM,SURF,RED,TOWN;","CALM,SURF,RED,TOWN,WHITE,SNOWF,SMOKE,BOW,LEAF;")
rep("""    b*=.34+1.22*A.g;
""","""    b=mix(b,b*mix(vec3(3.4,1.25,.42),vec3(2.5,1.7,.45),n2(p*vec2(26.,9.))),LEAF*smoothstep(.12,.24,dep)*(1.-smoothstep(.45,.6,dep)));
    b*=.34+1.22*A.g;
    b=mix(b,mix(cShade,cLit,.30+.45*LIGHT)*(.34+.62*LIGHT),WHITE*smoothstep(.36,.50,A.g)*step(dep,.60)*(1.-A.b)*(.86-.5*dep));
""")
rep("""    // the sun itself: bigger and deeper near the horizon""","""    // a rainbow, only on the morning you come back after a gap
    float bw=(length(p-vec2(-.05*R.x/R.y,HZ-.34))-.90)/.050;
    c+=vec3(smoothstep(.40,.85,bw),1.-abs(bw-.52)*2.3,smoothstep(.62,.12,bw))*smoothstep(0.,.18,bw)*smoothstep(1.,.80,bw)*BOW*.30*(.25+.75*LIGHT)*smoothstep(.0,.25,y);

    // the sun itself: bigger and deeper near the horizon""")
rep("""    // birds cross once the sun is up""","""    if(SMOKE>.0){                            // smoke from the cabin chimney
      vec2 k=p-vec2((CABINX+.014),HZ+.056); float s=max(k.y,0.),sway=(n1(s*13.-TIME*.45)-.35)*s*.75;
      c=mix(c,mix(cLit,cShade,.45)*(.35+.6*LIGHT),exp(-pow((k.x-sway)/(.0030+s*.085),2.))*exp(-s*11.)*smoothstep(0.,.006,k.y)*.42*SMOKE);
    }

    // birds cross once the sun is up""")
rep("uniform vec2 SUN;","uniform vec2 SUN; uniform float CABINX;")
rep("""    c=mix(c,cPage,smoothstep(FADE,0.,p.y)*step(.0001,FADE));     // settle""","""    if(SNOWF>.0)for(int i=0;i<4;i++){float f=float(i),s=11.+f*8.;     // falling snow
      vec2 q=vec2(p.x*s+sin(TIME*.30+f*2.1+p.y*2.)*.55+f*3.7,p.y*s+TIME*(.95+.28*f)),j=floor(q),g=q-j-.5; float h=h21(j+f*17.);
      vec2 o=(vec2(h21(j+3.1),h21(j+8.7))-.5)*.66;
      c=mix(c,cLit*(.42+.58*LIGHT)+.04,smoothstep(.115-.012*f,.02,length(g-o))*step(.50,h)*SNOWF*(.78-.14*f));}

    c=mix(c,cPage,smoothstep(FADE,0.,p.y)*step(.0001,FADE));     // settle""")

# --- coloured points: your stars, and lights on the cabin at the holidays
rep("attribute vec2 a; attribute float b; uniform vec2 R; uniform float SIZE,TIME; varying float B;","attribute vec2 a; attribute float b; attribute vec3 k; uniform float SIZE,TIME,TWINKLE; varying float B; varying vec3 K;")
rep("B=b*(.84+.16*sin(TIME*1.1+a.x*57.));}`;","K=k;B=b*(1.-TWINKLE+TWINKLE*sin(TIME*1.3+a.x*570.));}`;")
rep("precision mediump float; uniform float STARS; varying float B;","precision mediump float; uniform float STARS,CROSS; varying float B; varying vec3 K;")
rep("k*=smoothstep(1.,.5,r);gl_FragColor=vec4(vec3(1.,.95,.80)*k*B*STARS,0.);}`;","float dot_=exp(-r*13.)*1.5+exp(-r*3.)*.22;k=mix(dot_,k,CROSS)*smoothstep(1.,.5,r);gl_FragColor=vec4(K*k*B*STARS,0.);}`;")

a=s.index("      if (pal.stars > 0.02 && s.own.length) {"); b=s.index("    function draw() {\n      if (dead || lost")
s=s[:a]+"""      if (pal.stars > 0.02 && s.own.length) points(s.own.map(o => [o[0], o[1], o[2] == null ? 0.7 : o[2], 1, 0.95, 0.80]), Math.max(12, h * 0.062), pal.stars, 1, 0.16);
      if (place.id === 'lake' && holiday(s.date) && s.home > 0.02) {
        const cols = [[1, 0.30, 0.22], [0.35, 0.95, 0.45], [1, 0.78, 0.30], [0.40, 0.70, 1]], list = [], cx = s.cabin, per = h / w;
        for (let i = 0; i <= 12; i++) { const u = i / 6 - 1; list.push([cx + u * 0.040 * per, s.horizon + 0.004 + 0.0475 - Math.abs(u) * 0.0245, 0.75 * s.home].concat(cols[i % 4])); }
        points(list, Math.max(5, h * 0.0135), 1, 0, 0.30);
      }
    }
    function points(list, size, strength, cross, twinkle) {
      const sp = programs.stars, data = new Float32Array(list.flat()), at = n => gl.getAttribLocation(sp.p, n), b = at('b'), k = at('k');
      gl.useProgram(sp.p); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
      gl.bindBuffer(gl.ARRAY_BUFFER, starBuf); gl.bufferData(gl.ARRAY_BUFFER, data, gl.DYNAMIC_DRAW);
      gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(b); gl.vertexAttribPointer(b, 1, gl.FLOAT, false, 24, 8); gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, 3, gl.FLOAT, false, 24, 12);
      put(sp, 'SIZE', size); put(sp, 'TIME', clock % 1800); put(sp, 'STARS', strength); put(sp, 'CROSS', cross); put(sp, 'TWINKLE', twinkle);
      gl.drawArrays(gl.POINTS, 0, list.length); gl.disableVertexAttribArray(b); gl.disableVertexAttribArray(k); gl.disable(gl.BLEND);
    }
"""+s[b:]

# --- wiring
rep("put(pr, 'CALM', s.calm);","put(pr, 'CALM', s.calm); put(pr, 'CABINX', (s.cabin - 0.5) * asp); put(pr, 'SMOKE', place.id === 'lake' ? s.home : 0); put(pr, 'BOW', s.bow || 0);\n      const sea = seasonFor(s.date, place.id); put(pr, 'WHITE', sea.white); put(pr, 'SNOWF', sea.falling); put(pr, 'LEAF', sea.leaf);\n     ")
rep("const place = placeOf(s.place), key = [w, h, s.place, s.horizon, s.cabin, s.sunAt].join('|');","const place = placeOf(s.place), who = visitorFor(s.date, s.place), key = [w, h, s.place, s.horizon, s.cabin, s.sunAt, who && who.id].join('|');")
rep("""      gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      return L.tex;""","""      if (who) {
        const pr = programs.sprite, v = VISITORS[who.id], art = document.createElement('canvas'); art.width = art.height = 128;
        const c = art.getContext('2d'); c.scale(1.28, 1.28); v.draw(c);
        const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, t);
        gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, art); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
        for (const x of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, x, gl.CLAMP_TO_EDGE);
        for (const x of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, x, gl.LINEAR);
        gl.useProgram(pr.p); put(pr, 'R', [w, h]); put(pr, 'SPRITE', 3); put(pr, 'DEP', v.dep); put(pr, 'BOX', [(v.x(s) - 0.5) * w / h, v.y, v.size, v.size]);
        triangle(); gl.deleteTexture(t);
      }
      gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      return L.tex;""")
rep("program('stars', STAR_VERT, STAR_FRAG)]","program('stars', STAR_VERT, STAR_FRAG), program('sprite', VERT, LAND.sprite)]")

rep("""  /** Moon phase, 0 new""","""  /** Snow in winter, turning leaves in autumn. Real snowfall on about a third of winter days, and always on Christmas. */
  function seasonFor(date, place) {
    const m = +date.slice(5, 7), h = hash('weather:' + date), k = { lake: 1, pines: 1, city: 0.5 }[place] || 0;
    const winter = m === 12 || m <= 2, falling = winter && k && (holiday(date) || h % 3 === 0);
    return { white: winter ? k * 0.95 : m === 3 || m === 11 ? k * 0.25 : 0, falling: falling ? 1 : 0, leaf: (m === 10 || m === 11 || (m === 9 && +date.slice(8) > 20)) && k === 1 ? 0.9 : 0, winter };
  }
  const holiday = date => /-12-(2[0-6])$/.test(date);

  /* Now and then something passes through. Drawn in a 100 by 100 box, feet at the bottom.
     x: across the picture, y: height above the horizon, dep: how far away. */
  const shade = (c, v, g) => { c.fillStyle = c.strokeStyle = `rgb(${Math.round(v * 255)},${Math.round((g || 0) * 255)},0)`; };
  const disc = (c, x, y, rx, ry, a) => { c.beginPath(); c.ellipse(x, y, rx, ry || rx, a || 0, 0, 7); c.fill(); };
  const line = (c, w, pts) => { c.lineWidth = w; c.lineCap = c.lineJoin = 'round'; c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.stroke(); };
  const shape = (c, d) => c.fill(new Path2D(d));
  const VISITORS = {
    canoe: { name: 'A canoe is out', dep: 0.05, size: 0.085, y: -0.012, x: s => s.sunAt - 0.10, draw(c) { shade(c, 0.30); shape(c, 'M2 78 Q50 100 98 78 Q93 97 78 98 L22 98 Q7 97 2 78Z'); shape(c, 'M43 86 L46 60 Q52 54 58 60 L62 86Z'); disc(c, 52, 48, 7.5); line(c, 3.4, [[68, 50], [38, 95]]); } },
    deer: { name: 'A deer is at the shore', dep: 0.03, size: 0.060, y: 0.002, x: s => Math.min(0.94, s.sunAt + 0.13), draw(c) { shade(c, 0.32); disc(c, 60, 56, 21, 10.5, -0.05); shape(c, 'M46 60 L34 34 L42 30 L56 50Z'); disc(c, 32, 31, 9.5, 5, 0.25); disc(c, 41, 26, 5, 2, -0.7); line(c, 2, [[36, 27], [36, 14], [28, 5]]); line(c, 2, [[36, 16], [42, 7]]); line(c, 2, [[39, 27], [45, 15], [54, 9]]); line(c, 3.6, [[46, 62], [45, 98]]); line(c, 3.6, [[53, 63], [53, 98]]); line(c, 3.6, [[72, 62], [71, 80], [74, 98]]); line(c, 3.6, [[78, 60], [79, 80], [82, 98]]); disc(c, 81, 52, 4, 3); } },
    balloon: { name: 'A balloon is up', dep: 0.36, size: 0.125, y: 0.34, x: s => s.sunAt - 0.17, draw(c) { shade(c, 0.62); shape(c, 'M50 2 C84 2 94 30 86 50 C79 65 62 74 58 82 L42 82 C38 74 21 65 14 50 C6 30 16 2 50 2Z'); shade(c, 0.95); shape(c, 'M50 2 C64 2 68 30 64 50 C61 65 54 74 54 82 L46 82 C46 74 39 65 36 50 C32 30 36 2 50 2Z'); shade(c, 0.35); line(c, 1.4, [[44, 82], [45, 90]]); line(c, 1.4, [[56, 82], [55, 90]]); shape(c, 'M43 89 H57 L55.5 99 H44.5Z'); } },
    sail: { name: 'A sailboat is out', dep: 0.12, size: 0.110, y: -0.004, x: s => s.sunAt - 0.12, draw(c) { shade(c, 0.95); shape(c, 'M50 4 Q30 44 12 78 L50 78Z'); shade(c, 0.70); shape(c, 'M55 16 Q72 48 82 78 L55 78Z'); shade(c, 0.22); line(c, 2, [[52.5, 2], [52.5, 86]]); shape(c, 'M6 84 H94 L82 99 H20Z'); } },
    whale: { name: 'A whale is passing', dep: 0.22, size: 0.075, y: -0.004, x: s => s.sunAt - 0.17, draw(c) { shade(c, 0.34); shape(c, 'M42 99 Q47 70 44 56 Q28 56 6 32 Q30 26 50 42 Q70 26 94 32 Q72 56 56 56 Q53 70 58 99Z'); } },
    heron: { name: 'A heron is fishing', dep: 0.03, size: 0.070, y: -0.006, x: s => Math.max(0.10, s.cabin - 0.16), draw(c) { shade(c, 0.40); disc(c, 56, 52, 20, 9.5, 0.35); line(c, 4.6, [[42, 46], [33, 34], [40, 22], [34, 12]]); disc(c, 34, 11, 5, 3.6); shape(c, 'M31 9 L10 15 L31 14Z'); line(c, 2.2, [[54, 60], [52, 99]]); line(c, 2.2, [[60, 60], [61, 99]]); } },
    coyote: { name: 'A coyote is singing', dep: 0.02, size: 0.052, y: 0.006, x: s => Math.max(0.12, s.cabin - 0.14), draw(c) { shade(c, 0.36); disc(c, 46, 62, 21, 9, -0.12); shape(c, 'M56 62 L64 40 L76 36 L70 60Z'); shape(c, 'M62 44 L70 22 L78 6 L82 10 L78 30 L76 42Z'); shape(c, 'M66 30 L58 24 L68 24Z'); line(c, 4.2, [[60, 66], [62, 98]]); line(c, 4.2, [[54, 68], [54, 98]]); line(c, 4.2, [[34, 66], [30, 82], [33, 98]]); line(c, 4.2, [[28, 64], [23, 82], [25, 98]]); line(c, 5, [[27, 60], [14, 72], [10, 86]]); } },
    glider: { name: 'A glider is up', dep: 0.30, size: 0.085, y: 0.36, x: s => s.sunAt - 0.19, draw(c) { shade(c, 0.9); shape(c, 'M2 46 L52 26 L98 52 L56 44Z'); shade(c, 0.3); line(c, 1.6, [[52, 34], [44, 60]]); line(c, 1.6, [[56, 38], [62, 60]]); line(c, 1.6, [[44, 60], [62, 60]]); line(c, 5, [[34, 58], [62, 55]]); disc(c, 67, 54, 4); } },
  };
  const WHO = { lake: ['canoe', 'deer', 'heron', 'balloon'], coast: ['sail', 'whale', 'heron'], desert: ['coyote', 'balloon'], pines: ['deer', 'canoe', 'heron'], city: ['sail', 'balloon'], above: ['glider', 'balloon'] };
  /** About two days in five, something is out there. Same for everyone on the same date and in the same place. */
  function visitorFor(date, place) {
    const h = hash('visitor:' + date), list = WHO[place]; if (!list || h % 5 > 1) return null;
    const id = list[(h >>> 6) % list.length]; return { id, name: VISITORS[id].name };
  }

  /** Moon phase, 0 new""")
rep("window.DayScene = { _places: PLACES, create, skyFor, moonPhase,","window.DayScene = { create, skyFor, moonPhase, seasonFor, visitorFor,")
rep("fade: 0.10, calm: 1, own: [] };","fade: 0.10, calm: 1, bow: 0, own: [] };")
io.open(f,'w',encoding='utf-8',newline='\n').write(s)
