"""Left open for hours or overnight: the bell, a break, a talk with Ray and the evening pop-up. Nothing counts hours nobody worked, and nothing touches the wrong day."""
import sys; sys.path.append('../../dev'); from t_lib import *
import cdp; _open = cdp.Page.open
def tidy(p, *a, **k):      # what one part of the test left unsaved must not turn up in the next
    if p.js('!!window.Core'): p.saved()
    return _open(p, *a, **k)
cdp.Page.open = tidy
c = Check('left open'); ST = "document.body.dataset.st+'|'+UI.sheet"
def bell(p, at, m=5):
    p.open('data=lived&now=' + at, settle=1); p.js('App.start(Core.pick(), %d)' % m); p.wait(.4); p.js('SKIP(%d)' % (m * 60000 + 1000)); p.wait(until='UI.sheet==="time"'); p.calm().wait(.7)
with Browser() as b:
    p = b.page(390, 844, mobile=True)
    # a break that's over can be left there, whichever way it's closed
    for how in ('link', 'X', 'Escape'):
        p.open('data=lived&now=2026-12-26T15:00&how=' + how, settle=.8); p.js('App.rest(5)'); p.wait(.3); p.js('SKIP(301000)'); p.wait(until='UI.sheet==="rested"'); p.calm().wait(.7)
        p.key('Escape') if how == 'Escape' else p.click('#pane .ft [data-a=close]' if how == 'link' else '#pane .hd [data-a=close]'); p.wait(1.5); c.ok(p.js(ST) == 'ready|' and p.js('Core.day().rests.length') == 1, 'a finished break can be left: ' + how, [p.js(ST), p.js('Core.day().rests')])
    p.open('data=lived&now=2026-12-26T15:00', settle=.8); p.js('App.rest(5)'); p.wait(.3); p.js('SKIP(301000)'); p.wait(until='UI.sheet==="rested"'); p.calm().wait(.7); p.click('[data-a=restmore]'); p.wait(1.4); c.ok(p.js(ST) == 'rest|' and p.text('#clock').startswith('5'), 'five more minutes off still works', [p.js(ST), p.text('#clock')])
    # the bell's pop-up, answered hours later
    bell(p, '2026-12-26T14:00'); p.js('SKIP(150*60000)'); p.wait(1.6); c.ok('Were you still at it' in p.text('#sheet'), 'hours after the bell the open pop-up asks', p.text('#sheet')[:90]); p.calm().wait(.7); p.click('[data-a=tcount][data-x="5"]'); p.wait(.4); c.ok('2 h' not in p.text('#sheet'), 'and then shows what was counted', p.text('#sheet')[:90]); p.click('[data-a=tnote]'); p.wait(.4); p.click('[data-a=tskip]'); p.wait(.6); c.ok(p.js('Core.day().blocks.map(b=>b.mins)') == [5], 'five minutes, not two and a half hours', p.js('Core.day().blocks.map(b=>b.mins)'))
    # the bell's pop-up, overnight
    bell(p, '2026-12-26T21:00'); p.later('2026-12-27T08:00'); p.wait(2.4); c.ok(p.js('UI.sheet') == '' and '5 min on' in p.text('#notice'), 'the next morning the page is free and asks quietly', [p.js(ST), p.text('#notice')]); p.click('[data-a=oldyes]'); p.wait(.6); c.ok(p.js('[Core.day("2026-12-26").blocks.map(b=>b.mins), Core.day("2026-12-27").blocks.length]') == [[5], 0], 'yes counts five, on the day it happened', p.js('Core.day("2026-12-26").blocks.map(b=>b.mins)'))
    # "leave yourself a way back in", overnight, half typed
    bell(p, '2026-12-26T21:00'); p.click('[data-a=tnote]'); p.wait(.4); p.js('UI.$("#tnext").focus()'); p.type('Heading three'); p.later('2026-12-27T08:00'); p.wait(2.4); c.ok(p.js('UI.sheet') == '' and p.js('Core.day("2026-12-26").blocks.map(b=>[b.mins,b.next])') == [[5, 'Heading three']], 'they had already stopped: it is saved with their note', [p.js(ST), p.js('Core.day("2026-12-26").blocks.map(b=>[b.mins,b.next])')])
    # opened "Finish the day", then closed it: that's an answer for tonight
    p.open('data=lived&now=2026-12-26T19:30', settle=1); p.click('#hero [data-a=finish]'); p.wait(.4); p.click('#sheet .hd [data-a=close]'); p.wait(.4); p.js('SKIP(61000)'); p.wait(5.5); c.ok(p.js('UI.sheet') == '', 'closing it isn’t followed by the same question', p.js(ST)); p.later('2026-12-26T22:45'); p.settle('UI.sheet==="nudge"', 5); c.ok(p.js('UI.sheet') == 'nudge', 'near bedtime it still asks once more', p.js(ST))
    c.page(p, 'left open')
c.done()
