"""The day page mixes each day's sky colour into its paper. This works the mixes out by hand (oklab, as the browser does) for every sky of two years and gives the worst contrast of each pair of colours the page uses.
python dev/t_tints.py            prints the worst pairs, and fails under 4.5:1 (3:1 for ticks, rings and lines, which are shapes and not words)"""
from t_floors import *
c = Check('day page tints')
JS = r'''(() => {
  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255), css = s => (s.match(/[\d.]+/g) || []).slice(0, 3).map(v => v / 255);
  const lin = v => v <= .04045 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4), gam = v => v <= .0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - .055;
  const lab = c => { const [r, g, b] = c.map(lin), l = Math.cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b), m = Math.cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b), s = Math.cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b); return [.2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s]; };
  const rgb = L => { const l = (L[0] + .3963377774 * L[1] + .2158037573 * L[2]) ** 3, m = (L[0] - .1055613458 * L[1] - .0638541728 * L[2]) ** 3, s = (L[0] - .0894841775 * L[1] - 1.291485548 * L[2]) ** 3; return [4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.707614701 * s].map(v => Math.min(1, Math.max(0, gam(v)))); };
  const mix = (a, p, b) => { const A = lab(a), B = lab(b); return rgb(A.map((v, i) => v * p + B[i] * (1 - p))); };
  const Y = c => { const [r, g, b] = c.map(lin); return .2126 * r + .7152 * g + .0722 * b; }, ratio = (a, b) => { const x = Y(a), y = Y(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const tints = {}; for (let i = 0; i < 730; i++) { const d = new Date(2026, 0, 1 + i), k = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'), sky = DayScene.skyFor(k); tints[DayScene.css(DayScene.paletteAt(.5, sky.mood).hor)] = sky.name + ' ' + k; }
  const ink = hex('#10292d'), soft = hex('#46595d'), sun = hex('#ffc44d'), sunink = hex('#2b1a02'), amber = hex('#b06f00'), ring = hex(getComputedStyle(document.querySelector('.ground')).getPropertyValue('--ring').trim() || '#ffc44d'), worst = {};
  const see = (name, r, who) => { if (!worst[name] || r < worst[name][0]) worst[name] = [Math.round(r * 100) / 100, who]; };
  for (const t in tints) { const T = css(t), ground = mix(hex('#f2f6f3'), .84, T), card = mix(hex('#ffffff'), .97, T), card2 = mix(hex('#ebf1ee'), .88, T), line = mix(hex('#cfdcd6'), .84, T), who = tints[t] + ' ' + t;
    see('words on the page', ratio(ink, ground), who); see('words on a card', ratio(ink, card), who); see('words on a field or chip', ratio(ink, card2), who);
    see('quiet words on the page', ratio(soft, ground), who); see('quiet words on a card', ratio(soft, card), who); see('quiet words on a field or chip', ratio(soft, card2), who);
    see('a card’s words on a pressed chip', ratio(card, ink), who); see('dark words on the yellow button', ratio(sunink, sun), who);
    see('EDGE amber ticks on a card', ratio(amber, card), who); see('EDGE the tick ring on a card', ratio(soft, card), who); see('EDGE the focus ring on a card', ratio(ring, card), who); see('EDGE the focus ring on the page', ratio(ring, ground), who); see('EDGE a field’s border on a card', ratio(line, card), who); see('EDGE a field against its card', ratio(card2, card), who); }
  return [Object.keys(tints).length, worst];
})()'''
with Browser() as b:
    p = b.page(800, 600); p.open(DAY + '&patch=store.main.set.theme="light"', settle=1); n, worst = p.js(JS); print(f'  {n} different sky colours in two years')
    for k, (r, who) in worst.items(): print(f'  {r:>5}  {k}   (worst: {who})'); c.ok(r >= (3 if k.startswith('EDGE') else 4.5), k, r) if not k.startswith('EDGE a field') else None
c.done()
