import io


def sub(f, pairs):
    s = io.open(f, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:110])
        s = s.replace(a, b)
    io.open(f, 'w', encoding='utf-8', newline='\n').write(s)


sub('app/ui.js', [
    ("    if (!box.open) { box.showModal(); document.documentElement.classList.add('sheeted'); }\n",
     "    if (!box.open) { const r = document.documentElement; r.style.setProperty('--bar', innerWidth - r.clientWidth + 'px'); box.showModal(); r.classList.add('sheeted'); }      // keep the scrollbar's space, or the page behind slides sideways\n"),
])
sub('app/app.css', [
    (".sheeted { overflow: hidden; }\n", ".sheeted { overflow: hidden; } .sheeted body { padding-right: var(--bar, 0px); }\n"),
    (".note .link { margin-left: 8px; }\n", ""),
])
sub('app/app.js', [
    ("and the times are guesses. Change anything.${b('gotit'", "and the times are guesses. Change anything. ${b('gotit'"),
    ("x = sun ? at[0] : root.clientWidth * s.moonAt", "x = sun ? at[0] : wide() * s.moonAt"),
    ("    const W = root.clientWidth, H = Math.max(480, innerHeight), focus", "    const W = wide(), H = Math.max(480, innerHeight), focus"),
    ("return [root.clientWidth * (s.sunAt + p.sunX), t", "return [wide() * (s.sunAt + p.sunX), t"),
    ("  let ratio = 0, cropLater = 0;\n", "  let ratio = 0, cropLater = 0;\n  const wide = () => $('#stage').clientWidth || root.clientWidth;             // the picture's width, which a pop-up never changes\n"),
])
print('patched')
