from t_lib import *
# The personal side of Ray: the line that greets them each day and comes back when they finish, the day's quote, the voice, the name, what he remembers.
c = Check('Ray, personally')
with Browser() as b:
    p = b.page(390, 844, mobile=True); p.open('data=lived&greet=1&now=2026-12-26T08:10'); p.settle('UI.sheet === "morning"', 9); c.ok(p.js('UI.sheet') == 'morning', 'greets them on the first open', p.js('UI.sheet'))
    t = p.text('#sheet'); c.ok('I’m the type of person who destroys my tasks.' in t and p.js('Ray.quoteFor().text') in t, 'their line and the day’s quote', t); c.ok('Yesterday you finished' in t, 'something true about them', t); c.ok(not p.js('MOCK.writes.length'), 'nothing is saved by showing it')
    p.wait(1.6); p.click('#callme'); p.type('Sam'); p.click('#sheet [data-a=startthis]'); p.wait(1); c.ok(p.js('!!Core.S.main.timer') and p.js('Core.S.main.set.me') == 'Sam', 'one press starts the work, and a typed name is kept', p.js('Core.S.main.set.me'))
    p.wait(1); p.click('[data-a=did]'); p.wait(1.2); c.ok(p.js('document.body.classList.contains("moment")') and p.text('#shout') == 'I’m the type of person who destroys my tasks.', 'their line fills the sky when the big one is done', p.text('#shout')); p.wait(until='document.body.dataset.st === "won"', timeout=20); c.ok('destroys my tasks' in p.text('#hero'), 'and stays on the page', p.text('#hero')); c.page(p, 'finishing')
    p.wait(1); p.click('#today [data-a=tick]'); p.settle('/ready/.test(UI.$("#toast").innerText)', 4); c.ok('starts before I feel ready' in p.text('#toast'), 'the next one brings the next line', p.text('#toast'))
    p.wait(.8); p.open('data=kept&greet=1&now=2026-12-26T10:10', settle=3.5); c.ok(not p.js('UI.sheet'), 'only once a day'); p.open('data=kept&greet=1&now=2026-12-27T09:00'); p.settle('UI.sheet === "morning"', 9); c.ok('Good morning, Sam' in p.text('#sheet') and not p.js('!!UI.$("#callme")'), 'the next day it knows their name', p.text('#sheet'))
    p.wait(1); p.click('#sheet [data-a=close]'); p.wait(.8); c.ok(p.js('!!Core.day().greeted'), 'closing it counts as seen')
    for q, why in (('data=none&greet=1&now=2026-12-26T08:10', 'someone brand new'), ('data=lived&greet=1&now=2026-12-26T20:10', 'the evening')): p.open(q, settle=3.5); c.ok(p.js('UI.sheet') != 'morning', 'not for ' + why, p.js('UI.sheet'))
    c.page(p, 'mornings')

    # the voice
    p.open('data=lived&now=2026-12-26T09:40', settle=1); p.click('#hero [data-a=stuck]'); p.wait(.5); p.click('#sheet [data-a=voice]'); p.wait(.5); p.click('[data-a=setvoice][data-x=airy]'); p.wait(.3); p.click('[data-a=setpace][data-x="1.15"]'); p.wait(.3); c.ok(p.js('MOCK.how') == {'language': 'en', 'rate': 1.15, 'voice': 'airy'}, 'the voice and pace are used', p.js('MOCK.how')); p.click('[data-a=settone][data-x=hard]'); p.wait(.3); c.ok('Start it' in p.js('MOCK.spoken'), 'each style says hello its own way', p.js('MOCK.spoken'))
    p.open('data=lived&claude=db,user&now=2026-12-26T09:40', settle=1); p.js('ACT.voice()'); p.wait(.3); c.ok('Chrome or Edge' in p.text('#sheet'), 'says so where he can’t talk', p.text('#sheet'))

    # what he remembers
    p.open('data=lived&now=2026-12-26T09:40&slow=50&reply=Texas it is. Open the form.\n[[remember | Wants to move to Texas]]\n[[go 5 | Open the form]]', settle=1); p.click('#hero [data-a=stuck]'); p.wait(.4); p.js('Sheets.talk("I want to move to Texas")'); p.wait(until='Core.S.coach.about.length === 1'); c.ok('[[' not in p.text('#talk') and 'remember |' not in p.text('#talk'), 'the note itself never shows', p.text('#talk')); p.wait(.9); c.ok('Wants to move to Texas' in p.text('#toast').replace('wants', 'Wants'), 'they’re told', p.text('#toast'))
    p.js('Sheets.talk("okay")'); p.wait(.6); s = p.js('JSON.stringify(MOCK.said.at(-1))'); c.ok('They told you before: Wants to move to Texas' in s and 'destroys my tasks' in s, 'and Claude hears it next time'); c.ok(p.js('Core.S.coach.about.length') == 1, 'once each'); c.ok(p.js('Ray.keep("I feel worthless")') is None, 'nothing heavy is kept')
    p.wait(.8); p.js('ACT.settings()'); p.wait(.3); p.click('[data-a=unkeep]'); p.wait(.3); c.ok(p.js('Core.S.coach.about.length') == 0, 'and can be forgotten')

    # their lines
    p.js('UI.$("#s-line").focus()'); p.type('I keep my word <b>'); p.js('UI.$("[data-f=line]").requestSubmit()'); p.wait(.3); n = p.js('Core.S.main.set.lines.length'); p.click(f'[data-a=topline][data-x="{n - 1}"]'); p.wait(.3); c.ok(p.js('Ray.line(0)') == 'I keep my word <b>' and '<b>' in p.text('.lines.own li:first-child, #sheet'), 'a new line can go first', p.js('Core.S.main.set.lines'))
    p.js('Core.S.main.set.lines.slice().forEach(() => ACT.noline({dataset:{x:0}}))'); p.wait(.3); p.js('UI.close(); App.complete("now3")'); p.wait(.5); c.ok(p.text('#toast').startswith('Done.') and 'undefined' not in p.text('body'), 'no lines at all is fine too', p.text('#toast')); c.ok(p.js('Ray.QUOTES.every(q => q.by === "Your playbook" ? !q.url : /^https:\\/\\/x\\.com\\/retirementkeys\\/status\\/\\d+$/.test(q.url))'), 'every credited quote has its post'); c.page(p, 'settings')
c.done()
