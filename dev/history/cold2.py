"""Which part of the main shader is slow to prepare the first time. Compiles variants one after another, each new to the computer."""
import sys, json, random, re; sys.path.insert(0, 'dev'); from cdp import Browser
src = open('app/scene.js', encoding='utf-8').read()
q = src.replace("  window.DayScene = {", "  window.SRC = { MAIN, GROUNDS, VERT, LAND };\n  window.DayScene = {")
def cut(name, a, b): return [name, a, b]
JS = r'''
(async()=>{ const o=window.OUT2={}; const c=document.createElement('canvas'); c.width=c.height=8; const gl=c.getContext('webgl'), ext=gl.getExtension('KHR_parallel_shader_compile');
const full=SRC.MAIN.replace('GROUND',SRC.GROUNDS.water).replace('SEAOFCLOUD','0.');
const between=(s,a,b,r)=>{const i=s.indexOf(a),j=s.indexOf(b,i);if(i<0||j<0)throw Error('missing '+a);return s.slice(0,i)+(r||'')+s.slice(j)};
const V={full:s=>s, nosnow:s=>between(s,'if(SNOWF>.0)','c=mix(c,cPage'), nobirds:s=>between(s,'for(int i=0;i<5;i++){float f=float(i),n=ceil','if(SNOWF>.0)'), nocloud:s=>between(s,'// clouds on a plane','// a rainbow','float cov=0.;'), nonight:s=>between(s,'float up=smoothstep(.05,.55,e)*STARS;','// the moon'), short:s=>s.replace('for(int i=0;i<5;i++){s+=a*n2(p)','for(int i=0;i<3;i++){s+=a*n2(p)'),
 lite:s=>between(between(between(s,'for(int i=0;i<5;i++){float f=float(i),n=ceil','c=mix(c,cPage'),'// clouds on a plane','// a rainbow','float cov=0.;'),'float up=smoothstep(.05,.55,e)*STARS;','// the moon'), mount:s=>SRC.LAND.mount, trees:s=>SRC.LAND.trees, cabin:s=>SRC.LAND.cabin, sprite:s=>SRC.LAND.sprite};
for(const k of WHICH){ const kk=(Math.random()*.0008+.0001).toFixed(6); let s=V[k](full).replace('precision highp float;','precision highp float;\nconst float KK='+kk+';').replace('p=fract(p*.1031)','p=fract(p*.1031+KK)').replace('fract(vec3(p.xyx)*.1031)','fract(vec3(p.xyx)*.1031+KK)');
 const mk=(t,x)=>{const h=gl.createShader(t);gl.shaderSource(h,x);gl.compileShader(h);return h}; const t=performance.now(),p=gl.createProgram(),f=mk(gl.FRAGMENT_SHADER,s); gl.attachShader(p,mk(gl.VERTEX_SHADER,SRC.VERT));gl.attachShader(p,f);gl.linkProgram(p);
 while(!gl.getProgramParameter(p,ext.COMPLETION_STATUS_KHR))await new Promise(r=>setTimeout(r,20)); const ms=Math.round(performance.now()-t); o[k]=gl.getProgramParameter(p,gl.LINK_STATUS)?ms:gl.getShaderInfoLog(f).slice(0,200); }
o.done=1})()'''
which = (sys.argv[1] if len(sys.argv) > 1 else 'full,nosnow,nobirds,nocloud,nonight,short').split(',')
with Browser() as b:
    p = b.page(400, 300); p.open('T=1&w=8&h=8', page='scene.html'); p.wait(.3); p.js('(0,eval)(' + json.dumps(q) + '); window.WHICH=' + json.dumps(which)); p.js(JS); p.wait(until='window.OUT2&&OUT2.done', timeout=55); print(p.js('OUT2'), p.errors[:2])
