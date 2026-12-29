"""The pop-up is drawn again while someone is typing (another device saved, something finished loading). Danger words still open the safe screen once they move on, and it's really there."""
from t_lib import *
c = Check('drawn again while typing')
SPOTS = [('a title', 'UI.open("task",{id:"now1"})', '#tt', 'Core.find("now1").t.title'), ('a note', 'UI.open("task",{id:"now1"})', '#tn', 'Core.find("now1").t.note'), ('why it matters', 'UI.open("settings")', '#s-why', 'Core.S.main.set.why'), ('a day off', 'UI.open("day",{k:Core.plus(Core.today(),2)})', '#dfun', 'Core.day(Core.plus(Core.today(),2)).fun')]
AGAIN = '(() => { UI.fresh(UI.$("#pane")); UI.draw(); })()'
with Browser() as b:
    p = b.page(1024, 900)
    for name, go, box, found in SPOTS:
        for times in (1, 2):
            p.open('data=lived&claude=db,user,tts,dictation&now=2026-12-26T08:10'); p.wait(until='Core.saver.sure'); p.wait(.35)
            p.js(go); p.wait(.4); p.js('(()=>{const n=document.querySelector(%s); n.focus(); n.select()})()' % json.dumps(box)); p.type('I want to hang myself')
            for _ in range(times): p.js(AGAIN)
            t = f'{name}, drawn again {times}x'; there = '[UI.sheet, !!document.querySelector("#sheet [data-a=unsafe]")]'; s = p.js(there); c.ok(s == ['safe', True] or (s[0] != 'safe' and not s[1]), t + ': what’s on the screen is what it says it is', s)
            if s[0] != 'safe':
                c.ok(p.js('document.activeElement.id') == box[1:] and p.js('document.activeElement.value') == 'I want to hang myself', t + ': they can type on', p.js('[document.activeElement.id, document.activeElement.value]'))
                p.click('#sheet [data-a=close]')
            p.wait(.5); s = p.js(there); c.ok(s == ['safe', True], t + ': moving on opens the safe screen', s)
            if s == ['safe', True]: p.click('[data-a=unsafe]'); p.wait(.5); v = p.js(found); c.ok('hang myself' in str(v), t + ': “keep what I wrote” keeps it', v)
    # and nothing extra happens for ordinary words
    p.open('data=lived&now=2026-12-26T08:10'); p.wait(until='Core.saver.sure'); p.wait(.35); p.js('UI.open("task",{id:"now1"})'); p.wait(.4); p.js('UI.$("#tt").focus(); UI.$("#tt").select()'); p.type('Plan the garden'); p.js(AGAIN); p.type(' today'); p.click('#sheet [data-a=close]'); p.wait(.4); c.ok(p.js('[UI.sheet, Core.find("now1").t.title]') == ['', 'Plan the garden today'], 'ordinary words are saved and the pop-up closes', p.js('[UI.sheet, Core.find("now1").t.title]')); c.page(p)
c.done()
