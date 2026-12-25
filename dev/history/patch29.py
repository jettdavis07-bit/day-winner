import io
s=io.open('app/scene.js',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
r("SHAPE: [0.010, 0.36, 1.15, 24.6], LOOK: [0.70, 0.085, 1, -1.2], DROP: [0.62, 8]","SHAPE: [0.010, 0.36, 1.15, 3.1], LOOK: [0.70, 0.085, 1, -0.5], DROP: [0.62, 8]")
r("SHAPE: [0.070, 0.36, 1.15, 8.4], LOOK: [0.66, 0.15, 1, -0.5], DROP: [0.50, 8]","SHAPE: [0.070, 0.36, 1.15, 52.1], LOOK: [0.66, 0.15, 1, -0.7], DROP: [0.50, 8]")
r("SHAPE: [-0.030, 0.42, 1.0, 24.6], LOOK: [0.84, 0.06, 1, -1.0], DROP: [0.60, 5]","SHAPE: [-0.030, 0.44, 1.0, 57.7], LOOK: [0.84, 0.06, 1, -0.6], DROP: [0.60, 5]")
r("SHAPE: [-0.070, 0.34, 1.3, 8.4], LOOK: [0.64, 0.06, 1, -0.4], DROP: [0.70, 4]","SHAPE: [-0.070, 0.34, 1.3, 30.7], LOOK: [0.64, 0.06, 1, -0.6], DROP: [0.70, 4]")
io.open('app/scene.js','w',encoding='utf-8',newline='\n').write(s)
