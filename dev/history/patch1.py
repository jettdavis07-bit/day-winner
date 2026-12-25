import re,io
f='app/scene.js'; s=io.open(f,encoding='utf-8').read()

# ---------- colours: bolder sunrise, bluer land at first light, sea-glass instead of green
s=s.replace("""{ t: 0.22, zen: '#0a2c40', up: '#2d566c', low: '#b0707c', hor: '#ff9b6a', glow: '#ff8457', lit: '#ffa07c', shade: '#2c4a5f', far: '#46667a', near: '#061419', water: '#173846', stars: 0.35, glowAmt: 0.95, sunY: -0.08, sunX: 0.00, mist: 0.95, light: 0.45 }""",
"""{ t: 0.22, zen: '#0a2a3e', up: '#2b5169', low: '#b26c7a', hor: '#ff9a64', glow: '#ff7f4e', lit: '#ffa07c', shade: '#2a465b', far: '#37566c', near: '#051116', water: '#143341', stars: 0.35, glowAmt: 0.95, sunY: -0.07, sunX: 0.00, mist: 0.85, light: 0.40 }""")
s=s.replace("""{ t: 0.42, zen: '#1c5b84', up: '#6b9fb6', low: '#f2ab8f', hor: '#ffd08a', glow: '#ffb45e', lit: '#ffdfb6', shade: '#84879d', far: '#7d97a5', near: '#0b2526', water: '#2a5867', stars: 0.00, glowAmt: 1.00, sunY: 0.20, sunX: -0.01, mist: 1.00, light: 0.75 }""",
"""{ t: 0.42, zen: '#17527d', up: '#5f93ae', low: '#ec9c82', hor: '#ffbf72', glow: '#ff9f48', lit: '#ffd9ab', shade: '#7a7f97', far: '#64869a', near: '#0a2223', water: '#25505f', stars: 0.00, glowAmt: 1.00, sunY: 0.235, sunX: -0.01, mist: 0.90, light: 0.75 }""")
s=s.replace("rose:   { first: { low: '#8d5f93', hor: '#ff8f9e', glow: '#ff7488', lit: '#ff9db0' }, rise: { low: '#f3a3b4', hor: '#ffcbb8', glow: '#ffa79a', lit: '#ffd9da' } }",
            "rose:   { first: { low: '#8d5f93', hor: '#ff8f9e', glow: '#ff7086', lit: '#ff9db0' }, rise: { low: '#ec93aa', hor: '#ffb9a6', glow: '#ff8f86', lit: '#ffd3d4' } }")
s=s.replace("gold:   { first: { low: '#8a7a78', hor: '#ffbb50', glow: '#ffa233', lit: '#ffc680' }, rise: { low: '#f2c48c', hor: '#ffe390', glow: '#ffcb52', lit: '#ffebbb' } }",
            "gold:   { first: { low: '#94706a', hor: '#ffb54e', glow: '#ff9b30', lit: '#ffc07a' }, rise: { low: '#f0b080', hor: '#ffd37c', glow: '#ffb63e', lit: '#ffe4b0' } }")
s=s.replace("ember:  { first: { low: '#8a4552', hor: '#ff7443', glow: '#ff5630', lit: '#ff8862' }, rise: { low: '#ee8a6a', hor: '#ffb465', glow: '#ff8b40', lit: '#ffc698' } }",
            "ember:  { first: { low: '#8a4552', hor: '#ff7443', glow: '#ff5630', lit: '#ff8862' }, rise: { low: '#e67a5c', hor: '#ffa455', glow: '#ff7a34', lit: '#ffc094' } }")
s=s.replace("lilac:  { first: { low: '#7a62a6', hor: '#f29ac4', glow: '#e57fbd', lit: '#d3a5e8' }, rise: { low: '#c4a8df', hor: '#ffd0d4', glow: '#f9afc6', lit: '#efd9f6' } }",
            "lilac:  { first: { low: '#755f9e', hor: '#f79fb4', glow: '#ec82a6', lit: '#cfa3de' }, rise: { low: '#b79bd0', hor: '#ffc4b8', glow: '#ff9f9c', lit: '#ecd3ee' } }")
s=s.replace("meadow: { first: { low: '#5d8d92', hor: '#ffcf8a', glow: '#ffb469', lit: '#c5dfcf' }, rise: { low: '#b2d4c0', hor: '#ffe9b4', glow: '#ffd68c', lit: '#eff7e4' } }",
            "glass:  { first: { low: '#5b8797', hor: '#ffc592', glow: '#ff9f68', lit: '#b9d4d6' }, rise: { low: '#a5cbd2', hor: '#ffdcb2', glow: '#ffb676', lit: '#f3f1e6' } }")
s=s.replace("'lilac', 'meadow'];","'lilac', 'glass'];")
s=s.replace("meadow:  { clear: 'Clear meadow', wisps: 'Meadow veil', broken: 'Meadow drift', banks: 'Soft green bank', mist: 'Meadow mist' }",
            "glass:   { clear: 'Clear sea glass', wisps: 'Sea-glass veil', broken: 'Sea-glass drift', banks: 'Pearl bank', mist: 'Pearl mist' }")

# ---------- land shader, rewritten
a=s.index("  const LAND = `"); b=s.index("  const MAIN = `")
LAND=r'''  const LAND = `
  precision highp float;
  uniform vec2 R; uniform float PLACE, CABIN, SUNX;
  ${NOISE}
  float ridged(float x,float k){float a=.5,s=0.,w=1.;for(int i=0;i<7;i++){float n=1.-abs(2.*n1(x+k)-1.);n*=n;s+=a*n*w;w=clamp(n*1.7,0.,1.);x*=2.07;a*=.5;k+=7.7;}return s;}
  float soft(float x,float k){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n1(x+k);x*=2.1;a*=.46;k+=5.3;}return s;}
  float rid2(vec2 p){float a=.5,s=0.;for(int i=0;i<6;i++){float n=1.-abs(2.*n2(p)-1.);s+=a*n*n;p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.52;}return s;}
  float px(){return 1./R.y;}
  float asp(){return R.x/R.y;}
  float edge(float x){return smoothstep(.45,1.05,abs(x)/(asp()*.5));}

  // skylines of the mountain layers
  float peak(float x,float id){
    if(id<1.)return .045+.40*ridged(x*.95+2.35,4.);
    if(id<2.)return .030+.225*ridged(x*1.25+7.1,9.);
    if(id<3.)return .10+.30*ridged(x*.8+11.2,2.);
    float f=id-10.;return -.02-.012*f+(.40-.085*f)*ridged(x*(.62+.25*f)+f*3.9+.4,f*4.+1.);
  }
  // a mountain face: gullies run down from the ridge, the side toward the sun is bright
  vec3 face(float x,float y,float id,float snowline){
    float h=peak(x,id),v=max(h-y,0.);
    float s=(peak(x+.012,id)-peak(x-.012,id))/.024;
    float o=x+clamp(s,-2.2,2.2)*v*.42;
    vec2 q=vec2(o*11.,v*4.6+x*2.);
    float g=rid2(q),g2=rid2(q+vec2(.16,.03));
    float l=clamp(.46-.17*clamp(s,-1.6,1.6)+(g-g2)*2.6+.10*(g-.45),0.,1.);
    float snow=smoothstep(snowline,snowline+.10,y+.13*(g-.42)-.02*clamp(s,-1.,1.))*(.55+.45*smoothstep(.25,.55,g));
    return vec3(l,snow,g);
  }

  // ground lines that trees stand on
  float gnd(float x,float id){
    if(id<1.)return .004+.070*soft(x*2.7+9.2,6.);
    if(id<2.){float e=edge(x);return -.004+.010*n1(x*5.)+.040*e*e;}
    if(id<3.){float l=smoothstep(-.42,-1.05,x/(asp()*.5));return -.02+.16*l*l*(.8+.4*soft(x*4.,8.))+.006*n1(x*150.);}
    float f=id-10.;return .105-.028*f+.060*soft(x*(1.5+.4*f)+f*4.1,f*3.)+.05*pow(abs(x)/(asp()*.5),2.)*f*.32;
  }
  float tall(float x,float id){
    if(id<1.)return .95;
    if(id<2.){float e=edge(x);return (.50+1.35*e)*step(.32,e+.55*n1(x*7.+2.));}
    if(id<3.)return .95*step(.35,smoothstep(-.42,-1.05,x/(asp()*.5)));
    float f=id-10.;return 1.+.42*f*smoothstep(.25,1.,abs(x)/(asp()*.5));
  }
  // a conifer: x from -.5 to .5, y from 0 at the foot to 1 at the tip
  float pine(vec2 q,float k,float s){
    if(q.y<-.06||q.y>1.)return 0.;
    float t=9.+6.*h11(k*3.7);
    float f=fract(q.y*t+.12*sin(q.x*40.+k));
    float w=(1.-q.y)*.235*(.40+.60*(1.-f))*(.80+.20*sin(q.y*3.1416+.6))+.007;
    w*=.70+.60*n1(q.y*37.+k*9.+(q.x>0.?17.:0.));
    if(q.y<.055)w=.016;
    return smoothstep(s,-s,abs(q.x)-w);
  }
  float row(vec2 p,float size,float k,float id){
    float c=0.,i=floor(p.x/size);
    for(int j=-3;j<=3;j++){
      float n=i+float(j),r=h11(n*1.7+k),r2=h11(n*2.9+k+11.);
      float cx=(n+.5+(r-.5)*.9)*size,am=tall(cx,id);
      if(am<.1)continue;
      float hgt=size*(1.7+2.5*r2*r2)*am;
      vec2 q=vec2((p.x-cx)/hgt,(p.y-gnd(cx,id)+size*.10)/hgt);
      c=max(c,pine(q,n+k,px()/hgt*.8));
    }
    return c;
  }
  float box(vec2 p,vec2 c,vec2 b){vec2 d=abs(p-c)-b;return max(d.x,d.y);}
  float headland(float x){float r=smoothstep(.02,.98,x/(asp()*.5));return -.012+.235*r*r*(.72+.42*ridged(x*1.25+4.,5.))+.010*r*n1(x*60.);}

  void main(){
    vec2 p=vec2((gl_FragCoord.x-.5*R.x)/R.y,gl_FragCoord.y/R.y);
    float as=asp(),xn=p.x/(as*.5),e=px(),c;
    vec4 o=vec4(1.,.5,0.,0.);

    if(PLACE<.5){                                           // ---- lake under snowy peaks
      float x=p.x-SUNX+.61;                                 // the low pass always sits under the sun
      c=smoothstep(-e,e,peak(x,0.)-p.y);
      if(c>0.){vec3 f=face(x,p.y,0.,.115);o=mix(o,vec4(.92,f.x,f.y,1.),c);}
      c=smoothstep(-e,e,peak(x,1.)-p.y);
      if(c>0.){vec3 f=face(x,p.y,1.,.150);o=mix(o,vec4(.68,f.x*.92,f.y*.75,1.),c);}
      float h=.014+.105*soft(x*2.1+3.7,2.)+.0045*n1(x*190.);
      c=smoothstep(-e,e,h-p.y);
      if(c>0.)o=mix(o,vec4(.44,.32+.34*n2(vec2(x*120.,p.y*150.)),0.,1.),c);
      c=max(smoothstep(-e,e,gnd(p.x,0.)-p.y),row(p,.020,31.,0.));
      if(c>0.)o=mix(o,vec4(.24,.26+.36*n2(vec2(p.x*160.,p.y*90.)),0.,1.),c);
      c=max(smoothstep(-e,e,gnd(p.x,1.)-p.y),row(p,.045,71.,1.));
      if(c>0.)o=mix(o,vec4(.03,.22+.34*n2(vec2(p.x*140.,p.y*60.)),0.,1.),c);
      vec2 k=p-vec2((CABIN-.5)*as,.004);                    // the cabin; its light is on once you are up
      float cab=min(min(box(k,vec2(0.,.0125),vec2(.026,.0125)),max(abs(k.x)*.62+(k.y-.047),.0225-k.y)),box(k,vec2(.014,.040),vec2(.0032,.009)));
      c=smoothstep(e,-e,cab);
      if(c>0.){float win=smoothstep(e,-e,min(box(k,vec2(-.0125,.0125),vec2(.0048,.0056)),box(k,vec2(.0115,.0125),vec2(.0048,.0056))));
        float door=smoothstep(e,-e,box(k,vec2(0.,.0085),vec2(.0034,.0085)));
        o=mix(o,vec4(.05,mix(.34,.1,door)+.14*step(.0225,k.y),0.,1.),c);
        o=mix(o,vec4(.05,1.,1.,1.),win*c);}
    }else if(PLACE<1.5){                                    // ---- the coast: headlands, sea stacks, a lighthouse
      float h=.012+.050*soft(p.x*1.1+1.7,3.)*smoothstep(.0,-.9,xn);
      c=smoothstep(-e,e,h-p.y)*step(.012,h);
      if(c>0.)o=mix(o,vec4(.82,.42+.3*(n2(p*vec2(20.,60.))-.5),0.,1.),c);
      h=headland(p.x);
      c=smoothstep(-e,e,h-p.y);
      if(c>0.){float v=h-p.y;float cl=rid2(vec2(p.x*13.+1.5*n1(p.y*22.),p.y*4.));
        float gr=smoothstep(.016,.004,v-.010*n1(p.x*70.));
        o=mix(o,vec4(mix(.52,.40,gr),mix(.12+.75*cl,.30,gr),0.,1.),c);}
      for(int i=0;i<5;i++){float f=float(i),r=h11(f*5.+2.);
        float cx=(-.10+.155*f+.05*h11(f+3.))*as*.5;if(i==4)cx=-.50*as*.5;
        float hh=.050+.120*r*r,w=.016+.020*h11(f*7.+1.);
        float y=p.y/hh; float tilt=(h11(f*3.3)-.5)*.35;
        float ww=w*(1.-.42*pow(clamp(y,0.,1.),1.4)+.30*(n1(p.y*70.+f*9.)-.5)+.16*(n1(p.y*190.+f)-.5))+.004;
        float d=abs(p.x-cx-(y-.3)*w*tilt)-ww;
        float top=p.y-hh*(1.+.10*sin((p.x-cx)/w*2.3+f*2.))-.004*n1(p.x*160.);
        c=smoothstep(e,-e,max(d,top));
        if(c>0.){float st=rid2(vec2((p.x-cx)*34.,p.y*13.+f*4.));o=mix(o,vec4(.34-.045*f,clamp(.10+.62*st+.25*smoothstep(-1.,1.,(p.x-cx)/w),0.,1.),0.,1.),c);}}
      h=gnd(p.x,2.);
      c=max(smoothstep(-e,e,h-p.y),row(p,.050,19.,2.));
      if(c>0.)o=mix(o,vec4(.05,.18+.36*n2(vec2(p.x*50.,p.y*30.)),0.,1.),c);
      float lx=.66*as*.5; vec2 k=p-vec2(lx,headland(lx)-.004);
      float tw=max(abs(k.x)-(.0088-.045*k.y),max(-k.y-.01,k.y-.066));
      float lamp=box(k,vec2(0.,.0725),vec2(.0056,.0066));
      float cap=max(abs(k.x)*.9+(k.y-.0875),.0785-k.y); float rail=box(k,vec2(0.,.0655),vec2(.0088,.0011));
      c=smoothstep(e,-e,min(min(tw,cap),rail));
      if(c>0.)o=mix(o,vec4(.30,mix(.95,.40,step(.5,fract(k.y*45.))*step(k.y,.064)),0.,1.),c);
      c=smoothstep(e,-e,lamp);
      if(c>0.)o=mix(o,vec4(.10,1.,1.,1.),c);
    }else if(PLACE<2.5){                                    // ---- red mesas over a desert floor
      for(int i=0;i<4;i++){float f=float(i);
        float x=(p.x-SUNX)*(1.05+.38*f)+f*5.3+1.02;
        float id=floor(x),u=fract(x)-.5,r=h11(id+f*13.),r2=h11(id*3.+f*2.);
        float wd=mix(.07,.27,r2*r2),hh=(.250-.050*f)*(.50+.62*r)*(.85+.6*(.27-wd));
        if(r<.16){hh*=.25;}
        u+=(h11(id*5.)-.5)*.18;
        float d=abs(u)/wd, jag=.05*(n1(p.y*95.+id*7.)-.5)+.04*(n1(x*46.)-.5)*step(.2,wd);
        d+=jag;
        float cliff=1.-smoothstep(.93,1.10,d);
        float notch=.10*step(.62,n1(x*(8.+6.*r)+f*3.))*step(.10,wd);
        float talus=.40*pow(clamp(1.-(d-1.)/(1.6+1.2*(1.-r2)),0.,1.),1.9);
        float m=hh*max(cliff*(1.-notch),talus)+.004*n1(x*60.);
        m+=.010+.008*soft(p.x*3.,f);
        c=smoothstep(-e,e,m-p.y);
        if(c>0.){float v=clamp(p.y/hh,0.,1.2);
          float strata=n1(p.y*120.+.6*n1(p.x*14.)+id*3.)*.6+.4*n1(p.y*310.+id);
          float crack=rid2(vec2(x*21.,p.y*3.4+id));
          float side=smoothstep(-1.,1.,u/wd);
          float inCliff=smoothstep(.38,.46,v);
          float l=mix(.30+.22*n2(vec2(x*50.,p.y*40.))+.16*side,.08+.34*side+.30*strata+.42*crack,inCliff);
          o=mix(o,vec4(.88-.20*f,clamp(l,0.,1.),0.,1.),c);}}
      float g=.010+.012*soft(p.x*2.,4.)+.004*n1(p.x*80.);
      c=smoothstep(-e,e,g-p.y);
      if(c>0.)o=mix(o,vec4(.12,.4+.3*n2(p*vec2(60.,200.)),0.,1.),c);
      for(int i=0;i<8;i++){float f=float(i);                // saguaros, tallest toward the edges
        float cx=(h11(f*3.1+2.)*2.-1.)*as*.5;if(abs(cx-SUNX)<.14)cx+=.30;
        float hh=.040+.060*h11(f*1.9+5.)*(.6+1.1*abs(cx/(as*.5)));
        vec2 k=p-vec2(cx,.004);float w=hh*.062;
        float t=max(abs(k.x)-w,max(-k.y,k.y-hh));t=min(t,length(k-vec2(0.,hh))-w);
        float s=h11(f*7.7)>.5?1.:-1.;
        for(int a=0;a<2;a++){float A=float(a);if(A>.5&&h11(f*9.1)<.45)break;s=A>.5?-s:s;
          float ay=hh*(.36+.22*h11(f*4.4+A*3.)),ln=hh*(.24+.14*h11(f+A));
          t=min(t,box(k,vec2(s*hh*.11,ay),vec2(hh*.11,w*.72)));
          t=min(t,max(abs(k.x-s*hh*.215)-w*.76,max(ay-w*.7-k.y,k.y-ay-ln)));
          t=min(t,length(k-vec2(s*hh*.215,ay+ln))-w*.76);}
        c=smoothstep(e,-e,t);
        if(c>0.)o=mix(o,vec4(.02,.22+.30*step(0.,k.x)+.2*step(.5,fract(k.x/w*2.)),0.,1.),c);}
      vec2 k=p-vec2((CABIN-.5)*as,.010);                    // a small tent with a lamp inside
      float tent=max(abs(k.x)*1.05+(k.y-.030),-k.y);
      c=smoothstep(e,-e,tent);
      if(c>0.){float in_=smoothstep(.0,.016,-tent);o=mix(o,vec4(.04,.5+.5*in_,.30+.60*in_,1.),c);
        o.b*=1.-.55*smoothstep(e,-e,abs(k.x)*2.8+(k.y-.026));}
    }else if(PLACE<3.5){                                    // ---- high pines, close and tall, round a still tarn
      float x=p.x-SUNX+.20;
      c=smoothstep(-e,e,peak(x,2.)-p.y);
      if(c>0.){vec3 f=face(x,p.y,2.,.17);o=mix(o,vec4(.90,f.x,f.y,1.),c);}
      vec2 k=p-vec2((CABIN-.5)*as,.050);
      for(int i=0;i<5;i++){float f=float(i);
        if(i==3){                                           // a lookout tower with a lit room
          float lean=.0125+.085*(.105-k.y)*.16;
          float legs=min(abs(abs(k.x)-lean)-.0016,max(abs(fract(k.y*28.+(k.x>0.?1.:-1.)*k.x*36.)-.5)*.036-.0012,abs(k.x)-lean));
          legs=max(legs,max(-k.y-.03,k.y-.105));
          float room=box(k,vec2(0.,.118),vec2(.019,.0135)),deck=box(k,vec2(0.,.1045),vec2(.025,.0014));
          float roof=max(abs(k.x)*.42+(k.y-.146),.131-k.y);
          c=smoothstep(e,-e,min(min(legs,min(room,deck)),roof));
          if(c>0.){o=mix(o,vec4(.16,.34,0.,1.),c);
            float win=smoothstep(e,-e,box(vec2(abs(k.x),k.y),vec2(.0085,.119),vec2(.0062,.0072)));o=mix(o,vec4(.10,1.,1.,1.),win*c);}}
        float gate=mix(1.,smoothstep(.10,.34,abs(xn)),step(3.5,f));
        c=max(smoothstep(-e,e,gnd(p.x,10.+f)-p.y),row(p,.017+.0115*f,11.+f*23.,10.+f));
        if(f>3.5)c=max(smoothstep(-e,e,gnd(p.x,14.)-p.y),row(p,.063,103.,14.)*gate);
        if(c>0.)o=mix(o,vec4(.68-.160*f,.22+.40*n2(vec2(p.x*(150.-20.*f),p.y*70.)),0.,1.),c);}
    }else if(PLACE<4.5){                                    // ---- a city across the water
      for(int i=0;i<4;i++){float f=float(i);
        float w=.052-.004*f,x=p.x/w+f*7.7+3.,id=floor(x),u=fract(x);
        float r=h11(id*1.3+f*17.),r2=h11(id*2.1+f*5.),cx=((id+.5-f*7.7-3.)*w)/(as*.5);
        float mid=1.-.60*smoothstep(.05,.95,abs(cx-.10));
        if(f<2.)mid*=1.-.62*exp(-pow((cx*as*.5-SUNX)*9.,2.));    // a gap in the towers for the sun
        float hh=(.045+.32*r*r*mid)*(1.-.17*f)+.018,half_=.36+.14*r2,d=abs(u-.5);
        float st=r2>.55?hh*(d<half_*.55?1.:.86):hh;
        float top=d<half_?st:0.;top=max(top,(r>.86&&d<.035)?hh*1.22:0.);
        c=smoothstep(-e,e,top-p.y);
        if(c>0.){
          vec2 g=vec2(u*(9.+floor(6.*r2)),p.y*(155.-14.*f)),gi=floor(g),gf=fract(g);
          float lit=step(.60+.06*f,h21(gi+id*3.1+f*11.));
          float pane=step(.22,gf.x)*step(gf.x,.78)*step(.25,gf.y)*step(gf.y,.72)*step(d,half_*.86)*step(p.y,top-.010);
          float dep=.78-.21*f;
          o=mix(o,vec4(dep,.24+.42*(u>.5?1.:0.)+.10*h21(gi),0.,1.),c);
          o.b=mix(o.b,(.55+.45*h21(gi+9.))*(f<2.?.55:1.),pane*lit*c);}}
      c=smoothstep(-e,e,.006+.004*n1(p.x*30.)-p.y);
      if(c>0.)o=mix(o,vec4(.10,.3,0.,1.),c);
    }else{                                                  // ---- islands of rock above a sea of cloud
      for(int i=0;i<4;i++){float f=float(i);
        float x=p.x-SUNX+.35,drop=.050*f*(1.-abs(xn))+(f>1.5?.10*exp(-pow((p.x-SUNX)*2.6,2.)):0.);
        c=smoothstep(-e,e,peak(x,10.+f)-drop-p.y);
        if(c>0.){vec3 q=face(x,p.y+drop,10.+f,.12);
          o=mix(o,vec4(.92-.20*f,q.x,q.y*(f<2.?1.:.55),1.),c);}}
    }
    gl_FragColor=o;
  }`;

'''
s=s[:a]+LAND+s[b:]

# land pass uniforms
s=s.replace("const key = [w, h, place, st.horizon, st.cabin].join('|');","const key = [w, h, place, st.horizon, st.cabin, st.sunAt].join('|');")
s=s.replace("""      gl.uniform2f(land.u.R, w, h); gl.uniform1f(land.u.HZ, 0); gl.uniform1f(land.u.PLACE, place);
      gl.uniform1f(land.u.SEED, 1); gl.uniform1f(land.u.CABIN, st.cabin);""",
"""      gl.uniform2f(land.u.R, w, h); gl.uniform1f(land.u.PLACE, place);
      gl.uniform1f(land.u.CABIN, st.cabin); gl.uniform1f(land.u.SUNX, (st.sunAt - 0.5) * w / h);""")

# ---------- main shader: land light, sun, birds, cloud sea
s=s.replace("""      b*=.52+.96*L.g;
      if(dep>.5){vec3 s=mix(cFar*1.10,cLit,.35+.65*L.g);b=mix(b,s*(.42+.62*LIGHT),L.b*.80);}
      b+=cGlow*pow(L.g,3.)*near_*.20*GLOW*(1.-dep*.5);""",
"""      b*=.34+1.22*L.g;
      if(dep>.5){vec3 s=mix(cShade*.95+cFar*.25,cLit,smoothstep(.22,.80,L.g)*(.25+.75*LIGHT));b=mix(b,s*(.50+.50*LIGHT),L.b*.86);}
      b+=cGlow*pow(L.g,2.6)*(.05+.22*near_)*GLOW*(.35+.65*LIGHT)*(1.-dep*.35);""")
s=s.replace("float haze=smoothstep(.05,1.,dep)*.60;","float haze=smoothstep(.05,1.,dep)*(.30+.14*MIST);")
s=s.replace("haze+=near_*.18*GLOW*smoothstep(.1,.8,dep);","haze+=(1.-haze)*near_*.42*GLOW*smoothstep(.1,.8,dep);")
s=s.replace("""    c+=cGlow*(exp(-r*5.2/swell)*.42+exp(-r*1.9)*.13)*GLOW*(.35+.65*up)*(1.+.45*PULSE);
    float disc=smoothstep(.0475*swell,.0425*swell,rs);
    c=mix(c,vec3(1.35,1.22,.92)*mix(vec3(1.),cGlow*1.25+.18,.30),disc*veil*up);
    c+=cGlow*exp(-max(rs-.04,0.)*26.)*.62*up*veil;""",
"""    float low=1.-smoothstep(.10,.55,(SUN.y-HZ)/(1.-HZ));     // near the horizon the sun is bigger and deeper
    float rad=(.043+.015*low)*swell;
    c+=cGlow*(exp(-r*5.4/swell)*.34+exp(-r*1.9)*.10)*GLOW*(.35+.65*up)*(1.+.55*PULSE);
    float disc=smoothstep(rad*1.03,rad*.965,rs);
    vec3 face=mix(vec3(1.40,1.30,1.04),vec3(1.38,1.10,.66),low);
    c=mix(c,face,disc*veil*up);
    c+=cGlow*exp(-max(rs-rad,0.)*24.)*.50*up*veil*(1.-disc);""")
s=s.replace("else if(PLACE>1.5&&PLACE<3.5){        // dry ground: desert floor, or a dark forest slope","else if(PLACE>1.5&&PLACE<2.5){        // dry ground: the desert floor")
s=s.replace("""      float n=fbm(vec2(p.x*z*2.2,z*5.)+SEED),f=n2(vec2(p.x*z*16.,z*42.));
      vec3 b=PLACE<2.5?mix(cNear,cFar,.34)*vec3(1.9,.98,.70):cNear*1.15;
      b*=.60+.62*n+.18*f;
      float path=exp(-pow((p.x-SUN.x)*(1.6+1.4*d),2.));
      b+=cGlow*path*GLOW*(PLACE<2.5?.17:.06)*(.5+.8*n)*(1.-.55*d)*LIGHT;
      vec3 hz=mix(warm(p),cLow,.25);
      c=mix(b,hz,exp(-d*(PLACE<2.5?6.:4.2))*(PLACE<2.5?.62:.5)*(.6+.4*n));""",
"""      float n=fbm(vec2(p.x*z*2.0,z*4.)+SEED),f=n2(vec2(p.x*z*14.,z*30.));
      vec2 bq=vec2(p.x*z*3.4,z*7.),bi=floor(bq),bf=fract(bq)-.5; float bh=h21(bi+SEED);
      vec2 bo=(vec2(h21(bi+2.),h21(bi+5.))-.5)*.5; float bush=step(.58,bh)*smoothstep(.30,.16,length((bf-bo)*vec2(1.,1.35))+.10*(n2(bq*9.)-.5));
      vec3 b=mix(cNear,cFar,.30)*vec3(2.0,.98,.66);
      b*=.62+.60*n+.16*f;
      b=mix(b,cNear*(.55+.6*step(0.,(bf.x-bo.x)*sign(SUN.x-p.x))),bush*.78);
      float path=exp(-pow((p.x-SUN.x)*(1.6+1.4*d),2.));
      b+=cGlow*path*GLOW*.17*(.5+.8*n)*(1.-.55*d)*LIGHT;
      vec3 hz=mix(warm(p),cLow,.25);
      c=mix(b,hz,exp(-d*6.)*.62*(.6+.4*n));""")
s=s.replace("""      vec2 q=vec2(p.x*z*.75,z*2.1)+vec2(TIME*.012,TIME*.004)+SEED;
      float n=fbm(q*1.2),n_=fbm(q*1.2+vec2(sign(SUN.x-p.x)*.12,.10));
      float l=clamp(.50+(n-n_)*2.6+.20*(n-.5),0.,1.);
      vec3 far_=warm(p);
      c=mix(mix(cShade,cLow,.25),cLit,l); c=mix(c,far_,exp(-d*7.)*.85);""",
"""      vec2 q=vec2(p.x*z*1.05,z*2.3)+vec2(TIME*.012,TIME*.004)+SEED;
      float wq=fbm3(q*.9); q+=wq*.55; float sx=clamp((SUN.x-p.x)*1.4,-1.,1.);
      float n=1.-abs(2.*fbm(q*1.1)-1.),n_=1.-abs(2.*fbm(q*1.1+vec2(sx*.10,.09))-1.);
      float l=clamp(.44+(n-n_)*2.4+.42*(n-.62),0.,1.);
      vec3 far_=warm(p);
      c=mix(mix(cShade,cLow,.22),cLit,l); c=mix(c,far_,exp(-d*6.)*.80);""")
s=re.sub(r"      for\(int i=0;i<5;i\+\+\)\{float f=float\(i\);\n        float t=TIME\*\.020.*?gone\);\}\n",
"""      for(int i=0;i<5;i++){float f=float(i);
        float t=fract(TIME*.0085+SEED*.137); vec2 b=vec2((t*1.7-.85)*R.x/R.y,.71+.05*sin(t*7.));
        float side=(mod(f,2.)<.5?1.:-1.)*ceil(f*.5); b+=vec2(-abs(side)*.030,side*.017)+.006*vec2(sin(TIME*.7+f*2.),cos(TIME*.6+f));
        float sz=.0135-.0011*f; vec2 q=(p-b)/sz; float ax=abs(q.x);
        float fl=.62*sin(TIME*5.2+f*1.7)+.18; float w=q.y-fl*ax*(1.25-ax*.75)+.10*smoothstep(.12,0.,ax);
        float th=.13*(1.-ax)+.035; float k=smoothstep(th+.09,th,abs(w))*step(ax,1.);
        c=mix(c,cNear*1.3+cShade*.10,k*.78*gone);}
""",s,flags=re.S)
io.open(f,'w',encoding='utf-8',newline='\n').write(s)
