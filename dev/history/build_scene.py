# Assembles app/scene.js from the palette part already written and the new engine below.
import io,re
f='app/scene.js'; s=io.open(f,encoding='utf-8').read()
head=s[:s.index("  const PLACES = [")]
head=head.replace("""   Two passes. The land (peaks, hills, trees, cabin) never moves, so it is drawn once into a texture
   whenever the size or place changes. The sky, light, mist and water are drawn every frame on top of it. */""",
"""   Two stages. The land (peaks, hills, trees, cabin) never moves, so it is drawn once, layer by layer, into a
   texture whenever the size or place changes. The sky, light, mist and water are drawn every frame around it.
   Every shader is small and compiled in the background, so the page is usable before the picture arrives. */""")
helpers=s[s.index("  // ---------------------------------------------------------------- helpers"):s.index("  // ---------------------------------------------------------------- shaders")]

PLACES=r'''  /* Places. Each layer is one small shader with its own numbers, listed from far to near.
     mount: shape [base, height, frequency, offset], look [distance, snowline, snow, roughness], pass: which part sits under the sun
     trees: ground [base, height, frequency, offset, roughness, rise at the edges], tree [size, seed, height, extra height at the edges] */
  const PLACES = [
    { id: 'lake', name: 'Cabin Lake', need: 0, ground: 'water', layers: [
      ['mount', { SHAPE: [0.045, 0.40, 0.95, 2.35], LOOK: [0.92, 0.115, 1, 4], PASS: 0.61, DROP: [0, 1] }],
      ['mount', { SHAPE: [0.030, 0.225, 1.25, 7.1], LOOK: [0.68, 0.150, 0.75, 9], PASS: 0.61, DROP: [0, 1] }],
      ['trees', { G: [0.014, 0.105, 2.1, 3.7], G2: [2, 0, 0], TREE: [0, 0, 0, 0], GATE: [-1, 0], DEP: 0.44, PASS: 0.61 }],
      ['trees', { G: [0.004, 0.070, 2.7, 9.2], G2: [6, 0, 0], TREE: [0.020, 31, 0.95, 0], GATE: [-1, 0], DEP: 0.24, PASS: 9 }],
      ['trees', { G: [-0.004, 0.010, 5, 0], G2: [0, 0.040, 0], TREE: [0.045, 71, 0.50, 1.35], GATE: [0.32, 0], DEP: 0.03, PASS: 9 }],
      ['cabin', {}],
    ] },
    { id: 'coast', name: 'The Coast', need: 3, ground: 'water', surf: 1, layers: [
      ['trees', { G: [-0.020, 0, 1.1, 1.7], G2: [3, 0.085, -1], TREE: [0, 0, 0, 0], GATE: [-1, 0], DEP: 0.80, PASS: 9 }],
      ['cliff', {}],
      ['stack', { LAYER: 0 }], ['stack', { LAYER: 1 }], ['stack', { LAYER: 2 }], ['stack', { LAYER: 3 }], ['stack', { LAYER: 4 }],
      ['trees', { G: [-0.028, 0.030, 4, 8], G2: [8, 0.130, -1], TREE: [0.050, 19, 0.95, 0], GATE: [0.32, 0], DEP: 0.05, PASS: 9 }],
    ] },
    { id: 'desert', name: 'Red Mesa', need: 7, ground: 'sand', layers: [
      ['mesa', { LAYER: 0 }], ['mesa', { LAYER: 1 }], ['mesa', { LAYER: 2 }], ['mesa', { LAYER: 3 }],
      ['trees', { G: [0.006, 0.016, 2, 4], G2: [4, 0, 0], TREE: [0, 0, 0, 0], GATE: [-1, 0], DEP: 0.12, PASS: 9 }],
      ['cactus', { LAYER: 0 }], ['cactus', { LAYER: 1 }], ['cactus', { LAYER: 2 }], ['cactus', { LAYER: 3 }], ['cactus', { LAYER: 4 }],
      ['tent', {}],
    ] },
    { id: 'pines', name: 'High Pines', need: 12, ground: 'water', layers: [
      ['mount', { SHAPE: [0.10, 0.30, 0.8, 11.2], LOOK: [0.90, 0.17, 1, 2], PASS: 0.20, DROP: [0, 1] }],
      ['trees', { G: [0.105, 0.060, 1.5, 0], G2: [0, 0, 0], TREE: [0.017, 11, 1, 0], GATE: [-1, 0], DEP: 0.68, PASS: 9 }],
      ['trees', { G: [0.077, 0.060, 1.9, 4.1], G2: [3, 0.016, 0], TREE: [0.0285, 34, 1, 0.42], GATE: [-1, 0], DEP: 0.52, PASS: 9 }],
      ['trees', { G: [0.049, 0.060, 2.3, 8.2], G2: [6, 0.032, 0], TREE: [0.040, 57, 1, 0.84], GATE: [-1, 0], DEP: 0.36, PASS: 9 }],
      ['tower', {}],
      ['trees', { G: [0.021, 0.060, 2.7, 12.3], G2: [9, 0.048, 0], TREE: [0.0515, 80, 0.9, 1.1], GATE: [-1, 0.10], DEP: 0.20, PASS: 9 }],
      ['trees', { G: [-0.018, 0.050, 3.1, 16.4], G2: [12, 0.064, 0], TREE: [0.063, 103, 0.8, 1.7], GATE: [0.30, 0.24], DEP: 0.04, PASS: 9 }],
    ] },
    { id: 'city', name: 'City Water', need: 20, ground: 'water', layers: [
      ['blocks', { LAYER: 0 }], ['blocks', { LAYER: 1 }], ['blocks', { LAYER: 2 }], ['blocks', { LAYER: 3 }],
    ] },
    { id: 'above', name: 'Above the Clouds', need: 30, ground: 'cloud', layers: [
      ['mount', { SHAPE: [-0.020, 0.40, 0.62, 0.4], LOOK: [0.92, 0.12, 1, 1], PASS: 0.35, DROP: [0, 1] }],
      ['mount', { SHAPE: [-0.040, 0.33, 0.87, 4.3], LOOK: [0.72, 0.12, 1, 5], PASS: 0.35, DROP: [0.04, 1.2] }],
      ['mount', { SHAPE: [-0.060, 0.25, 1.12, 8.2], LOOK: [0.50, 0.12, 0.55, 9], PASS: 0.35, DROP: [0.14, 1.6] }],
      ['mount', { SHAPE: [-0.090, 0.21, 1.37, 12.1], LOOK: [0.28, 0.12, 0.45, 13], PASS: 0.35, DROP: [0.20, 1.3] }],
    ] },
  ];

'''

SHADERS=r'''  // ---------------------------------------------------------------- shaders
  const VERT = 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';

  // Smooth noise comes from one small random texture, which keeps every shader short and quick.
  const NOISE = `
  precision highp float;
  uniform sampler2D NOISE;
  uniform vec2 R;
  float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
  float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  float n2(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return texture2D(NOISE,(i+f+.5)/256.).r;}
  float n1(float x){float i=floor(x),f=x-i;f=f*f*(3.-2.*f);return texture2D(NOISE,vec2((i+f+.5)/256.,.6191)).r;}
  `;

  /* Land layers all write the same four numbers. Red: how far away (0 near, 1 far). Green: light and dark on
     the surface. Blue: snow on far layers, lit windows on near ones. Alpha: how much of the pixel is land. */
  const LANDLIB = NOISE + `
  uniform float CABIN,SUNX,PASS,LAYER;
  float asp(){return R.x/R.y;}
  float px(){return 1./R.y;}
  vec2 at(){return vec2((gl_FragCoord.x-.5*R.x)/R.y,gl_FragCoord.y/R.y);}
  float lx(float x){return PASS>8.?x:x-SUNX+PASS;}
  float soft(float x,float k){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n1(x+k);x*=2.1;a*=.46;k+=5.3;}return s;}
  float ridged(float x,float k){float a=.5,s=0.,w=1.;for(int i=0;i<7;i++){float n=1.-abs(2.*n1(x+k)-1.);n*=n;s+=a*n*w;w=clamp(n*1.7,0.,1.);x*=2.07;a*=.5;k+=7.7;}return s;}
  float rid2(vec2 p){float a=.5,s=0.;for(int i=0;i<6;i++){float n=1.-abs(2.*n2(p)-1.);s+=a*n*n;p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.52;}return s;}
  float box(vec2 p,vec2 c,vec2 b){vec2 d=abs(p-c)-b;return max(d.x,d.y);}
  void put(float dep,float light,float special,float c){gl_FragColor=vec4(vec3(dep,clamp(light,0.,1.),special)*c,c);}
  `;

  const LAND = {
    // a range of mountains: gullies run down from the ridge, and faces toward the sun are bright
    mount: LANDLIB + `
    uniform vec4 SHAPE,LOOK; uniform vec2 DROP;
    float peak(float x){return SHAPE.x+SHAPE.y*ridged(x*SHAPE.z+SHAPE.w,LOOK.w);}
    void main(){
      vec2 p=at(); float x=lx(p.x),dip=DROP.x*exp(-pow((p.x-SUNX)*DROP.y,2.));
      float h=peak(x)-dip,c=smoothstep(-px(),px(),h-p.y); if(c<=0.)discard;
      float v=max(h-p.y,0.),s=(peak(x+.012)-peak(x-.012))/.024;
      float o=x+clamp(s,-2.2,2.2)*v*.42; vec2 q=vec2(o*11.,v*4.6+x*2.);
      float g=rid2(q),g2=rid2(q+vec2(.16,.03));
      float l=.46-.17*clamp(s,-1.6,1.6)+(g-g2)*2.6+.10*(g-.45);
      float y=p.y+dip;
      float snow=smoothstep(LOOK.y,LOOK.y+.10,y+.13*(g-.42)-.02*clamp(s,-1.,1.))*(.55+.45*smoothstep(.25,.55,g));
      put(LOOK.x,l,snow*LOOK.z,c);
    }`,

    // rolling ground, with a row of conifers on it when TREE.x is above zero
    trees: LANDLIB + `
    uniform vec4 G,TREE; uniform vec3 G2; uniform vec2 GATE; uniform float DEP;
    float edge(float x){float n=x/(asp()*.5);return smoothstep(.45,1.05,G2.z<-.5?-n:abs(n));}
    float ground(float x){float e=edge(x);return G.x+G.y*soft(lx(x)*G.z+G.w,G2.x)+G2.y*e*e;}
    float tall(float x){float e=edge(x);return (TREE.z+TREE.w*e)*step(GATE.x,e+.55*n1(x*7.+2.))*smoothstep(GATE.y*.4-.001,GATE.y,abs(x/(asp()*.5)-.08));}
    float pine(vec2 q,float k,float s){       // x from -.5 to .5, y from 0 at the foot to 1 at the tip
      float t=9.+6.*h11(k*3.7),f=fract(q.y*t+.12*sin(q.x*40.+k));
      float w=(1.-q.y)*.235*(.40+.60*(1.-f))*(.80+.20*sin(q.y*3.1416+.6))+.007;
      w*=.70+.60*n1(q.y*37.+k*9.+(q.x>0.?17.:0.));
      w=q.y<.055?.016:w;
      return smoothstep(s,-s,abs(q.x)-w)*step(-.06,q.y)*step(q.y,1.);
    }
    void main(){
      vec2 p=at(); float c=smoothstep(-px(),px(),ground(p.x)-p.y);
      if(TREE.x>.0){
        float i=floor(p.x/TREE.x);
        for(int j=-3;j<=3;j++){
          float n=i+float(j),r=h11(n*1.7+TREE.y),r2=h11(n*2.9+TREE.y+11.),cx=(n+.5+(r-.5)*.9)*TREE.x;
          float am=tall(cx),hgt=max(TREE.x*(1.7+2.5*r2*r2)*am,.0001);
          vec2 q=vec2((p.x-cx)/hgt,(p.y-ground(cx)+TREE.x*.10)/hgt);
          c=max(c,pine(q,n+TREE.y,px()/hgt*.8)*step(.1,am));
        }
      }
      if(c<=0.)discard;
      put(DEP,.24+.36*n2(vec2(p.x*(170.-60.*DEP),p.y*(70.+60.*DEP))),0.,c);
    }`,

    cabin: LANDLIB + `
    void main(){
      vec2 k=at()-vec2((CABIN-.5)*asp(),.004); float e=px();
      float body=box(k,vec2(0.,.0125),vec2(.026,.0125)),roof=max(abs(k.x)*.62+(k.y-.047),.0225-k.y),chim=box(k,vec2(.014,.040),vec2(.0032,.009));
      float c=smoothstep(e,-e,min(min(body,roof),chim)); if(c<=0.)discard;
      float win=smoothstep(e,-e,min(box(k,vec2(-.0125,.0125),vec2(.0048,.0056)),box(k,vec2(.0115,.0125),vec2(.0048,.0056))));
      float door=smoothstep(e,-e,box(k,vec2(0.,.0085),vec2(.0034,.0085)));
      put(.05,mix(mix(.34,.1,door)+.14*step(.0225,k.y),1.,win),win,c);
    }`,

    // the right-hand headland and its lighthouse, whose lamp is your light
    cliff: LANDLIB + `
    float land(float x){float r=smoothstep(.02,.98,x/(asp()*.5));return -.012+.235*r*r*(.72+.42*ridged(x*1.25+4.,5.))+.010*r*n1(x*60.);}
    void main(){
      vec2 p=at(); float e=px(),h=land(p.x),c=smoothstep(-e,e,h-p.y),v=h-p.y;
      float rock=rid2(vec2(p.x*13.+1.5*n1(p.y*22.),p.y*4.)),grass=smoothstep(.016,.004,v-.010*n1(p.x*70.));
      vec3 o=vec3(mix(.52,.40,grass),mix(.12+.75*rock,.30,grass),0.);
      float x=.66*asp()*.5; vec2 k=p-vec2(x,land(x)-.004);
      float body=max(abs(k.x)-(.0088-.045*k.y),max(-k.y-.01,k.y-.066)),lamp=box(k,vec2(0.,.0725),vec2(.0056,.0066));
      float cap=max(abs(k.x)*.9+(k.y-.0875),.0785-k.y),rail=box(k,vec2(0.,.0655),vec2(.0088,.0011));
      float t=smoothstep(e,-e,min(min(body,cap),rail)),l=smoothstep(e,-e,lamp);
      o=mix(o,vec3(.30,mix(.95,.40,step(.5,fract(k.y*45.))*step(k.y,.064)),0.),t); o=mix(o,vec3(.10,1.,1.),l);
      c=max(c,max(t,l)); if(c<=0.)discard;
      put(o.x,o.y,o.z,c);
    }`,

    stack: LANDLIB + `
    void main(){
      vec2 p=at(); float f=LAYER,e=px(),r=h11(f*5.+2.);
      float cx=(f>3.5?-.50:-.10+.155*f+.05*h11(f+3.))*asp()*.5,hh=.050+.120*r*r,w=.016+.020*h11(f*7.+1.),y=p.y/hh;
      float ww=w*(1.-.42*pow(clamp(y,0.,1.),1.4)+.30*(n1(p.y*70.+f*9.)-.5)+.16*(n1(p.y*190.+f)-.5))+.004;
      float d=abs(p.x-cx-(y-.3)*w*(h11(f*3.3)-.5)*.35)-ww;
      float top=p.y-hh*(1.+.10*sin((p.x-cx)/w*2.3+f*2.))-.004*n1(p.x*160.);
      float c=smoothstep(e,-e,max(d,top)); if(c<=0.)discard;
      put(.34-.045*f,.10+.62*rid2(vec2((p.x-cx)*34.,p.y*13.+f*4.))+.25*smoothstep(-1.,1.,(p.x-cx)/w),0.,c);
    }`,

    mesa: LANDLIB + `
    void main(){
      vec2 p=at(); float f=LAYER,e=px(),x=(p.x-SUNX)*(1.05+.38*f)+f*5.3+1.02;
      float id=floor(x),u=fract(x)-.5,r=h11(id+f*13.),r2=h11(id*3.+f*2.);
      float wd=mix(.07,.27,r2*r2),hh=(.250-.050*f)*(.50+.62*r)*(.85+.6*(.27-wd))*(r<.16?.25:1.);
      u+=(h11(id*5.)-.5)*.18;
      float d=abs(u)/wd+.05*(n1(p.y*95.+id*7.)-.5)+.04*(n1(x*46.)-.5)*step(.2,wd);
      float cliff=1.-smoothstep(.93,1.10,d),notch=.10*step(.62,n1(x*(8.+6.*r)+f*3.))*step(.10,wd);
      float talus=.40*pow(clamp(1.-(d-1.)/(1.6+1.2*(1.-r2)),0.,1.),1.9);
      float m=hh*max(cliff*(1.-notch),talus)+.004*n1(x*60.)+.010+.008*soft(p.x*3.,f);
      float c=smoothstep(-e,e,m-p.y); if(c<=0.)discard;
      float v=clamp(p.y/hh,0.,1.2),strata=n1(p.y*120.+.6*n1(p.x*14.)+id*3.)*.6+.4*n1(p.y*310.+id);
      float crack=rid2(vec2(x*21.,p.y*3.4+id)),side=smoothstep(-1.,1.,u/wd);
      float l=mix(.30+.22*n2(vec2(x*50.,p.y*40.))+.16*side,.08+.34*side+.30*strata+.42*crack,smoothstep(.38,.46,v));
      put(.88-.20*f,l,0.,c);
    }`,

    cactus: LANDLIB + `
    void main(){
      vec2 p=at(); float f=LAYER,e=px(),cx=(h11(f*3.1+2.)*2.-1.)*asp()*.5; if(abs(cx-SUNX)<.14)cx-=.34;
      float hh=.040+.060*h11(f*1.9+5.)*(.6+1.1*abs(cx/(asp()*.5))),w=hh*.062; vec2 k=p-vec2(cx,.004);
      float t=max(abs(k.x)-w,max(-k.y,k.y-hh)); t=min(t,length(k-vec2(0.,hh))-w);
      float s=h11(f*7.7)>.5?1.:-1.;
      for(int a=0;a<2;a++){float A=float(a);s=A>.5?-s:s;
        float ay=hh*(.36+.22*h11(f*4.4+A*3.)),ln=hh*(.24+.14*h11(f+A)),far_=A>.5&&h11(f*9.1)<.45?1.:0.;
        t=min(t,far_+box(k,vec2(s*hh*.11,ay),vec2(hh*.11,w*.72)));
        t=min(t,far_+max(abs(k.x-s*hh*.215)-w*.76,max(ay-w*.7-k.y,k.y-ay-ln)));
        t=min(t,far_+length(k-vec2(s*hh*.215,ay+ln))-w*.76);}
      float c=smoothstep(e,-e,t); if(c<=0.)discard;
      put(.02,.22+.30*step(0.,k.x)+.2*step(.5,fract(k.x/w*2.)),0.,c);
    }`,

    tent: LANDLIB + `
    void main(){
      vec2 k=at()-vec2((CABIN-.5)*asp(),.010); float e=px(),t=max(abs(k.x)*1.05+(k.y-.030),-k.y);
      float c=smoothstep(e,-e,t); if(c<=0.)discard;
      float glow=smoothstep(0.,.016,-t),flap=smoothstep(e,-e,abs(k.x)*2.8+(k.y-.026));
      put(.04,.5+.5*glow,(.30+.60*glow)*(1.-.55*flap),c);
    }`,

    tower: LANDLIB + `
    void main(){
      vec2 k=at()-vec2((CABIN-.5)*asp(),.050); float e=px(),lean=.0125+.0136*(.105-k.y);
      float legs=min(abs(abs(k.x)-lean)-.0016,max(abs(fract(k.y*28.+abs(k.x)*36.)-.5)*.036-.0012,abs(k.x)-lean));
      legs=max(legs,max(-k.y-.03,k.y-.105));
      float room=min(box(k,vec2(0.,.118),vec2(.019,.0135)),box(k,vec2(0.,.1045),vec2(.025,.0014))),roof=max(abs(k.x)*.42+(k.y-.146),.131-k.y);
      float c=smoothstep(e,-e,min(min(legs,room),roof)); if(c<=0.)discard;
      float win=smoothstep(e,-e,box(vec2(abs(k.x),k.y),vec2(.0085,.119),vec2(.0062,.0072)));
      put(.14,mix(.34,1.,win),win,c);
    }`,

    blocks: LANDLIB + `
    void main(){
      vec2 p=at(); float f=LAYER,e=px(),w=.052-.004*f,x=p.x/w+f*7.7+3.,id=floor(x),u=fract(x);
      float r=h11(id*1.3+f*17.),r2=h11(id*2.1+f*5.),cx=(id+.5-f*7.7-3.)*w,cn=cx/(asp()*.5);
      float mid=1.-.60*smoothstep(.05,.95,abs(cn-.10));
      if(f<2.)mid*=1.-.62*exp(-pow((cx-SUNX)*9.,2.));          // a gap between the towers for the sun
      float hh=(.045+.32*r*r*mid)*(1.-.17*f)+.018,hf=.36+.14*r2,d=abs(u-.5),st=r2>.55?hh*(d<hf*.55?1.:.86):hh;
      float top=max(max(d<hf?st:0.,(r>.86&&d<.035)?hh*1.22:0.),.006+.004*n1(p.x*30.));
      float c=smoothstep(-e,e,top-p.y); if(c<=0.)discard;
      vec2 g=vec2(u*(9.+floor(6.*r2)),p.y*(155.-14.*f)),gi=floor(g),gf=fract(g);
      float lit=step(.60+.06*f,h21(gi+id*3.1+f*11.));
      float pane=step(.22,gf.x)*step(gf.x,.78)*step(.25,gf.y)*step(gf.y,.72)*step(d,hf*.86)*step(p.y,top-.010);
      put(.78-.21*f,.24+.42*(u>.5?1.:0.)+.10*h21(gi),pane*lit*(.55+.45*h21(gi+9.))*(f<2.?.55:1.),c);
    }`,
  };

  // Everything that moves: sky, sun, moon, clouds, the light on the land, and the ground plane in front.
  const MAIN = NOISE + `
  uniform float HZ,TIME,SEED;
  uniform vec2 SUN;
  uniform vec3 cZen,cUp,cLow,cHor,cGlow,cLit,cShade,cFar,cNear,cWater,cPage;
  uniform float STARS,GLOW,MIST,LIGHT,CLOUD,STREAK,HOME,PULSE,MOON,MOONX,FADE,RARE,CALM,SURF,RED,TOWN;
  uniform sampler2D LANDTEX;
  float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n2(p);p=mat2(1.62,1.18,-1.18,1.62)*p+3.7;a*=.5;}return s;}
  float fbm3(vec2 p){float a=.5,s=0.;for(int i=0;i<3;i++){s+=a*n2(p);p=mat2(1.62,1.18,-1.18,1.62)*p+3.7;a*=.5;}return s;}
  vec3 warm(float x){float d=x-SUN.x;return mix(cHor,cGlow,exp(-d*d*2.4)*.55*GLOW);}   // the horizon, hotter toward the sun
  float grid(vec2 p,float s,float cut,float tight){                                    // a scatter of stars
    vec2 q=p*s+SEED,i=floor(q),f=q-i-.5; float h=h21(i);
    vec2 o=(vec2(h21(i+3.),h21(i+7.))-.5)*.7;
    return step(cut,h)*exp(-dot(f-o,f-o)*tight)*(.72+.28*sin(TIME*(1.2+2.*h21(i+1.))+h*60.));
  }

  vec3 sky(vec2 p){
    float y=max(p.y-HZ,0.),e=y/(1.-HZ);
    vec2 g=vec2(SUN.x,max(SUN.y,HZ-.015)),d=p-g; float r=length(d);
    vec3 c=mix(warm(p.x),cLow,smoothstep(0.,.30,e));
    c=mix(c,cUp,smoothstep(.12,.62,e));
    c=mix(c,cZen,smoothstep(.42,1.05,e));
    c=mix(c,mix(cLow,cGlow,.55),exp(-dot(d*vec2(.75,1.7),d*vec2(.75,1.7))*2.6)*GLOW*.62);

    // night: stars, the band of the galaxy, a shooting star now and then, northern lights on rare nights
    float up=smoothstep(.05,.55,e)*STARS;
    float band=exp(-pow((p.y-.62-.35*p.x)*3.2,2.));
    c+=vec3(.55,.80,.82)*band*fbm3(p*7.+SEED)*.045*up;
    c+=(vec3(.80,.95,1.)*grid(p,74.,.965-.03*band,150.)*.55+vec3(1.,.95,.86)*grid(p+3.3,38.,.982,90.)*1.15)*up;
    float ti=floor(TIME/9.),tf=TIME-ti*9.;
    vec2 a=vec2((h11(ti*3.1+SEED)-.5)*1.4,.86+.08*h11(ti*1.7)),dir=normalize(vec2(h11(ti)>.5?1.:-1.,-.42));
    vec2 q=p-a-dir*tf*.62; float al=dot(q,-dir),pe=abs(dot(q,vec2(-dir.y,dir.x)));
    c+=vec3(.9,1.,1.)*step(0.,al)*exp(-al*13.)*exp(-pe*900.)*sin(clamp(tf/1.1,0.,1.)*3.1416)*1.1*STARS*step(.62-RARE,h11(ti+SEED));
    float w=fbm3(vec2(p.x*1.6+TIME*.018,SEED)),y0=.60+.26*(w-.45),cur=exp(-pow((p.y-y0)*(p.y>y0?4.6:17.),2.));
    c+=mix(vec3(.05,.75,.45),vec3(.30,.25,.75),smoothstep(y0,y0+.26,p.y))*cur*(.45+.55*n2(vec2(p.x*30.+w*13.+TIME*.10,TIME*.05)))*.34*STARS*RARE;

    // the moon, in tonight's real phase
    vec2 m=(p-vec2(MOONX,.80))/.036; float ml=length(m),mon=clamp(STARS*1.5,0.,1.),full=1.-abs(MOON-.5)*1.3;
    c+=vec3(.55,.85,.88)*(exp(-ml*.62)*.20+exp(-ml*.16)*.055)*mon*full;
    float lim=cos(MOON*6.2832)*sqrt(max(0.,1.-m.y*m.y)),litm=smoothstep(-.10,.10,m.x*(MOON<.5?1.:-1.)-lim),md=smoothstep(1.03,.97,ml)*mon;
    c=mix(c,vec3(.97,.98,.90)*(.80+.24*fbm3(m*2.1+4.))*(.93-.18*min(ml*ml,1.)),md*litm);

    // clouds on a plane overhead, lit from the sun's side
    float z=1./(y*1.55+.20);
    vec2 k=vec2(p.x*z*.85,z*1.25);
    k=mix(k,vec2(k.x*.42+k.y*.35,k.y*2.3),STREAK)+vec2(TIME*.0060,TIME*.0012)+SEED*.37;
    k=k*1.45+fbm3(k*1.1+4.)*.9;
    float n=fbm(k),cov=smoothstep(.90-CLOUD,1.26-CLOUD,n+.09*(1.-e))*step(.02,CLOUD);
    cov*=smoothstep(.015,.11,y)*(1.-.45*smoothstep(.75,1.1,e));
    cov*=1.-CALM*.72*smoothstep(.15,-.75,p.x/(R.x/R.y*.5))*smoothstep(.30,.62,p.y);
    vec2 to=normalize(vec2(SUN.x-p.x,(g.y-p.y)*1.7)+1e-4);
    float l=clamp(.42+(n-fbm(k+vec2(to.x,-to.y)*.20))*2.7,0.,1.)+exp(-r*2.4)*.42*(1.-cov*.5);
    vec3 cc=mix(cShade,cLit,clamp(l,0.,1.));
    cc=mix(cc,cGlow,exp(-r*2.8)*GLOW*.36);
    cc=mix(cc,warm(p.x),(1.-smoothstep(0.,.20,y))*.45);
    c=mix(c,cc,cov*.93);

    // the sun itself: bigger and deeper near the horizon
    float ris=smoothstep(HZ-.10,HZ+.06,SUN.y),low=1.-smoothstep(.10,.55,(SUN.y-HZ)/(1.-HZ)),swell=1.+.10*PULSE;
    float rad=(.043+.015*low)*swell,rs=length(p-SUN),veil=1.-cov*.72;
    c+=cGlow*(exp(-r*5.4/swell)*.34+exp(-r*1.9)*.10)*GLOW*(.35+.65*ris)*(1.+.55*PULSE);
    float disc=smoothstep(rad*1.03,rad*.965,rs);
    c=mix(c,mix(vec3(1.40,1.30,1.04),vec3(1.38,1.10,.66),low),disc*veil*ris);
    c+=cGlow*exp(-max(rs-rad,0.)*24.)*.50*ris*veil*(1.-disc);
    return c;
  }

  vec3 world(vec2 p){
    vec4 L=texture2D(LANDTEX,clamp(vec2(p.x*R.y/R.x+.5,(p.y-HZ)/(1.-HZ)),vec2(.001),vec2(.999)));
    vec3 A=L.rgb/max(L.a,.004); float y=max(p.y-HZ,0.),dep=A.r;
    vec3 c=sky(p);
    vec2 d=p-vec2(SUN.x,max(SUN.y,HZ)); float near_=exp(-dot(d,d)*3.2);
    vec3 b=mix(cNear,cFar,dep*dep*(3.-2.*dep));
    b=mix(b,b*vec3(1.75,.92,.70)+vec3(.030,0.,0.)*LIGHT,RED*(.75-.26*dep));
    b*=.34+1.22*A.g;
    vec3 s=mix(cShade*.95+cFar*.25,cLit,smoothstep(.22,.80,A.g)*(.25+.75*LIGHT));
    b=mix(b,s*(.50+.50*LIGHT),A.b*.86*step(.45,dep)*(1.-TOWN));
    b+=cGlow*pow(max(A.g,0.),2.6)*(.05+.22*near_)*GLOW*(.35+.65*LIGHT)*(1.-dep*.35);
    vec3 hz=mix(mix(warm(p.x),cLow,.25),cGlow,near_*.40*GLOW);
    float haze=smoothstep(.05,1.,dep)*(.30+.14*MIST),drift=.55+.45*n2(vec2(p.x*3.2+TIME*.012+dep*9.,y*16.));
    haze+=MIST*(1.-haze)*exp(-y*(12.+16.*(1.-dep)))*(.12+.72*smoothstep(.08,.75,dep))*drift;
    haze+=(1.-haze)*exp(-y*13.)*.85*SEAOFCLOUD;
    haze+=(1.-haze)*near_*.42*GLOW*smoothstep(.1,.8,dep);
    b=mix(b,hz,clamp(haze,0.,.96));
    float win=mix(HOME*(1.-.55*smoothstep(.8,1.,LIGHT))*step(dep,.45),clamp(1.15-LIGHT,0.,1.)*(.35+.65*HOME),TOWN);
    b=mix(b,vec3(1.25,.72,.26),clamp(A.b*win,0.,1.));
    return mix(c,b,L.a);
  }

  void main(){
    vec2 p=vec2((gl_FragCoord.x-.5*R.x)/R.y,gl_FragCoord.y/R.y);
    float below=step(p.y,HZ),d=clamp((HZ-p.y)/HZ,0.,1.); vec3 c;
    GROUND

    // birds cross once the sun is up
    float gone=smoothstep(.70,.85,LIGHT)*(1.-below),t=fract(TIME*.0085+SEED*.137);
    for(int i=0;i<5;i++){float f=float(i),n=ceil(f*.5)*(mod(f,2.)<.5?1.:-1.);
      vec2 q=(p-vec2((t*1.7-.85)*R.x/R.y-abs(n)*.030,.71+.05*sin(t*7.)+n*.017)-.006*vec2(sin(TIME*.7+f*2.),cos(TIME*.6+f)))/(.0135-.0011*f);
      float ax=abs(q.x),w=q.y-(.62*sin(TIME*5.2+f*1.7)+.18)*ax*(1.25-ax*.75)+.10*smoothstep(.12,0.,ax),th=.13*(1.-ax)+.035;
      c=mix(c,cNear*1.3+cShade*.10,smoothstep(th+.09,th,abs(w))*step(ax,1.)*.78*gone);}

    c=mix(c,cPage,smoothstep(FADE,0.,p.y)*step(.0001,FADE));     // settle into the page underneath
    vec3 hi=max(c-.62,0.); c=min(c,.62)+.38*(1.-exp(-hi/.38));    // roll highlights off gently
    c=sqrt(max(c,0.))+(h21(gl_FragCoord.xy+fract(TIME)*61.)-.5)*(1.7/255.);   // a trace of grain so skies never band
    gl_FragColor=vec4(c,1.);
  }`;

  const GROUNDS = {
    // the same world upside down, broken by ripples
    water: `
    float z=1./(d+.045),amp=1.+.9*SURF; vec2 q=vec2(p.x*z*1.5,z*3.4);
    float a=n2(q*vec2(1.,2.2)+vec2(TIME*.10,TIME*.32)),b=n2(q*vec2(3.1,5.3)+vec2(-TIME*.16,TIME*.52)),w=(a-.5)*.62+(b-.5)*.38;
    vec2 rp=vec2(p.x+w*.030*amp*(.25+d),max(HZ+(HZ-p.y)*.92+w*.105*amp*(.06+d),HZ+.0015));
    c=world(mix(p,rp,below));
    vec3 u=mix(cWater*(.72+.45*a),c,mix(.90,.46,smoothstep(0.,1.,d)));
    float road=exp(-pow((p.x-SUN.x)*(6.0-3.6*d),2.)),up=smoothstep(HZ-.06,HZ+.10,SUN.y);
    float glint=smoothstep(.54-.06*SURF,.88,n2(q*vec2(5.,9.)+vec2(TIME*.25,TIME*.95))*.55+b*.55);
    u+=cGlow*road*GLOW*(.14+1.30*glint)*(.12+.88*up)*(1.-.30*d)*.66;        // the road the sun lays on the water
    u+=vec3(.55,.85,.88)*exp(-pow((p.x-MOONX)*(9.-5.*d),2.))*glint*.34*STARS*(1.-abs(MOON-.5)*1.6);
    float mi=n2(vec2(p.x*2.6-TIME*.016,d*5.))*.6+.4*n2(vec2(p.x*6.+TIME*.02,d*11.));
    u=mix(u,mix(warm(p.x),cLow,.35),MIST*exp(-d*9.)*.52*mi);                // breath of mist lying on it
    float wv=sin(z*3.6+TIME*.35+2.5*n1(p.x*2.+TIME*.03));
    u=mix(u,cLit*(.35+.6*LIGHT),smoothstep(.93,1.,wv)*smoothstep(.25,.9,d)*(.4+.6*n2(vec2(p.x*46.,z*20.)))*.38*SURF);
    c=mix(c,u,below);`,
    // a desert floor with sagebrush
    sand: `
    c=world(vec2(p.x,max(p.y,HZ+.001)));
    float z=1./(d+.07),n=fbm(vec2(p.x*z*2.0,z*4.)+SEED),f=n2(vec2(p.x*z*14.,z*30.));
    vec2 bq=vec2(p.x*z*3.4,z*7.),bi=floor(bq),bf=bq-bi-.5,bo=(vec2(h21(bi+2.),h21(bi+5.))-.5)*.5;
    float bush=step(.58,h21(bi+SEED))*smoothstep(.30,.16,length((bf-bo)*vec2(1.,1.35))+.10*(n2(bq*9.)-.5));
    vec3 b=mix(cNear,cFar,.30)*vec3(2.0,.98,.66)*(.62+.60*n+.16*f);
    b=mix(b,cNear*(.55+.6*step(0.,(bf.x-bo.x)*sign(SUN.x-p.x+.0001))),bush*.78);
    b+=cGlow*exp(-pow((p.x-SUN.x)*(1.6+1.4*d),2.))*GLOW*.17*(.5+.8*n)*(1.-.55*d)*LIGHT;
    c=mix(c,mix(b,mix(warm(p.x),cLow,.25),exp(-d*6.)*.62*(.6+.4*n)),below);`,
    // a sea of cloud
    cloud: `
    c=world(vec2(p.x,max(p.y,HZ+.001)));
    float z=1./(d+.05); vec2 q=vec2(p.x*z*1.05,z*2.3)+vec2(TIME*.012,TIME*.004)+SEED; q=(q+fbm3(q*.9)*.55)*1.1;
    float n=1.-abs(2.*fbm(q)-1.),m=1.-abs(2.*fbm(q+vec2(clamp((SUN.x-p.x)*1.4,-1.,1.)*.10,.09))-1.);
    vec3 u=mix(mix(cShade,cLow,.22),cLit,clamp(.44+(n-m)*2.4+.42*(n-.62),0.,1.));
    u=mix(u,warm(p.x),exp(-d*6.)*.80);
    u+=cGlow*exp(-pow((p.x-SUN.x)*2.2,2.))*GLOW*.16*(1.-d*.6);
    c=mix(c,u*(1.-.18*d),below);`,
  };

  // Your own finished tasks, as brighter stars.
  const STAR_VERT = `
  attribute vec2 a; attribute float b; uniform vec2 R; uniform float SIZE,TIME; varying float B;
  void main(){gl_Position=vec4(a*2.-1.,0.,1.);gl_PointSize=SIZE*(.75+.45*b);B=b*(.84+.16*sin(TIME*1.1+a.x*57.));}`;
  const STAR_FRAG = `
  precision mediump float; uniform float STARS; varying float B;
  void main(){vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);
    float k=exp(-r*46.)*1.2+(exp(-abs(q.x)*46.)*exp(-abs(q.y)*4.2)+exp(-abs(q.y)*46.)*exp(-abs(q.x)*4.2))*.55+exp(-r*5.)*.13;
    k*=smoothstep(1.,.5,r);gl_FragColor=vec4(vec3(1.,.95,.80)*k*B*STARS,0.);}`;

'''

ENGINE=r'''  // ---------------------------------------------------------------- the picture itself
  const placeOf = id => PLACES.find(p => p.id === id) || PLACES[0];
  const BASE = { T: 0, date: '2026-01-01', place: 'lake', home: 0, pulse: 0, page: [0.02, 0.09, 0.12], horizon: 0.34, sunAt: 0.72, moonAt: 0.86, cabin: 0.58, fade: 0.10, calm: 1, own: [] };

  function create(canvas, opts) {
    opts = opts || {};
    const sync = !!(opts.sync || window.DAY_SCENE_SYNC);
    const st = Object.assign({}, BASE, { still: false });
    const attrs = { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'low-power', preserveDrawingBuffer: false };
    let gl = opts.flat ? null : (canvas.getContext('webgl', attrs) || canvas.getContext('experimental-webgl', attrs));
    if (gl) { const f = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT); if (!f || !f.precision) gl = null; }
    let flat = gl ? null : canvas.getContext('2d'), par = null, noise = null, fbo = null, quad = null, starBuf = null, programs = {}, lands = {};
    let running = false, raf = 0, last = 0, painted = 0, clock = 0, dead = false, lost = false, shown = false;
    let anim = null, pulseTo = 0, homeTo = null, cost = 0, wait = null;
    let markReady; const ready = new Promise(r => { markReady = r; });

    // ---- programs, compiled in the background where the browser allows it
    function program(name, vert, frag) {
      if (programs[name]) return programs[name];
      const mk = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
      const p = gl.createProgram(), v = mk(gl.VERTEX_SHADER, vert), f = mk(gl.FRAGMENT_SHADER, frag);
      gl.attachShader(p, v); gl.attachShader(p, f); gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p);
      return (programs[name] = { name, p, v, f, u: null });
    }
    function done(pr) {
      if (pr.u) return true;
      if (par && !sync && !gl.getProgramParameter(pr.p, par.COMPLETION_STATUS_KHR)) return false;
      if (!gl.getProgramParameter(pr.p, gl.LINK_STATUS)) throw new Error(pr.name + ': ' + (gl.getShaderInfoLog(pr.f) || gl.getShaderInfoLog(pr.v) || gl.getProgramInfoLog(pr.p)));
      pr.u = {};
      for (let i = 0, n = gl.getProgramParameter(pr.p, gl.ACTIVE_UNIFORMS); i < n; i++) { const a = gl.getActiveUniform(pr.p, i); pr.u[a.name.replace('[0]', '')] = { at: gl.getUniformLocation(pr.p, a.name), type: a.type }; }
      return true;
    }
    function mainFor(place) {
      return program('main:' + place.ground, VERT, MAIN.replace('GROUND', GROUNDS[place.ground]).replace('SEAOFCLOUD', place.ground === 'cloud' ? '1.' : '0.'));
    }
    function needs(place) {
      return [mainFor(place), program('stars', STAR_VERT, STAR_FRAG)].concat(place.layers.map(l => program(l[0], VERT, LAND[l[0]])));
    }
    /** True once everything this place needs has compiled. Without background compiling, does one program per call. */
    function prepared(place) {
      for (const pr of needs(place)) { if (pr.u) continue; if (!done(pr)) return false; if (!par && !sync) return false; }
      return true;
    }
    function put(pr, name, v) {
      const u = pr.u[name]; if (!u) return;
      if (u.type === gl.FLOAT) gl.uniform1f(u.at, v);
      else if (u.type === gl.FLOAT_VEC2) gl.uniform2f(u.at, v[0], v[1]);
      else if (u.type === gl.FLOAT_VEC3) gl.uniform3f(u.at, v[0], v[1], v[2]);
      else if (u.type === gl.FLOAT_VEC4) gl.uniform4f(u.at, v[0], v[1], v[2], v[3]);
      else gl.uniform1i(u.at, v);
    }
    function init() {
      par = gl.getExtension('KHR_parallel_shader_compile'); programs = {}; lands = {};
      quad = gl.createBuffer(); starBuf = gl.createBuffer(); fbo = gl.createFramebuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0);
      const n = 256, px = new Uint8Array(n * n * 4); let x = 2463534242;
      for (let i = 0; i < px.length; i += 4) { x ^= x << 13; x ^= x >>> 17; x ^= x << 5; px[i] = px[i + 1] = px[i + 2] = (x >>> 9) & 255; px[i + 3] = 255; }
      noise = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, noise);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, n, n, 0, gl.RGBA, gl.UNSIGNED_BYTE, px);
      for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, w, gl.REPEAT);
      for (const f of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, f, gl.LINEAR);
    }
    function giveUp(e) {                                            // the picture failed: fall back to plain colours, never break the page
      console.warn('Day winner scene: ' + (e && e.message || e)); gl = null; api.gpu = false;
      const c = canvas.cloneNode(false); if (canvas.parentNode) canvas.parentNode.replaceChild(c, canvas); canvas = c; api.canvas = c; flat = c.getContext('2d'); draw(); reveal();
    }
    function reveal() { if (!shown) { shown = true; markReady(api); } }

    // ---- drawing
    function triangle() {
      gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    function landFor(slot, s, w, h) {
      const place = placeOf(s.place), key = [w, h, s.place, s.horizon, s.cabin, s.sunAt].join('|');
      let L = lands[slot]; if (L && L.key === key) return L.tex;
      if (!L) L = lands[slot] = { tex: gl.createTexture() };
      L.key = key;
      const lh = Math.max(2, Math.round(h * (1 - s.horizon)));
      gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, L.tex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, lh, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      for (const t of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, t, gl.CLAMP_TO_EDGE);
      for (const t of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, t, gl.LINEAR);
      gl.bindTexture(gl.TEXTURE_2D, null);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, noise);
      gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, L.tex, 0);
      gl.viewport(0, 0, w, lh); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      for (const [name, u] of place.layers) {
        const pr = programs[name]; gl.useProgram(pr.p);
        put(pr, 'NOISE', 0); put(pr, 'R', [w, h]); put(pr, 'CABIN', s.cabin); put(pr, 'SUNX', (s.sunAt - 0.5) * w / h);
        for (const k in u) put(pr, k, u[k]);
        triangle();
      }
      gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      return L.tex;
    }
    function paint(slot, target, s, w, h) {
      const place = placeOf(s.place), land = landFor(slot, s, w, h), sky = skyFor(s.date), kind = SKIES[sky.sky], pal = paletteAt(s.T, sky.mood);
      const pr = mainFor(place), asp = w / h, day = clamp(pal.light * 1.4, 0, 1);
      gl.bindFramebuffer(gl.FRAMEBUFFER, target); gl.viewport(0, 0, w, h); gl.useProgram(pr.p);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, noise); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, land);
      put(pr, 'NOISE', 0); put(pr, 'LANDTEX', 1);
      put(pr, 'R', [w, h]); put(pr, 'HZ', s.horizon); put(pr, 'TIME', clock % 1800); put(pr, 'SEED', sky.seed % 97);
      put(pr, 'SUN', [(s.sunAt + pal.sunX - 0.5) * asp, s.horizon + pal.sunY * (1 - s.horizon)]);
      const map = { zen: 'cZen', up: 'cUp', low: 'cLow', hor: 'cHor', glow: 'cGlow', lit: 'cLit', shade: 'cShade', far: 'cFar', near: 'cNear', water: 'cWater' };
      for (const k in map) put(pr, map[k], lin(pal[k]));
      put(pr, 'cPage', lin(s.page));
      put(pr, 'STARS', pal.stars); put(pr, 'GLOW', pal.glowAmt); put(pr, 'LIGHT', pal.light); put(pr, 'MIST', clamp(pal.mist * kind.mist, 0, 1.6));
      put(pr, 'CLOUD', kind.cloud * (0.62 + 0.38 * day)); put(pr, 'STREAK', kind.streak); put(pr, 'HOME', s.home); put(pr, 'PULSE', s.pulse);
      put(pr, 'MOON', moonPhase(s.date)); put(pr, 'MOONX', (s.moonAt - 0.5) * asp); put(pr, 'FADE', s.fade); put(pr, 'RARE', sky.rare ? 1 : 0);
      put(pr, 'CALM', s.calm); put(pr, 'SURF', place.surf ? 1 : 0); put(pr, 'RED', place.id === 'desert' ? 1 : 0); put(pr, 'TOWN', place.id === 'city' ? 1 : 0);
      triangle();
      if (pal.stars > 0.02 && s.own.length) {
        const sp = programs.stars, data = new Float32Array(s.own.length * 3);
        s.own.forEach((o, i) => { data[i * 3] = o[0]; data[i * 3 + 1] = o[1]; data[i * 3 + 2] = o[2] == null ? 0.7 : o[2]; });
        gl.useProgram(sp.p); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
        gl.bindBuffer(gl.ARRAY_BUFFER, starBuf); gl.bufferData(gl.ARRAY_BUFFER, data, gl.DYNAMIC_DRAW);
        const b = gl.getAttribLocation(sp.p, 'b');
        gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 12, 0); if (b >= 0) { gl.enableVertexAttribArray(b); gl.vertexAttribPointer(b, 1, gl.FLOAT, false, 12, 8); }
        put(sp, 'R', [w, h]); put(sp, 'SIZE', Math.max(12, h * 0.062)); put(sp, 'TIME', clock % 1800); put(sp, 'STARS', pal.stars);
        gl.drawArrays(gl.POINTS, 0, s.own.length);
        if (b >= 0) gl.disableVertexAttribArray(b); gl.disable(gl.BLEND);
      }
    }
    function draw() {
      if (dead || lost || canvas.width < 2 || canvas.height < 2) return;
      if (!gl) { drawFlat(flat, st, canvas.width, canvas.height); reveal(); return; }
      try {
        const place = placeOf(st.place);
        if (!prepared(place)) { if (!wait) wait = setTimeout(() => { wait = null; draw(); }, par ? 60 : 16); return; }
        paint('screen', null, st, canvas.width, canvas.height); reveal();
      } catch (e) { giveUp(e); }
    }

    // ---- motion
    function step(now) {
      const dt = Math.min(0.1, (now - last) / 1000 || 0); last = now; if (!st.still) clock += dt;
      if (anim) {
        const a = anim, k = clamp((now - a.t0) / a.ms, 0, 1); st.T = lerp(a.from, a.to, ease(k)); if (a.onframe) a.onframe(st.T);
        if (k >= 1 && anim === a) { anim = null; a.done(); }
      }
      st.pulse = Math.abs(st.pulse - pulseTo) > 0.004 ? st.pulse + (pulseTo - st.pulse) * Math.min(1, dt * 5) : pulseTo;
      if (homeTo != null) { if (Math.abs(st.home - homeTo) > 0.004) st.home += (homeTo - st.home) * Math.min(1, dt * 1.6); else { st.home = homeTo; homeTo = null; } }
    }
    const busy = () => anim || homeTo != null || Math.abs(st.pulse - pulseTo) > 0.004;
    function loop() {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(function frame(now) {
        if (!running || dead) { raf = 0; return; }
        const b = busy();
        if (now - painted >= 1000 / (b ? 60 : opts.fps || 30) - 2) {
          const gap = now - painted; painted = now; step(now);
          if (b || (gl && !st.still)) { draw(); if (gap < 400) cost = cost * 0.94 + gap * 0.06; }
        }
        raf = requestAnimationFrame(frame);
      });
    }

    if (gl) {
      canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); lost = true; });
      canvas.addEventListener('webglcontextrestored', () => { lost = false; init(); draw(); });
      init();
    }

    const api = {
      canvas, gpu: !!gl, state: st, ready,
      set(next) {
        for (const k in next) if (next[k] !== undefined && k !== 'ease') {
          if (k === 'T') { if (anim) { const a = anim; anim = null; a.done(); } st.T = clamp(next.T, 0, 2); }
          else if (k === 'home' && next.ease && !st.still) homeTo = next.home;
          else { if (k === 'home') homeTo = null; st[k] = next[k]; }
        }
        if (!running || st.still || !gl) draw();
        return api;
      },
      /** Move the day along, e.g. go(.42, 4000). Resolves when it gets there. */
      go(T, ms, onframe) {
        T = clamp(T, 0, 2);
        if (anim) { const a = anim; anim = null; a.done(); }
        if (st.still || !ms || !running) { st.T = T; draw(); if (onframe) onframe(T); return Promise.resolve(); }
        return new Promise(done => { anim = { from: st.T, to: T, t0: performance.now(), ms, done, onframe }; });
      },
      pulse(v) { pulseTo = st.still ? 0 : clamp(v, 0, 1); },
      size(cssW, cssH, ratio) {
        const w = Math.max(2, Math.round(cssW * ratio)), h = Math.max(2, Math.round(cssH * ratio));
        if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; draw(); }
      },
      start() { if (running || dead) return; running = true; last = performance.now(); painted = 0; loop(); },
      stop() { running = false; cancelAnimationFrame(raf); raf = 0; },
      draw,
      at(seconds) { clock = seconds; return api; },
      cost: () => cost,
      palette: T => paletteAt(T == null ? st.T : T, skyFor(st.date).mood),
      /** Compile what a place needs ahead of time. */
      prepare(place) {
        return new Promise(r => { (function go() { if (!gl || dead) return r(); try { if (prepared(placeOf(place))) return r(); } catch (e) { giveUp(e); return r(); } setTimeout(go, par ? 60 : 16); })(); });
      },
      /** A still picture of any day, as a canvas: for the week strip, the collection and share cards. */
      async snap(s, w, h) {
        const out = document.createElement('canvas'); out.width = w; out.height = h; const c = out.getContext('2d'); s = Object.assign({}, BASE, { fade: 0, calm: 0, home: 1 }, s);
        await api.prepare(s.place);
        if (!gl || lost || dead) { drawFlat(c, s, w, h); return out; }
        const t = gl.createTexture(), fb = gl.createFramebuffer();
        gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
        paint('snap', fb, s, w, h);
        const raw = new Uint8Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, raw);
        gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(fb); gl.deleteTexture(t);
        const img = c.createImageData(w, h); for (let y = 0; y < h; y++) img.data.set(raw.subarray((h - 1 - y) * w * 4, (h - y) * w * 4), y * w * 4);
        c.putImageData(img, 0, 0); return out;
      },
      destroy() { dead = true; api.stop(); clearTimeout(wait); const x = gl && gl.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); },
    };
    return api;
  }

  // Plain-canvas version for browsers without WebGL: same colours, simpler land, drawn only when something changes.
  function drawFlat(c, s, w, h) {
    if (!c) return;
    const pal = paletteAt(s.T, skyFor(s.date).mood), hz = h * (1 - s.horizon), rnd = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
    const sky = c.createLinearGradient(0, 0, 0, hz);
    sky.addColorStop(0, css(pal.zen)); sky.addColorStop(0.45, css(pal.up)); sky.addColorStop(0.8, css(pal.low)); sky.addColorStop(1, css(pal.hor));
    c.globalAlpha = 1; c.fillStyle = sky; c.fillRect(0, 0, w, hz + 1);
    const sx = w * (s.sunAt + pal.sunX), sy = hz - pal.sunY * hz, tone = pal.glow.map(v => Math.round(v * 255)).join(',');
    if (pal.stars > 0.02) {
      c.fillStyle = '#eafcff';
      for (let i = 0; i < 140; i++) { c.globalAlpha = pal.stars * (0.25 + 0.7 * rnd(i + 9)); c.beginPath(); c.arc(rnd(i) * w, rnd(i + 0.5) * hz * 0.8, (rnd(i + 5) > 0.9 ? 1.5 : 0.8) * Math.max(1, w / 1400), 0, 7); c.fill(); }
      c.globalAlpha = pal.stars; for (const o of s.own) { c.beginPath(); c.arc(o[0] * w, h * (1 - o[1]), Math.max(1.6, h * 0.005), 0, 7); c.fill(); }
    }
    c.globalAlpha = 1;
    const g = c.createRadialGradient(sx, Math.min(sy, hz), 0, sx, Math.min(sy, hz), h * 0.8);
    g.addColorStop(0, `rgba(${tone},${0.75 * pal.glowAmt})`); g.addColorStop(0.3, `rgba(${tone},${0.28 * pal.glowAmt})`); g.addColorStop(1, `rgba(${tone},0)`);
    c.fillStyle = g; c.fillRect(0, 0, w, hz);
    c.fillStyle = '#fff3d6'; c.beginPath(); c.arc(sx, sy, h * 0.05, 0, 7); c.fill();
    const hill = (seed, base, amp, f, col) => {
      c.fillStyle = col; c.beginPath(); c.moveTo(0, hz + 1);
      for (let x = 0; x <= w + 3; x += 3) { let q = x / h * f + seed, y = 0, a = 0.5; for (let i = 0; i < 5; i++) { const k = Math.floor(q), t = q - k, m = t * t * (3 - 2 * t), n = lerp(rnd(k + seed), rnd(k + 1 + seed), m); y += a * (1 - Math.abs(2 * n - 1)); q *= 2.07; a *= 0.5; } c.lineTo(x, hz - (base + amp * y) * h); }
      c.lineTo(w, hz + 1); c.closePath(); c.fill();
    };
    const mixc = (a, b, k) => css(a.map((v, i) => lerp(v, b[i], k)));
    hill(3, 0.02, 0.30, 1.0, mixc(pal.far, pal.hor, 0.45)); hill(9, 0.01, 0.19, 1.4, mixc(pal.far, pal.hor, 0.18)); hill(14, 0, 0.11, 2.2, mixc(pal.near, pal.far, 0.55)); hill(21, 0, 0.055, 3.4, css(pal.near));
    const wa = c.createLinearGradient(0, hz, 0, h);
    wa.addColorStop(0, mixc(pal.hor, pal.water, 0.35)); wa.addColorStop(0.35, css(pal.water)); wa.addColorStop(1, s.fade ? css(s.page) : css(pal.water));
    c.fillStyle = wa; c.fillRect(0, hz, w, h - hz);
    if (pal.sunY > 0) { c.fillStyle = css(pal.glow); for (let i = 0; i < 26; i++) { const k = i / 26, ww = h * (0.03 + 0.10 * k) * (0.5 + rnd(i)); c.globalAlpha = 0.5 * (1 - k); c.fillRect(sx - ww + (rnd(i + 3) - 0.5) * 14, hz + (h - hz) * k * 0.8 + 2, ww * 2, 1.6); } }
    c.globalAlpha = 1;
  }

  window.DayScene = { create, skyFor, moonPhase, paletteAt, css, PLACES: PLACES.map(p => ({ id: p.id, name: p.name, need: p.need })) };
})();
'''
io.open(f,'w',encoding='utf-8',newline='\n').write(head+PLACES+helpers+SHADERS+ENGINE)
