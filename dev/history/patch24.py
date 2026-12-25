import io
s=io.open('app/scene.js',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("vec2 q=g*SHAPE.z+vec2(SHAPE.w,SHAPE.w*.37),d=vec2(0.);","vec2 q=g*SHAPE.z+vec2(SHAPE.w+LOOK.w*smoothstep(1.35,.8,asp()),SHAPE.w*.37),d=vec2(0.);")
r("      return amp*max(s*s*.95-.05,0.)*smoothstep(1.,1.85,g.y)*(1.-.6*smoothstep(1.95,2.6,g.y));","      s=max(s*s*.95-.05,0.); return amp*(s<.55?s:.55+.45*(1.-exp((.55-s)/.45)))*smoothstep(1.,1.85,g.y)*(1.-.6*smoothstep(1.95,2.6,g.y));")
r("if(p.y>SHAPE.x+SHAPE.y*1.2)discard;","if(p.y>SHAPE.x+SHAPE.y)discard;")
r("    // a range of mountains, as real ground:","    /* SHAPE: base, tallest, frequency, which stretch of country. LOOK: distance, snowline, snow, how far to slide along on a narrow screen.\n       DROP: how much lower and how wide the gap is where the sun comes up. */\n    // a range of mountains, as real ground:")
r("     mount: shape [base, height, frequency, offset], look [distance, snowline, snow, roughness], pass: which part sits under the sun\n","     mount: explained at the shader itself\n")
io.open('app/scene.js','w',encoding='utf-8',newline='\n').write(s)
