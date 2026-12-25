import io


def sub(f, pairs):
    s = io.open(f, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:110])
        s = s.replace(a, b)
    io.open(f, 'w', encoding='utf-8', newline='\n').write(s)


sub('app/app.js', [
    ("  let press = null;\n  document.addEventListener('pointerdown'",
     "  let press = null, tap = null;\n"
     "  /** Two quick taps in one place are one tap. The second must not press whatever just appeared under the finger. */\n"
     "  function again(e) {\n"
     "    const hit = e.target.closest('button,[data-a]'); if (!hit || !e.detail) return false;\n"
     "    const id = hit.dataset.a ? hit.dataset.a + '|' + (hit.dataset.x || '') : 'send', t = tap;\n"
     "    if (t && t.id !== id && e.timeStamp - t.at < 480 && Math.abs(e.clientX - t.x) + Math.abs(e.clientY - t.y) < 24) { e.preventDefault(); return true; }\n"
     "    tap = { id, at: e.timeStamp, x: e.clientX, y: e.clientY }; return false;\n"
     "  }\n"
     "  document.addEventListener('pointerdown'"),
    ("if (performance.now() < shield && e.detail) return;\n    const from = press; press = null;",
     "if (performance.now() < shield && e.detail) return;\n    const from = press; press = null; if (again(e)) return;"),
])
print('patched')
