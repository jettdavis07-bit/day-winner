import io
f='app/scene.js'; s=io.open(f,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1, 'missing: '+a[:90]
    s=s.replace(a,b) if n==0 else s.replace(a,b,n)
# snow: solid on the ground, dusted on the trees
rep("""float g=n2(vec2(p.x*(170.-60.*DEP),p.y*(70.+60.*DEP)));
      put(DEP,mix(.20+.36*g,.34+.24*g,TREE.x>.0?bare*step(c,bare+.001):0.),0.,c);""",
"""float g=n2(vec2(p.x*150.,p.y*90.)),f_=n2(vec2(p.x*330.+p.y*90.,p.y*300.));
      put(DEP,TREE.x>.0?mix(.17+.22*g+.14*f_,.50+.12*g,bare*step(c,bare+.001)):.24+.34*g,0.,c);""")
rep("WHITE*smoothstep(.36,.50,A.g)*step(dep,.60)*(1.-A.b)*(.86-.5*dep)","WHITE*smoothstep(.37,.47,A.g)*step(dep,.60)*(1.-A.b)*(.88-.5*dep)")
# falling snow: finer and lighter
rep("s=11.+f*8.;     // falling snow","s=15.+f*13.;     // falling snow")
rep("smoothstep(.115-.012*f,.02,length(g-o))*step(.50,h)*SNOWF*(.78-.14*f)","smoothstep(.085-.004*f,.01,length(g-o))*step(.60,h)*SNOWF*(.80-.13*f)")
# calm sky behind the words: the left on wide pictures (CALM 1), the top on tall ones (CALM 2)
rep("cov*=1.-CALM*.72*smoothstep(.15,-.75,p.x/(R.x/R.y*.5))*smoothstep(.30,.62,p.y);",
    "cov*=1.-.78*(CALM>1.5?smoothstep(.50,.74,p.y):CALM*smoothstep(.20,-.70,p.x/(R.x/R.y*.5))*smoothstep(.30,.62,p.y));")
# a bolder sun: richer sky around it when it is low, and a clear bright disc
rep("rad=(.043+.015*low)*swell,rs=length(p-SUN),veil=1.-cov*.72;","rad=(.043+.017*low)*swell,rs=length(p-SUN),veil=1.-cov*.38;")
rep("c+=cGlow*(exp(-r*5.4/swell)*.34+exp(-r*1.9)*.10)*GLOW*(.35+.65*ris)*(1.+.55*PULSE);",
    "c=mix(c,c*mix(vec3(1.),cGlow*1.12,.55),exp(-r*3.1)*low*ris);\n    c+=cGlow*(exp(-r*5.4/swell)*mix(.34,.15,low)+exp(-r*1.9)*mix(.10,.05,low))*GLOW*(.35+.65*ris)*(1.+.8*PULSE);")
rep("mix(vec3(1.40,1.30,1.04),vec3(1.38,1.10,.66),low),disc*veil*ris);","mix(vec3(1.60,1.50,1.22),vec3(1.95,1.55,.92),low),disc*veil*ris);")
rep("c+=cGlow*exp(-max(rs-rad,0.)*24.)*.50*ris*veil*(1.-disc);","c+=cGlow*exp(-max(rs-rad,0.)*30.)*mix(.50,.42,low)*ris*veil*(1.-disc);")
io.open(f,'w',encoding='utf-8',newline='\n').write(s)
