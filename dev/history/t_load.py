import sys; sys.path.insert(0, 'dev'); from cdp import Browser
with Browser() as b:
    for w, h, m, d in ((1440, 900, False, 1), (390, 844, True, 3)):
        p = b.page(w, h, m, d); p.open('data=user&now=2026-12-24T23:05'); p.wait(6)
        print(w, p.js('({marks: MARKS, cost: SCENE.cost(), gpu: SCENE.gpu, cv: [document.querySelector("#scene").width, document.querySelector("#scene").height], T: SCENE.state.T})'), p.errors)
        p.shot(f'load{w}')
