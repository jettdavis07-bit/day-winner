"""The odd fields that did stop a screen: a list with something in it that doesn't belong there."""
from t_lib import *
Q = 'now=2026-12-26T08:10'
c = Check('odd lists')
with Browser() as b:
    p = b.page(1024, 768); p.open('data=lived&' + Q, settle=.3); p.wait(until='Core.saver.sure')
    p.js('window.GOOD = JSON.stringify(Core.whole()); window.TRY = async (f, go) => { const d = JSON.parse(GOOD); f(d); UI.close(true); Core.S.main = Core.fill("main", {}); for (const k in Core.S.days) delete Core.S.days[k]; try { Core.bringBack(d); App.refresh(); await go(); App.refresh(); return ""; } catch (e) { return String(e && e.message || e); } finally { Core.S.main.timer = null; UI.close(true); } }')
    for name, f, go in [
        ('a number among the sites', 'd => { d.set.sites = [1, null, "a.com"]; }', '() => { App.start(Core.pick(), 5); ACT.drift(); }'),
        ('nothing among the logs', 'd => { d.days["2026-12-26"].logs = [null]; }', '() => { UI.open("suns", {}); UI.open("hours", {r:"all"}); }'),
        ('nothing among the links', 'd => { d.days["2026-12-26"].tasks[0].links = [null]; }', '() => UI.open("task", {id: "now1"})'),
        ('odd buttons under an answer', 'd => { d.coach.msgs = [{id:"r", who:"ray", text:"hi", t:Core.now(), acts:[null]}]; }', '() => ACT.stuck()'),
        ('buttons that are words', 'd => { d.coach.msgs = [{id:"r", who:"ray", text:"hi", t:Core.now(), acts:"go"}]; }', '() => ACT.stuck()')]:
        r = p.js('await TRY(%s, %s)' % (f, go)); c.ok(r == '', name, r)
c.done()
