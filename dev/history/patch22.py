import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/ui.js',[("    box.addEventListener('close', () => { if (cur) close(); });","    box.addEventListener('close', () => { if (cur && !box.open) close(); });      // this arrives late: by then another pop-up may already be open")])
sub('app/scene.js',[
 ("float l=.47-.13*s-.050*lam+.07*(r-.5)+.05*e.x;","float l=.50-.12*s-.62*lam+.08*(r-.5)+.10*e.x;"),
 ("float steep=length(e.yz)*.075+.10*abs(s)+.34*(n2(p*vec2(46.,60.))-.5)+.16*(r-.5);","float steep=length(e.yz)*.62+.05*abs(s)+.30*(n2(p*vec2(40.,58.))-.5)+.14*(r-.5)+.10*smoothstep(.0,-.4,e.x);"),
 ("y-.045*e.x+.05*(r-.5))*(1.-.88*smoothstep(.36,.56,steep));","y-.055*e.x+.03*(r-.5))*(1.-.92*smoothstep(.27,.40,steep));"),
])
