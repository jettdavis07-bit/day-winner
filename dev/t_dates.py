"""Dates and times typed on a keyboard, the reminder file, the report's sentences, and the shared picture without its font."""
from t_lib import *
c = Check('dates, reminder and report'); O = 'data=lived&now=2026-12-26T08:10'
def keys(p, text, gap):
    for ch in text: e = dict(key=ch, code=('Digit' if ch.isdigit() else 'Key') + ch.upper(), windowsVirtualKeyCode=ord(ch.upper())); p.do('Input.dispatchKeyEvent', type='keyDown', text=ch, **e); p.do('Input.dispatchKeyEvent', type='keyUp', **e); p.wait(gap)
with Browser() as b:
    p = b.page(1280, 800); p.open(O, settle=.3)
    # picking a day from the keyboard. The year goes in one digit at a time
    p.js('UI.open("task",{id:"now2"})'); p.wait(.3); p.js('document.querySelector("#tday").focus()'); keys(p, '01052027', .06); p.wait(.3); c.ok(p.js('Core.find("now2").k') == '2027-01-05' and 'Moved to Tue, Jan 5' in p.text('#toast'), 'a typed day is the day it goes to', [p.js('Core.find("now2").k'), p.text('#toast')])
    p.js('UI.close(true); document.querySelector("#planday").focus()'); keys(p, '01052027', .06); p.wait(.3); c.ok(p.js('UI.sheet==="day" && UI.args.k') == '2027-01-05', 'planning a day the same way opens that day', p.js('UI.args && UI.args.k'))
    # at the speed people type, while every change is being saved
    p.open(O, settle=.3); p.js('UI.open("task",{id:"now2"})'); p.wait(.3); p.js('document.querySelector("#tdue").focus()'); keys(p, '01052027', .75); c.ok(p.js('Core.find("now2").t.due') == '2027-01-05T23:59', 'a due date typed slowly', p.js('Core.find("now2").t.due'))
    p.js('document.querySelector("#ta").focus()'); keys(p, '0945a', .75); c.ok(p.js('Core.find("now2").t.at') == '09:45', 'and a time', p.js('Core.find("now2").t.at'))
    p.js('UI.open("settings")'); p.wait(.3); p.js('document.querySelector("#s-wake").focus()'); keys(p, '0645a', .75); c.ok(p.js('Core.S.main.set.wake') == '06:45', 'and when they get up', p.js('Core.S.main.set.wake'))
    p.js('UI.open("task",{id:"now2"})'); p.wait(.3); p.js('document.querySelector("#tn").focus()'); p.type('A long line about the paper. ' * 15); p.js('document.querySelector("#tn").scrollTop = 9999'); at = p.js('document.querySelector("#tn").scrollTop'); p.saved(); p.wait(.4); c.ok(at > 50 and p.js('document.querySelector("#tn").scrollTop') == at, 'a long note stays where they are writing', [at, p.js('document.querySelector("#tn").scrollTop')])
    p.saved(); p.wait(.2); c.ok(p.js('MOCK.store.main.set.wake') == '06:45', 'and that is what is saved')
    # the reminder file starts the next time that hour comes round
    for now, at, eve, want in (('2026-12-26T08:10', '19:00', 1, '20261226T190000'), ('2026-12-26T08:10', '07:30', 0, '20261227T073000'), ('2026-12-26T22:30', '00:15', 1, '20261227T001500'), ('2026-12-27T01:00', '00:30', 1, '20261228T003000'), ('2026-12-27T01:00', '23:00', 1, '20261227T230000'), ('2026-12-31T23:50', '00:15', 1, '20270101T001500')):
        p.open(f'data=lived&now={now}&claude=db,user,downloads', settle=.1); p.js(f'App.reminder({"true" if eve else "false"},"{at}")'); p.wait(.1); f = p.js('MOCK.files[0].data'); c.ok(f'DTSTART:{want}\r\n' in f, f'set at {now[11:]} for {at}', [x for x in f.split('\r\n') if x.startswith('DTSTART')])
    # the report
    p.open(O); p.wait(until='!!Core.find("nx1")'); p.js('Core.find("now1").t.title="Call the bank."; Core.find("nx1").t.title="Pick a topic?"; ACT.report()'); p.wait(.2); t = p.js('UI.args.text'); c.ok('Call the bank. Not finished yet.' in t and t.endswith('Pick a topic?'), 'no doubled full stops', t)
    r = p.js('''(() => { const a=UI.args, el=document.querySelector("#pane [data-a=mailgo]"), out=[]; for (let i=0;i<4;i++) { a.text="x".repeat(i)+"Good day \\u{1F600}".repeat(400); el.href="https://mail.google.com/mail/"; try { ACT.mailgo(el); } catch (e) { out.push(e.message); continue; } const u=new URL(el.href).searchParams.get("body"); out.push(u && a.text.startsWith(u) && el.href.length < 6300 ? "ok" : "bad"); } return out; })()'''); c.ok(r == ['ok'] * 4, 'a long report with emoji still reaches Gmail', r); c.page(p, 'report')
    # the blocker hears about a new site at once, saved or not
    p.open('data=lived&now=2026-12-26T08:10&claude=off', settle=.2); p.js('window.NOTES=[]; document.addEventListener("daywinner:page", e => NOTES.push(JSON.parse(e.detail))); App.start(Core.add("X", Core.today(), {big:true}), 25); ACT.settings()'); p.wait(.4); p.js('document.querySelector("#s-site").focus()'); p.type('example.com'); p.key('Enter'); p.wait(.3); c.ok(p.js('NOTES[NOTES.length-1].sites.includes("example.com")'), 'a site added in a session is shut at once'); p.js('ACT.nosite({dataset:{x:"example.com"}})'); c.ok(not p.js('NOTES[NOTES.length-1].sites.includes("example.com")'), 'and opened when it is taken off')
    # the picture, when the font file can't be reached
    p.close(); p = b.page(1280, 800); p.do('Network.enable'); p.do('Network.setBlockedURLs', urls=['*fonts.gstatic.com*']); p.open(O); p.wait(until='!!Core.find("now1") && !!App.view()'); p.js('ACT.share()'); p.settle('!!UI.args.url', 5); c.ok(p.js('!!UI.args.url'), 'the picture comes without the font too', p.text('#card-pic')); p.wait(.3); p.shot('t_dates_share')
c.done()
