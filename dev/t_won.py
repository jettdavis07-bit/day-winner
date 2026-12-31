"""Won or only showed up? A full sun means the one thing got done, that day, and once it's there it stays."""
import sys; sys.path.append('../../dev'); from t_lib import *
import cdp; _open = cdp.Page.open
def tidy(p, *a, **k):      # what one part of the test left unsaved must not turn up in the next
    if p.js('!!window.Core'): p.saved()
    return _open(p, *a, **k)
cdp.Page.open = tidy
c = Check('won or showed up'); ST = "document.body.dataset.st+'|'+UI.sheet"
def shut(p): p.js('ACT.fnextstep()'); p.wait(.2); p.js('ACT.closeday()'); p.wait(.9); p.at(200, 300); p.wait(1.1)
SMALL = 'Core.find("now2").t.done=Core.now(); Core.drop("now3"); Core.save(true); App.refresh();'
with Browser() as b:
    p = b.page(390, 844, mobile=True)
    for how, left in (('not', ''), ('part', 'drop')):
        p.open('data=lived&now=2026-12-26T20:30&h=' + how, settle=.8); w = p.js('Core.totals().won'); p.js(SMALL + 'ACT.finish()'); p.wait(.3); p.click('[data-a=fhow][data-x=%s]' % how); p.wait(.2)
        if left: p.click('[data-a=fleft][data-x="now1|drop"]'); p.wait(.2)
        shut(p); r = p.js('[Core.level(Core.day()), Core.day().result, Core.totals().won]'); c.ok(r == [1, 'part', w], 'the one thing wasn’t done, so closing the day is not a win: ' + how + ' ' + left, r)
    p.js('ACT.reopen()'); p.wait(.8); c.ok('You won' not in p.text('#hero') and p.js('Core.level(Core.day())') == 1, 'and reopening it doesn’t make it one', p.text('#hero')[:90]); c.ok(p.js('document.querySelectorAll("[data-a=finish]").length') == 1, 'an evening with nothing left on the day can still be finished')
    # its big thing is brought over the next morning
    p.open('data=lived&now=2026-12-26T20:30', settle=.8); p.js(SMALL); p.wait(.5); p.later('2026-12-27T08:00'); p.wait(1.4); p.js('ACT.bring({dataset:{x:"now1"}})'); p.wait(.4); c.ok(p.js('Core.level(Core.day("2026-12-26"))') == 1, 'bringing yesterday’s big thing over doesn’t turn yesterday into a win', p.js('Core.level(Core.day("2026-12-26"))'))
    # moved away at noon, then back, then done
    p.open('data=lived&now=2026-12-26T12:30', settle=.8); p.js(SMALL + 'App.send("now1","2026-12-27")'); p.wait(.6); c.ok('You won' not in p.text('#hero'), 'moving the big thing to tomorrow isn’t winning', p.text('#hero')[:90]); p.click('#toast button'); p.wait(.6); c.ok(p.js('Core.bigOf(Core.day()).id') == 'now1' and not p.js('Core.day().slid'), 'undo puts it back as it was'); p.js('App.complete("now1")'); p.wait(6.2); c.ok('You won' in p.text('#hero'), 'and doing it wins')
    # won, then something else on top
    w = p.js('Core.totals().won'); p.js('ACT.swap()'); p.wait(.5); p.js('UI.$("#pnew").focus()'); p.type('Water the plants'); p.click('#pane .send'); p.wait(.7); c.ok(p.js('[Core.level(Core.day()), Core.totals().won]') == [2, w] and 'Water the plants' in p.text('#hero'), 'another one thing after winning is on the screen, and the full sun stays', [p.js('[Core.level(Core.day()), Core.totals().won]'), p.text('#hero')[:90]]); p.click('#hero [data-a=tick]'); p.wait(1.2); c.ok('You won' in p.text('#hero') and not p.js('document.body.classList.contains("moment")'), 'doing it is quiet, and the page still says they won', p.text('#hero')[:90])
    p.js('ACT.untick({dataset:{x:"now1"}})'); p.wait(.6); c.ok(p.js('Core.level(Core.day())') == 1, 'un-ticking the big one takes the win back', p.js('Core.level(Core.day())'))
    # letting go of something that's done
    p.js('App.complete("now1")'); p.wait(6.2); n = p.js('[Core.suns().length, Core.totals().won]'); p.js('ACT.tdrop({dataset:{x:"now1"}})'); p.wait(.4); c.ok(p.js('[Core.suns().length, Core.totals().won]') == n, 'tidying away a finished thing costs no sun', [n, p.js('[Core.suns().length, Core.totals().won]')])
    # ten past four in the morning
    p.open('data=lived&now=2026-12-27T03:50', settle=.8); p.js('App.start(Core.pick(),25)'); p.wait(.4); p.js('SKIP(20*60000)'); p.wait(1.4); p.click('[data-a=did]'); p.wait(6.3); r = p.js('["2026-12-26","2026-12-27"].map(k=>[Core.level(Core.day(k)),Core.day(k).tasks.length,Core.day(k).blocks.map(b=>b.mins)])'); c.ok(r[0][0] == 2 and r[0][2] == [20] and r[1] == [0, 1, []], 'finished at ten past four, the win and the minutes both belong to the night it began', r); c.ok('Biology' in p.text('#hero'), 'and the new day shows its own one thing', p.text('#hero')[:90])
    c.page(p, 'won')
c.done()
