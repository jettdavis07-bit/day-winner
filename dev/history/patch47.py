import io


def sub(f, pairs):
    s = io.open(f, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:110])
        s = s.replace(a, b)
    io.open(f, 'w', encoding='utf-8', newline='\n').write(s)


sub('app/app.js', [
    ("    const id = (el.dataset.a || 'send') + '|' + (el.dataset.x || ''), t = tap;\n", "    const id = (el.dataset.a || el.id || el.className) + '|' + (el.dataset.x || ''), t = tap;\n"),
    ("at < (t.seen ? t.seen + 400 : t.at + 1500)", "at < (t.seen ? t.seen + 450 : t.at + 1500)"),
    ("press = { el, x: e.clientX, y: e.clientY, at: pressed(e) }; }, true);\n",
     "press = { el, x: e.clientX, y: e.clientY, at: pressed(e) }; }, true);\n"
     "  document.addEventListener('click', e => {                                   // before anything else sees it: was this press meant for what is there now?\n"
     "    if (skip || !e.detail) return; const at = press ? press.at : pressed(e), hit = e.target.closest('button,[data-a]') || (e.target.id === 'sheet' && e.target);\n"
     "    if (at < shield || (hit && again(hit, e, at))) { press = null; e.preventDefault(); e.stopImmediatePropagation(); }\n"
     "  }, true);\n"),
    ("    if (e.detail && (at < shield || (hit && again(hit, e, at)))) return e.preventDefault();\n", ""),
])
print('patched')
