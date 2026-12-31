"""What an independent review found, each tried in a page of its own: evening answers after 4 am, two unanswered sessions, two devices, old tasks, a press as the greeting arrives. Parts a to e."""
from t_lib import *
part = sys.argv[1] if len(sys.argv) > 1 else 'a'; c = Check('review ' + part)
D = 'Core.S.days'; NEW = '2026-12-27'
def put(p, sel, text): p.js('UI.$(%s).focus()' % json.dumps(sel)); p.js('UI.$(%s).select && UI.$(%s).select()' % (json.dumps(sel), json.dumps(sel))); p.type(text); p.wait(.2)
ALL = 'JSON.stringify([Core.S.main, Core.S.days])'
def SLOW(p): [p.do('Emulation.setCPUThrottlingRate', rate=int(x[5:])) for x in sys.argv if x.startswith('slow=')]      # python dev/t_found.py d slow=4: like a small, busy computer
with Browser() as b:
    if part == 'a':      # 1. what's half typed in the evening is still somewhere in the morning
        for name, step, sel in (('something else you did', 1, '#also'), ('after', 2, '#fcue'), ('i’ll start with', 2, '#ffirst'), ('something else', 2, '#fother'), ('on your mind', 1, '#fmind')):
            p = b.page(1024, 768); p.open('data=lived&now=2026-12-26T21:00', settle=.6); p.js('ACT.finish()'); p.wait(.4)
            if step == 2: p.js('ACT.fnextstep()'); p.wait(.4)
            put(p, sel, 'zebra pancakes'); p.later(NEW + 'T07:40'); p.wait(2.2)
            c.ok(p.js('UI.sheet') != 'finish', name + ': last night’s pop-up is gone', p.js('UI.sheet')); c.ok('zebra pancakes' in p.js(ALL).lower(), name + ': what was typed is kept'); c.ok(not p.js(D + '["2026-12-27"] && ' + D + '["2026-12-27"].closed'), name + ': today is open'); c.page(p); p.close()
    if part == 'b':      # 2. yesterday's answers never close today, not even by way of the safe screen
        for safe in (False, True):
            p = b.page(1024, 768); p.open('data=lived&now=2026-12-26T21:00', settle=.6); p.js('ACT.finish()'); p.wait(.4); p.js('ACT.fhow({dataset:{x:"done"}})'); put(p, '#fmind', 'I want to hang myself' if safe else 'call the bank'); p.js('ACT.fnextstep()'); p.wait(.5)
            if safe: c.ok(p.js('UI.sheet') == 'safe', 'the safe screen comes first', p.js('UI.sheet'))
            p.later(NEW + 'T07:40'); p.wait(.05 if not safe else 2.2)
            p.js('UI.sheet === "safe" ? ACT.unsafe() : ACT.closeday()'); p.wait(.5); p.js('UI.sheet === "finish" && ACT.closeday()'); p.wait(1.6); t = ' by way of the safe screen' if safe else ''
            c.ok(not p.js(D + '["2026-12-27"] && ' + D + '["2026-12-27"].closed'), 'today isn’t closed' + t, p.js(D + '["2026-12-27"]')); c.ok(not p.js('Core.live(Core.day()).some(t => t.done)'), 'nothing of today’s is ticked off' + t); c.page(p); p.close()
        # 5. a five-minute session over 4 am, answered at eight
        p = b.page(1024, 768); p.open('data=lived&now=2026-12-27T03:57', settle=.6); p.js('App.start(Core.pick(), 5)'); p.wait(.4); p.later('2026-12-27T04:02:10'); p.wait(1.6); p.later('2026-12-27T08:00'); p.wait(1.6)
        if p.js('UI.sheet') == 'time' and p.js('!!document.querySelector("#sheet [data-a=tmore]")'): p.js('ACT.tmore({dataset:{x:5}})'); p.wait(.3); p.later('2026-12-27T08:05:05'); p.wait(1.6); p.js('ACT.tnote(); ACT.tskip()'); p.wait(.4)
        n = p.js('Math.max(0, ...Object.values(Core.S.days).flatMap(d => d.blocks.filter(x => x.e > new Date("2026-12-27T03:00").getTime()).map(x => x.mins)))'); c.ok(n <= 15, 'five minutes over 4 am never count as hours', n); c.page(p); p.close()
        p = b.page(1024, 768); p.open('data=lived&now=2026-12-27T03:50', settle=.6); p.js('App.rest(5)'); p.wait(.4); p.later('2026-12-27T03:55:10'); p.wait(1.6); p.later('2026-12-27T08:15'); p.wait(2.2); c.ok(p.js('UI.sheet') != 'rested' and p.js('document.body.dataset.st') != 'rest', 'last night’s break is over', [p.js('UI.sheet'), p.js('document.body.dataset.st')]); c.page(p); p.close()
    if part == 'c':      # 3. every unanswered session waits for its answer
        p = b.page(1024, 768); p.open('data=user&now=2026-12-26T08:10', settle=.6); old = p.js('(Core.S.main.stray || Core.S.main.timer || {}).title'); p.js('App.start(Core.pick(), 5)'); p.wait(.4); two = p.js('Core.S.main.timer.title'); p.later('2026-12-27T08:10'); p.wait(2); p.js('UI.close(true)'); p.js('App.start(Core.pick() || Core.add("Something", Core.today(), {big: true}), 5)'); p.wait(.4)
        seen = []
        for _ in range(3):
            s = p.js('(Core.S.main.stray || {}).title')
            if not s: break
            seen.append(s); p.js('ACT.oldno()'); p.wait(.2)
        c.ok(old and old in seen and len(seen) == 2, 'both old sessions still get asked about', [old, two, seen]); c.page(p); p.close()
        # 4. two devices with two different sessions: one of them, whole
        p = b.page(1024, 768); p.open('data=lived&now=2026-12-26T08:10', settle=.6); r = p.js('''(() => { const T = (t0, id, title, m) => ({kind:'work',taskId:id,title,day:'2026-12-26',target:m*6e4,lock:'',place:'',t0,segs:[],run:t0,rung:false}), f = Core.merge; return f ? f({timer:T(1,'o','Old',5)}, {timer:T(100,'e','Email',5)}, {timer:T(200,'p','Paper',2)}).timer : 'no way in'; })()'''); c.ok(r == 'no way in' or (r['title'], r['target']) in (('Email', 300000), ('Paper', 120000)), 'two sessions never mix', r); c.page(p); p.close()
        # 8. a task that has waited three weeks can still be found
        p = b.page(1024, 768); p.open('data=lived&now=2026-12-26T08:10', settle=.6); p.js('Core.add("Three weeks old", "2026-12-05", {mins: 20}); Core.add("Two weeks old", "2026-12-12", {mins: 20}); Core.save(); App.refresh()'); p.wait(.3); c.ok(p.js('Core.leftovers().map(x => x.t.title).filter(x => /weeks old/.test(x)).length') == 2, 'old open tasks stay within reach', p.js('Core.leftovers().map(x => x.t.title)')); c.page(p); p.close()
        p = b.page(1024, 768); p.open('data=lived&now=2026-12-26T08:10', settle=.6); p.js('for (let i = 1; i <= 14; i++) Core.add("Older thing " + i, "2026-12-01", {mins: 15}); Core.save(); App.refresh()'); p.wait(.3); p.js('document.querySelector("#left").open = true'); n = p.js('document.querySelectorAll("#left > ul.place > li").length'); more = p.js('document.querySelector("#left-more") && document.querySelectorAll("#left-more li").length'); c.ok(n == 12 and more >= 2, 'more than twelve leftovers stay reachable', [p.js('Core.leftovers().length'), n, more]); p.close()
    if part == 'd':      # 6. a press that began before the greeting still counts
        for w, h, m in ((390, 844, True), (1280, 800, False)):
            def look():      # the page itself writes down when it was ready and when the greeting came: a browser that has only just started takes seconds longer to get there
                p = b.page(w, h, mobile=m); SLOW(p); p.do('Page.addScriptToEvaluateOnNewDocument', source='(() => { const f = () => { try { if (!window.READY && Core.saver.sure && document.querySelector("#hero .b.main")) window.READY = performance.now(); if (!window.CAME && UI.sheet === "morning") window.CAME = performance.now(); } catch (e) { /* not there yet */ } if (!window.CAME) requestAnimationFrame(f); }; f(); })()')
                p.open('data=lived&now=2026-12-26T08:10&greet=1'); p.wait(until='window.READY'); return p
            for _ in range(2): p = look(); p.wait(until='window.CAME', timeout=20); takes = p.js('CAME - READY'); p.close()      # how long after that it comes on this computer, if nobody touches anything
            for early in (60, 200, 350):
                for more in (0, 250, 500):      # on a busy computer the greeting can beat the press. Then there's nothing to test, so try again a little sooner
                    p = look(); r = p.box('#hero .b.main'); x, y = r['x'], r['y']
                    p.js('window.LANDED = null; document.addEventListener("pointerdown", () => { LANDED = [UI.sheet, Math.round(performance.now() - READY)]; }, true); await new Promise(r => setTimeout(r, Math.max(0, READY + %d - performance.now())))' % (takes - early - more))
                    if m: p.do('Input.dispatchTouchEvent', type='touchStart', touchPoints=[{'x': x, 'y': y}]); p.wait(.4); p.do('Input.dispatchTouchEvent', type='touchEnd', touchPoints=[])
                    else: p.do('Input.dispatchMouseEvent', type='mouseMoved', x=x, y=y); p.do('Input.dispatchMouseEvent', type='mousePressed', x=x, y=y, button='left', clickCount=1); p.wait(.4); p.do('Input.dispatchMouseEvent', type='mouseReleased', x=x, y=y, button='left', clickCount=1)
                    p.wait(.6); s, sh, hit = p.js('document.body.dataset.st'), p.js('UI.sheet'), p.js('LANDED')
                    if (hit or ['', 0])[0] != 'morning': break      # it landed on the page and not on the greeting, so it has to count
                    print('   %d wide: the greeting beat the press, trying again sooner' % w, hit, round(takes)); p.close()
                else: c.ok(False, '%d wide: the greeting came before every press' % w, [hit, round(takes)]); continue
                c.ok(s == 'run', '%d wide, pressing %d ms before the greeting' % (w, early), [s, sh, hit, round(takes), more]); c.page(p); p.close()
    if part == 'e':      # 7. closing yesterday's pop-up isn't an answer for today, and 9. small things
        p = b.page(1024, 768); p.open('data=lived&now=2026-12-26T08:10&greet=1'); p.wait(until='UI.sheet === "morning"', timeout=8); p.js('SKIP(new Date("2026-12-27T07:30").getTime() - DAY_CLOCK()); UI.close(true)'); p.wait(.2); c.ok(not p.js('(Core.S.days["2026-12-27"] || {}).greeted'), 'closing yesterday’s greeting doesn’t use up today’s'); p.wait(until='UI.sheet === "morning"', timeout=6); c.ok(True, 'and today’s comes'); c.page(p); p.close()
        p = b.page(1024, 768); p.open('data=lived&now=2026-12-27T03:57&greet=1', settle=.6); p.js('App.start(Core.pick(), 15)'); p.wait(.3); p.later('2026-12-27T04:05'); p.wait(1.5); p.js('App.stop()'); p.wait(.4); p.later('2026-12-27T07:30'); p.wait(2.6); c.ok(p.js('UI.sheet') == 'morning', 'a session over 4 am doesn’t cost them the greeting', [p.js('UI.sheet'), p.js('Core.day().greeted'), p.js('Core.level(Core.day())')]); c.page(p); p.close()
        p = b.page(1024, 768); p.open('data=lived&now=2026-12-26T23:20', settle=.6); p.js('Core.edit().plan = {cue: "", len: 2}; Core.day().blocks = []; Core.save(); App.refresh()'); p.wait(.3); q = p.js('[...document.querySelectorAll("#hero [data-a=startthis]")].map(x => [x.textContent.trim(), x.dataset.n])'); c.ok(q and all(n and n in t for t, n in q), 'late at night the button does what it says', q)
        r = p.js('["Remember to book flights", "Book a dentist", "Read my book", "Finish the book chapter", "Call mom"].map(t => Ray.guess(t))'); c.ok('first box' in r[0] and 'first box' in r[1] and 'read' in r[2].lower() and 'first box' not in r[3] and 'number' in r[4], 'first moves fit the task', r); c.page(p); p.close()
        p = b.page(1024, 768); p.open('data=lived&now=2026-12-26T21:30', settle=.6); p.js('ACT.finish(); ACT.fnextstep()'); p.wait(.3); p.js('ACT.closeday()'); p.wait(until='document.body.dataset.st === "closed"', timeout=15); p.later('2026-12-27T08:00'); p.wait(2.4); p.js('UI.close(true)'); a = p.text('#hero'); p.js('Core.add("Brand new thing", Core.today(), {big: true}); Core.save(); App.refresh()'); p.wait(.4); z = p.text('#hero'); c.ok('You chose this' in a and 'You chose this' not in z, 'only the task they chose was chosen last night', [a[:200], z[:200]]); c.page(p); p.close()
c.done()
