"""A phone's keyboard takes the lower part of the screen. With one up, can you see the field you are typing in, and the button that sends it?
Headless has no keyboard, so this makes the window as short as a keyboard leaves it, which is what Firefox on Android and older Chrome do. iPhones and newer Chrome slide the page up instead and only a real phone shows that.
python dev/t_kbd.py [hero|pops] [390x844] [left=480]     every field on the picture and in the cards (hero), in each pop-up (pops), or both. left is how tall the window is with the keyboard up."""
from t_floors import *
part = [a for a in sys.argv[1:] if a in ('hero', 'pops')]; args = [a for a in sys.argv[1:] if '=' not in a and a not in part]; opt = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
w, h = size(args[0]) if args else (390, 844); left = int(opt.get('left', 480)); c = Check(f'keyboard up {w}x{left} {" ".join(part)}'.strip())
FIELDS = r'''(() => { const box = document.querySelector('dialog[open]') || document; let n = 0;
  return [...box.querySelectorAll('input:not([type=checkbox]):not([type=radio]):not([type=file]):not([type=date]):not([type=range]):not([type=time]), textarea')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 30 && r.height > 10 && !e.disabled && getComputedStyle(e).visibility !== 'hidden'; }).map(e => { e.dataset.kb = n; return [n++, e.id || e.name || e.placeholder || e.tagName]; }); })()'''
# after the window has shrunk: bring the field in as the browser does, then say what of it and of its button can be seen
SEE = r'''(n => { const e = document.querySelector('[data-kb="' + n + '"]'); if (!e) return { gone: 1 }; e.focus({ preventScroll: true }); e.scrollIntoView({ block: 'nearest' });
  const H = innerHeight, W = innerWidth, seen = x => { const r = x.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return 0; const cx = Math.min(W - 2, Math.max(1, r.left + r.width / 2)); let ok = 0;
    for (const y of [r.top + 3, r.top + r.height / 2, r.bottom - 3]) { if (y < 0 || y > H) continue; const t = document.elementFromPoint(cx, y); if (t && (t === x || x.contains(t) || t.contains(x) && t.closest('label, .mix, .one, .say-row, .fld'))) ok++; } return ok; };
  const wrap = e.closest('.mix, .one, .say-row'), form = e.closest('form'), dlg = e.closest('dialog');
  const go = (wrap && [...wrap.querySelectorAll('button')].pop()) || (form && form.querySelector('button[type=submit], button:not([type]), .go')) || (dlg && dlg.querySelector('.ft .go, .ft .b')) || null;
  const r = e.getBoundingClientRect(), g = go && go.getBoundingClientRect();
  return { field: seen(e), top: Math.round(r.top), bottom: Math.round(r.bottom), go: go ? seen(go) : -1, goName: go ? (go.innerText || go.getAttribute('aria-label') || '').trim().slice(0, 24) : '', goTop: g ? Math.round(g.top) : 0, H, room: dlg ? Math.round((dlg.querySelector('.bd') || dlg).clientHeight) : 0, wide: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - W }; })'''
def fields(p, where, again):
    for n, name in p.js(FIELDS):
        p.size(w, left); p.wait(.35); r = p.js(f'{SEE}({n})')
        ok = r.get('field') == 3 and r.get('go') in (3, -1) and r.get('wide', 0) <= 1
        c.ok(ok, f'{where}: {name}', r); p.size(w, h); p.wait(.25)
with Browser() as b:
    p = b.page(w, h, mobile=w < 700)
    for name in ('welcome', 'empty', 'ready', 'note', 'drift', 'won') if 'hero' in part or not part else ():
        q, do = STATES[name]; p.open(q, settle=.9); do and do(p); p.wait(until='!document.querySelector("#toast.on") && getComputedStyle(document.querySelector("#toast")).visibility === "hidden"', timeout=12); fields(p, name, None)      # the word about Undo leaves after 8 s, then fades: it still covers the field until it is hidden, and a slow runner draws that fade late
    p.open(DAY, settle=.9)
    for name, js in POPS.items() if 'pops' in part or not part else ():
        p.js('UI.close(true)'); p.js(js); p.wait(.9 if name in ('coach2', 'share') else .45); fields(p, name, js)
    c.page(p, 'keyboard')
c.done()
