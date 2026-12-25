"""Where does the freeze come from? Times every graphics call during a first visit."""
import sys, json, random; sys.path.insert(0, 'dev'); from cdp import Browser
src = open('app/scene.js', encoding='utf-8').read(); kk = '%.6f' % random.uniform(.0001, .0009)
q = src.replace("precision highp float;\n  uniform sampler2D NOISE;", "precision highp float;\n  const float KK=%s;\n  uniform sampler2D NOISE;" % kk).replace("p=fract(p*.1031)", "p=fract(p*.1031+KK)").replace("fract(vec3(p.xyx)*.1031)", "fract(vec3(p.xyx)*.1031+KK)")
for a in sys.argv[1:]: x, y = a.split('=>'); assert x in q, x; q = q.replace(x, y)
with Browser() as b:
    p = b.page(1280, 800); p.open('T=1&w=8&h=8', page='scene.html'); p.wait(.3)
    p.js('''window.DAY_SCENE_SYNC=false; window.LOG=[]; const P=WebGLRenderingContext.prototype; const Z=performance.now(); for(const k of Object.getOwnPropertyNames(P)){ const d=Object.getOwnPropertyDescriptor(P,k); if(typeof d.value!=="function")continue; const f=d.value; P[k]=function(...a){ const t=performance.now(), r=f.apply(this,a), m=performance.now()-t; if(m>25)LOG.push([k, typeof a[1]==="number"?a[1]:"", Math.round(t-Z), Math.round(m)]); return r } }
    (0,eval)(''' + json.dumps(q) + '''); document.body.innerHTML="<canvas id=c style=\\"width:1280px;height:800px\\"></canvas>"; window.G=[]; (async()=>{ let l=Z; (function f(n){ if(n-l>90)G.push([Math.round(l-Z),Math.round(n-l)]); l=n; requestAnimationFrame(f)})(Z); const s=window.S=DayScene.create(c,{}); s.set({date:"2026-12-29",T:0,home:1}); s.size(1280,800,1); s.start(); s.ready.then(()=>{window.READY=Math.round(performance.now()-Z); s.go(1,4000)}); })()''')
    p.wait(until='window.READY', timeout=25); p.wait(6); print('first', p.js('READY'), 'hitches', p.js('G'), '\n  slow calls', p.js('LOG'), p.errors[:2])
