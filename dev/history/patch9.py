import io
f='app/scene.js'; s=io.open(f,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:100]); s=s.replace(a,b)
rep("x=(p.x-SUNX)*(1.05+.38*f)+f*5.3+1.02;","x=(p.x-SUNX)*(1.05+.38*f)+f*7.+1.02+.05*sin(f*4.);   // every range leaves a gap where the sun comes up")
rep("float v=clamp(p.y/hh,0.,1.2),strata=n1(p.y*120.+.6*n1(p.x*14.)+id*3.)*.6+.4*n1(p.y*310.+id);\n      float crack=rid2(vec2(x*21.,p.y*3.4+id)),side=smoothstep(-1.,1.,u/wd);\n      float l=mix(.30+.22*n2(vec2(x*50.,p.y*40.))+.16*side,.08+.34*side+.30*strata+.42*crack,smoothstep(.38,.46,v));",
    "float v=clamp(p.y/hh,0.,1.2),band=n1(p.y*54.+1.4*n1(p.x*7.+id)+id*3.),side=smoothstep(-1.,1.,u/wd);\n      float split=n2(vec2(x*15.+1.2*n1(p.y*26.+id),p.y*2.2+id)),deep=smoothstep(.55,.20,split);   // long uneven clefts, not a grid\n      float l=mix(.26+.16*n2(vec2(x*34.,p.y*30.))+.20*side,.20+.40*side+.16*smoothstep(.35,.75,band)*smoothstep(.55,.95,v)+.16*split-.22*deep,smoothstep(.36,.46,v));")
a=s.index("    // a desert floor with sagebrush"); b=s.index("    // a sea of cloud")
s=s[:a]+"""    // desert floor after rain: sand bars, and shallow pools holding the sky
    sand: `
    float z=1./(d+.06),n=fbm(vec2(p.x*z*1.5,z*3.)+SEED),f=n2(vec2(p.x*z*11.,z*24.));
    float w=n2(vec2(p.x*z*2.2,z*7.)+vec2(TIME*.06,TIME*.13))-.5;
    vec2 rp=vec2(p.x+w*.010*(.2+d),max(HZ+(HZ-p.y)*.94+w*.026*(.04+d),HZ+.0015));
    c=world(mix(p,rp,below));
    float lie=fbm(vec2(p.x*z*.46+SEED*.7,z*.92+3.))+.05*(f-.5)+.05*(n-.5),pool=smoothstep(.455,.50,lie);
    vec3 b=mix(cNear,cFar,.34)*vec3(1.95,1.02,.72)*(.66+.50*n+.14*f)*mix(1.,.66,smoothstep(.33,.47,lie));
    b+=cGlow*exp(-pow((p.x-SUN.x)*(1.6+1.4*d),2.))*GLOW*.15*(.5+.8*n)*(1.-.55*d)*LIGHT;
    vec3 u=mix(cWater*.85,c,mix(.94,.66,d));
    u+=cGlow*exp(-pow((p.x-SUN.x)*(6.-3.4*d),2.))*GLOW*(.10+.55*smoothstep(.56,.80,w+.5))*smoothstep(HZ-.06,HZ+.10,SUN.y)*.6;
    b=mix(b,u,pool);
    c=mix(c,mix(b,mix(warm(p.x),cLow,.25),exp(-d*7.)*.46*(.6+.4*n)),below);`,
"""+s[b:]
io.open(f,'w',encoding='utf-8',newline='\n').write(s); print('ok')
