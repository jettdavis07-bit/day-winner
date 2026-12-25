import io
s=io.open('app/scene.js',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
i=s.index("    /* SHAPE: base, tallest,"); j=s.index("    // rolling ground, with a row of conifers")
s=s[:i]+r"""    /* A range of mountains, in two short steps, because one long shader keeps the graphics driver busy for seconds.
       First the ground itself, as a map: across is the picture's width and a bit more, up is distance. It holds the height twice, rough and in full detail.
       SHAPE: base, tallest, frequency, which stretch of country. LOOK: distance, snowline, snow, how far to slide along on a narrow screen.
       DROP: how much lower and how wide the gap is where the sun comes up. */
    relief: LANDLIB + `
    uniform vec4 SHAPE,LOOK; uniform vec2 DROP,SIZE;
    vec3 slope(vec2 p){                       // smooth noise, and which way it leans
      vec2 i=floor(p),f=p-i,u=f*f*f*(f*(f*6.-15.)+10.),w=30.*f*f*(f*(f-2.)+1.); vec4 t=texture2D(NOISE,(i+.5)/256.); float k=t.r-t.g-t.b+t.a;
      return vec3(t.r+(t.g-t.r)*u.x+(t.b-t.r)*u.y+k*u.x*u.y,w*(vec2(t.g-t.r,t.b-t.r)+k*u.yx));
    }
    float rise(float s){s=max(s*s*.95-.05,0.);return s<.55?s:.55+.45*(1.-exp((.55-s)/.45));}
    vec2 pack(float h){h=clamp(h,0.,.999)*255.;return vec2(floor(h)/255.,fract(h));}
    void main(){
      vec2 uv=gl_FragCoord.xy/SIZE; float x=uv.x*(asp()+.6)-.5*asp()-.1-SUNX,z=1.+1.6*uv.y;
      vec2 q=vec2(x*z,z)*SHAPE.z+vec2(SHAPE.w+LOOK.w*smoothstep(1.35,.8,asp()),SHAPE.w*.37),d=vec2(0.); float s=0.,a=1.,rough=0.;
      for(int i=0;i<9;i++){vec3 n=slope(q); d+=n.yz; s+=a*n.x/(1.+dot(d,d)); a*=.5; q=mat2(1.6,-1.2,1.2,1.6)*q; if(i==4)rough=s;}   // detail counts for less where it's already steep, which is what weather does to rock
      float m=(1.-DROP.x*exp(-x*x*DROP.y))*smoothstep(1.,1.85,z)*(1.-.6*smoothstep(1.95,2.6,z));
      gl_FragColor=vec4(pack(rise(rough)*m),pack(rise(s)*m));
    }`,

    // Then the view across it: every pixel looks into the map until it meets the ground, and the ground is lit from the sun's side with its own shadows.
    mount: LANDLIB + `
    uniform sampler2D RELIEF; uniform vec4 SHAPE,LOOK; uniform vec2 SIZE;
    float rough(vec2 m){vec2 t=texture2D(RELIEF,m).rg;return (t.x+t.y/255.)*SHAPE.y*1.9;}
    float fine(vec2 m){vec2 t=texture2D(RELIEF,m).ba;return (t.x+t.y/255.)*SHAPE.y*1.9;}
    float across(float x){return (x+.5*asp()+.1)/(asp()+.6);}
    void main(){
      vec2 p=at(); float e=px(); if(p.y>SHAPE.x+SHAPE.y*1.1)discard;
      float u=across(p.x),best=-1.,v=0.,hit=0.,was=-1.;
      for(int i=0;i<72;i++){float f=float(i)/71.,t=SHAPE.x+rough(vec2(u,f))/(1.+1.6*f)-p.y; if(t>best){best=t;v=f;} if(t>0.){hit=1.;v=clamp(f-t/(t-was)/71.,0.,1.);break;} was=t;}
      float c=max(hit,smoothstep(-1.6*e,0.,best)); if(c<=0.)discard;
      vec2 s=1.5/SIZE,m=vec2(u,v); float z=1.+1.6*v,x=p.x-SUNX,h=fine(m);
      float hx=(fine(m+vec2(s.x,0.))-fine(m-vec2(s.x,0.)))/(2.*s.x*(asp()+.6))/z,hz=(fine(m+vec2(0.,s.y))-fine(m-vec2(0.,s.y)))/(3.2*s.y)-x*hx;
      vec3 n=normalize(vec3(-hx,1.,-hz)),L=normalize(vec3(.80,.44,-.42)); float sh=1.;
      for(int i=1;i<13;i++){float t=.012+.034*float(i),z2=max(z+L.z*t,1.); sh=min(sh,.25+9.*(h+L.y*t-rough(vec2(across((x*z+L.x*t)/z2+SUNX),(z2-1.)/1.6)))/t);}
      float lam=max(dot(n,L),0.)*clamp(sh,0.,1.),r=n2(p*vec2(260.,220.)),high=h/z;
      float l=.13+.74*lam+.15*n.y+.05*(r-.5);
      float snow=smoothstep(LOOK.y-.02,LOOK.y+.07,high+.05*(r-.5))*smoothstep(.40,.62,n.y+.35*high+.10*(r-.5));
      put(mix(LOOK.x-.16,LOOK.x,smoothstep(1.2,2.1,z)),l,snow*LOOK.z,c);
    }`,

"""+s[j:]
# the noise picture also carries each spot's three neighbours, so one look gives all four corners
r("const n = 256, px = new Uint8Array(n * n * 4); let x = 2463534242;\n      for (let i = 0; i < px.length; i += 4) { x ^= x << 13; x ^= x >>> 17; x ^= x << 5; px[i] = px[i + 1] = px[i + 2] = (x >>> 9) & 255; px[i + 3] = 255; }",
  "const n = 256, px = new Uint8Array(n * n * 4), dots = new Uint8Array(n * n); let x = 2463534242;\n      for (let i = 0; i < dots.length; i++) { x ^= x << 13; x ^= x >>> 17; x ^= x << 5; dots[i] = (x >>> 9) & 255; }\n      for (let i = 0; i < dots.length; i++) { const a = i % n, b = (i - a) / n, a1 = (a + 1) % n, b1 = (b + 1) % n; px.set([dots[i], dots[b * n + a1], dots[b1 * n + a], dots[b1 * n + a1]], i * 4); }   // each spot with its three neighbours, so one look gives all four corners")
r("""      for (const [name, u] of place.layers) {
        const pr = programs[name]; gl.useProgram(pr.p);
""","""      for (const [name, u] of place.layers) {
        let map = null, size = null;
        if (name === 'mount') {                                     // the ground first, as a map
          size = [Math.min(2048, Math.round(w * 1.15)), 512]; map = gl.createTexture(); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, map);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, size[0], size[1], 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
          for (const t of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, t, gl.CLAMP_TO_EDGE);
          for (const t of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, t, gl.LINEAR);
          gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, map, 0); gl.viewport(0, 0, size[0], size[1]); gl.disable(gl.BLEND);
          const pr = programs.relief; gl.useProgram(pr.p); put(pr, 'NOISE', 0); put(pr, 'R', [w, h]); put(pr, 'SIZE', size); put(pr, 'SUNX', (s.sunAt - 0.5) * w / h); for (const k in u) put(pr, k, u[k]); triangle();
          gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, L.tex, 0); gl.viewport(0, 0, w, lh); gl.enable(gl.BLEND);
        }
        const pr = programs[name]; gl.useProgram(pr.p); if (map) { put(pr, 'RELIEF', 3); put(pr, 'SIZE', size); }
""")
r("""        for (const k in u) put(pr, k, u[k]);
        triangle();
      }
""","""        for (const k in u) put(pr, k, u[k]);
        triangle(); if (map) gl.deleteTexture(map);
      }
""")
r("].concat(place.layers.map(l => program(l[0], VERT, LAND[l[0]])));","].concat(place.layers.some(l => l[0] === 'mount') ? program('relief', VERT, LAND.relief) : [], place.layers.map(l => program(l[0], VERT, LAND[l[0]])));")
io.open('app/scene.js','w',encoding='utf-8',newline='\n').write(s)
