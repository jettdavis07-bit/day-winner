import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/app.js',[
 ("clamp(H * (phone ? 0.8 : W < 1000 ? 0.66 : 0.62), phone ? 520 : 430, H - 40)","clamp(H * (phone ? 0.8 : W < 1000 ? 0.66 : 0.62), phone ? 600 : 430, H - 40)"),
 ("line = focus ? H * (1 - hz) : hero * (phone ? 0.62 : tall ? 0.66 : 0.70), tilt","acts = phone && !focus && $('.act'), line = focus ? H * (1 - hz) : acts ? clamp(acts.offsetTop + 14, hero * 0.48, hero * 0.68) : hero * (phone ? 0.62 : tall ? 0.66 : 0.70), tilt"),
])
