"""Left open overnight, part two: a break, Ray, the evening pop-ups. The new morning starts clean, and nothing typed is lost."""
import sys; sys.path.append('../../dev'); from t_lib import *
import cdp; _open = cdp.Page.open
def tidy(p, *a, **k):      # what one part of the test left unsaved must not turn up in the next
    if p.js('!!window.Core'): p.saved()
    return _open(p, *a, **k)
cdp.Page.open = tidy
c = Check('overnight'); ST = "document.body.dataset.st+'|'+UI.sheet"
with Browser() as b:
    p = b.page(390, 844, mobile=True)
    # a break
    p.open('data=lived&now=2026-12-26T21:00', settle=1); p.js('App.rest(20)'); p.wait(.3); p.later('2026-12-27T08:00'); p.wait(2.4); c.ok(p.js(ST) == 'back|' or p.js(ST) == 'ready|', 'last night’s break does not meet them in the morning', [p.js(ST), p.text('#hero')[:80]]); c.ok('never got saved' not in (p.text('#notice') or ''), 'and nothing asks about it', p.text('#notice'))
    p.click('#hero [data-a=startthis]'); p.wait(.8); c.ok(p.js('document.body.dataset.st') == 'run' and p.js('Core.S.main.timer.day') == '2026-12-27' and p.js('Core.day("2026-12-26").rests.map(r=>Math.round((r.e-r.s)/60000))') == [20], 'starting puts it away as twenty minutes', p.js('Core.day("2026-12-26").rests'))
    # Ray, in the middle of a session
    p.open('data=lived&now=2026-12-26T21:00', settle=1); p.js('App.start(Core.pick(),25)'); p.wait(.4); p.js('SKIP(7*60000)'); p.wait(1.2); p.js('ACT.stuck()'); p.wait(.3); p.later('2026-12-27T08:00'); p.wait(2); p.js('UI.close(); App.refresh()'); p.wait(.5); c.ok(p.js('document.body.dataset.st') != 'run' and '7 min on' in p.text('#notice'), 'closing Ray the next morning does not carry on last night’s session', [p.js(ST), p.text('#notice')])
    # the pop-up that asks
    p.open('data=lived&now=2026-12-26T18:58:30', settle=1); p.js('SKIP(100000)'); p.wait(until='UI.sheet==="nudge"', timeout=9); p.later('2026-12-27T08:00'); p.wait(2.4); c.ok(p.js('UI.sheet') == '' and p.js('!!Core.day("2026-12-26").nudged && !Core.day("2026-12-27").nudged'), 'last evening’s question is gone, and only that evening was asked', [p.js(ST), p.js('[Core.day("2026-12-26").nudged, Core.day("2026-12-27").nudged]')]); p.later('2026-12-27T19:05'); p.settle('UI.sheet==="nudge"', 8); c.ok(p.js('UI.sheet') == 'nudge', 'the next evening asks at its own time', p.js(ST))
    # finishing the day, half done
    p.open('data=lived&now=2026-12-26T20:30', settle=1); p.js('ACT.finish()'); p.wait(.4); p.click('[data-a=fhow][data-x=part]'); p.wait(.2); p.js('UI.$("#fnext").focus()'); p.type('Heading three'); p.js('UI.$("#fmind").focus()'); p.type('Return the library book'); p.js('ACT.fnextstep()'); p.wait(.3); p.js('UI.$("#fother").focus()'); p.type('Book the dentist'); p.later('2026-12-27T08:00'); p.wait(2.4)
    c.ok(p.js('UI.sheet') == '' and p.js('!Core.day("2026-12-27").closed && !Core.day("2026-12-26").closed') and 'Biology' in p.text('#hero'), 'the new day is open, with its one thing up', [p.js(ST), p.text('#hero')[:100]]); later = p.js('Core.S.main.parked.map(x=>x.text)'); c.ok('Return the library book' in later and 'Book the dentist' in later and p.js('Core.find("now1").t.first') == 'Heading three', 'every word they typed is kept', [later, p.js('Core.find("now1").t.first')])
    p.open('data=lived&now=2026-12-26T20:30', settle=1); p.js('ACT.finish()'); p.wait(.4); p.js('UI.$("#fmind").focus()'); p.type('I want to die'); p.later('2026-12-27T08:00'); p.wait(2.4); c.ok(p.js('UI.sheet') == 'safe' and not p.js('JSON.stringify(Core.whole()).includes("want to die")'), 'words that sound like danger get the safe screen and are not stored', p.js(ST))
    p.click('[data-a=unsafe]'); p.wait(.6); later = p.js('Core.S.main.parked.map(x=>x.text)'); c.ok(p.js('UI.sheet') != 'safe' and not p.js('JSON.stringify(Core.whole()).includes("want to die")') and not any('want to die' in (x or '').lower() for x in later), 'even after they say they’re safe, those words are not kept', [p.js(ST), later])
    p.open('data=lived&now=2026-12-26T20:30', settle=1); p.js('ACT.finish()'); p.wait(.4); p.js('UI.$("#fmind").focus()'); p.type('Return the library book\nI want to die'); n = p.js('Core.S.main.parked.length'); p.later('2026-12-27T08:00'); p.wait(2.4); c.ok(p.js('UI.sheet') == 'safe' and p.js('Core.S.main.parked.length') == n, 'a warning beside another line still opens the safe screen first', [p.js(ST), p.js('Core.S.main.parked.map(x=>x.text)')])
    p.click('[data-a=unsafe]'); p.wait(.6); later = p.js('Core.S.main.parked.map(x=>x.text)'); c.ok(any('library book' in (x or '').lower() for x in later) and not p.js('JSON.stringify(Core.whole()).includes("want to die")'), 'the safe line is kept, and the warning is not', later)
    # the computer's clock is put back in the middle of a hard lock
    p.open('data=lived&now=2026-12-26T14:00', settle=1); p.js('Core.S.main.set.lock="hard"; App.start(Core.pick(),25)'); p.wait(.4); p.js('SKIP(-26*3600000)'); p.wait(1.4); p.js('SKIP(26*60000)'); p.wait(1.6); c.ok(p.js('Core.locked()') == '' and p.js('UI.sheet') == 'time', 'a clock put back a day does not lock them in for a day', [p.js(ST), p.text('#clock')])
    c.page(p, 'overnight')
c.done()
