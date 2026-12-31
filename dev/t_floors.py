"""Not a test. Shared by the layout and accessibility tests (t_targets, t_short, t_focus4, t_contrast, t_ring, t_tints, t_kbd) and by dev/survey.py: one look at what is on the screen right now, and how to reach every state and pop-up.

AUDIT is page code that returns a list of [kind, what, numbers] for everything on screen that breaks a hard floor in the handbook:
  wide     the page scrolls sideways            off      something visible pokes out of the window
  small    a target under 44 px                 tiny     text under 13 px, or a field under 16 px
  covered  a target with something on top of it  overlap  two targets on top of each other
  noname   a control a screen reader can't name  clip     words cut off by their own box
  sheet    the pop-up doesn't fit the window
"""
import sys, json; sys.path.insert(0, 'dev'); from cdp import Browser
from t_lib import Check

AUDIT = r'''(() => {
  const out = [], sheet = document.querySelector('#sheet[open]'), root = sheet || document.body, W = innerWidth, H = innerHeight;
  const seen = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && e.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true }); };
  const name = e => (e.getAttribute('aria-label') || (e.getAttribute('aria-labelledby') && (document.getElementById(e.getAttribute('aria-labelledby')) || {}).innerText) || (e.labels && e.labels[0] && e.labels[0].innerText) || e.innerText || e.getAttribute('title') || '').trim();
  const say = e => (e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\s+/).join('.') : '') + (e.dataset && e.dataset.a ? '[' + e.dataset.a + ']' : '') + ' "' + (name(e) || e.placeholder || '').replace(/\s+/g, ' ').slice(0, 26) + '"');
  const rd = n => Math.round(n * 10) / 10;
  // 1. sideways scroll
  const wide = Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - W; if (wide > 0) out.push(['wide', 'page', wide]);
  for (const e of root.querySelectorAll('.bd, #pane, .talk')) if (seen(e) && e.scrollWidth > e.clientWidth + 1) out.push(['wide', say(e), e.scrollWidth - e.clientWidth]);
  // 2. what can be pressed. A hidden native control inside a label is pressed through the label.
  const T = [...root.querySelectorAll('button, a[href], summary, input, textarea, select, label.b, label.sw, [tabindex="0"]')].filter(e => !e.disabled).map(e => (e.matches('input') && e.closest('label.b, label.sw')) || e).filter((e, i, l) => l.indexOf(e) === i && seen(e));
  const part = e => { let r = e.getBoundingClientRect(), l = r.left, t = r.top, R = r.right, B = r.bottom; for (let a = e.parentElement; a && a !== document.documentElement; a = a.parentElement) { const s = getComputedStyle(a); if (/auto|scroll|hidden|clip/.test(s.overflowX + s.overflowY) && !a.matches('body')) { const q = a.getBoundingClientRect(); l = Math.max(l, q.left); t = Math.max(t, q.top); R = Math.min(R, q.right); B = Math.min(B, q.bottom); } } return { left: l, top: t, right: R, bottom: B, width: R - l, height: B - t, x: l, y: t }; };
  for (const e of T) {
    const full = e.getBoundingClientRect(), inl = getComputedStyle(e).display === 'inline'; let r = full;
    if (Math.min(r.width, r.height) < 43.5) out.push([inl ? 'small-inline' : 'small', say(e), [rd(r.width), rd(r.height)]]);
    if (!name(e) && !(e.matches('input,textarea') && e.closest('label'))) out.push(['noname', say(e), '']);
    r = part(e); if (r.width > 8 && r.height > 8 && r.height >= full.height * .6 && r.bottom > 0 && r.top < H && r.right > 0 && r.left < W) {      // mostly scrolled out of sight is not covered
      const x = Math.min(W - 1, Math.max(0, r.x + r.width / 2)), y = Math.min(H - 1, Math.max(0, r.y + r.height / 2)), t = document.elementFromPoint(x, y);
      if (t && !(e.contains(t) || t.contains(e)) && !(t.closest('label') && t.closest('label') === e.closest('label'))) out.push(['covered', say(e), say(t)]);
    }
  }
  for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) { const a = T[i], b = T[j]; if (a.contains(b) || b.contains(a)) continue; const p = part(a), q = part(b); if (p.width <= 0 || p.height <= 0 || q.width <= 0 || q.height <= 0) continue; const w = Math.min(p.right, q.right) - Math.max(p.left, q.left), h = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top); if (w > 2 && h > 2) out.push(['overlap', say(a) + ' + ' + say(b), [rd(w), rd(h)]]); }
  // 3. words: size, and whether they stay inside the window and inside their own box
  const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), done = new Set(); let n;
  while (n = tw.nextNode()) {
    const e = n.parentElement; if (!n.data.trim() || done.has(e) || !seen(e) || e.closest('.vh, script, style, #toast:not(.on)')) continue; done.add(e);
    const cs = getComputedStyle(e), fs = parseFloat(cs.fontSize); if (fs < 12.95) out.push(['tiny', say(e), rd(fs)]);
    const rg = document.createRange(); rg.selectNodeContents(n); for (const r of rg.getClientRects()) { if (r.width < 2) continue; if (r.right > W + 1 || r.left < -1) { out.push(['off', say(e), [rd(r.left), rd(r.right)]]); break; }
      // cut off by a box that hides what doesn't fit
      let a = e, cut = null; while (a && a !== document.documentElement && !cut) { const s = getComputedStyle(a); if (/auto|scroll/.test(s.overflowY)) break;      // it scrolls into view
        if (/hidden|clip/.test(s.overflowX + s.overflowY) && !a.matches('.stage, body, dialog, .ground')) { const q = a.getBoundingClientRect(); if (r.right > q.right + 1.5 || r.left < q.left - 1.5 || r.bottom > q.bottom + 3 || r.top < q.top - 3) cut = a; } a = a.parentElement; }
      if (cut) { out.push(['clip', say(e) + ' in ' + say(cut), '']); break; } }
  }
  for (const e of root.querySelectorAll('input, textarea, select')) if (seen(e) && parseFloat(getComputedStyle(e).fontSize) < 15.95) out.push(['tiny', say(e), rd(parseFloat(getComputedStyle(e).fontSize))]);
  for (const e of T) { const r = e.getBoundingClientRect(); if (r.right > W + 1 || r.left < -1) out.push(['off', say(e), [rd(r.left), rd(r.right)]]); }
  // 4. the pop-up itself
  if (sheet) { const p = document.querySelector('#pane').getBoundingClientRect(); if (p.top < -1 || p.bottom > H + 1 || p.left < -1 || p.right > W + 1) out.push(['sheet', 'pane', [rd(p.left), rd(p.top), rd(p.right), rd(p.bottom)]]);
    for (const s of ['.hd', '.ft']) { const e = sheet.querySelector(s); if (e) { const r = e.getBoundingClientRect(); if (r.top < p.top - 1 || r.bottom > p.bottom + 1) out.push(['sheet', s + ' outside the pane', [rd(r.top), rd(r.bottom)]]); } }
    const bd = sheet.querySelector('.bd'); if (bd && bd.clientHeight < 80 && bd.scrollHeight > bd.clientHeight + 4) out.push(['sheet', 'only ' + bd.clientHeight + ' px left to read in', bd.scrollHeight]); }
  return out;
})()'''

DAY = 'data=lived&now=2026-12-29T08:10'
def won(p): p.click('.b.main'); p.wait(.8); p.js('SKIP(120000)'); p.wait(.5); p.click('[data-a=did]'); p.wait(1); p.wait(until='!document.body.classList.contains("moment")', timeout=14); p.wait(.6)
def closed(p): p.js('ACT.finish()'); p.wait(.4); p.js('ACT.fnextstep()'); p.wait(.3); p.js('ACT.closeday()'); p.wait(1); p.wait(until='!document.body.classList.contains("moment")', timeout=14); p.wait(.6)
# name -> (query, what to do once it's open). Every state where() can return, and the faces each one has.
STATES = {
    'opening':  (DAY + '&dbwait=60000', None),
    'slow':     (DAY + '&dbwait=60000', lambda p: (p.js('1'), p.wait(until='Core.saver.slow', timeout=14))),
    'welcome':  ('data=none&now=2026-12-29T08:10', None),
    'empty':    (DAY + '&patch=store["day-"+dk(0)].tasks=[]', None),
    'ready':    (DAY, None),
    'lens':     (DAY, lambda p: (p.click('.split .more'), p.wait(.5))),
    'back':     (DAY + '&patch=for(const n of [1,2,3,4]) delete store["day-"+dk(-n)]', None),
    'evening':  ('data=lived&now=2026-12-29T19:40', lambda p: (p.js('UI.close(true)'), p.wait(.3))),
    'late':     ('data=lived&now=2026-12-29T22:50', lambda p: (p.js('UI.close(true)'), p.wait(.3))),
    'run':      (DAY, lambda p: (p.click('.b.main'), p.wait(1.4))),
    'paused':   (DAY, lambda p: (p.click('.b.main'), p.wait(1.2), p.js('ACT.pause()'), p.wait(.5))),
    'drift':    (DAY, lambda p: (p.click('.b.main'), p.wait(1.2), p.js('ACT.drift()'), p.wait(.5))),
    'note':     (DAY, lambda p: (p.click('.b.main'), p.wait(1.2), p.js('ACT.note()'), p.wait(.5))),
    'locked':   (DAY + '&patch=store.main.set.lock="hard"', lambda p: (p.click('.b.main'), p.wait(1.4))),
    'rest':     (DAY, lambda p: (p.js('App.rest(5)'), p.wait(1.4))),
    'won':      (DAY, won),
    'closed':   (DAY, lambda p: (won(p), closed(p))),
    'off':      (DAY + '&patch=store["day-"+dk(0)]={off:true,fun:"Hiking with Dana"}', None),
}
# name -> page code that opens it (on a lived day, before starting unless it says otherwise)
POPS = {
    'coach': 'ACT.stuck()', 'coach2': 'ACT.stuck(); ACT.wall({dataset:{x:"big"}})', 'walk': 'UI.open("walk",{})', 'morning': 'UI.open("morning",{ask:true})', 'morning2': 'UI.open("morning",{})', 'voice': 'UI.open("voice")', 'safe': 'UI.open("safe",{})',
    'nudge': 'UI.open("nudge")', 'finish': 'ACT.finish()', 'finish2': 'ACT.finish(); ACT.fnextstep()', 'pick': 'UI.open("pick",{})', 'shrink': 'UI.open("shrink",{id:Core.pick().id})', 'task': 'UI.open("task",{id:Core.pick().id})',
    'projects': 'UI.open("projects",{})', 'day': 'UI.open("day",{k:Core.nextOpen()})', 'dump': 'UI.open("dump",{})', 'suns': 'UI.open("suns",{})', 'hours': 'UI.open("hours",{})', 'share': 'UI.open("share",{})', 'settings': 'UI.open("settings",{})',
    'report': 'UI.open("report",{})', 'remind': 'UI.open("remind",{})', 'copy': 'UI.open("copy",{text:"Some words to copy, a few lines of them."})',
}
RUNPOPS = {'time': 'SKIP(301000)', 'timenote': 'SKIP(301000)', 'wait': None, 'rested': None}

def audit(p): return [tuple(x) for x in p.js(AUDIT)]
def tell(found, skip=()): return [f for f in found if f[0] not in skip]
def size(a): w, h = a.split('x'); return int(w), int(h)

# Every target on screen whose pressable area is under 44 by 44: asks the browser what is under the points 22 px from its middle, so room added around a small picture counts and a neighbour that steals it doesn't.
HIT = r"""(() => {
  const out = [], sheet = document.querySelector('#sheet[open]'), root = sheet || document.body, t = document.querySelector('#toast'); if (t) t.classList.remove('on');
  const seen = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && e.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true }); };
  const T = [...root.querySelectorAll('button, a[href], summary, input, textarea, select, label.b, label.sw')].filter(e => !e.disabled).map(e => (e.matches('input') && e.closest('label.b, label.sw')) || e).filter((e, i, l) => l.indexOf(e) === i && seen(e));
  for (const e of T) {
    e.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = e.getBoundingClientRect(), cx = r.x + r.width / 2, cy = r.y + r.height / 2;
    const mine = (x, y) => { const q = document.elementFromPoint(x, y); return !!q && (e.contains(q) || (q.matches('label') && q.contains(e))); };
    // a box that is big enough only has to be free in the middle. A smaller one has to answer 22 px out on its short sides, which room added around it does
    const miss = [[0, 0, 'middle'], ...(r.width < 43.5 ? [[-21.9, 0, 'left'], [21.9, 0, 'right']] : []), ...(r.height < 43.5 ? [[0, -21.9, 'top'], [0, 21.9, 'bottom']] : [])].filter(([x, y]) => !mine(cx + x, cy + y)).map(q => q[2]);
    if (miss.length) out.push([(e.dataset.a || e.id || e.className || e.tagName) + ' "' + (e.getAttribute('aria-label') || e.innerText || '').trim().slice(0, 24) + '"', Math.round(r.width * 10) / 10 + 'x' + Math.round(r.height * 10) / 10, miss.join(' ')]);
  }
  return out;
})()"""

# Every word under the horizon or in the open pop-up, against the plain colour behind it: [words, ratio, needed, size, colour, behind]. Pictures and gradients behind words are left to t_read.py.
CONTRAST = r"""(() => {
  const out = [], sheet = document.querySelector('#sheet[open]'), roots = sheet ? [sheet] : [document.querySelector('#ground'), document.querySelector('#toast.on')].filter(Boolean);
  const rgb = s => {      // newer Chrome reports color-mix() as oklab(), whose first number is not red
    if (!s) return null; let m;
    if ((m = /oklab\(\s*([\d.]+)\s+([-\d.]+)\s+([-\d.]+)(?:\s*\/\s*([\d.]+%?))?\s*\)/.exec(s))) {
      const L = +m[1], A = +m[2], B = +m[3], a = m[4] == null ? 1 : m[4].endsWith('%') ? parseFloat(m[4]) / 100 : +m[4];
      const l = (L + .3963377774 * A + .2158037573 * B) ** 3, M = (L - .1055613458 * A - .0638541728 * B) ** 3, S = (L - .0894841775 * A - 1.291485548 * B) ** 3;
      const lin = [4.0767416621 * l - 3.3077115913 * M + .2309699292 * S, -1.2684380046 * l + 2.6097574011 * M - .3413193965 * S, -.0041960863 * l - .7034186147 * M + 1.707614701 * S].map(v => Math.min(1, Math.max(0, v)));
      const gam = v => v <= .0031308 ? 12.92 * v : 1.055 * v ** (1 / 2.4) - .055;
      return [gam(lin[0]) * 255, gam(lin[1]) * 255, gam(lin[2]) * 255, a];
    }
    if ((m = /color\(\s*srgb\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)(?:\s*\/\s*([\d.]+))?\s*\)/.exec(s))) return [+m[1] * 255, +m[2] * 255, +m[3] * 255, m[4] == null ? 1 : +m[4]];
    m = (s.match(/[\d.]+/g) || []).map(Number); return m.length < 3 ? null : [m[0], m[1], m[2], m[3] == null ? 1 : m[3]];
  };
  const over = (f, b) => [0, 1, 2].map(i => f[i] * f[3] + b[i] * (1 - f[3]));
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
  const behind = e => { const l = []; let pic = false; for (let a = e; a; a = a.parentElement) { const s = getComputedStyle(a), c = rgb(s.backgroundColor); if (s.backgroundImage !== 'none' && !a.matches('html, body, .ground')) pic = true; if (c && c[3] > 0) { l.push(c); if (c[3] === 1) break; } } let b = rgb(getComputedStyle(document.documentElement).backgroundColor) || [255, 255, 255, 1]; b = [b[0], b[1], b[2]]; for (const c of l.reverse()) b = over(c, [...b, 1]); return pic ? null : b; };
  const rate = (e, col, text, size, weight) => { const b = behind(e); if (!b) return; let f = rgb(col); if (!f) return; let op = 1; for (let a = e; a; a = a.parentElement) op *= +getComputedStyle(a).opacity; f = over([f[0], f[1], f[2], f[3] * op], [...b, 1]); const A = lum(f), B = lum(b), r = (Math.max(A, B) + .05) / (Math.min(A, B) + .05), need = size >= 24 || (size >= 18.66 && weight >= 700) ? 3 : 4.5;
    if (r < need) out.push([text.trim().replace(/\s+/g, ' ').slice(0, 30), Math.round(r * 100) / 100, need, Math.round(size * 10) / 10, col, 'rgb(' + b.map(Math.round).join(', ') + ')']); };
  for (const root of roots) { const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let n;
    while (n = tw.nextNode()) { const e = n.parentElement; if (!n.data.trim() || e.closest('.vh, script, style') || !e.checkVisibility({ checkVisibilityCSS: true }) || !e.getClientRects().length) continue; const s = getComputedStyle(e); if (e.closest('button:disabled')) continue; rate(e, s.color, n.data, parseFloat(s.fontSize), +s.fontWeight); }
    for (const e of root.querySelectorAll('input[placeholder], textarea[placeholder]')) { if (e.value || !e.checkVisibility({ checkVisibilityCSS: true, checkOpacity: true })) continue; const s = getComputedStyle(e, '::placeholder'); rate(e, s.color, 'placeholder: ' + e.placeholder, parseFloat(getComputedStyle(e).fontSize), 400); } }
  return out;
})()"""
