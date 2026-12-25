import io
s=io.open('app/scene.js',encoding='utf-8').read()
i=s.index("    // a range of mountains:"); j=s.index("    // rolling ground, with a row of conifers")
s=s[:i]+r"""    // a range of mountains, as real ground: a height map that each pixel looks into, lit from the sun's side with its own shadows
    mount: LANDLIB + `
    uniform vec4 SHAPE,LOOK; uniform vec2 DROP; float amp;
    vec3 slope(vec2 p){                       // smooth noise, and which way it leans
      vec2 i=floor(p),f=p-i,u=f*f*f*(f*(f*6.-15.)+10.),w=30.*f*f*(f*(f-2.)+1.); float a=h21(i),b=h21(i+vec2(1.,0.)),c=h21(i+vec2(0.,1.)),k=a-b-c+h21(i+1.);
      return vec3(a+(b-a)*u.x+(c-a)*u.y+k*u.x*u.y,w*(vec2(b-a,c-a)+k*u.yx));
    }
    float land(vec2 g,float fine){            // finer detail counts for less where it's already steep, which is what weather does to rock
      vec2 q=g*SHAPE.z+vec2(SHAPE.w,SHAPE.w*.37),d=vec2(0.); float s=0.,a=1.;
      for(int i=0;i<9;i++){if(float(i)>=fine)break; vec3 n=slope(q); d+=n.yz; s+=a*n.x/(1.+dot(d,d)); a*=.5; q=mat2(1.6,-1.2,1.2,1.6)*q;}
      return amp*max(s*s*.95-.05,0.)*smoothstep(1.,1.85,g.y)*(1.-.6*smoothstep(1.95,2.6,g.y));
    }
    void main(){
      vec2 p=at(); float x=p.x-SUNX,e=px(); if(p.y>SHAPE.x+SHAPE.y*1.2)discard;
      amp=SHAPE.y*1.9*(1.-DROP.x*exp(-x*x*DROP.y));                                      // lower where the sun comes up
      float best=-1.,z=1.,near=1.,far=1.,hit=0.;
      for(int i=0;i<72;i++){far=1.+1.6*float(i)/71.; float t=SHAPE.x+land(vec2(x*far,far),5.)/far-p.y; if(t>best){best=t;z=far;} if(t>0.){hit=1.;break;} near=far;}
      float c=max(hit,smoothstep(-1.6*e,0.,best)); if(c<=0.)discard;
      if(hit>.5){for(int i=0;i<5;i++){z=(near+far)*.5; if(SHAPE.x+land(vec2(x*z,z),5.)/z>p.y)far=z;else near=z;} z=far;}
      vec2 g=vec2(x*z,z); float s=.0030,h=land(g,9.); vec3 n=normalize(vec3(h-land(g+vec2(s,0.),9.),s,h-land(g+vec2(0.,s),9.))),L=normalize(vec3(.80,.44,-.42));
      float sh=1.; for(int i=1;i<13;i++){float t=.012+.034*float(i); sh=min(sh,.25+9.*(h+L.y*t-land(g+L.xz*t,4.))/t);}
      float lam=max(dot(n,L),0.)*clamp(sh,0.,1.),r=n2(p*vec2(260.,220.)),high=h/z;
      float l=.13+.74*lam+.15*n.y+.05*(r-.5);
      float snow=smoothstep(LOOK.y-.02,LOOK.y+.07,high+.05*(r-.5))*smoothstep(.40,.62,n.y+.35*high+.10*(r-.5));
      put(mix(LOOK.x-.16,LOOK.x,smoothstep(1.2,2.1,z)),l,snow*LOOK.z,c);
    }`,

"""+s[j:]
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("      ['mount', { SHAPE: [0.045, 0.40, 0.95, 2.35], LOOK: [0.92, 0.115, 1, 4], PASS: 1.95, FLIP: 1, DROP: [0, 1] }],\n      ['mount', { SHAPE: [0.030, 0.225, 1.25, 7.1], LOOK: [0.68, 0.150, 0.75, 9], PASS: 1.95, FLIP: 1, DROP: [0.03, 3] }],\n","      ['mount', { SHAPE: [0.010, 0.36, 1.15, 2.35], LOOK: [0.92, 0.085, 1, 0], DROP: [0.62, 5] }],\n")
io.open('app/scene.js','w',encoding='utf-8',newline='\n').write(s)
