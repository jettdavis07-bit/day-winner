"""From opening the page to the timer running: the morning pop-up, old timers, a page left open overnight, days off, long gaps."""
from t_lib import *
c = Check('mornings')
DAY = 'data=lived&greet=1&now=2026-12-26T08:10'
OLD = '&patch=const s=+at(-1,%s);store.main.timer={kind:"%s",taskId:"%s",title:"Statistics problem set 4",day:dk(-1),target:1200000,lock:"",place:"",t0:s,segs:[],run:s,rung:%s}'
GONE = 'data=lived&greet=1&now=2026-12-26T08:10&patch=const G=%d,all={};for(let n=-24;n<4;n++){const v=store["day-"+dk(n)];if(v)all["day-"+dk(n-G)]=v;delete store["day-"+dk(n)]}for(const v of Object.values(all))for(const t of v.tasks||[])t.due="";Object.assign(store,all)'
pane = 'document.querySelector("#pane").innerText'; hero = 'document.querySelector("#hero").innerText'
with Browser() as b:
    def page(q): p = b.page(390, 844, mobile=True); p.open(q); p.settle('document.body.dataset.st!=="opening"'); return p
    def came(p, s=6): p.settle('UI.sheet==="morning"', s); return p.js('UI.sheet') == 'morning'
    # the button does what it says, and the first move is there to read
    for n in (2, 10):
        p = page(DAY + f'&patch=store["day-"+dk(0)].plan.len={n}'); came(p); p.calm(); p.wait(.6); t = p.js(pane); says = p.js('document.querySelector("#sheet .go").textContent').strip()
        c.ok('Open the prompt and copy the question'.lower() in t.lower(), 'the first move is in the pop-up', t[-160:]); p.click('#sheet .go'); p.settle('Core.S.main.timer'); m = p.js('Core.S.main.timer.target/60000'); c.ok(says == f'Start {n} minutes' and m == n, f'Start {n} starts {n}', [says, m]); c.page(p); p.close()
    # a session or a break from yesterday that was never answered
    p = page(DAY + OLD % (20, 'work', 'd1', 'true')); c.ok(came(p), 'an old session doesn’t keep the greeting away', p.js('UI.sheet')); c.ok('never got saved' in p.js('document.querySelector("#notice").innerText'), 'and it still asks about the old one'); 
    p.calm(); p.wait(.6); p.click('#sheet .go') if came(p, 1) else 0; p.wait(.5); c.ok(p.js('Core.S.main.stray && Core.S.main.stray.title') == 'Statistics problem set 4', 'starting sets the old one aside', p.js('Core.S.main.stray')); c.page(p); p.close()
    p = page(DAY + OLD % (21, 'rest', '', 'false')); came(p); c.ok(p.js('[document.body.dataset.st, UI.sheet]') == ['ready', 'morning'], 'last night’s break is over', p.js('[document.body.dataset.st, UI.sheet]')); c.ok(p.js('MOCK.writes.length') == 0, 'and opening saved nothing', p.js('MOCK.writes')); c.ok(p.js('document.querySelector("#notice").hidden'), 'nothing asks about it')
    if came(p, 1): p.calm(); p.wait(.6); p.click('#sheet .go'); p.wait(.5); c.ok(p.js('[Core.S.main.timer.title, Core.S.main.stray]') == ['Outline the history paper', None], 'and today starts', p.js('[Core.S.main.timer.title, Core.S.main.stray]'))
    c.page(p); p.close()
    # chosen two nights ago, with a day off in between
    p = page(DAY + '&patch=store["day-"+dk(-1)]={off:true,fun:"Nothing"};store["day-"+dk(0)].ready=+at(-2,21)'); t = p.js(hero); c.ok('You chose this on Thursday.' in t, 'it says which night', t[:200]); p.close()
    p = page(DAY); c.ok('You chose this last night.' in p.js(hero), 'and last night when it was'); p.close()
    # forty days away: what was open is still offered
    for n in (10, 40): p = page(GONE % n); t = p.js(hero); c.ok('Nothing’s lost' in t and 'Biology flashcards' in t, f'{n} days away, nothing’s lost', t[60:330]); p.close()
c.done()
