"""Pressing something halfway down a pop-up must leave you where you are. A new step starts at its top. python dev/t_scroll.py [WxH]

Found on the live page: clearing the coach's messages in Settings threw the reader back to the top.
"""
from t_lib import *
w, h = map(int, (sys.argv[1] if len(sys.argv) > 1 else '1280x631').split('x'))
c = Check(f'stays where you are {w}x{h}')
TOP = 'Math.round((document.querySelector("#sheet .bd") || {scrollTop: -1}).scrollTop)'
ROOM = '(b => b.scrollHeight - b.clientHeight)(document.querySelector("#sheet .bd"))'


def press(p, sel, what):
    """Bring one control to the middle, press it, and see how far it moved under the finger."""
    p.js('document.querySelector(%r).closest("button,label,.sw,li,div").scrollIntoView({block:"center"})' % sel); p.wait(.15)
    was, y = p.js(TOP), p.box(sel)['y']
    p.click(sel); p.wait(.35)
    now = p.js(TOP); r = p.js('(n => n ? Math.round(n.getBoundingClientRect().top) : null)(document.querySelector(%r))' % sel)
    c.ok(was > 0 and abs(now - was) <= 2, what, {'scrolled': [was, now], 'top': r})


with Browser() as b:
    p = b.page(w, h, mobile=w < 700)
    p.open('data=lived&now=2026-12-26T09:40', settle=1)

    # settings, all the way down
    p.js('Core.S.coach.msgs.push({id:"m1",t:Core.now(),who:"you",text:"hello",wall:""}); UI.open("settings")'); p.wait(.5)
    press(p, '#sheet [data-a=settone][data-x=straight]', 'choosing a tone')
    press(p, '#sheet [data-a=nosite][data-x="reddit.com"]', 'removing a site')
    p.js('document.querySelector("#sheet [data-a=forget]").scrollIntoView({block:"center"})'); p.wait(.15)
    was = p.js(TOP); p.click('#sheet [data-a=forget]'); p.wait(.35)
    c.ok(was > 0 and abs(p.js(TOP) - was) <= 60 and p.js('Core.S.coach.msgs.length') == 0, 'clearing the conversations', [was, p.js(TOP)])
    p.js('UI.close(true)'); p.wait(.3)

    # putting everything down: sorting a long list, then moving things about
    p.js('UI.open("dump")'); p.wait(.3)
    p.js('UI.args.items = [..."ABCDEFGHIJ"].map((x, i) => ({title: "Thing " + x + " with a few more words", to: i ? "later" : "one", mins: 30})); document.querySelector("#sheet .bd").scrollTop = 50; UI.draw()'); p.wait(.3)
    c.ok(p.js(TOP) == 0, 'a new step starts at its top', p.js(TOP))
    press(p, '#sheet [data-a=dumpto][data-x="7|small"]', 'placing one of ten things')
    p.js('UI.close(true)'); p.wait(.3)

    # finishing the day, second step
    p.later('2026-12-26T21:30'); p.wait(.5); p.js('UI.close(true)'); p.js('ACT.finish()'); p.wait(.5); p.js('ACT.fnextstep()'); p.wait(.4)
    c.ok(p.js(TOP) == 0, 'step two starts at its top', p.js(TOP))
    if p.js(ROOM) > 40:
        p.js('(b => { b.scrollTop = b.scrollHeight })(document.querySelector("#sheet .bd"))'); p.wait(.2); was = p.js(TOP)
        p.js('ACT.fpick({dataset: {x: UI.args.pick}})'); p.wait(.3); c.ok(p.js(TOP) >= min(was, p.js(ROOM)) - 2, 'changing the pick keeps the place', [was, p.js(TOP), p.js(ROOM)])
        p.js('ACT.fback()'); p.wait(.3); c.ok(p.js(TOP) == 0, 'going back starts at the top', p.js(TOP))
    p.js('UI.close(true)'); p.wait(.3)

    # the coach follows the talk
    p.open('data=lived&now=2026-12-26T09:40&again=1', settle=1)
    p.js('for (let i = 0; i < 9; i++) Core.S.coach.msgs.push({id: "q" + i, t: Core.now(), who: i % 2 ? "ray" : "you", text: "Line " + i + " with enough words in it to take up two whole rows in the pop-up", wall: "", acts: i === 7 ? [{do: "start", mins: 5}] : undefined})')
    p.click('#hero [data-a=stuck]'); p.wait(.6)
    c.ok(p.js('(b => b.scrollHeight - b.clientHeight - b.scrollTop)(document.querySelector("#sheet .bd"))') < 4, 'the coach opens at the newest words')
    if p.js('!!document.querySelector("#sheet [data-a=walls]")'):
        p.click('#sheet [data-a=walls]'); p.wait(.4)
        seen = p.js('(() => { const w = document.querySelector("#sheet [data-a=wall]"), b = document.querySelector("#sheet .bd").getBoundingClientRect(); if (!w) return "gone"; const r = w.getBoundingClientRect(); return r.top >= b.top - 2 && r.bottom <= b.bottom + 2 })()')
        c.ok(seen is True, 'asking for the choices brings them into view', seen)
    c.page(p, 'scrolling')
c.done()
