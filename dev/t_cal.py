"""The daily reminder goes straight into the calendar: one press, one event, and every way it can go wrong says what to do."""
from t_lib import *
c = Check('reminder in the calendar'); CAL = 'Object.values(MOCK.cal)'
OPEN = 'data=lived&now=2026-12-26T08:10&'
def sheet(p, q=''): p.open(OPEN + q, settle=1); p.js('ACT.remind()'); p.wait(until='!!document.querySelector("#sheet [data-a=remcal]")'); p.wait(.6)
def press(p, a): p.click('#sheet [data-a=%s]' % a); p.wait(until='!/One moment/.test(document.querySelector("#sheet").innerText)'); p.wait(.3)
with Browser() as b:
    p = b.page(390, 844); sheet(p); c.ok(not p.js('!!document.querySelector("#sheet [data-a=remfile]")'), 'no file in sight when the calendar can be reached')
    p.js('document.querySelector("#sheet [data-a=remcal]").click(); ACT.remcal(); ACT.remcal()'); p.wait(until='!/One moment/.test(document.querySelector("#sheet").innerText)'); p.wait(.3); e = p.js(CAL)
    c.ok(len(e) == 1, 'three quick presses make one event', len(e)); e = e[0]
    c.ok(e['startTime'] == '2026-12-27T07:30:00' and e['endTime'] == '2026-12-27T07:40:00', '7:30 has gone by today, so it starts tomorrow', e)
    c.ok(e['recurrenceData'] == ['RRULE:FREQ=DAILY'] and e['overrideReminders'] == [{'method': 'popup', 'minutes': 0}] and 'claude.ai' in e['description'], 'every day, with an alert and the link', e)
    c.ok('every day at 7:30' in p.text('#sheet') and p.js('Core.S.main.set.cal.morn.id') == 'ev1', 'it says so and remembers it', p.text('#sheet'))
    p.js('UI.args.at="09:15"'); press(p, 'remcal'); e = p.js(CAL); c.ok(len(e) == 1 and e[0]['startTime'] == '2026-12-26T09:15:00', 'a new time replaces the old one, today if it is still ahead', e)
    p.click('#sheet [data-a=remwhen][data-x=eve]'); p.wait(.6); press(p, 'remcal'); c.ok(len(p.js(CAL)) == 2, 'morning and evening live side by side')
    p.wait(1); press(p, 'remoff'); e = p.js(CAL); c.ok(len(e) == 1 and e[0]['summary'] == 'Bring the sun up' and not p.js('App.inCal("eve")'), 'taking the evening off leaves the morning', e)
    p.js('UI.args.when="morn"; MOCK.cal={}; UI.draw()'); p.wait(.6); press(p, 'remoff'); c.ok(not p.js('App.inCal("morn")'), 'deleted by hand in the calendar: it lets go', p.text('#sheet'))
    p.wait(1); c.ok(p.js('MOCK.store.main.set.cal') == {k: {'id': '', 'at': ''} for k in ('morn', 'eve')}, 'and that is saved', p.js('MOCK.store.main.set.cal')); c.page(p, 'calendar')
    for code, says in (('server_not_connected', 'Settings, Connectors'), ('needs_reauth', 'Settings, Connectors'), ('approval_required', 'choose Allow'), ('blocked_by_policy', 'be reached from here'), ('upstream_error', 'before you try again'), ('server_unavailable', 'before you try again')):
        sheet(p, 'calfail=' + code); press(p, 'remcal'); t = p.text('#sheet'); c.ok(says in t and p.js('!!document.querySelector("#sheet [data-a=remfile]")') and not p.js('!!Core.S.main.set.cal'), code + ' says what to do and offers the file', t)
    sheet(p); press(p, 'remcal'); p.js('UI.args.at="10:00"; const o=claude.use, m=await o("mcp"), was=m.callTool; m.callTool=async(s,t,i)=>{ if(t==="delete_event") throw {code:"upstream_error"}; return was(s,t,i); }'); press(p, 'remcal'); c.ok('might still be there' in p.text('#sheet') and p.js('Core.S.main.set.cal.morn.at') == '10:00', 'an old event that will not go is mentioned', p.text('#sheet'))
    sheet(p, 'calfail=approval_required'); p.js('UI.args.at="09:15"'); press(p, 'remcal'); p.js('MOCK.calfail=""'); press(p, 'remcal'); e = p.js(CAL); c.ok(len(e) == 1 and e[0]['startTime'].endswith('09:15:00'), 'the time they picked survives a refusal', e)
    c.ok(p.js('document.activeElement.dataset.a') == 'remcal', 'the keyboard keeps its place', p.js('document.activeElement.outerHTML.slice(0,80)'))
    sheet(p, 'calslow=2500'); p.click('#sheet [data-a=remcal]'); p.js('UI.close(true); ACT.remind()'); p.wait(.6); p.click('#sheet [data-a=remcal]'); p.wait(3.2); c.ok(len(p.js(CAL)) == 1, 'closing and opening it halfway still makes one', p.js(CAL))
    sheet(p, 'calslow=1500'); p.click('#sheet [data-a=remcal]'); p.js('MOCK.cal.other={summary:"x"}; Core.S.main.set.cal={morn:{id:"other",at:"06:00"}}'); p.wait(until='!!App.inCal("morn") && App.inCal("morn").id!=="other"', timeout=6); p.wait(1.9); c.ok(len(p.js(CAL)) == 1, 'one added on another device meanwhile is replaced, not doubled', p.js(CAL))
    p.open(OPEN + 'dbwait=6000', settle=1); p.js('ACT.remind()'); p.wait(.6); p.click('#sheet [data-a=remcal]'); p.wait(.5); c.ok(not p.js(CAL) and 'still loading' in p.text('#sheet'), 'waits for the saved days first', p.text('#sheet'))
    p.open(OPEN + 'claude=db,user,downloads', settle=1); p.js('ACT.remind()'); p.wait(.6); p.click('#sheet [data-a=remfile]'); p.wait(.4); c.ok(p.js('MOCK.files.length') == 1 and 'RRULE:FREQ=DAILY' in p.js('MOCK.files[0].data') and not p.js('!!document.querySelector("#sheet [data-a=remcal]")'), 'without a calendar the file still works')
    for w, h in ((360, 740), (1280, 800)): p.size(w, h); sheet(p); press(p, 'remcal'); c.ok(p.js('document.documentElement.scrollWidth <= innerWidth && document.querySelector("#sheet").scrollWidth <= innerWidth'), 'fits at %d' % w); p.shot('cal%d' % w)
c.done()
