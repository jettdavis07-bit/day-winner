"""Can the words on the picture be read at every place, including Above the Clouds? python dev/t_places.py 390x844"""
from t_lib import *
w, h = map(int, sys.argv[1].split('x')); c = Check('readable places ' + sys.argv[1])
RECTS = '''(()=>{const out=[];const w=document.createTreeWalker(document.querySelector('#stage'),NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.data.trim())continue;const el=n.parentElement,cs=getComputedStyle(el);if(cs.visibility==='hidden'||cs.display==='none'||el.closest('[hidden],.sr'))continue;const r=document.createRange();r.selectNodeContents(n);for(const b of r.getClientRects()){if(b.width<4||b.top<0||b.bottom>innerHeight||b.right>innerWidth+1)continue;out.push({t:n.data.trim().slice(0,28),x:b.x,y:b.y,w:b.width,h:b.height,c:cs.color,s:parseFloat(cs.fontSize),b:+cs.fontWeight})}}
const s=document.createElement('style');s.id='HIDE';s.textContent='#stage *{-webkit-text-fill-color:transparent!important}';document.head.append(s);return out})()'''
RATE = '''async(url,rects)=>{document.querySelector('#HIDE').remove();const i=new Image();i.src=url;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(i,0,0);const L=(r,g,b)=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(r)+.7152*f(g)+.0722*f(b)};
return rects.map(q=>{const m=q.c.match(/[\\d.]+/g).map(Number),a=m[3]==null?1:m[3],d=g.getImageData(Math.max(0,q.x|0),Math.max(0,q.y|0),Math.max(1,q.w|0),Math.max(1,q.h|0)).data,v=[];for(let k=0;k<d.length;k+=16){const p=L(d[k],d[k+1],d[k+2]),t=L(m[0]*a+d[k]*(1-a),m[1]*a+d[k+1]*(1-a),m[2]*a+d[k+2]*(1-a));v.push((Math.max(p,t)+.05)/(Math.min(p,t)+.05))}v.sort((x,y)=>x-y);const worst=v[Math.floor(v.length*.05)],big=q.s>=24||(q.s>=18.66&&q.b>=700);return {t:q.t,worst:+worst.toFixed(2),need:big?3:4.5,size:q.s}})}'''
SUNS = 'for(let n=1;n<=42;n++){store["day-"+dk(-n)]=store["day-"+dk(-n)]||{tasks:[task("z"+n,"Shown up",{big:true,done:+at(-n,11)})],blocks:[block(-n,"z"+n,"Shown up",25,8)],closed:+at(-n,21),result:"won"}}'
low = []
def rate(p, where):
    p.calm()
    rects = p.js(RECTS); p.js('window.TWO=0;requestAnimationFrame(()=>requestAnimationFrame(()=>{window.TWO=1}));0'); p.wait(until='window.TWO', timeout=10); data = p.do('Page.captureScreenshot', format='png')['data']
    p.js('window.RES=null;(%s)("data:image/png;base64,%s",%s).then(r=>{window.RES=r},e=>{window.RES=String(e)})' % (RATE, data, json.dumps(rects))); p.wait(until='window.RES', timeout=10); res = p.js('RES'); assert isinstance(res, list) and len(res) == len(rects) and res, (where, res, len(rects))
    bad = [r for r in res if r['worst'] < r['need']]; low.append(min((r['worst'] / r['need'], r['worst'], r['t'], where) for r in res)); c.ok(rects and not bad, where, [(r['t'], r['worst'], r['need']) for r in bad][:5])
    if bad: p.shot(f'places_{w}x{h}_' + where.replace(' ', '_'))
with Browser() as b:
    p = b.page(w, h, mobile=w < 700, reduced=True)
    for pid in ('lake', 'coast', 'desert', 'pines', 'city', 'above'):
        p.open(f'data=lived&now=2026-12-29T08:10&patch={SUNS};store.main.set.place="{pid}"', settle=1.1)
        c.ok(p.js('SCENE && SCENE.state && SCENE.state.place') == pid, 'the picture is at ' + pid, p.js('SCENE && SCENE.state && SCENE.state.place'))
        rate(p, pid + ' morning')
    for pid in ('city', 'above'):
        p.open(f'data=lived&now=2026-12-29T12:30&patch={SUNS};store.main.set.place="{pid}"', settle=1.0); rate(p, pid + ' noon')
        p.open(f'data=lived&now=2026-12-29T18:30&patch={SUNS};store.main.set.place="{pid}"', settle=1.0); rate(p, pid + ' dusk')
print('  closest call:', min(low)); c.done()
