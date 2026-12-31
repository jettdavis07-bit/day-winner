"""The safe screen remembers the exact words someone said were fine, box by box, and nothing else: a real warning typed later still opens it, at night too, and coming back from it never stops a session it wasn't about."""
from t_lib import *
c = Check('safe screen, what it remembers')
def put(p, sel, text): p.js('UI.$(%s).focus()' % json.dumps(sel)); p.js('UI.$(%s).select && UI.$(%s).select()' % (json.dumps(sel), json.dumps(sel))); p.type(text); p.wait(.2)
LATER = 'Core.S.main.parked.map(x => x.text)'
def fine(p):      # “I’m safe. Keep what I wrote”, when the safe screen is up
    if p.js('UI.sheet') == 'safe': p.click('[data-a=unsafe]'); p.wait(.6)
with Browser() as b:
    # a false alarm cleared in one box, then a real warning in another
    p = b.page(1024, 900); p.open('data=lived&now=2026-12-26T08:10', settle=.3); p.wait(until='Core.saver.sure')
    c.ok(p.js('Ray.danger("I am going to end it tonight\\nCall Mom")'), 'a new line ends a sentence, as a full stop does')
    p.js('UI.open("task",{id:"now1"})'); p.wait(.4); put(p, '#tn', 'Suicide prevention sources'); p.key('Tab'); p.wait(.5); c.ok(p.js('UI.sheet') == 'safe', 'the note asks once', p.js('UI.sheet')); fine(p)
    put(p, '#tsub', 'I feel suicidal right now'); p.key('Enter'); p.wait(.5); c.ok(p.js('UI.sheet') == 'safe' and not p.js('Core.find("now1").t.subs.length'), 'a real warning in the next box opens it, and isn’t saved first', [p.js('UI.sheet'), p.js('Core.find("now1").t.subs.map(x => x.text)')])
    fine(p); c.ok(p.js('Core.find("now1").t.subs.map(x => x.text)') == ['I feel suicidal right now'], 'and what they wrote is kept when they say so', p.js('Core.find("now1").t.subs.map(x => x.text)'))
    put(p, '#tsub', 'Suicide prevention sources'); p.key('Enter'); p.wait(.5); c.ok(p.js('UI.sheet') == 'task' and p.js('Core.find("now1").t.subs.length') == 2, 'the same words aren’t asked about twice', [p.js('UI.sheet'), p.js('Core.find("now1").t.subs.length')]); c.page(p, 'task'); p.close()
    # the evening's boxes are read one by one: what was cleared stays cleared, and a new box is read
    p = b.page(1024, 900); p.open('data=lived&now=2026-12-26T21:00', settle=.6); p.js('ACT.finish()'); p.wait(.4); put(p, '#fmind', 'Essay on suicide prevention\nCall Mom'); p.js('ACT.fnextstep()'); p.wait(.5); c.ok(p.js('UI.sheet') == 'safe', 'the evening asks about the essay', p.js('UI.sheet')); fine(p)
    put(p, '#fcue', 'tea'); p.js('ACT.closeday()'); p.wait(.4); c.ok(p.js('UI.sheet') != 'safe', 'and not again when the day is closed with another box changed', p.js('UI.sheet')); c.page(p, 'evening'); p.close()
    p = b.page(1024, 900); p.open('data=lived&now=2026-12-26T21:00', settle=.6); p.js('ACT.finish()'); p.wait(.4); put(p, '#fmind', 'Essay on suicide prevention'); p.js('ACT.fnextstep()'); p.wait(.5); fine(p)
    put(p, '#fother', 'I want to kill myself'); p.js('ACT.closeday()'); p.wait(.4); c.ok(p.js('UI.sheet') == 'safe' and not p.js('Core.day().closed'), 'a warning in another box does open it, before the day closes', [p.js('UI.sheet'), p.js('Core.day().closed')]); c.page(p, 'evening 2'); p.close()
    # left open overnight: read as it was typed, not after the full stops are gone
    p = b.page(1024, 900); p.open('data=lived&now=2026-12-26T21:00', settle=.6); p.js('ACT.finish()'); p.wait(.4); put(p, '#fmind', 'I am going to end it tonight.\nCall Mom'); n = p.js('Core.S.main.parked.length'); p.later('2026-12-27T07:40'); p.wait(2.2)
    c.ok(p.js('UI.sheet') == 'safe' and p.js('Core.S.main.parked.length') == n, 'at 4 am a warning opens the safe screen and isn’t put in Later first', [p.js('UI.sheet'), p.js(LATER)]); fine(p)
    c.ok('call mom' in ' '.join(p.js(LATER)).lower() and not p.js('JSON.stringify(Core.whole()).toLowerCase().includes("end it tonight")') and p.js('Core.S.main.parked.length') == n + 1, 'the safe line is kept, and the warning is not stored', p.js(LATER)); c.page(p, 'overnight'); p.close()
    # the one thing was moved away on another device: the way back in they typed isn't lost with it
    p = b.page(1024, 900); p.open('data=lived&now=2026-12-26T21:00', settle=.6); p.js('ACT.finish(); ACT.fhow({dataset:{x:"part"}})'); p.wait(.4); put(p, '#fnext', 'Zebra outline, second heading'); p.js('Core.move("now1", Core.plus(Core.today(), 3)); Core.save()'); p.later('2026-12-27T07:40'); p.wait(2.2)
    c.ok('zebra outline' in p.js('JSON.stringify([Core.S.main, Core.S.days])').lower(), 'a next move typed for a task that has since moved is still somewhere', p.js(LATER)); c.page(p, 'moved'); p.close()
    # the safe screen was about session A. Another device stopped A and started a locked B meanwhile
    p = b.page(1024, 900); p.open('data=lived&now=2026-12-26T08:10', settle=.6); p.js('App.start(Core.pick(), 25)'); p.wait(.4); p.js('SKIP(120000)'); p.js('ACT.halt()'); p.wait(.4); put(p, '#tnext', 'Suicide prevention sources, page 3'); p.click('[data-a=tstop]'); p.wait(.5); c.ok(p.js('UI.sheet') == 'safe', 'the stop note asks', p.js('UI.sheet'))
    t0 = p.js('(() => { const A = Core.S.main.timer, a = A.t0; Core.end({ of: A }); SKIP(60000); const B = Core.begin(Core.find("now2").t, 25); B.lock = "hard"; Core.save(); UI.draw(); return [a, B.t0]; })()'); p.wait(.3)
    c.ok(p.js('Core.locked()') == 'hard', 'the safe screen drawn again leaves the new session’s lock alone', p.js('Core.locked()')); fine(p); T = p.js('Core.S.main.timer')
    c.ok(T and T['t0'] == t0[1] and T['lock'] == 'hard' and T['run'], 'coming back leaves the other session running and locked', T); bl = p.js('Core.day().blocks.map(x => [x.s, x.next, x.title])')
    c.ok([x for x in bl if x[0] == t0[0] and 'page 3' in x[1]] and not [x for x in bl if x[0] == t0[1]] and p.js('UI.sheet') == '', 'and the note is with the session it was about', [bl, p.js('UI.sheet')]); c.page(p, 'two sessions'); p.close()
c.done()
