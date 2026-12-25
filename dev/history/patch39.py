import io


def sub(f, pairs):
    s = io.open(f, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:110])
        s = s.replace(a, b)
    io.open(f, 'w', encoding='utf-8', newline='\n').write(s)


sub('app/index.html', [('<dialog id="sheet"><div></div></dialog>', '<dialog id="sheet"><div id="pane"></div></dialog>')])
sub('app/ui.js', [
    ("let box = null, cur = null, back = null;", "let box = null, pane = null, cur = null, back = null;      // pane is ours alone: browser extensions add things of their own to the box"),
    ("fresh(box.firstElementChild); draw();", "fresh(pane); draw();"),
    ("    box.firstElementChild.scrollTop = 0;", "    pane.scrollTop = 0;"),
    ("    put(box.firstElementChild, `<header", "    put(pane, `<header"),
    ("    if (s.after) s.after(box);", "    for (const t of pane.querySelectorAll('textarea')) for (const k of ['data-gramm', 'data-gramm_editor', 'data-enable-grammarly']) t.setAttribute(k, 'false');      // its badge covers the microphone and the send button\n    if (s.after) s.after(box);"),
    ("    box = $('#sheet');\n", "    box = $('#sheet'); pane = $('#pane');\n"),
])
print('patched')
