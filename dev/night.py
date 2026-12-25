"""Pictures of the closed-day screen: finish a day with a few finished tasks. python dev/night.py name WxH date"""
from t_lib import *
name, size, date = sys.argv[1], [int(x) for x in sys.argv[2].split('x')], sys.argv[3]; place = sys.argv[4] if len(sys.argv) > 4 else ''
with Browser() as b:
    p = b.page(*size); p.open('data=lived&now=%sT21:40' % date, settle=1.1)
    if place: p.js('Core.S.main.set.place="%s"; App.refresh()' % place); p.wait(1)
    p.js('Core.day().tasks.slice(0,4).forEach(t=>{ if(!t.done) App.complete(t.id) })'); p.wait(6); p.js('UI.close()'); p.js('ACT.finish()'); p.wait(.4); p.js('ACT.fnextstep()'); p.wait(.4); p.js('ACT.closeday()'); p.wait(9); p.shot(name); print(p.text('#hero')[:300], p.js('scrollY'), p.errors[:2])
