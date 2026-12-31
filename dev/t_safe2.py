"""The safe screen, other ways in: Escape, speaking, Claude noticing what the list didn't, and different words in a box that was already cleared."""
from t_lib import *
Q = 'now=2026-12-26T08:10'
c = Check('safe screen, other ways in')
LONG = 'I need to finish my report and then call the office about the thing from last week, my roommate is loud, take 20 minutes, jump on the bus and walk to class. '
with Browser() as b:
    p = b.page(1024, 900); p.open('data=lived&' + Q, settle=.3); p.wait(until='Core.saver.sure && Voice.mic && Ray.live')
    # leaving the box with Escape
    p.js('Core.begin(Core.pick(), 25).lock="hard"; Core.save(); UI.open("task",{id:"now1"})'); p.wait(.4); p.js('UI.$("#tn").focus(); UI.$("#tn").setSelectionRange(9999, 9999)'); p.type('i cant live anymore'); p.key('Escape'); p.wait(.5)
    c.ok(p.js('UI.sheet') == 'safe' and p.js('Core.locked()') == '', 'a note left with Escape opens it, and the lock is off', [p.js('UI.sheet'), p.js('Core.locked()')]); p.shot('safe_note')
    p.click('[data-a=unsafe]'); p.wait(.4); c.ok(p.js('Core.find("now1").t.note') == 'i cant live anymore', 'and the note is still there'); p.js('Core.S.main.timer=null; UI.close(true)')
    # a note cleared once, then something worse in it
    p.js('UI.open("task",{id:"now1"})'); p.wait(.4); p.js('UI.$("#tn").focus(); UI.$("#tn").select()'); p.type('suicide prevention sources'); p.key('Tab'); p.wait(.4); c.ok(p.js('UI.sheet') == 'safe', 'asks about the essay', p.js('UI.sheet')); p.wait(.5); p.click('[data-a=unsafe]'); p.wait(.5)
    p.js('UI.$("#tn").focus(); UI.$("#tn").setSelectionRange(9999, 9999)'); p.type(' and quotes'); p.key('Tab'); p.wait(.4); c.ok(p.js('UI.sheet') == 'task', 'not again while they work on that note', p.js('UI.sheet'))
    p.js('UI.$("#tn").focus(); UI.$("#tn").setSelectionRange(9999, 9999)'); p.type('. i want to die'); p.key('Tab'); p.wait(.4); c.ok(p.js('UI.sheet') == 'safe', 'but other danger words in it do open it', p.js('UI.sheet')); p.js('UI.close(true)'); p.wait(.3)
    # spoken to Ray
    p.js('const d = await claude.use("dictation"); d.start = async () => {}; d.stop = async () => {};')
    p.js('Voice.listen(UI.$("#ask"), said => { UI.$("#ask").value=""; Sheets.talk(said, {spoken:true}); })'); p.js('UI.$("#ask").value = "he’s hitting me again"; await Voice.done()'); p.wait(.4)
    c.ok(p.js('UI.sheet') == 'safe' and p.js('MOCK.said.length') == 0, 'spoken to Ray: opens before anything is sent', [p.js('UI.sheet'), p.js('MOCK.said.length')]); c.ok('hitting' not in p.js('JSON.stringify(Core.S.coach)'), 'and it is not stored'); p.js('UI.close(true)'); p.wait(.3)
    # Claude notices in the brain dump
    p.js('const s = await claude.use("sample"); s.json = async () => ({safe: true});'); p.js('UI.open("dump",{})'); p.wait(.4); p.js('UI.$("#dump").focus()'); p.type('laundry\neverything ends on friday, already gave my things away'); p.click('[data-a=dumpgo]'); p.wait(.9)
    c.ok(p.js('UI.sheet') == 'safe', 'Claude can open it from the brain dump', p.js('UI.sheet')); p.click('[data-a=unsafe]'); p.wait(.5); c.ok(p.js('UI.sheet') == 'dump' and p.js('(UI.args.items||[]).length') == 2, 'and nothing they wrote is lost', p.js('UI.args.items')); p.js('UI.close(true)')
    # Ray's own answer
    q = b.page(390, 844, mobile=True); q.open('data=lived&reply=[[safe]]&' + Q, settle=.3); q.wait(until='Core.saver.sure && Ray.live'); q.js('Core.begin(Core.pick(), 25).lock="hard"; App.refresh(); Sheets.talk("nothing feels real")'); q.wait(until='UI.sheet==="safe"', timeout=6)
    c.ok(q.js('Core.locked()') == '', 'Ray’s own answer opens it and takes the lock off'); q.shot('safe_phone'); c.page(q, 'ray')
    # quick, even on the longest brain dump
    ms = p.js('(()=>{ const t = %s, a = performance.now(); for (let i=0;i<5;i++) Ray.danger(t); return (performance.now()-a)/5; })()' % json.dumps((LONG * 50)[:6000])); c.ok(ms < 30, 'reads 6000 characters in %.1f ms' % ms, ms)
    c.page(p, 'other ways')
c.done()
