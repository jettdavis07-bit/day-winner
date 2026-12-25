"""The first seconds of a daytime opening: words must be readable before, while and after the picture arrives. python dev/t_first.py [WxH]"""
from t_lib import *
w, h = map(int, (sys.argv[1] if len(sys.argv) > 1 else '1280x631').split('x'))
c = Check(f'first seconds {w}x{h}')
SEE = '''(()=>{const h=document.querySelector('h1');if(!h)return null;const m=getComputedStyle(h).color.match(/[\\d.]+/g).map(Number);
return [m[0]>128?'light':'dark', document.documentElement.classList.contains('seen'), +(+getComputedStyle(document.querySelector('#scene')).opacity).toFixed(2), Math.round(performance.now())]})()'''
with Browser() as b:
    for still in (True, False):
        p = b.page(w, h, mobile=w < 700, reduced=still); p.open('data=user&now=2026-12-25T12:30&cold=1', settle=0); seen = []
        for i in range(60):
            s = p.js(SEE)
            if s: seen.append(s)
            if s and s[0] == 'dark' and s[2] == 1 and i > 8: break
            p.wait(.06)
        early = [s for s in seen if s[0] == 'dark' and s[2] < .55]
        c.ok(not early, ('calm' if still else 'moving') + ': no dark words before the picture is there', early[:4])
        c.ok(seen[-1][0] == 'dark' and seen[-1][2] == 1, 'dark words on the bright sky afterwards', seen[-1]); print('  ', len(seen), 'looks, first', seen[0], 'last', seen[-1]); p.close()
c.done()
