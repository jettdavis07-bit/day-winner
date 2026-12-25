import io,re
s=io.open('app/scene.js',encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("LOOK: [0.70, 0.085, 1, -1.3], DROP: [0.62, 8]","LOOK: [0.70, 0.085, 1, -1.2], DROP: [0.62, 8]")
r("      ['mount', { SHAPE: [0.10, 0.30, 0.8, 11.2], LOOK: [0.90, 0.17, 1, 2], PASS: 1.62, FLIP: 1, DROP: [0.05, 2.4] }],\n","      ['mount', { SHAPE: [0.070, 0.36, 1.15, 8.4], LOOK: [0.66, 0.15, 1, -0.5], DROP: [0.50, 8] }],\n")
i=s.index("    { id: 'above'"); j=s.index("    ] },",i)
s=s[:i]+"""    { id: 'above', name: 'Above the Clouds', need: 40, ground: 'cloud', layers: [
      ['mount', { SHAPE: [-0.030, 0.42, 1.0, 24.6], LOOK: [0.84, 0.06, 1, -1.0], DROP: [0.60, 5] }],
      ['mount', { SHAPE: [-0.070, 0.34, 1.3, 8.4], LOOK: [0.64, 0.06, 1, -0.4], DROP: [0.70, 4] }],
"""+s[j:]
io.open('app/scene.js','w',encoding='utf-8',newline='\n').write(s)
