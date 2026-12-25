import io


def sub(f, pairs):
    s = io.open(f, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:110])
        s = s.replace(a, b)
    io.open(f, 'w', encoding='utf-8', newline='\n').write(s)


sub('app/app.js', [
    ("    box.style.minHeight = was; void box.offsetHeight; box.style.transition = box.style.minHeight = '';                // then let it glide there from where it was\n",
     "    if (layout.focus !== focus) { if (layout.focus != null) layout.until = performance.now() + 1100; layout.focus = focus; }\n"
     "    if (performance.now() < layout.until) box.style.minHeight = was;                                                   // glide into and out of focus from where it was, and never move a button otherwise\n"
     "    void box.offsetHeight; box.style.transition = box.style.minHeight = '';\n"),
    ("    const el = e.target.closest('[data-a]'); if (!el || el.disabled) return; Sound.wake();",
     "    const from = press; press = null;\n"
     "    if (from && e.detail && !e.target.closest('button,[data-a]') && Math.abs(e.clientX - from.x) + Math.abs(e.clientY - from.y) < 14) {      // the button moved or was redrawn under their finger: the press still counts\n"
     "      const a = from.el, same = n => n.dataset.a === a.dataset.a && (n.dataset.x || '') === (a.dataset.x || '') && n.offsetParent;\n"
     "      const now = document.contains(a) ? a : a.dataset.a ? Array.from(document.querySelectorAll('[data-a]')).find(same) : null; if (now) now.click(); return;\n"
     "    }\n"
     "    const el = e.target.closest('[data-a]'); if (!el || el.disabled) return; Sound.wake();"),
    ("  document.addEventListener('click', e => {\n    if (skip)",
     "  let press = null;\n"
     "  document.addEventListener('pointerdown', e => { const el = e.target.closest && e.target.closest('button,[data-a]'); press = el ? { el, x: e.clientX, y: e.clientY } : null; }, true);\n"
     "  document.addEventListener('click', e => {\n    if (skip)"),
])
print('patched')
