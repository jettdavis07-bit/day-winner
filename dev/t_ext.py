"""A browser extension that pushes its own elements in everywhere, at the start and the end of everything. The app must not notice.

Found on the live page: Grammarly put itself first inside the pop-up, and the coach's answers were drawn into the wrong element.
"""
from t_lib import *

RUDE = '''window.RUDE = () => {
  for (const q of ["body", "#sheet", "#hero", "#stage", "main", ".in", ".wrap", ".card", "#toast", "form", "header"])
    document.querySelectorAll(q).forEach(n => {
      if (n.querySelector(":scope > x-ext")) return;
      const a = document.createElement("x-ext"), b = document.createElement("x-ext");
      a.style.cssText = b.style.cssText = "display:none"; n.prepend(a); n.append(b);
    });
}; RUDE(); setInterval(RUDE, 60); document.addEventListener("focusin", RUDE, true); document.querySelectorAll("x-ext").length'''

c = Check('rude extension')
QUIET = '!document.body.classList.contains("moment")'; BEGUN = QUIET[1:]
with Browser() as b:
    p = b.page(1024, 768)
    p.open('data=lived&now=2026-12-26T08:10', settle=1)
    c.ok(p.js(RUDE) > 8, 'the extension is in')

    p.click('#hero [data-a=stuck]'); p.wait(.8)
    p.js('UI.$("#say").focus()'); p.type('Where do I start?'); p.wait(.3); p.click('#sheet .send')
    p.settle('!!document.querySelector("#sheet .acts .go") && !document.querySelector("#livemsg")')
    t = p.text('#sheet')
    c.ok('Where do I start?' in t and p.js('document.querySelectorAll("#sheet .msg.ray").length') == 1, 'your words and the answer both show', t[:200])
    c.ok(p.js('document.querySelector("#say").dataset.gramm') == 'false', 'the box asks Grammarly to stay out')

    p.click('#sheet .acts .go'); p.wait(1.2)
    c.ok(p.js('document.body.dataset.st') == 'run' and p.js('UI.sheet') == '', 'the button starts the timer', p.js('[document.body.dataset.st, UI.sheet]'))
    p.js('SKIP(Core.S.main.timer.target - Core.elapsed(Core.S.main.timer) + 1500)'); p.wait(until='UI.sheet==="time"'); p.calm().wait(.6)
    c.ok('Keep going' in p.text('#sheet'), 'the bell shows', p.text('#sheet')[:100])
    p.click('#sheet [data-a=tdone]'); p.settle(BEGUN); p.settle(QUIET, 12); p.wait(.6); p.js('UI.close(true)')
    c.ok('won' in p.text('#hero'), 'the win shows', p.text('#hero')[:120])

    p.js('ACT.finish()'); p.wait(.6)
    c.ok(len(p.text('#sheet')) > 60, 'finishing the day shows', p.text('#sheet')[:100])
    p.js('ACT.fnextstep()'); p.wait(.5); p.js('ACT.closeday()'); p.settle(BEGUN); p.settle(QUIET, 14); p.wait(.6)
    c.ok('Tomorrow' in p.text('#hero'), 'the closed day shows', p.text('#hero')[:120])
    c.page(p, 'extension')
c.done()
