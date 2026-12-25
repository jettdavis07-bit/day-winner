import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
s=io.open('app/scene.js',encoding='utf-8').read()
i=s.index("    // a range of mountains:"); j=s.index("    // rolling ground, with a row of conifers")
s=s[:i]+r"""    // a range of mountains: spurs and gullies run down from the ridge and branch as they go, snow lies where it isn't too steep
    mount: LANDLIB + `
    uniform vec4 SHAPE,LOOK; uniform vec2 DROP;
    float peak(float x){return SHAPE.x+SHAPE.y*ridged(x*SHAPE.z+SHAPE.w,LOOK.w);}
    vec3 gully(vec2 p,vec2 dir){              // ridges lying along one direction: height, then its slope across and up
      vec2 i=floor(p),f=p-i; vec3 s=vec3(0.); float w=0.;
      for(int a=-1;a<=2;a++)for(int b=-1;b<=2;b++){vec2 o=vec2(float(a),float(b)),c=f-o+(vec2(h21(i+o),h21(i+o+19.7))-.5)*.8;
        float k=exp(-dot(c,c)*2.1),m=dot(c,dir)*6.2832; s+=k*vec3(cos(m),-sin(m)*dir); w+=k;}
      return s/w;
    }
    void main(){
      vec2 p=at(); float dip=DROP.x*exp(-pow((p.x-SUNX)*DROP.y,2.));
      float x=p.x,h=peak(lx(x))-dip,c=smoothstep(-px(),px(),h-p.y); if(c<=0.)discard;
      float v=max(h-p.y,0.),wide=(peak(lx(x+.055))-peak(lx(x-.055)))/.11,fine=(peak(lx(x+.010))-peak(lx(x-.010)))/.02;
      float s=mix(clamp(wide,-1.7,1.7),clamp(fine,-1.7,1.7),exp(-v*26.));
      vec2 q=vec2(x*8.5+PASS*7.+LOOK.w,p.y*7.)+(vec2(n2(p*13.+LOOK.w),n2(p*13.+7.))-.5)*.55,dir=normalize(vec2(1.,-.55*s));
      vec3 e=vec3(0.); float a=.52,fr=1.;
      for(int n=0;n<5;n++){e+=gully(q*fr,dir+vec2(-e.z,e.y)*.05)*a*vec3(1.,fr,fr);a*=.47;fr*=2.03;}
      float r=n2(p*vec2(210.,170.)),lam=dot(e.yz,vec2(.86,.40));
      float l=.47-.13*s-.050*lam+.07*(r-.5)+.05*e.x;
      float steep=length(e.yz)*.075+.10*abs(s)+.34*(n2(p*vec2(46.,60.))-.5)+.16*(r-.5);
      float y=p.y+dip,snow=smoothstep(LOOK.y,LOOK.y+.085,y-.045*e.x+.05*(r-.5))*(1.-.88*smoothstep(.36,.56,steep));
      put(LOOK.x,l,snow*LOOK.z,c);
    }`,

"""+s[j:]
io.open('app/scene.js','w',encoding='utf-8',newline='\n').write(s)
sub('app/scene.js',[
 # the far woods: two rows of small trees instead of speckle
 ("      ['trees', { G: [0.014, 0.105, 2.1, 3.7], G2: [2, 0, 0], TREE: [0, 0, 0, 0], GATE: [-1, 0], DEP: 0.44, PASS: 1.95, FLIP: 1 }],\n",
  "      ['trees', { G: [0.022, 0.075, 2.1, 3.7], G2: [2, 0, 0], TREE: [0.0075, 17, 1, 0], GATE: [-1, 0], DEP: 0.50, PASS: 1.95, FLIP: 1 }],\n      ['trees', { G: [0.010, 0.060, 2.4, 6.1], G2: [4, 0, 0], TREE: [0.0105, 23, 1, 0], GATE: [-1, 0], DEP: 0.37, PASS: 9 }],\n"),
 # the moon adds its light to the sky, so it's never a grey disc
 ("vec2 m=(p-vec2(MOONX,MOONY))/.036;","vec2 m=(p-vec2(MOONX,MOONY))/.031;"),
 ("    c=mix(c,vec3(.97,.98,.90)*(.80+.24*fbm3(m*2.1+4.))*(.93-.18*min(ml*ml,1.)),md*litm);","    float sea=smoothstep(.40,.60,fbm3(m*1.25+4.)),pit=n2(m*7.+3.);\n    c=mix(c*(1.-.55*md*litm),c,1.-STARS)+vec3(1.,.97,.88)*(.92-.40*sea-.10*pit)*(1.-.22*ml*ml)*md*litm*mix(.42,1.,smoothstep(.2,.9,STARS));"),
 # the rainbow needs a sun
 ("*BOW*.30*(.25+.75*LIGHT)*","*BOW*.34*smoothstep(.30,.02,STARS)*LIGHT*"),
 ("    // a rainbow, only on the morning you come back after a gap","    // a rainbow, only on the day you come back after a gap, and only once the sun is up"),
 # the sun: glare instead of a paper disc
 ("float rad=(.043+.017*low)*swell,","float rad=(.036+.015*low)*swell,"),
 ("    float disc=smoothstep(rad*1.03,rad*.965,rs);","    float disc=smoothstep(rad*1.10,rad*.86,rs);"),
 ("    c+=cGlow*exp(-max(rs-rad,0.)*30.)*mix(.50,.42,low)*ris*veil*(1.-disc);","    float off_=max(rs-rad*.9,0.);\n    c+=mix(cGlow,vec3(1.,.96,.86),.35)*(exp(-off_*58.)*.95+exp(-off_*15.)*.34)*ris*veil*(1.-disc);"),
])
sub('app/core.js',[
 ("  function away() {\n    const k = today(), last = suns().filter(x => x < k).pop(); if (!last || level(S.days[k])) return 0;","  function away(anyway) {\n    const k = today(), last = suns().filter(x => x < k).pop(); if (!last || (!anyway && level(S.days[k]))) return 0;"),
 ("  /** How many ordinary days went by since they last showed up. 0 if there was no gap, or no history. */","  /** How many ordinary days went by since they last showed up. 0 if there was no gap, or no history, or they're back already (unless `anyway`). */"),
])
sub('app/app.js',[("bow: st === 'back' ? 1 : 0,","bow: st !== 'closed' && C.away(true) ? 1 : 0,")])
