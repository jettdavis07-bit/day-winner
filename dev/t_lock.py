"""Soft and hard locks: every way out of a session, and what the page tells the blocker."""
from t_lib import *
c = Check('locks and the blocker')
ON = "document.body.dataset.st + '|' + Core.locked()"
HEAR = 'window.NOTES=[]; document.addEventListener("daywinner:page", e => NOTES.push(JSON.parse(e.detail))); document.dispatchEvent(new CustomEvent("daywinner:blocker",{detail:JSON.stringify({hello:true})}))'
with Browser() as b:
    p = b.page(390, 844, mobile=True)
    p.open('data=lived&now=2026-12-26T08:10', settle=1); p.js(HEAR)
    p.click('[data-a=lens]'); p.wait(.6); p.click('[data-a=lock][data-x=soft]'); p.wait(.5); p.click('.b.main'); p.wait(1)
    c.ok(p.js(ON) == 'run|soft' and not p.js('!!document.querySelector("#hero [data-a=pause]")'), 'a soft lock has no pause', p.js(ON))
    n = p.js('NOTES[NOTES.length-1]'); c.ok(n['on'] and n['lock'] == 'soft' and 'instagram.com' in n['sites'] and 250000 < n['until'] - p.js('Date.now()') <= 300000, 'the blocker hears when it ends', n)
    p.click('[data-a=quit]'); p.wait(.4); c.ok(p.js('UI.sheet') == 'wait' and p.js('UI.$("#pane [data-a=waitgo]").disabled'), 'stopping early opens the wait'); p.js('ACT.waitgo()'); c.ok(p.js(ON) == 'run|soft', 'and it can’t be skipped')
    p.js('SKIP(60000)'); p.wait(1.3); p.click('#pane .ft [data-a=close]'); p.wait(.3); p.click('[data-a=quit]'); p.wait(.5); c.ok(p.text('#pane .mini').startswith(('2:00', '1:5')), 'going back starts the wait over', p.text('#pane .mini'))
    p.js('SKIP(121000)'); p.wait(1.3); p.click('#pane [data-a=waitgo]'); p.wait(.4); c.ok(p.js('UI.sheet') == 'time' and p.js(ON) == 'run|', 'after two minutes they can go', p.js('[UI.sheet, document.body.dataset.st]')); p.click('[data-a=tskip]'); p.wait(.8); c.ok(p.js('Core.day().blocks.map(b=>b.mins)') == [3] and not p.js('NOTES[NOTES.length-1]')['on'], 'the time counts and the sites open again', p.js('[Core.day().blocks.map(b=>b.mins), NOTES[NOTES.length-1]]'))
    # the bell comes during the wait
    p.js('App.start(Core.pick(), 2)'); p.wait(.4); p.js('SKIP(60000)'); p.click('[data-a=quit]'); p.wait(.3); p.js('SKIP(61000)'); p.wait(until='UI.sheet==="time"'); c.ok(p.js('Core.locked()') == '', 'the bell ends the wait and the lock'); c.page(p, 'soft')
    # hard, in a fresh window so nothing carries over
    p.close(); p = b.page(390, 844, mobile=True); p.open('data=lived&now=2026-12-26T08:10', settle=1); p.js(HEAR); p.js('Core.S.main.set.lock="hard"; App.start(Core.pick(), 25)'); p.wait(.8); c.ok('Locked until' in p.text('#hero') and not p.js('!!document.querySelector("#hero [data-a=pause], #hero [data-a=halt], #hero [data-a=quit]")'), 'a hard lock shows when it ends and has no way out', p.text('#hero'))
    for x in ('ACT.pause()', 'ACT.halt()', 'ACT.finish()', 'App.rest(10)', 'App.postpone(Core.pick())', 'App.start(Core.find("now3").t, 5)', 'App.held()', 'ACT.waitgo()'): p.js(x); p.wait(.1); c.ok(p.js(ON + " + '|' + !!Core.S.main.timer.run + '|' + Core.S.main.timer.taskId") == 'run|hard|true|now1', 'still locked after ' + x, p.js(ON))
    p.js('ACT.stuck()'); p.wait(.3); c.ok(p.js('!!Core.S.main.timer.run'), 'talking to Ray keeps the clock going'); p.js('UI.close(); ACT.nosite({dataset:{x:"instagram.com"}})'); c.ok(p.js('Core.S.main.set.sites.includes("instagram.com")'), 'the list can’t be thinned out in the middle')
    p.js('Core.save(true)'); p.saved(); p.open('data=kept&now=2026-12-26T08:15', settle=1); c.ok(p.js(ON) == 'run|hard', 'closing the page doesn’t get out of it', p.js(ON)); p.js(HEAR)
    p.click('[data-a=did]'); p.wait(6.5); c.ok(p.js(ON) == 'run|hard' and p.js('!!Core.find("now1").t.done') and p.js('Core.S.main.timer.taskId') != 'now1' and 19 < p.js('Core.S.main.timer.target/60000') < 20.1, 'finishing early hands the rest of the time to the next task', p.js('[Core.S.main.timer, document.body.dataset.st]'))
    # tries
    p.js('const now=Core.now(); window.TRY={tries:[{id:"a",t:now,site:"instagram.com"},{id:"b",t:now,site:"<img>"},{id:"c",t:now-9*864e5,site:"x.com"}]}; for (let i=0;i<2;i++) document.dispatchEvent(new CustomEvent("daywinner:blocker",{detail:JSON.stringify(TRY)})); document.dispatchEvent(new CustomEvent("daywinner:blocker",{detail:"nonsense"}))'); c.ok(p.js('Core.day().logs.filter(l=>l.type==="block").map(l=>l.src)') == ['instagram.com'] and p.js('NOTES[NOTES.length-1].ack') == ['a', 'b', 'c'], 'each try is written down once, and only real ones', p.js('[Core.day().logs, NOTES[NOTES.length-1]]'))
    p.js('UI.open("safe")'); p.wait(.2); c.ok(p.js('Core.locked()') == '' and p.js('NOTES.filter(n=>"on" in n).pop().lock') == '', 'the safe screen always takes the lock off'); c.page(p, 'hard')
    # which addresses count
    import io; p.js(io.open('blocker/rules.js', encoding='utf-8').read()); r = p.js('''(() => { const n = 1e12, s = Rules.clean({on:true, until:n+9e9, lock:'hard', sites:['X.com','www.reddit.com','claude.ai','not a site',5]}, n), at = u => Rules.siteOf(u, s, n); return [s.sites, s.until - n, ['https://x.com/a','https://mobile.x.com','https://netflix.com','http://old.reddit.com/r/','https://claude.ai/x','chrome://settings','https://x.com.evil.org'].map(at), Rules.siteOf('https://x.com', s, s.until), Rules.clean({on:false,until:n+5,sites:['x.com']}, n), Rules.clean({on:true,until:n-5,sites:['x.com']}, n)]; })()''')
    c.ok(r == [['x.com', 'reddit.com'], 4 * 36e5, ['x.com', 'x.com', '', 'reddit.com', '', '', ''], '', None, None], 'the blocker shuts the right addresses and nothing else', r)
c.done()
