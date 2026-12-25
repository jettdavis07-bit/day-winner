import io,re
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
s=io.open('app/app.css',encoding='utf-8').read()
i=s.index("  .scrim { background: linear-gradient(180deg, rgba(4, 20, 27, .64)"); j=s.index("\n",s.index("-webkit-mask-image",i)); phone=s[i:j+1]
m=s.index("  .mist { background: linear-gradient(180deg",i); n=s.index("\n",m); mist=s[m:n+1]
s=s.replace(phone,"").replace(mist,"")
a=s.index("  .scrim { background: linear-gradient(180deg, rgba(4, 20, 27, .42), rgba(4, 20, 27, 0) 118px), linear-gradient(90deg, rgba(4, 20, 27, .62), rgba(4, 20, 27, .54) 62%"); b=s.index("\n",a)
s=s[:a]+"  /* words at the top, picture in the middle, buttons at the bottom, so the sun never ends up behind a sentence */\n  .in { justify-content: space-between; padding-top: 90px; padding-bottom: 86px; } .top { max-width: 80%; } .act { margin-top: 28px; }\n"+phone+mist+s[b+1:]
io.open('app/app.css','w',encoding='utf-8',newline='\n').write(s)
sub('app/app.css',[
 ("  .in, .focus .in { justify-content: space-between; padding: calc(78px + env(safe-area-inset-top)) 20px 96px; }\n","  .in, .focus .in { padding: calc(78px + env(safe-area-inset-top)) 20px 96px; } .top { max-width: none; }\n"),
 ("  .act { margin-top: 28px; }\n  .do .split","  .do .split"),
])
sub('app/app.js',[
 ("phone = W < 640, hz = 0.34;","phone = W < 640, tall = innerWidth <= 1040, hz = 0.34;      // tall: words on top, picture below, as in app.css"),
 ("line = focus ? H * (1 - hz) : hero * (phone ? 0.62 : 0.70),","line = focus ? H * (1 - hz) : hero * (phone ? 0.62 : tall ? 0.66 : 0.70),"),
 ("words = phone && top ?","words = tall && top ?"),
 ("Math.max(120, words + 64)) / (0.4356 * H), phone ? 0.12 : 0.4, 1);","Math.max(120, words + 64)) / (0.4356 * H), tall ? 0.12 : 0.4, 1);"),
 ("calm: phone ? 2 : 1,","calm: tall ? 2 : 1,"),
 ("    // on a phone the words sit right above the picture,","    // on narrow screens the words sit right above the picture,"),
])
s=io.open('dev/t_read.py',encoding='utf-8').read(); s=s.replace("SKIP(840000)","SKIP(540000)").replace("'twenty minutes in'","'fifteen minutes in'"); io.open('dev/t_read.py','w',encoding='utf-8',newline='\n').write(s)
