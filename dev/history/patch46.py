import io


def sub(f, pairs):
    s = io.open(f, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:110])
        s = s.replace(a, b)
    io.open(f, 'w', encoding='utf-8', newline='\n').write(s)


sub('app/app.js', [
    ("  let shield = 0;                                                            // a pop-up that opened by itself ignores a tap meant for what was under it\n",
     "  /** When a press really happened, even if a busy computer only gets round to it later. */\n"
     "  const pressed = e => { const n = performance.now(), t = e.timeStamp; return t > 0 && t <= n && n - t < 5000 ? t : n; };\n"
     "  /** Once what just changed is on the screen. Waits count from here, so a slow computer gets the same care. */\n"
     "  const onceSeen = f => requestAnimationFrame(() => requestAnimationFrame(f));\n"
     "  let shield = 0;                                                            // a pop-up that opened by itself ignores a tap meant for what was under it\n"
     "  const cover = () => { shield = performance.now() + 1500; onceSeen(() => { shield = performance.now() + 450; }); };\n"),
    ("UI.open(T.kind === 'rest' ? 'rested' : 'time'); shield = performance.now() + 450;", "UI.open(T.kind === 'rest' ? 'rested' : 'time'); cover();"),
    ("UI.open('nudge'); shield = performance.now() + 450;", "UI.open('nudge'); cover();"),
    ("  document.addEventListener('pointerdown', () => { downAt = performance.now(); }, true);\n", "  document.addEventListener('pointerdown', e => { downAt = pressed(e); }, true);\n"),
    ("""  /** Two quick taps in one place are one tap. The second must not press whatever just appeared under the finger. */
  function again(e) {
    const hit = e.target.closest('button,[data-a]'); if (!hit || !e.detail) return false;
    const id = hit.dataset.a ? hit.dataset.a + '|' + (hit.dataset.x || '') : 'send', t = tap;
    if (t && t.id !== id && e.timeStamp - t.at < 480 && Math.abs(e.clientX - t.x) + Math.abs(e.clientY - t.y) < 24) { e.preventDefault(); return true; }
    tap = { id, at: e.timeStamp, x: e.clientX, y: e.clientY }; return false;
  }
  document.addEventListener('pointerdown', e => { const el = e.target.closest && e.target.closest('button,[data-a]'); press = el ? { el, x: e.clientX, y: e.clientY } : null; }, true);
""",
     """  /** Two quick taps in one place are one tap. A button that only just appeared under the finger waits until it has been seen, and until the tapping stops. */
  function again(el, e, at) {
    const id = (el.dataset.a || 'send') + '|' + (el.dataset.x || ''), t = tap;
    if (t && t.id !== id && Math.abs(e.clientX - t.x) + Math.abs(e.clientY - t.y) < 24 && at < (t.seen ? t.seen + 400 : t.at + 1500)) { if (t.seen < at && t.seen) t.seen = at; return true; }
    const me = tap = { id, at, x: e.clientX, y: e.clientY, seen: 0 }; onceSeen(() => { me.seen = performance.now(); }); return false;
  }
  document.addEventListener('pointerdown', e => { const el = e.target.closest && e.target.closest('button,[data-a]'); press = { el, x: e.clientX, y: e.clientY, at: pressed(e) }; }, true);
"""),
    ("""    if (skip) { if (!e.detail || downAt > began + 500) skip(); return; } if (performance.now() < shield && e.detail) return;
    const from = press; press = null; if (again(e)) return;
    if (from && e.detail && !e.target.closest('button,[data-a]') && Math.abs(e.clientX - from.x) + Math.abs(e.clientY - from.y) < 14) {      // the button moved or was redrawn under their finger: the press still counts
""",
     """    const from = press, hit = e.target.closest('button,[data-a]'), at = from ? from.at : pressed(e); press = null;
    if (skip) { if (!e.detail || downAt > began + 500) skip(); return; }
    if (e.detail && (at < shield || (hit && again(hit, e, at)))) return e.preventDefault();
    if (from && from.el && e.detail && !hit && Math.abs(e.clientX - from.x) + Math.abs(e.clientY - from.y) < 14) {      // the button moved or was redrawn under their finger: the press still counts
"""),
    (".find(same) : null; if (now) now.click(); return;\n", ".find(same) : null; if (now && !again(now, e, at)) now.click(); return;\n"),
    ("  document.addEventListener('keydown', e => {\n    if (e.key === 'Enter' && !e.shiftKey",
     "  document.addEventListener('keydown', e => {\n    if (e.repeat && e.key === 'Enter' && e.target.closest('button,[data-a]')) return e.preventDefault();      // holding Enter is one press\n    if (e.key === 'Enter' && !e.shiftKey"),
])
print('patched')
