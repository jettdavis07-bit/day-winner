"""How heavy is the page? Run it alone. Uses two years of days."""
from t_lib import *
src = sys.argv[1] if len(sys.argv) > 1 else ''
with Browser() as b:
    p = b.page(1280, 800); q = open('dev/t_save1.py', encoding='utf-8').read(); import re; m = re.search(r"data=[^'\"]*", q[q.index('two years') - 900:q.index('two years')])
    p.open('data=lived&now=2026-12-29T08:10' + src, settle=4)
    p.js('''window.TIMES={}; const wrap=(o,k,n)=>{const f=o[k]; o[k]=function(...a){const t=performance.now(); try{return f.apply(this,a)}finally{const m=performance.now()-t; (TIMES[n||k]=TIMES[n||k]||[]).push(+m.toFixed(1))}}}; wrap(App,"refresh"); const P=WebGLRenderingContext.prototype; wrap(P,"readPixels"); wrap(P,"getProgramParameter"); wrap(P,"texImage2D")''')
    p.js('for(let i=0;i<8;i++){App.refresh()}'); p.wait(.3); print('8 redraws ms', p.js('TIMES.refresh')); p.js('TIMES={}')
    p.click('.b.main'); p.wait(1.5); p.js('SKIP(200000)'); p.wait(1); p.click('[data-a=did]'); p.wait(7); print('win', p.js('JSON.stringify(TIMES)')[:900]); print(p.js('JSON.stringify(performance.getEntriesByType("longtask").map(x=>[Math.round(x.startTime),Math.round(x.duration)]))') or '')
