"""Every field of every kind of saved record, set to an odd value, one at a time: does the page still draw, and every pop-up? For looking around, not part of all.sh.
   python dev/x_fuzz.py state=empty             the page only, on an empty day. Also state=closed, state=off, or nothing for an ordinary day. About 7 seconds
   python dev/x_fuzz.py sheets task_open plan    the pop-ups too, for these records only. One at a time for the big ones: a run that takes over 45 seconds is cut off ("set" is)
Prints: record.field > where it broke | the odd values that broke it. "NOTHING ODD" means the script itself is wrong."""
import sys; sys.path.insert(0,'dev'); from t_lib import *
FUZZ = r'''
const all0 = JSON.parse(JSON.stringify(Core.whole())), T = '2026-12-26', Y = '2026-12-25', out = {};
const full = {id:'zz1', title:'Odd one', finish:'f', first:'g', place:'Desk', at:'13:00', mins:30, kind:'make', type:'mover', big:false, done:null, due:'2026-12-28T10:00', note:'n', setup:[], links:['https://a.test/x'], subs:[{id:'s1',text:'step',done:null}], proj:'pp', clar:null, slips:1, whole:'All of it', sorted:0, gone:0};
all0.projects = [{id:'pp', name:'Flat', archived:false, tasks:[Object.assign({}, full, {id:'zp1', title:'In the project'})]}];
all0.parked.push({id:'zl1', text:'Parked task', t:1, until:'', task:Object.assign({}, full, {id:'zl1', title:'Parked task'})});
all0.loops = [{id:'lo1', what:'Loop', when:'soon'}]; all0.reports = all0.reports || [];
all0.days[T].tasks.push(Object.assign({}, full, {id:'zt1'})); all0.days[Y].tasks.push(Object.assign({}, full, {id:'zy1', title:'Done piece', done:5}), Object.assign({}, full, {id:'zy2', title:'Left over'}));
all0.days[T].blocks = [{id:'bz', taskId:'zt1', title:'Odd one', s:DAY_CLOCK()-36e5, e:DAY_CLOCK()-33e5, segs:[[DAY_CLOCK()-36e5, DAY_CLOCK()-33e5]], mins:5, raw:3e5, planned:5, place:'', status:'partly', next:'page 8', proj:'pp', wall:'push', got:'', stands:'', thinking:'', other:'', type:'', broke:false, logged:true}];
all0.days[T].logs = [{id:'lz', t:DAY_CLOCK()-3e5, type:'drift', src:'Phone'}, {id:'lb', t:DAY_CLOCK()-3e5, type:'block', src:'x.com'}]; all0.days[T].rests = [{id:'rz', s:DAY_CLOCK()-3e5, e:DAY_CLOCK()-1e5}]; Object.assign(all0.days[T], {plan:{cue:'coffee', len:5}, fun:'Hike', now:'', nudged:0, up:0, greeted:0, result:'', slid:0});
all0.coach.msgs = [{id:'c1', who:'you', text:'hi', t:1}, {id:'c2', who:'ray', text:'hello', t:2, acts:[{do:'go', mins:5, first:'x', label:'Go'}]}]; all0.coach.about = [{id:'a1', text:'likes tea', t:1}]; all0.coach.helped = {big:{yes:1,no:0,mins:5}};
const spots = {
  'task open': a => a.days[T].tasks.find(t => t.id === 'zt1'), 'task done yesterday': a => a.days[Y].tasks.find(t => t.id === 'zy1'), 'task left over': a => a.days[Y].tasks.find(t => t.id === 'zy2'), 'project': a => a.projects[0], 'project task': a => a.projects[0].tasks[0],
  'step': a => a.days[T].tasks.find(t => t.id === 'zt1').subs[0], 'parked': a => a.parked.find(x => x.id === 'zl1'), 'parked task': a => a.parked.find(x => x.id === 'zl1').task, 'loop': a => a.loops[0], 'block': a => a.days[T].blocks[0], 'log': a => a.days[T].logs[0], 'log2': a => a.days[T].logs[1], 'rest': a => a.days[T].rests[0], 'day': a => a.days[T], 'yesterday': a => a.days[Y], 'plan': a => a.days[T].plan, 'main': a => a, 'set': a => a.set, 'run': a => a.run, 'coach': a => a.coach, 'msg': a => a.coach.msgs[1], 'act': a => a.coach.msgs[1].acts[0], 'about': a => a.coach.about[0] };
const odd = [42, {x: 1}, [7], [null], null, true, 'odd', ''], SH = [['task',{id:'zt1'}],['task',{id:'zp1'}],['day',{k:T}],['day',{k:Y}],['FINISH',{}],['pick',{k:T}],['projects',{}],['project',{id:'pp'}],['suns',{}],['hours',{}],['share',{}],['settings',{}],['report',{}],['remind',{}],['dump',{k:T}],['shrink',{id:'zt1'}],['morning',{k:T, ask:false}],['coach',{}],['walk',{}]];
const put = a => { const m = Object.assign({}, a); Core.load(m); for (const k of Object.keys(Core.S.days)) if (!a.days[k]) delete Core.S.days[k]; };
Core.save = () => {}; const real = console.error; let n = 0;
const go = (name, f) => { try { f(); return ''; } catch (e) { return name + ': ' + String(e && e.stack || e).split('\n').slice(0, 2).join(' ').replace(/file:\S+\/app\//g, '').slice(0, 190); } };
const run = a => { const bad = []; let r = go('load', () => put(a)); if (r) return [r]; r = go('page', () => App.refresh()); if (r) bad.push(r); if (window.SHEETS_TOO) for (const [s, x] of SH) { r = go('pop-up ' + s, () => { if (s === 'FINISH') { const c = Core.S.days[T] && Core.S.days[T].closed; ACT.finish(); } else UI.open(s, JSON.parse(JSON.stringify(x))); }); if (r) bad.push(r); go('', () => UI.close(true)); } return bad; };
if (window.STATE === 'empty') all0.days[T].tasks = all0.days[T].tasks.filter(t => t.id === 'zt1').map(t => Object.assign(t, {gone: 5})); if (window.STATE === 'closed') all0.days[T].closed = 5; if (window.STATE === 'off') { all0.days[T].off = true; all0.days[T].tasks = all0.days[T].tasks.filter(t => t.id === 'zt1'); }
const base = run(JSON.parse(JSON.stringify(all0))); if (base.length) out['NOTHING ODD'] = base;
for (const [name, get] of Object.entries(spots)) for (const f of Object.keys(get(all0) || {})) { if (name === 'main' && /^(days|coach)$/.test(f)) continue; if (window.ONLY && !window.ONLY.includes(name)) continue; for (const v of (window.SHEETS_TOO ? odd.filter((x, i) => i !== 5 && i !== 6) : odd)) { const a = JSON.parse(JSON.stringify(all0)); get(a)[f] = v; n++; for (const x of run(a)) { const k = name + '.' + f + ' > ' + x.replace(/ at .*?\(?([a-z]+\.js:\d+).*/, ' @$1'); (out[k] = out[k] || []).push(JSON.stringify(v)); } } }
return [n, out];'''
with Browser() as b:
    p=b.page(1280,900,reduced=True); p.open('data=lived&nogl=1&now=2026-12-26T08:10'); p.wait(until='Core.saver.sure'); p.wait(.4)
    p.js('window.SHEETS_TOO = %s; window.STATE = "%s"; window.ONLY = %s; 1' % ('true' if 'sheets' in sys.argv else 'false', next((x[6:] for x in sys.argv if x.startswith('state=')), ''), json.dumps([x.replace('_',' ') for x in sys.argv[1:] if x != 'sheets' and not x.startswith('state=')]) if [x for x in sys.argv[1:] if x != 'sheets' and not x.startswith('state=')] else 'null'))
    n, out = p.js('await (async () => {' + FUZZ + '})()'); print(n, 'odd copies,', len(out), 'kinds of trouble')
    for k, v in out.items(): print(' ', k[:260], '|', ' '.join(v)[:110])
    print('page errors', len(p.errors), p.errors[:3])
