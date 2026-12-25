"""What someone sees the very first time a computer opens the page: when the first view appears, when the land is fully there, and the longest hitch.
A tiny random change defeats the browser's cache. python dev/cold.py [scene file]"""
import sys, json, random; sys.path.insert(0, 'dev'); from cdp import Browser
src = open(sys.argv[1] if len(sys.argv) > 1 else 'app/scene.js', encoding='utf-8').read(); kk = '%.6f' % random.uniform(.0001, .0009)
q = src.replace("precision highp float;\n  uniform sampler2D NOISE;", "precision highp float;\n  const float KK=%s;\n  uniform sampler2D NOISE;" % kk).replace("p=fract(p*.1031)", "p=fract(p*.1031+KK)").replace("fract(vec3(p.xyx)*.1031)", "fract(vec3(p.xyx)*.1031+KK)"); assert q != src
with Browser() as b:
    p = b.page(1280, 800); p.open('T=1&w=8&h=8', page='scene.html'); p.wait(.3)
    p.js('window.DAY_SCENE_SYNC=false; localStorage.removeItem("day-scene-seen"); (0,eval)(' + json.dumps(q) + '); document.body.innerHTML="<canvas id=c style=\\"width:1280px;height:800px\\"></canvas>"; window.G=[]; (async()=>{ const t=performance.now(); let l=t; (function f(n){ if(n-l>90)G.push([Math.round(l-t),Math.round(n-l)]); l=n; requestAnimationFrame(f)})(t); const s=window.S=DayScene.create(c,{}); s.set({date:"2026-12-29",T:0,home:1}); s.size(1280,800,1); s.start(); s.ready.then(()=>{window.READY=Math.round(performance.now()-t); s.go(1,4000); (function f(){ if(!s.standing||s.standing())window.LAND=Math.round(performance.now()-t); else requestAnimationFrame(f)})()}); })()')
    p.wait(until='window.LAND', timeout=25); p.wait(.5); p.shot('cold1'); p.wait(5); p.shot('cold2'); print('first view', p.js('READY'), 'ms; land there', p.js('LAND'), 'ms; hitches [at, length]:', p.js('G'), p.errors[:2])
