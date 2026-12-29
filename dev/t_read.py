"""Can every word on the picture be read? Compares each word's colour with the pixels behind it, through a whole day and several skies. python dev/t_read.py 390x844 [part]"""
from t_lib import *
w, h = map(int, sys.argv[1].split('x')); part = sys.argv[2] if len(sys.argv) > 2 else 'day'
RECTS = '''(()=>{const out=[];const w=document.createTreeWalker(document.querySelector('#stage'),NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.data.trim())continue;const el=n.parentElement,cs=getComputedStyle(el);if(cs.visibility==='hidden'||cs.display==='none'||el.closest('[hidden],.sr'))continue;const r=document.createRange();r.selectNodeContents(n);for(const b of r.getClientRects()){if(b.width<4||b.top<0||b.bottom>innerHeight||b.right>innerWidth+1)continue;out.push({t:n.data.trim().slice(0,28),x:b.x,y:b.y,w:b.width,h:b.height,c:cs.color,s:parseFloat(cs.fontSize),b:+cs.fontWeight})}}
const s=document.createElement('style');s.id='HIDE';s.textContent='#stage *{-webkit-text-fill-color:transparent!important}';document.head.append(s);return out})()'''
RATE = '''async(url,rects)=>{document.querySelector('#HIDE').remove();const i=new Image();i.src=url;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(i,0,0);const L=(r,g,b)=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(r)+.7152*f(g)+.0722*f(b)};
return rects.map(q=>{const m=q.c.match(/[\\d.]+/g).map(Number),a=m[3]==null?1:m[3],d=g.getImageData(Math.max(0,q.x|0),Math.max(0,q.y|0),Math.max(1,q.w|0),Math.max(1,q.h|0)).data,v=[];for(let k=0;k<d.length;k+=16){const p=L(d[k],d[k+1],d[k+2]),t=L(m[0]*a+d[k]*(1-a),m[1]*a+d[k+1]*(1-a),m[2]*a+d[k+2]*(1-a));v.push((Math.max(p,t)+.05)/(Math.min(p,t)+.05))}v.sort((x,y)=>x-y);const worst=v[Math.floor(v.length*.05)],big=q.s>=24||(q.s>=18.66&&q.b>=700);return {t:q.t,worst:+worst.toFixed(2),need:big?3:4.5,size:q.s}})}'''
low = []
c = Check(f'readable {sys.argv[1]} {part}')
def rate(p, where):
    p.calm()
    rects = p.js(RECTS); p.js('window.TWO=0;requestAnimationFrame(()=>requestAnimationFrame(()=>{window.TWO=1}));0'); p.wait(until='window.TWO', timeout=10); data = p.do('Page.captureScreenshot', format='png')['data'];      # the words are hidden first, and that has to reach the screen, or they'd be measured against themselves
    p.js('window.RES=null;(%s)("data:image/png;base64,%s",%s).then(r=>{window.RES=r},e=>{window.RES=String(e)})' % (RATE, data, json.dumps(rects))); p.wait(until='window.RES', timeout=10); res = p.js('RES'); assert isinstance(res, list) and len(res) == len(rects) and res, (where, res, len(rects))
    bad = [r for r in res if r['worst'] < r['need']]; low.append(min((r['worst'] / r['need'], r['worst'], r['t'], where) for r in res)); c.ok(rects and not bad, where, [(r['t'], r['worst'], r['need']) for r in bad][:5])
    if bad: p.shot(f'read_{w}x{h}_' + where.replace(' ', '_').replace(':', ''))
with Browser() as b:
    p = b.page(w, h, mobile=w < 700, reduced=True)
    if part in ('day', 'late'):
        for t in {'day': '06:20 07:30 08:20 09:20 10:20', 'late': '12:30 16:30 18:30 20:00 20:50 22:30'}[part].split(): p.open(f'data=user&now=2026-12-25T{t}', settle=1.1); rate(p, 'day off ' + t)
    if part in ('skies', 'skies2'):
        for d in {'skies': '2026-12-28 2026-12-30 2027-01-03', 'skies2': '2027-01-05 2027-01-09 2027-07-14'}[part].split():
            for t in ('09:20', '18:30'): p.open(f'data=none&now={d}T{t}', settle=.7); p.js('UI.close(true)'); p.click('.links .link:last-child'); p.wait(.5); rate(p, f'{d} {t}')
    if part == 'work':
        p.open('data=lived&now=2026-12-29T08:10', settle=1.1); rate(p, 'before starting'); p.click('.b.main'); p.wait(1.2); rate(p, 'just started'); p.js('SKIP(120000)'); p.wait(1.2); rate(p, 'two minutes in'); p.js('SKIP(200000)'); p.wait(until='UI.sheet==="time"'); p.calm().wait(.6); p.click('#sheet .go'); p.wait(.8); c.ok(p.js('!UI.sheet'), 'pop-up answered', p.js('UI.sheet')); rate(p, 'five minutes in'); p.js('SKIP(540000)'); p.wait(1.2); c.ok(p.js('!UI.sheet'), 'no pop-up', p.js('UI.sheet')); rate(p, 'fifteen minutes in')
        p.open('data=lived&now=2026-12-29T08:10', settle=.8); p.click('.b.main'); p.wait(.6); p.js('SKIP(120000)'); p.click('[data-a=did]'); p.wait(until='!document.body.classList.contains("moment")', timeout=12); p.wait(2.2); rate(p, 'won'); p.later('2026-12-29T21:40'); p.wait(1.5); p.js('UI.close(true)'); p.wait(.5); rate(p, 'won, evening')
        p.open('data=lived&now=2026-12-29T22:10', settle=1.1); rate(p, 'evening'); p.js('ACT.finish()'); p.wait(.4); p.js('ACT.fnextstep()'); p.wait(.3); p.click('.ft [data-a=closeday]'); p.wait(2); rate(p, 'closed')
print('  closest call:', min(low)); c.done()
