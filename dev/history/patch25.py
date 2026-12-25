import io,re
s=io.open('app/scene.js',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("float win=mix(HOME*(1.-.55*smoothstep(.8,1.,LIGHT))*step(dep,.45),","float win=mix(HOME*(1.-.55*smoothstep(.8,1.,LIGHT))*step(dep,.20)*smoothstep(0.,.2,A.b-dep*1.2),")   # tree edges in front of snow are not windows
r("SHAPE: [0.010, 0.36, 1.15, 2.35], LOOK: [0.92, 0.085, 1, 0], DROP: [0.62, 5]","SHAPE: [0.010, 0.36, 1.15, 24.6], LOOK: [0.70, 0.085, 1, -1.3], DROP: [0.62, 8]")
io.open('app/scene.js','w',encoding='utf-8',newline='\n').write(s)
