import io


def sub(f, pairs):
    s = io.open(f, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:110])
        s = s.replace(a, b)
    io.open(f, 'w', encoding='utf-8', newline='\n').write(s)


sub('app/core.js', [
    ("  // ---------------------------------------------------------------- what it all adds up to\n  function totals() {",
     "  /** The timer they're in now. An old one still waiting for \"did you do it?\" isn't it. */\n  function current() { const t = S.main.timer; return t && !stale(t) ? t : null; }\n\n  // ---------------------------------------------------------------- what it all adds up to\n  function totals() {"),
    ("end, aside, stale, totals,", "end, aside, stale, current, totals,"),
])
sub('app/app.js', [
    ("const d = C.day(), T = S.main.timer, on = T && T.kind !== 'rest'", "const d = C.day(), T = C.current(), on = T && T.kind !== 'rest'"),
    ("${t.done || k !== now || S.main.timer ? '' :", "${t.done || k !== now || C.current() ? '' :"),
])
sub('app/sheets.js', [
    ("const talkTask = () => { const T = S.main.timer;", "const talkTask = () => { const T = C.current();"),
    ("    const T = S.main.timer, on = T && T.kind !== 'rest';\n", "    const T = C.current(), on = T && T.kind !== 'rest';\n"),
    ("function openCoach() { const T = S.main.timer;", "function openCoach() { const T = C.current();"),
    ("const t = talkTask(), T = S.main.timer;", "const t = talkTask(), T = C.current();"),
    ("now = C.today(), T = S.main.timer;\n    const spots", "now = C.today(), T = C.current();\n    const spots"),
])
sub('app/coach.js', [
    ("x = scene(task), T = S.main.timer, L =", "x = scene(task), T = C.current(), L ="),
])
print('patched')
