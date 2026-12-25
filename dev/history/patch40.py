import io


def sub(f, pairs):
    s = io.open(f, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:110])
        s = s.replace(a, b)
    io.open(f, 'w', encoding='utf-8', newline='\n').write(s)


sub('app/sheets.js', [
    ("b('notyet', 'Not yet', { cls: 'soft' }) }; };\n  ACT.notyet = () => { C.edit().nudged = C.now(); C.save(); UI.close(); };",
     "b('notyet', 'Not yet', { cls: 'soft' }), gone: () => { C.edit().nudged = C.now(); C.save(); } }; };      // however they close it, it was asked: the X and Escape mean \"not yet\" too\n"
     "  ACT.notyet = () => UI.close();"),
])
sub('dev/t_pop.py', [
    ("c.done()",
     "with Browser() as b:\n"
     "    p = b.page(1024, 768)\n"
     "    for way in ('the X', 'Escape', 'a click beside it'):\n"
     "        p.open('data=lived&now=2026-12-26T19:30&w=%d' % len(way), settle=1); p.js('SKIP(100000)'); p.wait(until='UI.sheet===\"nudge\"', timeout=5); p.wait(.7)\n"
     "        if way == 'the X': p.click('#sheet [data-a=close]')\n"
     "        elif way == 'Escape': p.key('Escape')\n"
     "        else: p.at(20, 400)\n"
     "        p.wait(.5); shut = p.js('UI.sheet'); p.js('SKIP(130000)'); p.wait(1.6); p.js('SKIP(600000)'); p.wait(1.6); c.ok(shut == '' and p.js('UI.sheet') == '', 'the evening pop-up stays closed after ' + way, [shut, p.js('UI.sheet')])\n"
     "c.done()"),
])
print('patched')
