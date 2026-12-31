"""Pressing the page's own Start just as the morning pop-up arrives: it starts, or nothing happens and the pop-up's Start works."""
from t_lib import *
import time
c = Check('pressing as it arrives'); seen = {}
with Browser() as b:
    for w, h in ((390, 844), (1280, 800)):
        p = b.page(w, h, mobile=w < 700)
        # The page brings a session back if it's left before the session is saved, as it should. So each round saves first, or the next one opens on the last one's session.
        for wait in (0, .15, .3, .45, .6, .75, .9, 1.1, 1.4):
            if p.js('!!window.Core'): p.saved()
            p.open('data=lived&greet=1&now=2026-12-26T08:10'); p.wait(until='document.body.dataset.st==="ready"'); r = p.js('(()=>{const r=document.querySelector(".b.main").getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()'); time.sleep(wait); p.at(*r); time.sleep(.35); s = p.js('[document.body.dataset.st, UI.sheet, performance.now()|0]')
            if s[0] != 'run': p.settle('UI.sheet==="morning"||document.body.dataset.st==="run"', 3); s = p.js('[document.body.dataset.st, UI.sheet]')
            kind = 'started' if s[0] == 'run' else 'pop-up' if s[1] == 'morning' else 'closed'; seen.setdefault(w, []).append((wait, kind))
            if kind == 'pop-up': p.calm(); p.wait(.6); p.click('#sheet .go'); p.wait(.3)
            elif kind == 'closed': p.wait(.5); p.click('.b.main'); p.wait(.3)
            c.ok(p.js('document.body.dataset.st') == 'run', f'{w} {wait}: working after at most one more press', s); c.page(p)
        p.close()
    print(seen)
    # the words about when it was chosen
    p = b.page(390, 844, mobile=True); p.open('data=lived&now=2026-12-26T08:10&patch=store["day-"+dk(0)].ready=+at(-1,13)'); p.wait(until='document.body.dataset.st==="ready"'); c.ok('You chose this yesterday.' in p.js('document.querySelector("#hero").innerText'), 'chosen at one in the afternoon', p.js('document.querySelector("#hero").innerText')[:160])
    # the shape of the owner's own days: an old unanswered timer
    p.open('data=user&greet=1&now=2026-12-27T08:10'); p.settle('UI.sheet==="morning"', 6); p.calm(); p.wait(.8); p.shot('user1'); c.ok(p.js('UI.sheet') == 'morning', 'greeted with an old timer around'); p.click('#sheet [data-a=close].soft'); p.wait(1); p.shot('user2'); p.close(); b.montage('userm', ['user1', 'user2'], .6)
c.done()
