import io,re
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/app.css',[
 (".scrim { background: linear-gradient(180deg, rgba(4, 20, 27, .42), rgba(4, 20, 27, 0) 118px), linear-gradient(90deg, rgba(4, 20, 27, .62), rgba(4, 20, 27, .5) 34%, rgba(4, 20, 27, 0) 68%); }",
  "/* dark enough behind the words to read them, with a window left open around the sun or the moon */\n.scrim { background: linear-gradient(180deg, rgba(4, 20, 27, .42), rgba(4, 20, 27, 0) 118px), linear-gradient(90deg, rgba(4, 20, 27, .62), rgba(4, 20, 27, .54) 480px, rgba(4, 20, 27, .44) 700px, rgba(4, 20, 27, 0) 1000px);\n  -webkit-mask-image: radial-gradient(circle at var(--wx, 72%) var(--wy, 50%), transparent 34px, #000 112px); mask-image: radial-gradient(circle at var(--wx, 72%) var(--wy, 50%), transparent 34px, #000 112px); }"),
 ("linear-gradient(0deg, rgba(4, 20, 27, .56), rgba(4, 20, 27, 0) 44%);","linear-gradient(0deg, rgba(4, 20, 27, .62), rgba(4, 20, 27, .54) 25%, rgba(4, 20, 27, 0) 46%);"),
 ("  .bar, .in { padding-left: 24px; padding-right: 24px; }\n","  .bar, .in { padding-left: 24px; padding-right: 24px; }\n  .scrim { background: linear-gradient(180deg, rgba(4, 20, 27, .42), rgba(4, 20, 27, 0) 118px), linear-gradient(90deg, rgba(4, 20, 27, .62), rgba(4, 20, 27, .54) 62%, rgba(4, 20, 27, .34) 90%, rgba(4, 20, 27, .2)); }\n"),
])
sub('app/app.js',[
 ("    if (scene && innerWidth < 640) {                                         // and it opens a window around the sun or the moon","    if (scene) {                                                             // the darkening behind the words leaves a window around the sun or the moon"),
 ("x = sun ? at[0] : innerWidth * s.moonAt,","x = sun ? at[0] : root.clientWidth * s.moonAt,"),
])
s=io.open('dev/t_read.py',encoding='utf-8').read()
i=s.index("p.js('SKIP(200000)'); p.wait(1.2);"); j=s.index("rate(p, 'five minutes in');")
s=s[:i]+"p.js('SKIP(200000)'); p.wait(until='UI.sheet===\"time\"'); p.wait(.6); p.click('#sheet .go'); p.wait(.8); c.ok(p.js('!UI.sheet'), 'pop-up answered', p.js('UI.sheet')); "+s[j:]
s=s.replace("p.js('SKIP(1500000)'); p.wait(1.2); p.js('UI.close(true)'); p.wait(.4); rate(p, 'half an hour in')","p.js('SKIP(840000)'); p.wait(1.2); c.ok(p.js('!UI.sheet'), 'no pop-up', p.js('UI.sheet')); rate(p, 'twenty minutes in')")
s=s.replace("    if part == 'day':\n        for t in '06:20 07:30 08:20 09:20 10:20 12:30 16:30 18:30 20:00 20:50 22:30'.split():","    if part in ('day', 'late'):\n        for t in {'day': '06:20 07:30 08:20 09:20 10:20', 'late': '12:30 16:30 18:30 20:00 20:50 22:30'}[part].split():")
s=s.replace("p.click('[data-a=]')","p.js('UI.close(true)'); p.click('.links .link:last-child')")
io.open('dev/t_read.py','w',encoding='utf-8',newline='\n').write(s)
