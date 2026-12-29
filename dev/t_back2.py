"""A damaged or hostile copy: it opens, every screen still draws, and nothing in it ever runs."""
from t_lib import *
Q = 'now=2026-12-26T08:10'
import random
c = Check('hostile copy')
EVIL = '"><img src=x onerror="window.PWNED=1"><script>window.PWNED=2</script>'
WALK = r'''window.TOUR = async () => { const bad = [], see = async (n, f) => { try { await f(); await new Promise(r => setTimeout(r, 30)); if (document.querySelector('img[src="x"],#sheet script,#hero script,.ground script')) bad.push(n + ': markup got in: ' + document.querySelector('img[src="x"],#sheet script,#hero script,.ground script').parentNode.outerHTML.slice(0, 160)); const h = [...document.querySelectorAll('a[href]')].find(a => !/^(https?:|tel:|sms:)/.test(a.href)); if (h) bad.push(n + ': link to ' + h.href.slice(0, 60)); } catch (e) { bad.push(n + ': ' + (e && e.stack || e).toString().slice(0, 220)); } };
  const S = Core.S, k = Core.today(); await see('page', () => App.refresh());
  for (const n of ['coach','voice','pick','projects','hours','suns','settings','remind','report0','morning','nudge','dump','walk0','walk1','finish','finish2','finish3','share0']) { UI.close(true); await see(n, () => n === 'report0' ? ACT.report() : n === 'walk0' ? UI.open('walk', {said: []}) : n === 'walk1' ? UI.open('walk', {said: ['a'], id: 'big', n: 1}) : n === 'finish' ? ACT.finish() : n === 'finish2' ? (ACT.finish(), ACT.fnextstep()) : n === 'finish3' ? (ACT.finish(), UI.args.how = 'not', UI.args.each = true, UI.draw()) : n === 'share0' ? null : n === 'hours' ? UI.open('hours', {r: 'all'}) : UI.open(n, {})); }
  for (const p of S.main.projects.slice(0, 4)) { UI.close(true); await see('project', () => UI.open('project', {id: p.id})); }
  for (const q of Object.keys(S.days)) { UI.close(true); await see('day ' + q, () => UI.open('day', {k: q})); for (const t of S.days[q].tasks.slice(0, 3)) { UI.close(true); await see('task ' + q, () => UI.open('task', {id: t.id})); await see('shrink', () => UI.open('shrink', {id: t.id})); } }
  UI.close(true); const t = Core.pick(); if (t) { S.main.timer = null; await see('running', () => App.start(t, 5)); await see('drifting', () => { ACT.drift(); }); await see('stuck', () => ACT.stuck()); await see('bell', () => { UI.close(true); S.main.timer.rung = true; UI.open('time', {}); }); await see('note', () => { ACT.tnote(); }); UI.close(true); S.main.timer.t0 -= 9e7; S.main.timer.run -= 9e7; S.main.timer.day = Core.plus(k, -1); await see('old timer', () => App.refresh()); S.main.timer = null; }
  await see('closed', () => { const d = Core.edit(); d.closed = 1; App.refresh(); }); return bad; };'''
with Browser() as b:
    p = b.page(1024, 768); p.open('data=lived&' + Q, settle=.3); p.wait(until='Core.saver.sure'); p.js('Core.addProject("P"); Core.S.main.projects[0].tasks.push(Core.newTask("In it")); Core.S.main.loops=[{what:"loop",when:"soon"}]; Object.assign(Core.day().tasks[0], {links:[{url:"https://ok.example/",name:"ok"}], subs:[{id:"s1",text:"step",done:null}], slips:3, whole:"All of it", finish:"when done", note:"n"}); Ray.say("ray","hi",{acts:[{do:"start",mins:5,label:"Go",first:"f"},{do:"rest",mins:20}]}); Core.S.coach.about.push({id:"a1",text:"likes tea",t:1}); Core.S.main.set.cal={morn:{id:"x",at:"07:00"}}; Core.edit(Core.plus(Core.today(),-1)).blocks[0].next="open it"; Core.edit(Core.today()).blocks.push({id:"q",taskId:"now1",title:"t",s:Core.now()-9e5,e:Core.now()-6e5,mins:5,next:"go on",segs:[]})')
    good = p.js('Core.whole()'); p.close()
    def leaves(o, path=()):
        if isinstance(o, dict):
            for k, v in o.items(): yield from leaves(v, path + (k,))
        elif isinstance(o, list):
            for i, v in enumerate(o): yield from leaves(v, path + (i,))
        yield path, o
    def put(o, path, v):
        for k in path[:-1]: o = o[k]
        o[path[-1]] = v
    # 1: every text, and every number, turned into markup
    def evil(o, key=''):
        if isinstance(o, dict): return {k: evil(v, k) for k, v in o.items()}
        if isinstance(o, list): return [evil(v, key) for v in o]
        if key in ('t', 's', 'e') and isinstance(o, (int, float)): return 1.8e12 if key == 't' else o
        if key == 'id' and isinstance(o, str): return o + EVIL
        if key == 'taskId' and isinstance(o, str): return o + EVIL
        if key == 'url': return 'javascript:window.PWNED=3'
        return EVIL if isinstance(o, str) or (isinstance(o, (int, float)) and not isinstance(o, bool)) else o
    e = evil(good); e['set']['wake'] = '07:30'; e['set']['wind'] = '19:00'; e['set']['bed'] = '23:00'; e['set']['roll'] = 4; e['days']['2026-12-26']['plan'] = {'cue': EVIL, 'len': EVIL}
    for m in e['coach']['msgs']: m['acts'] = [{'do': 'start', 'mins': EVIL, 'label': EVIL, 'first': EVIL}, {'do': 'rest', 'mins': EVIL}]
    soft = json.loads(json.dumps(e)); soft['set'] = dict(good['set'], me=EVIL, why=EVIL, lines=[EVIL], sites=[EVIL], pName=EVIL, pMail=EVIL)
    for m in soft['coach']['msgs']: m['who'] = 'ray'
    for name, d in [('all of it', e), ('all but the settings', soft)]:
        q = b.page(1024, 768); q.open('data=none&' + Q, settle=.3); q.wait(until='Core.saver.sure'); q.js(WALK); q.js('Core.bringBack(%s); App.refresh()' % json.dumps(d)); r = q.js('await TOUR()'); c.ok(r == [], 'every screen draws, markup stays text: ' + name, r[:6]); q.wait(.4); c.ok(q.js('window.PWNED') is None, 'nothing in it ran: ' + name, q.js('window.PWNED')); c.ok(not [x for x in q.errors if 'ERR_FILE' not in x], 'no page errors: ' + name, q.errors[:3]); q.close()
    # 2: one field at a time, replaced by something of the wrong kind
    random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 5); todo = [x for x, v in leaves(good) if x and x[0] != 'timer' and not (x[0] == 'days' and len(x) < 3)]; seen = set(); picks = []
    for x in todo:
        k = tuple('*' if isinstance(y, int) or (i == 1 and x[0] == 'days') else y for i, y in enumerate(x))
        if k not in seen: seen.add(k); picks.append(x)
    q = b.page(1024, 768); q.open('data=none&' + Q, settle=.3); q.wait(until='Core.saver.sure'); bad = {}; t0 = time.time() if 'time' in globals() else __import__('time').time(); import time as T; n = 0
    q.js('window.HURT = async (all) => { for (const k in Core.S.days) delete Core.S.days[k]; Core.S.main = Core.fill("main", {}); Core.S.coach = Core.fill("coach", {}); try { Core.bringBack(all); App.refresh(); for (const s of ["coach","settings","suns","hours","projects","pick"]) { UI.close(true); UI.open(s, s === "hours" ? {r:"all"} : {}); } ACT.finish(); ACT.fnextstep(); UI.close(true); UI.open("task", {id:"now1"}); UI.close(true); ACT.report(); UI.close(true); App.start(Core.pick(), 5); ACT.drift(); Core.S.main.timer = null; UI.close(true); App.refresh(); Core.notes(); Ray.goodnightPlain(); return ""; } catch (e) { return (e && e.stack || e).toString().replace(/file:.*?app\\//g, "").slice(0, 170); } }')
    random.shuffle(picks)
    for x in picks:
        if T.time() - t0 > 40: break
        for v in random.sample([None, 7, 'text', [], {}, [None], [1, 'a', None], {'a': 1}, True], 3):
            d = json.loads(json.dumps(good)); put(d, x, v); r = q.js('await HURT(%s)' % json.dumps(d)); n += 1
            if r: bad['.'.join(map(str, x)) + ' = ' + json.dumps(v)] = r.split('\n')[0] + ' | ' + ' '.join(r.split('\n')[1:3]).strip()
    print(f'  {n} damaged copies, {len(picks)} kinds of field'); c.ok(not bad, 'one damaged field never stops the page', list(bad.items())[:14])
    for k, v in list(bad.items())[:30]: print('   ', k, '->', v)
c.done()
