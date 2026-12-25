import io


def sub(f, pairs):
    s = io.open(f, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:110])
        s = s.replace(a, b)
    io.open(f, 'w', encoding='utf-8', newline='\n').write(s)


sub('app/ui.js', [
    # opening: put it where it belongs once it's really on screen (nothing scrolls before that)
    ("    if (!box.open) { box.showModal(); document.documentElement.classList.add('sheeted'); }\n"
     "    pane.scrollTop = 0; const b = $('.bd', box); if (b) b.scrollTop = 0;\n",
     "    if (!box.open) { box.showModal(); document.documentElement.classList.add('sheeted'); }\n"
     "    place();\n"),
    ("  function draw() {\n"
     "    if (!cur) return; const s = SHEETS[cur.name](cur.args) || {};",
     "  /** Where the pop-up is scrolled to: a talk sits at its newest words, everything else stays where they left it. */\n"
     "  function place() { const b = $('.bd', pane); pane.scrollTop = 0; if (b) b.scrollTop = cur.end ? b.scrollHeight : cur.top; }\n"
     "  /** Draw it again without moving them. Only a new step starts at its top. */\n"
     "  function draw() {\n"
     "    if (!cur) return; const s = SHEETS[cur.name](cur.args) || {}, was = $('.bd', pane), step = s.step || ''; cur.top = cur.step === step && was ? was.scrollTop : 0; cur.step = step; cur.end = !!s.end;"),
    ("    put(pane, `<header", "    const moved = put(pane, `<header"),
    ("    if (s.after) s.after(box);\n", "    if (moved) place(); if (s.after) s.after(box);\n"),
])
sub('app/sheets.js', [
    ("      after: () => { const n = UI.$('.sheet .bd'); if (n && list.length && !a.more) n.scrollTop = n.scrollHeight; },\n",
     "      end: !!list.length,\n"),
    ("cls: 'mid lock', lock: true, title: 'Leave yourself a way back in',", "cls: 'mid lock', lock: true, step: 'note', title: 'Leave yourself a way back in',"),
    ("cls: 'mid lock', lock: true, title: `The bell went ${C.dur(over)} ago`,", "cls: 'mid lock', lock: true, step: 'late', title: `The bell went ${C.dur(over)} ago`,"),
    ("cls: 'mid tall', title: 'How did today go?',", "cls: 'mid tall', step: 'today', title: 'How did today go?',"),
    ("cls: 'mid tall', title: one ? `${C.near(k, true)}’s one thing` : 'Which one would make it a win?',",
     "cls: 'mid tall', step: 'sorted', title: one ? `${C.near(k, true)}’s one thing` : 'Which one would make it a win?',"),
    ("a.first = null; UI.draw(); UI.$('.sheet .bd').scrollTop = 0; UI.$('#sheet-h').focus();", "a.first = null; UI.draw(); UI.$('#sheet-h').focus();"),
])
print('patched')
