import io,re
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/app.css',[
 ("linear-gradient(90deg, rgba(4, 20, 27, .6), rgba(4, 20, 27, .4) 32%, rgba(4, 20, 27, 0) 66%)","linear-gradient(90deg, rgba(4, 20, 27, .62), rgba(4, 20, 27, .5) 34%, rgba(4, 20, 27, 0) 68%)"),
 ("rgba(4, 20, 27, .62), rgba(4, 20, 27, .46) calc(var(--words, 250px) - 24px), rgba(4, 20, 27, 0) calc(var(--words, 250px) + 96px)), linear-gradient(0deg, rgba(4, 20, 27, .5), rgba(4, 20, 27, 0) 40%);","rgba(4, 20, 27, .64), rgba(4, 20, 27, .58) calc(var(--words, 250px) - 12px), rgba(4, 20, 27, 0) calc(var(--words, 250px) + 104px)), linear-gradient(0deg, rgba(4, 20, 27, .56), rgba(4, 20, 27, 0) 44%);"),
])
s=io.open('dev/t_read.py',encoding='utf-8').read()
s=s.replace("p.later('2026-12-29T21:40'); p.wait(1.5); rate(p, 'won, evening')","p.later('2026-12-29T21:40'); p.wait(1.5); p.js('UI.close(true)'); p.wait(.5); rate(p, 'won, evening')")
io.open('dev/t_read.py','w',encoding='utf-8',newline='\n').write(s)
