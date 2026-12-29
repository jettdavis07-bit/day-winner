"""Can keyboard focus be seen? The ring (or a field's border) against the plain colour around it, 3:1 or better, at night and on the day page, on cards and in pop-ups. On the picture it checks the ring is the light one or the dark one to suit what is behind it.
python dev/t_ring.py [pics=tag]"""
from t_floors import *
opt = dict(a.split('=') for a in sys.argv[1:] if '=' in a); c = Check('focus ring')
RING = r'''(sel => { const e = document.querySelector(sel); if (!e) return 'not there: ' + sel; e.focus(); const a = document.activeElement;
  const rgb = s => { const m = (s.match(/[\d.]+/g) || []).map(Number); return [m[0], m[1], m[2], m[3] == null ? 1 : m[3]]; }, over = (f, b) => [0, 1, 2].map(i => f[i] * f[3] + b[i] * (1 - f[3]));
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
  const behind = e => { const l = []; for (let a = e; a; a = a.parentElement) { const c = rgb(getComputedStyle(a).backgroundColor); if (c[3] > 0) { l.push(c); if (c[3] === 1) break; } } let b = rgb(getComputedStyle(document.documentElement).backgroundColor).slice(0, 3); for (const c of l.reverse()) b = over(c, [...b, 1]); return b; };
  // where the ring is drawn: on the thing itself, on the switch beside it, on the label around it, or as the border of the field it sits in
  const who = [a, a.matches('.sw input') && a.nextElementSibling, a.closest('label.day, label.file')].filter(Boolean).find(n => { const s = getComputedStyle(n); return s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) >= 2; });
  const box = !who && [a, a.closest('.mix, .one, .say-row')].filter(Boolean).find(n => parseFloat(getComputedStyle(n).borderTopWidth) >= 1 && getComputedStyle(n).boxShadow !== 'none');
  if (!who && !box) return 'no ring at all';
  const col = rgb(who ? getComputedStyle(who).outlineColor : getComputedStyle(box).borderTopColor), bg = behind((who || box).parentElement), A = lum(col), B = lum(bg);
  return { ratio: Math.round((Math.max(A, B) + .05) / (Math.min(A, B) + .05) * 100) / 100, ring: col.slice(0, 3).join(','), on: bg.map(Math.round).join(',') }; })'''
def ring(p, sel, where, need=3):
    r = p.js(f'{RING}({json.dumps(sel)})'); c.ok(isinstance(r, dict) and r['ratio'] >= need, where, r); return r
shots = []
with Browser() as b:
    for mode in ('night', 'day'):
        p = b.page(1280, 800); p.open(DAY + f'&patch=store.main.set.theme="{"light" if mode == "day" else "dark"}"', settle=1.2); p.wait(1.8); p.key('Tab')      # from here on focus is by keyboard, so the ring shows
        for sel, what in (('#today .tick', 'a tick'), ('#today .tt', 'a task'), ('#add', 'the add field'), ('#today [data-a=finish]', 'a wide button'), ('#ray .wall', 'a wall'), ('#suns .b.link', 'a text link'), ('#planday', 'plan another day'), ('#later .ib.tiny', 'a remove button')): ring(p, sel, f'{mode}: {what}')
        if opt.get('pics'): p.js('document.querySelector("#today .tick").focus()'); n = f'ring_{opt["pics"]}_{mode}_page'; p.shot(n); shots.append(n)
        p.js(POPS['settings']); p.wait(.5)
        for sel, what in (('#sheet [data-a=close]', 'the close button'), ('#sheet .sw input', 'a switch'), ('#sheet .chip', 'a chip'), ('#sheet .fld > input', 'a field'), ('#sheet .mix input', 'a field with its button'), ('#sheet label.file input', 'bring a copy back')): ring(p, sel, f'{mode}, settings: {what}')
        if opt.get('pics'): p.js('document.querySelector("#sheet .sw input").focus()'); n = f'ring_{opt["pics"]}_{mode}_set'; p.shot(n); shots.append(n)
        p.js('UI.close(true)'); p.js(POPS['coach']); p.wait(.5); ring(p, '#say', f'{mode}, Ray: the field'); ring(p, '#sheet .wall', f'{mode}, Ray: a wall'); c.page(p, mode); p.close()
    # on the picture: a bright sky has dark words, so the ring is dark too
    p = b.page(1280, 800); p.open(DAY, settle=1); won(p); p.wait(2.5); p.key('Tab'); sky = p.js('document.documentElement.dataset.sky'); r = p.js('(()=>{const e=document.querySelector("#hero .b.main, #hero .b");e.focus();return getComputedStyle(e).outlineColor})()')
    c.ok(sky == 'bright' and r == 'rgb(7, 38, 47)', 'bright sky: the ring on the picture is the dark one', [sky, r])
    if opt.get('pics'): n = f'ring_{opt["pics"]}_bright'; p.shot(n); shots.append(n)
    # ...but the field there is dark itself, and so is the backing the links get in a short window: on those the ring stays yellow
    p.click('.b.main'); p.wait(1.6); p.js('ACT.note()'); p.wait(.6); r = p.js('(()=>{const e=document.querySelector("#parkit");e.focus();return [document.documentElement.dataset.sky, getComputedStyle(e.closest(".one")).borderTopColor]})()')
    c.ok(r == ['bright', 'rgb(255, 196, 77)'], 'bright sky: the field on the picture keeps a yellow edge', r); p.close()
    p = b.page(640, 400); p.open(DAY, settle=1); won(p); p.wait(2.5); p.click('.b.main'); p.wait(1.6); p.key('Tab')
    r = p.js('(()=>{const e=document.querySelector("#hero .links .b.link");e.focus();const s=getComputedStyle(e),l=getComputedStyle(e.parentElement);return [document.documentElement.dataset.sky, l.backgroundColor, s.outlineColor, s.outlineOffset]})()')
    c.ok(r == ['bright', 'rgba(7, 27, 34, 0.74)', 'rgb(255, 196, 77)', '-3px'], 'bright sky, short window: the ring on a link is yellow, on its dark backing', r)
    if opt.get('pics'): n = f'ring_{opt["pics"]}_short'; p.shot(n); shots.append(n); b.montage('ring_' + opt['pics'], shots, .5)
c.done()
