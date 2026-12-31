/* Day winner: the living landscape.

   The page says how far along the day is (T), which day it is, and where we are. This file paints it.
   T runs: 0 night, .22 first light, .42 sunrise, .65 golden morning, 1 full day,
           1.35 golden evening, 1.55 sunset, 1.78 dusk, 2 night.

   Two stages. The land (peaks, hills, trees, cabin) never moves, so it is drawn once, layer by layer, into a
   texture whenever the size or place changes. The sky, light, mist and water are drawn every frame around it.
   Every shader is small and compiled in the background, so the page is usable before the picture arrives.
   On a computer's first visit the sky and water show as soon as they can, and the land fades in after them. */
(function () {
  'use strict';

  // ---------------------------------------------------------------- colour keys
  const KEYS = [
    { t: 0.00, zen: '#04131b', up: '#082936', low: '#0f424e', hor: '#2d6f75', glow: '#5fa39c', lit: '#3a6d75', shade: '#071d27', far: '#134350', near: '#020a0e', water: '#06212b', stars: 1.00, glowAmt: 0.30, sunY: -0.34, sunX: 0.00, mist: 0.55, light: 0.20 },
    { t: 0.22, zen: '#0a2a3e', up: '#2b5169', low: '#b26c7a', hor: '#ff9a64', glow: '#ff7f4e', lit: '#ffa07c', shade: '#2a465b', far: '#37566c', near: '#051116', water: '#143341', stars: 0.35, glowAmt: 0.95, sunY: -0.07, sunX: 0.00, mist: 0.85, light: 0.40 },
    { t: 0.42, zen: '#17527d', up: '#5f93ae', low: '#ec9c82', hor: '#ffbf72', glow: '#ff9f48', lit: '#ffd9ab', shade: '#7a7f97', far: '#64869a', near: '#0a2223', water: '#25505f', stars: 0.00, glowAmt: 1.00, sunY: 0.235, sunX: -0.01, mist: 0.90, light: 0.75 },
    { t: 0.65, zen: '#2173b3', up: '#70b2dc', low: '#f3dab4', hor: '#ffe9ba', glow: '#ffe19a', lit: '#fff5e2', shade: '#9db0c6', far: '#7fabc0', near: '#103a34', water: '#2c7089', stars: 0.00, glowAmt: 0.85, sunY: 0.42, sunX: -0.02, mist: 0.70, light: 0.92 },
    { t: 1.00, zen: '#1670c8', up: '#459ee4', low: '#a2d5f5', hor: '#e2f3fb', glow: '#fff4d2', lit: '#ffffff', shade: '#a7c2da', far: '#76abc9', near: '#174f3b', water: '#2684ac', stars: 0.00, glowAmt: 0.60, sunY: 0.66, sunX: -0.04, mist: 0.35, light: 1.00 },
    { t: 1.35, zen: '#2766a6', up: '#88adc9', low: '#f6c497', hor: '#ffd691', glow: '#ffc36d', lit: '#ffe3bd', shade: '#8f93ad', far: '#7f9cb0', near: '#10332f', water: '#2e647c', stars: 0.00, glowAmt: 0.95, sunY: 0.36, sunX: 0.02, mist: 0.60, light: 0.85 },
    { t: 1.55, zen: '#193b63', up: '#76678f', low: '#ec7c72', hor: '#ffa463', glow: '#ff7a48', lit: '#ffa984', shade: '#565277', far: '#696a88', near: '#0a1b20', water: '#35465f', stars: 0.05, glowAmt: 1.00, sunY: 0.17, sunX: 0.04, mist: 0.75, light: 0.60 },
    { t: 1.78, zen: '#092234', up: '#22435c', low: '#7a5b7d', hor: '#d98a86', glow: '#d97b74', lit: '#b98397', shade: '#24394e', far: '#365169', near: '#050f14', water: '#15303e', stars: 0.45, glowAmt: 0.80, sunY: -0.10, sunX: 0.05, mist: 0.70, light: 0.35 },
    { t: 2.00, zen: '#04131b', up: '#082936', low: '#0f424e', hor: '#2d6f75', glow: '#5fa39c', lit: '#3a6d75', shade: '#071d27', far: '#134350', near: '#020a0e', water: '#06212b', stars: 1.00, glowAmt: 0.30, sunY: -0.34, sunX: 0.05, mist: 0.55, light: 0.20 },
  ];
  const COLORS = ['zen', 'up', 'low', 'hor', 'glow', 'lit', 'shade', 'far', 'near', 'water'];
  const NUMS = ['stars', 'glowAmt', 'sunY', 'sunX', 'mist', 'light'];

  // Each day gets one of these moods. They recolour the hours around sunrise and sunset.
  const MOODS = {
    apricot: null,
    rose:   { first: { low: '#8d5f93', hor: '#ff8f9e', glow: '#ff7086', lit: '#ff9db0' }, rise: { low: '#ec93aa', hor: '#ffb9a6', glow: '#ff8f86', lit: '#ffd3d4' } },
    gold:   { first: { low: '#94706a', hor: '#ffb54e', glow: '#ff9b30', lit: '#ffc07a' }, rise: { low: '#f0b080', hor: '#ffd37c', glow: '#ffb63e', lit: '#ffe4b0' } },
    ember:  { first: { low: '#8a4552', hor: '#ff7443', glow: '#ff5630', lit: '#ff8862' }, rise: { low: '#e67a5c', hor: '#ffa455', glow: '#ff7a34', lit: '#ffc094' } },
    lilac:  { first: { low: '#755f9e', hor: '#f79fb4', glow: '#ec82a6', lit: '#cfa3de' }, rise: { low: '#b79bd0', hor: '#ffc4b8', glow: '#ff9f9c', lit: '#ecd3ee' } },
    glass:  { first: { low: '#5b8797', hor: '#ffc592', glow: '#ff9f68', lit: '#b9d4d6' }, rise: { low: '#a5cbd2', hor: '#ffdcb2', glow: '#ffb676', lit: '#f3f1e6' } },
  };
  const MOOD_LIST = ['apricot', 'rose', 'gold', 'ember', 'lilac', 'glass'];
  const SKIES = {
    clear:  { cloud: 0.10, streak: 0.0, mist: 0.9 },
    wisps:  { cloud: 0.34, streak: 1.0, mist: 0.9 },
    broken: { cloud: 0.50, streak: 0.0, mist: 0.9 },
    banks:  { cloud: 0.64, streak: 0.25, mist: 0.8 },
    mist:   { cloud: 0.22, streak: 0.5, mist: 1.9 },
  };
  const SKY_LIST = ['clear', 'wisps', 'wisps', 'broken', 'broken', 'banks', 'mist', 'mist'];
  const SKY_NAMES = {
    apricot: { clear: 'Clear apricot', wisps: 'Apricot brushstrokes', broken: 'Peach drift', banks: 'Apricot bank', mist: 'Apricot mist' },
    rose:    { clear: 'Clear rose', wisps: 'Rose ribbons', broken: 'Pink drift', banks: 'Rose bank', mist: 'Rose mist' },
    gold:    { clear: 'Clear gold', wisps: 'Gold thread', broken: 'Honey drift', banks: 'Gold-lined bank', mist: 'Gold mist' },
    ember:   { clear: 'Clear ember', wisps: 'Ember streaks', broken: 'Fire drift', banks: 'Ember bank', mist: 'Smoulder mist' },
    lilac:   { clear: 'Clear lilac', wisps: 'Lilac ribbons', broken: 'Lilac drift', banks: 'Violet bank', mist: 'Lilac mist' },
    glass:   { clear: 'Clear sea glass', wisps: 'Sea-glass veil', broken: 'Sea-glass drift', banks: 'Pearl bank', mist: 'Pearl mist' },
  };

  /* Places. Each layer is one small shader with its own numbers, listed from far to near.
     mount: explained at the shader itself
     trees: ground [base, height, frequency, offset, roughness, rise at the edges], tree [size, seed, height, extra height at the edges] */
  const PLACES = [
    { id: 'lake', name: 'Cabin Lake', need: 0, ground: 'water', layers: [
      ['mount', { SHAPE: [0.010, 0.36, 1.15, 3.1], LOOK: [0.70, 0.085, 1, -0.5], DROP: [0.62, 8] }],
      ['trees', { G: [0.022, 0.075, 2.1, 3.7], G2: [2, 0, 0], TREE: [0.0075, 17, 1, 0], GATE: [-1, 0], DEP: 0.50, PASS: 1.95, FLIP: 1 }],
      ['trees', { G: [0.010, 0.060, 2.4, 6.1], G2: [4, 0, 0], TREE: [0.0105, 23, 1, 0], GATE: [-1, 0], DEP: 0.37, PASS: 9 }],
      ['trees', { G: [0.004, 0.070, 2.7, 9.2], G2: [6, 0, 0], TREE: [0.020, 31, 0.95, 0], GATE: [-1, 0], DEP: 0.24, PASS: 9 }],
      ['trees', { G: [-0.004, 0.010, 5, 0], G2: [0, 0.040, 0], TREE: [0.045, 71, 0.50, 1.35], GATE: [0.32, 0], DEP: 0.03, PASS: 9 }],
      ['cabin', {}],
    ] },
    { id: 'coast', name: 'The Coast', need: 3, ground: 'water', surf: 1, layers: [
      ['trees', { G: [-0.020, 0, 1.1, 1.7], G2: [3, 0.085, -1], TREE: [0, 0, 0, 0], GATE: [-1, 0], DEP: 0.80, PASS: 9 }],
      ['cliff', {}],
      ['stack', { LAYER: 0 }], ['stack', { LAYER: 1 }], ['stack', { LAYER: 2 }], ['stack', { LAYER: 3 }], ['stack', { LAYER: 4 }],
      ['trees', { G: [-0.028, 0.030, 4, 8], G2: [8, 0.130, -1], TREE: [0.050, 19, 0, 1.25], GATE: [-1, 0], DEP: 0.05, PASS: 9 }],
    ] },
    { id: 'desert', name: 'Red Mesa', need: 7, ground: 'sand', layers: [
      ['mesa', { LAYER: 0 }], ['mesa', { LAYER: 1 }], ['mesa', { LAYER: 2 }], ['mesa', { LAYER: 3 }],
      ['trees', { G: [0.006, 0.016, 2, 4], G2: [4, 0, 0], TREE: [0, 0, 0, 0], GATE: [-1, 0], DEP: 0.12, PASS: 9 }],
      ['cactus', { LAYER: 0 }], ['cactus', { LAYER: 1 }], ['cactus', { LAYER: 2 }], ['cactus', { LAYER: 3 }], ['cactus', { LAYER: 4 }],
      ['tent', {}],
    ] },
    { id: 'pines', name: 'High Pines', need: 14, ground: 'water', layers: [
      ['mount', { SHAPE: [0.070, 0.36, 1.15, 52.1], LOOK: [0.66, 0.15, 1, -0.7], DROP: [0.50, 8] }],
      ['trees', { G: [0.105, 0.060, 1.5, 0], G2: [0, 0, 0], TREE: [0.017, 11, 1, 0], GATE: [-1, 0], DEP: 0.68, PASS: 9 }],
      ['trees', { G: [0.077, 0.060, 1.9, 4.1], G2: [3, 0.016, 0], TREE: [0.0285, 34, 1, 0.42], GATE: [-1, 0], DEP: 0.52, PASS: 9 }],
      ['trees', { G: [0.049, 0.060, 2.3, 8.2], G2: [6, 0.032, 0], TREE: [0.040, 57, 1, 0.84], GATE: [-1, 0], DEP: 0.36, PASS: 9 }],
      ['tower', {}],
      ['trees', { G: [0.021, 0.060, 2.7, 12.3], G2: [9, 0.048, 0], TREE: [0.0515, 80, 0.9, 1.1], GATE: [-1, 0.10], DEP: 0.20, PASS: 9 }],
      ['trees', { G: [-0.018, 0.050, 3.1, 16.4], G2: [12, 0.064, 0], TREE: [0.063, 103, 0.8, 1.7], GATE: [0.30, 0.24], DEP: 0.04, PASS: 9 }],
    ] },
    { id: 'city', name: 'City Water', need: 25, ground: 'water', layers: [
      ['blocks', { LAYER: 0 }], ['blocks', { LAYER: 1 }], ['blocks', { LAYER: 2 }], ['blocks', { LAYER: 3 }],
    ] },
    { id: 'above', name: 'Above the Clouds', need: 40, ground: 'cloud', layers: [
      ['mount', { SHAPE: [-0.030, 0.44, 1.0, 57.7], LOOK: [0.84, 0.06, 1, -0.6], DROP: [0.60, 5] }],
      ['mount', { SHAPE: [-0.070, 0.34, 1.3, 30.7], LOOK: [0.64, 0.06, 1, -0.6], DROP: [0.70, 4] }],
    ] },
  ];

  // ---------------------------------------------------------------- helpers
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
  const lin = c => c.map(v => v * v);            // cheap "linear light": square in, square root out
  const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
  const ease = k => k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;

  /** The sky a given date gets. The same date always gives the same sky, on every device. */
  function skyFor(date) {
    const h = hash('sky:' + date);
    const mood = MOOD_LIST[h % MOOD_LIST.length];
    const sky = SKY_LIST[(h >>> 8) % SKY_LIST.length];
    const rare = (h >>> 16) % 11 === 0;          // about one day in eleven gets a showier night
    return { mood, sky, rare, seed: (h >>> 4) % 997, name: SKY_NAMES[mood][sky] };
  }

  /** Snow in winter, turning leaves in autumn. Real snowfall on about a third of winter days, and always on Christmas. */
  function seasonFor(date, place) {
    const m = +date.slice(5, 7), h = hash('weather:' + date), k = { lake: 1, pines: 1, city: 0.5 }[place] || 0;
    const winter = m === 12 || m <= 2, falling = winter && k && (holiday(date) || h % 3 === 0);
    return { white: winter ? k * 0.95 : m === 3 || m === 11 ? k * 0.25 : 0, falling: falling ? 1 : 0, leaf: (m === 10 || m === 11 || (m === 9 && +date.slice(8) > 20)) && k === 1 ? 0.9 : 0, winter };
  }
  const holiday = date => /-12-(2[0-6])$/.test(date);

  /* Now and then something passes through. Drawn in a 100 by 100 box, feet at the bottom.
     x: across the picture, y: height above the horizon, dep: how far away.
     Whoever is at the shore is nearly black, and keeps to the gap in the tall trees, on a phone and on a computer. */
  const shade = (c, v, g) => { c.fillStyle = c.strokeStyle = `rgb(${Math.round(v * 255)},${Math.round((g || 0) * 255)},0)`; };
  const disc = (c, x, y, rx, ry, a) => { c.beginPath(); c.ellipse(x, y, rx, ry || rx, a || 0, 0, 7); c.fill(); };
  const line = (c, w, pts) => { c.lineWidth = w; c.lineCap = c.lineJoin = 'round'; c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.stroke(); };
  const shape = (c, d) => c.fill(new Path2D(d));
  const VISITORS = {
    canoe: { name: 'A canoe is out', dep: 0.05, size: 0.100, y: -0.002, x: s => 0.32 + s.cabin * 0.35, draw(c) { shade(c, 0.06); shape(c, 'M39 87 L43 62 Q50 55 58 62 L62 87Z'); disc(c, 50.5, 48.5, 7.5); line(c, 4.4, [[46, 65], [59, 72], [70, 64]]); line(c, 4.4, [[56, 63], [66, 53]]); shade(c, 0.36, 0.32); shape(c, 'M2 72 Q9 84 24 85 H76 Q91 84 98 72 Q98 91 82 98 H18 Q2 91 2 72Z'); shade(c, 0.06); line(c, 3, [[65, 48], [77, 88]]); disc(c, 78, 90, 4.2, 9, -0.29); } },
    deer: { name: 'A deer is at the shore', dep: 0.03, size: 0.078, y: 0.002, x: s => 0.32 + s.cabin * 0.35, draw(c) { shade(c, 0.06); shape(c, 'M52 46 Q68 48 80 46 Q87 49 86 59 L82 67 Q72 63 62 66 Q50 70 43 65 Q37 58 36 50 L30 33 L39 27 Q43 40 52 46Z'); shape(c, 'M40 27 Q35 20 28 23 L16 30 Q14 34 18 35 L30 36 Q38 36 40 27Z'); shape(c, 'M37 26 L50 19 L42 31Z'); shape(c, 'M84 48 L91 58 L85 61Z'); line(c, 2.4, [[33, 23], [35, 13], [28, 3]]); line(c, 2.4, [[35, 13], [41, 3]]); line(c, 2.4, [[37, 23], [47, 13], [49, 2]]); line(c, 2.4, [[47, 13], [58, 8]]); shape(c, 'M41 58 L50 62 L48 79 L48.5 98 H44.5 L44 79Z'); shape(c, 'M48 62 L56 62 L53.5 79 L55.5 98 H51.5 L49.5 79Z'); shape(c, 'M69 60 L84 55 L82 69 L77 79 L79 98 H75 L73 79Z'); shape(c, 'M76 58 L86 54 L87 70 L83.5 79 L86.5 98 H82.5 L79.5 79Z'); } },
    balloon: { name: 'A balloon is up', dep: 0.36, size: 0.125, y: 0.27, x: s => s.sunAt - 0.17, draw(c) { shade(c, 0.62); shape(c, 'M50 2 C84 2 94 30 86 50 C79 65 62 74 58 82 L42 82 C38 74 21 65 14 50 C6 30 16 2 50 2Z'); shade(c, 0.95); shape(c, 'M50 2 C64 2 68 30 64 50 C61 65 54 74 54 82 L46 82 C46 74 39 65 36 50 C32 30 36 2 50 2Z'); shade(c, 0.35); line(c, 1.4, [[44, 82], [45, 90]]); line(c, 1.4, [[56, 82], [55, 90]]); shape(c, 'M43 89 H57 L55.5 99 H44.5Z'); } },
    sail: { name: 'A sailboat is out', dep: 0.12, size: 0.110, y: -0.004, x: s => s.sunAt - 0.12, draw(c) { shade(c, 0.95); shape(c, 'M50 4 Q30 44 12 78 L50 78Z'); shade(c, 0.70); shape(c, 'M55 16 Q72 48 82 78 L55 78Z'); shade(c, 0.22); line(c, 2, [[52.5, 2], [52.5, 86]]); shape(c, 'M6 84 H94 L82 99 H20Z'); } },
    whale: { name: 'A whale is passing', dep: 0.22, size: 0.075, y: -0.004, x: s => s.sunAt - 0.17, draw(c) { shade(c, 0.34); shape(c, 'M42 99 Q47 70 44 56 Q28 56 6 32 Q30 26 50 42 Q70 26 94 32 Q72 56 56 56 Q53 70 58 99Z'); } },
    heron: { name: 'A heron is fishing', dep: 0.03, size: 0.070, y: -0.006, x: s => 0.33 + s.cabin * 0.15, draw(c) { shade(c, 0.06); disc(c, 56, 52, 20, 9.5, 0.35); line(c, 4.6, [[42, 46], [33, 34], [40, 22], [34, 12]]); disc(c, 34, 11, 5, 3.6); shape(c, 'M31 9 L10 15 L31 14Z'); line(c, 2.2, [[54, 60], [52, 99]]); line(c, 2.2, [[60, 60], [61, 99]]); } },
    coyote: { name: 'A coyote is singing', dep: 0.02, size: 0.062, y: 0.014, x: s => 0.32 + s.cabin * 0.35, draw(c) { shade(c, 0.06); shape(c, 'M25 98 Q17 84 25 70 Q33 55 47 45 Q44 33 53 25 L61 19 L77 2 L81 5 L73 16 L84 11 L85 15 L71 29 Q67 36 67 46 Q69 60 64 78 L65 93 L70 98 H57 L55 80 Q52 88 47 92 L51 98Z'); shape(c, 'M57 23 L42 17 L50 32Z'); shape(c, 'M28 86 Q13 86 3 98 H30Z'); } },
    glider: { name: 'A glider is up', dep: 0.30, size: 0.085, y: 0.36, x: s => s.sunAt - 0.19, draw(c) { shade(c, 0.9); shape(c, 'M2 46 L52 26 L98 52 L56 44Z'); shade(c, 0.3); line(c, 1.6, [[52, 34], [44, 60]]); line(c, 1.6, [[56, 38], [62, 60]]); line(c, 1.6, [[44, 60], [62, 60]]); line(c, 5, [[34, 58], [62, 55]]); disc(c, 67, 54, 4); } },
  };
  const WHO = { lake: ['canoe', 'deer', 'heron', 'balloon'], coast: ['sail', 'whale', 'heron'], desert: ['coyote', 'balloon'], pines: ['deer', 'canoe', 'heron'], city: ['sail', 'balloon'], above: ['glider', 'balloon'] };
  /** About two days in five, something is out there. Same for everyone on the same date and in the same place. */
  function visitorFor(date, place) {
    const h = hash('visitor:' + date), list = WHO[place]; if (!list || h % 5 > 1) return null;
    const id = list[(h >>> 6) % list.length]; return { id, name: VISITORS[id].name };
  }

  /** Moon phase, 0 new .. .5 full .. 1 new, from a known new moon (2000-01-06 18:14 UTC). */
  function moonPhase(date) {
    const days = (new Date(date + 'T04:00:00Z').getTime() - Date.UTC(2000, 0, 6, 18, 14)) / 864e5;
    const p = (days / 29.530588853) % 1;
    return p < 0 ? p + 1 : p;
  }

  function paletteAt(T, moodName) {
    T = clamp(T, 0, 2);
    let i = 0;
    while (i < KEYS.length - 2 && T > KEYS[i + 1].t) i++;
    const mood = MOODS[moodName];
    const tint = key => {
      if (!mood) return key;
      if (key.t === 0.22 || key.t === 1.78) return Object.assign({}, key, mixIn(key, mood.first, key.t === 0.22 ? 1 : 0.45));
      if (key.t === 0.42) return Object.assign({}, key, mood.rise);
      if (key.t === 1.55) return Object.assign({}, key, mixIn(key, mood.first, 0.55));
      if (key.t === 0.65 || key.t === 1.35) return Object.assign({}, key, mixIn(key, mood.rise, 0.35));
      return key;
    };
    const a = tint(KEYS[i]), b = tint(KEYS[i + 1]);
    const k = clamp((T - a.t) / (b.t - a.t), 0, 1);
    const out = {};
    for (const c of COLORS) { const x = toRgb(a[c]), y = toRgb(b[c]); out[c] = x.map((v, j) => lerp(v, y[j], k)); }
    for (const n of NUMS) out[n] = lerp(a[n], b[n], k);
    return out;
  }
  const toRgb = c => typeof c === 'string' ? rgb(c) : c;
  function mixIn(key, tint, k) {
    const o = {};
    for (const c in tint) { const x = toRgb(key[c]), y = rgb(tint[c]); o[c] = x.map((v, j) => lerp(v, y[j], k)); }
    return o;
  }
  const css = c => 'rgb(' + c.map(v => Math.round(clamp(v, 0, 1) * 255)).join(',') + ')';

  // ---------------------------------------------------------------- shaders
  const VERT = 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';

  // Smooth noise comes from one small random texture, which keeps every shader short and quick.
  const NOISE = `
  precision highp float;
  uniform sampler2D NOISE;
  uniform vec2 R;
  float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
  float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  float n2(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return texture2D(NOISE,(i+f+.5)/256.).r;}
  float n1(float x){float i=floor(x),f=x-i;f=f*f*(3.-2.*f);return texture2D(NOISE,vec2((i+f+.5)/256.,.6191)).r;}
  `;

  /* Land layers all write the same four numbers. Red: how far away (0 near, 1 far). Green: light and dark on
     the surface. Blue: snow on far layers, lit windows on near ones. Alpha: how much of the pixel is land. */
  const LANDLIB = NOISE + `
  uniform float CABIN,SUNX,PASS,LAYER,FLIP;
  float asp(){return R.x/R.y;}
  float px(){return 1./R.y;}
  vec2 at(){return vec2((gl_FragCoord.x-.5*R.x)/R.y,gl_FragCoord.y/R.y);}
  float lx(float x){return PASS>8.?x:FLIP>.5?PASS+.12*smoothstep(1.5,.8,asp())-(x-SUNX):x-SUNX+PASS;}
  float soft(float x,float k){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n1(x+k);x*=2.1;a*=.46;k+=5.3;}return s;}
  float ridged(float x,float k){float a=.5,s=0.,w=1.;for(int i=0;i<7;i++){float n=1.-abs(2.*n1(x+k)-1.);n*=n;s+=a*n*w;w=clamp(n*1.7,0.,1.);x*=2.07;a*=.5;k+=7.7;}return s;}
  float rid2(vec2 p){float a=.5,s=0.;for(int i=0;i<6;i++){float n=1.-abs(2.*n2(p)-1.);s+=a*n*n;p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.52;}return s;}
  float box(vec2 p,vec2 c,vec2 b){vec2 d=abs(p-c)-b;return max(d.x,d.y);}
  void put(float dep,float light,float special,float c){gl_FragColor=vec4(vec3(dep,clamp(light,0.,1.),special)*c,c);}
  `;

  const LAND = {
    /* A range of mountains, in two short steps, because one long shader keeps the graphics driver busy for seconds.
       First the ground itself, as a map: across is the picture's width and a bit more, up is distance. It holds the height twice, rough and in full detail.
       SHAPE: base, tallest, frequency, which stretch of country. LOOK: distance, snowline, snow, how far to slide along on a narrow screen.
       DROP: how much lower and how wide the gap is where the sun comes up (deeper and tighter on a phone, where the sun stays low). */
    relief: LANDLIB + `
    uniform vec4 SHAPE,LOOK; uniform vec2 DROP,SIZE;
    vec3 slope(vec2 p){                       // smooth noise, and which way it leans
      vec2 i=floor(p),f=p-i,u=f*f*f*(f*(f*6.-15.)+10.),w=30.*f*f*(f*(f-2.)+1.); vec4 t=texture2D(NOISE,(i+.5)/256.); float k=t.r-t.g-t.b+t.a;
      return vec3(t.r+(t.g-t.r)*u.x+(t.b-t.r)*u.y+k*u.x*u.y,w*(vec2(t.g-t.r,t.b-t.r)+k*u.yx));
    }
    float rise(float s){s=max(s*s*.95-.05,0.);return s<.55?s:.55+.45*(1.-exp((.55-s)/.45));}
    vec2 pack(float h){h=clamp(h,0.,.999)*255.;return vec2(floor(h)/255.,fract(h));}
    void main(){
      vec2 uv=gl_FragCoord.xy/SIZE; float x=uv.x*(asp()+.6)-.5*asp()-.1-SUNX,z=1.+1.6*uv.y,slim=smoothstep(1.35,.8,asp());
      vec2 q=vec2(x*z,z)*SHAPE.z+vec2(SHAPE.w+LOOK.w*slim,SHAPE.w*.37),d=vec2(0.); float s=0.,a=1.,rough=0.;
      for(int i=0;i<9;i++){vec3 n=slope(q); d+=n.yz; s+=a*n.x/(1.+dot(d,d)); a*=.5; q=mat2(1.6,-1.2,1.2,1.6)*q; if(i==4)rough=s;}   // detail counts for less where it's already steep, which is what weather does to rock
      float m=(1.-mix(DROP.x,.93,slim)*exp(-x*x*mix(DROP.y,20.,slim)))*smoothstep(1.,1.85,z)*(1.-.6*smoothstep(1.95,2.6,z));
      gl_FragColor=vec4(pack(rise(rough)*m),pack(rise(s)*m));
    }`,

    // Then the view across it: every pixel looks into the map until it meets the ground, and the ground is lit from the sun's side with its own shadows.
    mount: LANDLIB + `
    uniform sampler2D RELIEF; uniform vec4 SHAPE,LOOK; uniform vec2 SIZE;
    float rough(vec2 m){vec2 t=texture2D(RELIEF,m).rg;return (t.x+t.y/255.)*SHAPE.y*1.9;}
    float fine(vec2 m){vec2 t=texture2D(RELIEF,m).ba;return (t.x+t.y/255.)*SHAPE.y*1.9;}
    float across(float x){return (x+.5*asp()+.1)/(asp()+.6);}
    void main(){
      vec2 p=at(); float e=px(); if(p.y>SHAPE.x+SHAPE.y*1.1)discard;
      float u=across(p.x),best=-1.,v=0.,hit=0.,was=-1.;
      for(int i=0;i<72;i++){float f=float(i)/71.,t=SHAPE.x+rough(vec2(u,f))/(1.+1.6*f)-p.y; if(t>best){best=t;v=f;} if(t>0.){hit=1.;v=clamp(f-t/(t-was)/71.,0.,1.);break;} was=t;}
      float c=max(hit,smoothstep(-1.6*e,0.,best)); if(c<=0.)discard;
      vec2 s=1.5/SIZE,m=vec2(u,v); float z=1.+1.6*v,x=p.x-SUNX,h=fine(m);
      float hx=(fine(m+vec2(s.x,0.))-fine(m-vec2(s.x,0.)))/(2.*s.x*(asp()+.6))/z,hz=(fine(m+vec2(0.,s.y))-fine(m-vec2(0.,s.y)))/(3.2*s.y)-x*hx;
      vec3 n=normalize(vec3(-hx,1.,-hz)),L=normalize(vec3(.80,.44,-.42)); float sh=1.;
      for(int i=1;i<13;i++){float t=.012+.034*float(i),z2=max(z+L.z*t,1.); sh=min(sh,.25+9.*(h+L.y*t-rough(vec2(across((x*z+L.x*t)/z2+SUNX),(z2-1.)/1.6)))/t);}
      float lam=max(dot(n,L),0.)*clamp(sh,0.,1.),r=n2(p*vec2(260.,220.)),high=h/z;
      float l=.13+.74*lam+.15*n.y+.05*(r-.5);
      float snow=smoothstep(LOOK.y-.02,LOOK.y+.07,high+.05*(r-.5))*smoothstep(.40,.62,n.y+.35*high+.10*(r-.5));
      put(mix(LOOK.x-.16,LOOK.x,smoothstep(1.2,2.1,z)),l,snow*LOOK.z,c);
    }`,

    // rolling ground, with a row of conifers on it when TREE.x is above zero
    trees: LANDLIB + `
    uniform vec4 G,TREE; uniform vec3 G2; uniform vec2 GATE; uniform float DEP;
    float edge(float x){float n=x/(asp()*.5);return smoothstep(.45,1.05,G2.z<-.5?-n:abs(n));}
    float ground(float x){float e=edge(x);return G.x+G.y*soft(lx(x)*G.z+G.w,G2.x)+G2.y*e*e;}
    float tall(float x){float e=edge(x);return (TREE.z+TREE.w*e)*step(GATE.x,e+.55*n1(x*7.+2.))*smoothstep(GATE.y*.4-.001,GATE.y,abs(x/(asp()*.5)-.08));}
    float pine(vec2 q,float k,float s){       // x from -.5 to .5, y from 0 at the foot to 1 at the tip
      float t=9.+6.*h11(k*3.7),f=fract(q.y*t+.12*sin(q.x*40.+k));
      float w=(1.-q.y)*.235*(.40+.60*(1.-f))*(.80+.20*sin(q.y*3.1416+.6))+.007;
      w*=.70+.60*n1(q.y*37.+k*9.+(q.x>0.?17.:0.));
      w=q.y<.055?.016:w;
      return smoothstep(s,-s,abs(q.x)-w)*step(-.06,q.y)*step(q.y,1.);
    }
    void main(){
      vec2 p=at(); float c=smoothstep(-px(),px(),ground(p.x)-p.y),bare=c;
      if(TREE.x>.0){
        float i=floor(p.x/TREE.x);
        for(int j=-3;j<=3;j++){
          float n=i+float(j),r=h11(n*1.7+TREE.y),r2=h11(n*2.9+TREE.y+11.),cx=(n+.5+(r-.5)*.9)*TREE.x;
          float am=tall(cx),hgt=max(TREE.x*(1.7+2.5*r2*r2)*am,.0001);
          vec2 q=vec2((p.x-cx)/hgt,(p.y-ground(cx)+TREE.x*.10)/hgt);
          c=max(c,pine(q,n+TREE.y,px()/hgt*.8)*step(.1,am));
        }
      }
      if(c<=0.)discard;
      float g=n2(vec2(p.x*150.,p.y*90.)),f_=n2(vec2(p.x*330.+p.y*90.,p.y*300.));
      put(DEP,TREE.x>.0?mix(.17+.22*g+.14*f_,.50+.12*g,bare*step(c,bare+.001)):.24+.34*g,0.,c);
    }`,

    cabin: LANDLIB + `
    void main(){
      vec2 k=at()-vec2((CABIN-.5)*asp(),.004); float e=px();
      float body=box(k,vec2(0.,.0125),vec2(.026,.0125)),roof=max(abs(k.x)*.62+(k.y-.047),.0225-k.y),chim=box(k,vec2(.014,.040),vec2(.0032,.009));
      float c=smoothstep(e,-e,min(min(body,roof),chim)); if(c<=0.)discard;
      float win=smoothstep(e,-e,min(box(k,vec2(-.0125,.0125),vec2(.0048,.0056)),box(k,vec2(.0115,.0125),vec2(.0048,.0056))));
      float door=smoothstep(e,-e,box(k,vec2(0.,.0085),vec2(.0034,.0085)));
      put(.05,mix(mix(.34,.1,door)+.14*step(.0225,k.y),1.,win),win,c);
    }`,

    // the right-hand headland and its lighthouse, whose lamp is your light
    cliff: LANDLIB + `
    float land(float x){float r=smoothstep(.02,.98,x/(asp()*.5));return -.012+.235*r*r*(.72+.42*ridged(x*1.25+4.,5.))+.010*r*n1(x*60.);}
    void main(){
      vec2 p=at(); float e=px(),h=land(p.x),c=smoothstep(-e,e,h-p.y),v=h-p.y;
      float rock=rid2(vec2(p.x*13.+1.5*n1(p.y*22.),p.y*4.)),grass=smoothstep(.016,.004,v-.010*n1(p.x*70.));
      vec3 o=vec3(mix(.52,.40,grass),mix(.12+.75*rock,.30,grass),0.);
      float x=.66*asp()*.5; vec2 k=p-vec2(x,land(x)-.004);
      float body=max(abs(k.x)-(.0088-.045*k.y),max(-k.y-.01,k.y-.066)),lamp=box(k,vec2(0.,.0725),vec2(.0056,.0066));
      float cap=max(abs(k.x)*.9+(k.y-.0875),.0785-k.y),rail=box(k,vec2(0.,.0655),vec2(.0088,.0011));
      float t=smoothstep(e,-e,min(min(body,cap),rail)),l=smoothstep(e,-e,lamp);
      o=mix(o,vec3(.30,mix(.95,.40,step(.5,fract(k.y*45.))*step(k.y,.064)),0.),t); o=mix(o,vec3(.10,1.,1.),l);
      c=max(c,max(t,l)); if(c<=0.)discard;
      put(o.x,o.y,o.z,c);
    }`,

    stack: LANDLIB + `
    void main(){
      vec2 p=at(); float f=LAYER,e=px(),r=h11(f*5.+2.);
      float cx=(f>3.5?-.50:-.10+.155*f+.05*h11(f+3.))*asp()*.5,hh=.050+.120*r*r,w=.016+.020*h11(f*7.+1.),y=p.y/hh;
      float ww=w*(1.-.42*pow(clamp(y,0.,1.),1.4)+.30*(n1(p.y*70.+f*9.)-.5)+.16*(n1(p.y*190.+f)-.5))+.004;
      float d=abs(p.x-cx-(y-.3)*w*(h11(f*3.3)-.5)*.35)-ww;
      float top=p.y-hh*(1.+.10*sin((p.x-cx)/w*2.3+f*2.))-.004*n1(p.x*160.);
      float c=smoothstep(e,-e,max(d,top)); if(c<=0.)discard;
      put(.34-.045*f,.10+.62*rid2(vec2((p.x-cx)*34.,p.y*13.+f*4.))+.25*smoothstep(-1.,1.,(p.x-cx)/w),0.,c);
    }`,

    mesa: LANDLIB + `
    void main(){
      vec2 p=at(); float f=LAYER,e=px(),x=(p.x-SUNX)*(1.05+.38*f)+f*7.+1.02+.05*sin(f*4.);   // every range leaves a gap where the sun comes up
      float id=floor(x),u=fract(x)-.5,r=h11(id+f*13.),r2=h11(id*3.+f*2.);
      float wd=mix(.07,.27,r2*r2),hh=(.250-.050*f)*(.50+.62*r)*(.85+.6*(.27-wd))*(r<.16?.25:1.);
      u+=(h11(id*5.)-.5)*.18;
      float d=abs(u)/wd+.05*(n1(p.y*95.+id*7.)-.5)+.04*(n1(x*46.)-.5)*step(.2,wd);
      float cliff=1.-smoothstep(.93,1.10,d),notch=.10*step(.62,n1(x*(8.+6.*r)+f*3.))*step(.10,wd);
      float talus=.40*pow(clamp(1.-(d-1.)/(1.6+1.2*(1.-r2)),0.,1.),1.9);
      float m=hh*max(cliff*(1.-notch),talus)+.004*n1(x*60.)+.010+.008*soft(p.x*3.,f);
      float c=smoothstep(-e,e,m-p.y); if(c<=0.)discard;
      float v=clamp(p.y/hh,0.,1.2),band=n1(p.y*54.+1.4*n1(p.x*7.+id)+id*3.),side=smoothstep(-1.,1.,u/wd);
      float split=n2(vec2(x*15.+1.2*n1(p.y*26.+id),p.y*2.2+id)),deep=smoothstep(.55,.20,split);   // long uneven clefts, not a grid
      float l=mix(.26+.16*n2(vec2(x*34.,p.y*30.))+.20*side,.20+.40*side+.16*smoothstep(.35,.75,band)*smoothstep(.55,.95,v)+.16*split-.22*deep,smoothstep(.36,.46,v));
      put(.88-.20*f,l,0.,c);
    }`,

    cactus: LANDLIB + `
    void main(){
      vec2 p=at(); float f=LAYER,e=px(),cx=(h11(f*3.1+2.)*2.-1.)*asp()*.5; if(abs(cx-SUNX)<.14)cx-=.34;
      float hh=.040+.060*h11(f*1.9+5.)*(.6+1.1*abs(cx/(asp()*.5))),w=hh*.062; vec2 k=p-vec2(cx,.004);
      float t=max(abs(k.x)-w,max(-k.y,k.y-hh)); t=min(t,length(k-vec2(0.,hh))-w);
      float s=h11(f*7.7)>.5?1.:-1.;
      for(int a=0;a<2;a++){float A=float(a);s=A>.5?-s:s;
        float ay=hh*(.36+.22*h11(f*4.4+A*3.)),ln=hh*(.24+.14*h11(f+A)),far_=A>.5&&h11(f*9.1)<.45?1.:0.;
        t=min(t,far_+box(k,vec2(s*hh*.11,ay),vec2(hh*.11,w*.72)));
        t=min(t,far_+max(abs(k.x-s*hh*.215)-w*.76,max(ay-w*.7-k.y,k.y-ay-ln)));
        t=min(t,far_+length(k-vec2(s*hh*.215,ay+ln))-w*.76);}
      float c=smoothstep(e,-e,t); if(c<=0.)discard;
      put(.02,.22+.30*step(0.,k.x)+.2*step(.5,fract(k.x/w*2.)),0.,c);
    }`,

    tent: LANDLIB + `
    void main(){
      vec2 k=at()-vec2((CABIN-.5)*asp(),.010); float e=px(),t=max(abs(k.x)*1.05+(k.y-.030),-k.y);
      float c=smoothstep(e,-e,t); if(c<=0.)discard;
      float glow=smoothstep(0.,.016,-t),flap=smoothstep(e,-e,abs(k.x)*2.8+(k.y-.026));
      put(.04,.5+.5*glow,(.30+.60*glow)*(1.-.55*flap),c);
    }`,

    tower: LANDLIB + `
    void main(){
      vec2 k=at()-vec2((CABIN-.5)*asp(),.050); float e=px(),lean=.0125+.0136*(.105-k.y);
      float legs=min(abs(abs(k.x)-lean)-.0016,max(abs(fract(k.y*28.+abs(k.x)*36.)-.5)*.036-.0012,abs(k.x)-lean));
      legs=max(legs,max(-k.y-.03,k.y-.105));
      float room=min(box(k,vec2(0.,.118),vec2(.019,.0135)),box(k,vec2(0.,.1045),vec2(.025,.0014))),roof=max(abs(k.x)*.42+(k.y-.146),.131-k.y);
      float c=smoothstep(e,-e,min(min(legs,room),roof)); if(c<=0.)discard;
      float win=smoothstep(e,-e,box(vec2(abs(k.x),k.y),vec2(.0085,.119),vec2(.0062,.0072)));
      put(.14,mix(.34,1.,win),win,c);
    }`,

    blocks: LANDLIB + `
    void main(){
      vec2 p=at(); float f=LAYER,e=px(),w=.052-.004*f,x=p.x/w+f*7.7+3.,id=floor(x),u=fract(x);
      float r=h11(id*1.3+f*17.),r2=h11(id*2.1+f*5.),cx=(id+.5-f*7.7-3.)*w,cn=cx/(asp()*.5);
      float mid=1.-.60*smoothstep(.05,.95,abs(cn-.10));
      mid*=1.-(f<2.?.70:.55)*exp(-pow((cx-SUNX)*8.,2.));          // a gap between the towers for the sun
      float hh=(.045+.32*r*r*mid)*(1.-.17*f)+.018,hf=.36+.14*r2,d=abs(u-.5),st=r2>.55?hh*(d<hf*.55?1.:.86):hh;
      float top=max(max(d<hf?st:0.,(r>.86&&d<.035)?hh*1.22:0.),.006+.004*n1(p.x*30.));
      float c=smoothstep(-e,e,top-p.y); if(c<=0.)discard;
      vec2 g=vec2(u*(9.+floor(6.*r2)),p.y*(155.-14.*f)),gi=floor(g),gf=fract(g);
      float lit=step(.60+.06*f,h21(gi+id*3.1+f*11.));
      float pane=step(.22,gf.x)*step(gf.x,.78)*step(.25,gf.y)*step(gf.y,.72)*step(d,hf*.86)*step(p.y,top-.010);
      put(.78-.21*f,.24+.42*(u>.5?1.:0.)+.10*h21(gi),pane*lit*(.55+.45*h21(gi+9.))*(f<2.?.55:1.),c);
    }`,
  };

  // a visitor: red is light and dark, green is glow, alpha is the shape
  LAND.sprite = LANDLIB + `
    uniform sampler2D SPRITE; uniform vec4 BOX; uniform float DEP;
    void main(){
      vec2 q=(at()-BOX.xy)/BOX.zw+vec2(.5,0.); if(q.x<0.||q.x>1.||q.y<0.||q.y>1.)discard;
      vec4 t=texture2D(SPRITE,vec2(q.x,1.-q.y)); if(t.a<.01)discard;
      put(DEP,t.r/max(t.a,.01),t.g/max(t.a,.01),t.a);
    }`;

  // Everything that moves: sky, sun, moon, clouds, the light on the land, and the ground plane in front.
  const MAIN = NOISE + `
  uniform float HZ,TIME,SEED;
  uniform vec2 SUN; uniform float CABINX;
  uniform vec3 cZen,cUp,cLow,cHor,cGlow,cLit,cShade,cFar,cNear,cWater,cPage;
  uniform float STARS,GLOW,MIST,LIGHT,CLOUD,STREAK,HOME,PULSE,MOON,MOONX,MOONY,FADE,RARE,CALM,UP,SURF,RED,TOWN,WHITE,SNOWF,SMOKE,BOW,LEAF,RICH;
  uniform sampler2D LANDTEX;
  float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n2(p);p=mat2(1.62,1.18,-1.18,1.62)*p+3.7;a*=.5;}return s;}
  float fbm3(vec2 p){float a=.5,s=0.;for(int i=0;i<3;i++){s+=a*n2(p);p=mat2(1.62,1.18,-1.18,1.62)*p+3.7;a*=.5;}return s;}
  vec3 warm(float x){float d=x-SUN.x;return mix(cHor,cGlow,exp(-d*d*2.4)*.55*GLOW);}   // the horizon, hotter toward the sun
  float grid(vec2 p,float s,float cut,float tight){                                    // a scatter of stars
    vec2 q=p*s+SEED,i=floor(q),f=q-i-.5; float h=h21(i);
    vec2 o=(vec2(h21(i+3.),h21(i+7.))-.5)*.7;
    return step(cut,h)*exp(-dot(f-o,f-o)*tight)*(.72+.28*sin(TIME*(1.2+2.*h21(i+1.))+h*60.));
  }

  vec3 sky(vec2 p){
    float y=max(p.y-HZ,0.),e=y/(1.-HZ);
    vec2 g=vec2(SUN.x,max(SUN.y,HZ-.015)),d=p-g; float r=length(d);
    vec3 c=mix(warm(p.x),cLow,smoothstep(0.,.30,e));
    c=mix(c,cUp,smoothstep(.12,.62,e));
    c=mix(c,cZen,smoothstep(.42,1.05,e));
    c=mix(c,mix(cLow,cGlow,.55),exp(-dot(d*vec2(.75,1.7),d*vec2(.75,1.7))*2.6)*GLOW*.62);

    // night: stars, the band of the galaxy, a shooting star now and then, northern lights on rare nights
    //<
    float up=smoothstep(.05,.55,e)*STARS*RICH;
    float band=exp(-pow((p.y-.62-.35*p.x)*3.2,2.));
    c+=vec3(.55,.80,.82)*band*fbm3(p*7.+SEED)*.045*up;
    c+=(vec3(.80,.95,1.)*grid(p,74.,.965-.03*band,150.)*.55+vec3(1.,.95,.86)*grid(p+3.3,38.,.982,90.)*1.15)*up;
    float ti=floor(TIME/9.),tf=TIME-ti*9.;
    vec2 a=vec2((h11(ti*3.1+SEED)-.5)*1.4,.86+.08*h11(ti*1.7)),dir=normalize(vec2(h11(ti)>.5?1.:-1.,-.42));
    vec2 q=p-a-dir*tf*.62; float al=dot(q,-dir),pe=abs(dot(q,vec2(-dir.y,dir.x)));
    c+=vec3(.9,1.,1.)*step(0.,al)*exp(-al*13.)*exp(-pe*900.)*sin(clamp(tf/1.1,0.,1.)*3.1416)*1.1*STARS*RICH*step(.62-RARE,h11(ti+SEED));
    float w=fbm3(vec2(p.x*1.6+TIME*.018,SEED)),y0=.60+.26*(w-.45),cur=exp(-pow((p.y-y0)*(p.y>y0?4.6:17.),2.));
    c+=mix(vec3(.05,.75,.45),vec3(.30,.25,.75),smoothstep(y0,y0+.26,p.y))*cur*(.45+.55*n2(vec2(p.x*30.+w*13.+TIME*.10,TIME*.05)))*.34*STARS*RARE*RICH;
    //>

    // the moon, in tonight's real phase
    vec2 m=(p-vec2(MOONX,MOONY))/.031; float ml=length(m),mon=clamp(STARS*1.5,0.,1.),full=1.-abs(MOON-.5)*1.3;
    c+=vec3(.55,.85,.88)*(exp(-ml*.62)*.20+exp(-ml*.16)*.055)*mon*full;
    float lim=cos(MOON*6.2832)*sqrt(max(0.,1.-m.y*m.y)),litm=smoothstep(-.10,.10,m.x*(MOON<.5?1.:-1.)-lim),md=smoothstep(1.03,.97,ml)*mon;
    float sea=smoothstep(.40,.60,fbm3(m*1.25+4.)),pit=n2(m*7.+3.);
    c=mix(c*(1.-.55*md*litm),c,1.-STARS)+vec3(1.,.98,.92)*(1.12-.46*sea-.10*pit)*(1.-.22*ml*ml)*md*litm*mix(.78,1.,smoothstep(.2,.9,STARS));

    // clouds on a plane overhead, lit from the sun's side
    float cov=0.;
    //<
    float z=1./(y*1.55+.20);
    vec2 k=vec2(p.x*z*.85,z*1.25);
    k=mix(k,vec2(k.x*.42+k.y*.35,k.y*2.3),STREAK)+vec2(TIME*.0060,TIME*.0012)+SEED*.37;
    k=k*1.45+fbm3(k*1.1+4.)*.9;
    float n=fbm(k); cov=smoothstep(.90-CLOUD,1.26-CLOUD,n+.09*(1.-e))*step(.02,CLOUD);
    cov*=RICH*smoothstep(.015,.11,y)*(1.-.45*smoothstep(.75,1.1,e));
    cov*=1.-.78*(CALM>1.5?smoothstep(.50,.74,p.y):CALM*smoothstep(.20,-.70,p.x/(R.x/R.y*.5))*smoothstep(.30,.62,p.y));
    vec2 to=normalize(vec2(SUN.x-p.x,(g.y-p.y)*1.7)+1e-4);
    float l=clamp(.42+(n-fbm(k+vec2(to.x,-to.y)*.20))*2.7,0.,1.)+exp(-r*2.4)*.42*(1.-cov*.5);
    vec3 cc=mix(cShade,cLit,clamp(l,0.,1.));
    cc=mix(cc,cGlow,exp(-r*2.8)*GLOW*.36);
    cc=mix(cc,warm(p.x),(1.-smoothstep(0.,.20,y))*.45);
    c=mix(c,cc,cov*.93);
    //>

    // a rainbow, only on the day you come back after a gap, and only once the sun is up
    float bw=(length(p-vec2(-.05*R.x/R.y,HZ-.34))-.90)/.050;
    c+=vec3(smoothstep(.40,.85,bw),1.-abs(bw-.52)*2.3,smoothstep(.62,.12,bw))*smoothstep(0.,.18,bw)*smoothstep(1.,.80,bw)*BOW*.34*smoothstep(.30,.02,STARS)*LIGHT*smoothstep(.0,.25,y);

    // the sun itself: bigger and deeper near the horizon
    float ris=smoothstep(HZ-.10,HZ+.06,SUN.y),low=1.-smoothstep(.10,.55,(SUN.y-HZ)/(1.-HZ)),swell=1.+.10*PULSE;
    float rad=(.036+.015*low)*swell,rs=length(p-SUN),veil=1.-cov*.38;
    c=mix(c,c*mix(vec3(1.),cGlow*1.12,.55),exp(-r*3.1)*low*ris);
    c+=cGlow*(exp(-r*5.4/swell)*mix(.34,.15,low)+exp(-r*1.9)*mix(.10,.05,low))*GLOW*(.35+.65*ris)*(1.+.8*PULSE);
    float disc=smoothstep(rad*1.10,rad*.86,rs);
    c=mix(c,mix(vec3(1.60,1.50,1.22),vec3(1.95,1.55,.92),low),disc*veil*ris);
    float off_=max(rs-rad*.9,0.);
    c+=mix(cGlow,vec3(1.,.96,.86),.35)*(exp(-off_*58.)*.95+exp(-off_*15.)*.34)*ris*veil*(1.-disc);
    return c;
  }

  vec3 world(vec2 p){
    vec4 L=texture2D(LANDTEX,clamp(vec2(p.x*R.y/R.x+.5,(p.y-HZ)/(1.-HZ)),vec2(.001),vec2(.999)));
    vec3 A=L.rgb/max(L.a,.004); float y=max(p.y-HZ,0.),dep=A.r;
    vec3 c=sky(p);
    vec2 d=p-vec2(SUN.x,max(SUN.y,HZ)); float near_=exp(-dot(d,d)*3.2);
    vec3 b=mix(cNear,cFar,dep*dep*(3.-2.*dep));
    b=mix(b,dot(b,vec3(.34,.52,.14))*vec3(1.72,.92,.62)+vec3(.02,0.,0.)*LIGHT,RED*(.92-.34*dep)*smoothstep(.08,.22,dep));   // red rock
    b=mix(b,b*mix(vec3(3.4,1.25,.42),vec3(2.5,1.7,.45),n2(p*vec2(26.,9.))),LEAF*smoothstep(.12,.24,dep)*(1.-smoothstep(.45,.6,dep)));
    b*=.34+1.22*A.g;
    b=mix(b,mix(cShade,cLit,.30+.45*LIGHT)*(.34+.62*LIGHT),WHITE*smoothstep(.37,.47,A.g)*step(dep,.60)*(1.-A.b)*(.88-.5*dep));
    vec3 s=mix(cShade*.95+cFar*.25,cLit,smoothstep(.22,.80,A.g)*(.25+.75*LIGHT));
    b=mix(b,s*(.50+.50*LIGHT),A.b*.86*step(.45,dep)*(1.-TOWN));
    b+=cGlow*pow(max(A.g,0.),2.6)*(.05+.22*near_)*GLOW*(.35+.65*LIGHT)*(1.-dep*.35);
    vec3 hz=mix(mix(warm(p.x),cLow,.25),cGlow,near_*.40*GLOW);
    float haze=smoothstep(.05,1.,dep)*(.30+.14*MIST),drift=.55+.45*n2(vec2(p.x*3.2+TIME*.012+dep*9.,y*16.));
    haze+=MIST*(1.-haze)*exp(-y*(12.+16.*(1.-dep)))*(.12+.72*smoothstep(.08,.75,dep))*drift;
    haze+=(1.-haze)*exp(-y*13.)*.85*SEAOFCLOUD;
    haze+=(1.-haze)*near_*.42*GLOW*smoothstep(.1,.8,dep);
    b=mix(b,hz,clamp(haze,0.,.96));
    float win=mix(HOME*(1.-.55*smoothstep(.8,1.,LIGHT))*step(dep,.20)*smoothstep(0.,.2,A.b-dep*1.2),clamp(1.15-LIGHT,0.,1.)*(.35+.65*HOME),TOWN);
    b=mix(b,vec3(1.25,.72,.26),clamp(A.b*win,0.,1.));
    return mix(c,b,L.a*UP);
  }

  void main(){
    vec2 p=vec2((gl_FragCoord.x-.5*R.x)/R.y,gl_FragCoord.y/R.y);
    float below=step(p.y,HZ),d=clamp((HZ-p.y)/HZ,0.,1.); vec3 c;
    GROUND

    if(SMOKE>.0){                            // smoke from the cabin chimney
      vec2 k=p-vec2((CABINX+.014),HZ+.056); float s=max(k.y,0.),sway=(n1(s*13.-TIME*.45)-.35)*s*.75;
      c=mix(c,mix(cLit,cShade,.45)*(.35+.6*LIGHT),exp(-pow((k.x-sway)/(.0030+s*.085),2.))*exp(-s*11.)*smoothstep(0.,.006,k.y)*.42*SMOKE);
    }

    //<
    // birds cross once the sun is up
    float gone=smoothstep(.70,.85,LIGHT)*(1.-below)*RICH,t=fract(TIME*.0085+SEED*.137);
    for(int i=0;i<5;i++){float f=float(i),n=ceil(f*.5)*(mod(f,2.)<.5?1.:-1.);
      vec2 q=(p-vec2((t*1.7-.85)*R.x/R.y-abs(n)*.030,.71+.05*sin(t*7.)+n*.017)-.006*vec2(sin(TIME*.7+f*2.),cos(TIME*.6+f)))/(.0135-.0011*f);
      float ax=abs(q.x),w=q.y-(.62*sin(TIME*5.2+f*1.7)+.18)*ax*(1.25-ax*.75)+.10*smoothstep(.12,0.,ax),th=.13*(1.-ax)+.035;
      c=mix(c,cNear*1.3+cShade*.10,smoothstep(th+.09,th,abs(w))*step(ax,1.)*.78*gone);}

    if(SNOWF>.0)for(int i=0;i<4;i++){float f=float(i),s=15.+f*13.;     // falling snow
      vec2 q=vec2(p.x*s+sin(TIME*.30+f*2.1+p.y*2.)*.55+f*3.7,p.y*s+TIME*(.95+.28*f)),j=floor(q),g=q-j-.5; float h=h21(j+f*17.);
      vec2 o=(vec2(h21(j+3.1),h21(j+8.7))-.5)*.66;
      c=mix(c,cLit*(.42+.58*LIGHT)+.04,smoothstep(.085-.004*f,.01,length(g-o))*step(.60,h)*SNOWF*(.80-.13*f));}
    //>

    c=mix(c,cPage,smoothstep(FADE,0.,p.y)*step(.0001,FADE));     // settle into the page underneath
    vec3 hi=max(c-.62,0.); c=min(c,.62)+.38*(1.-exp(-hi/.38));    // roll highlights off gently
    c=sqrt(max(c,0.))+(h21(gl_FragCoord.xy+fract(TIME)*61.)-.5)*(1.7/255.);   // a trace of grain so skies never band
    gl_FragColor=vec4(c,1.);
  }`;

  // The same picture without clouds, stars, birds and falling snow. It's ready in less than half the time, so a brand-new visitor sees it first.
  const QUICK = MAIN.replace(/\/\/<[\s\S]*?\/\/>/g, '');

  const GROUNDS = {
    // the same world upside down, broken by ripples
    water: `
    float z=1./(d+.045),amp=1.+.9*SURF; vec2 q=vec2(p.x*z*1.5,z*3.4);
    float a=n2(q*vec2(1.,2.2)+vec2(TIME*.10,TIME*.32)),b=n2(q*vec2(3.1,5.3)+vec2(-TIME*.16,TIME*.52)),w=(a-.5)*.62+(b-.5)*.38;
    vec2 rp=vec2(p.x+w*.030*amp*(.25+d),max(HZ+(HZ-p.y)*.92+w*.105*amp*(.06+d),HZ+.0015));
    c=world(mix(p,rp,below));
    vec3 u=mix(cWater*(.72+.45*a),c,mix(.90,.46,smoothstep(0.,1.,d)));
    float road=exp(-pow((p.x-SUN.x)*(6.0-3.6*d),2.)),up=smoothstep(HZ-.06,HZ+.10,SUN.y);
    float glint=smoothstep(.54-.06*SURF,.88,n2(q*vec2(5.,9.)+vec2(TIME*.25,TIME*.95))*.55+b*.55);
    u+=cGlow*road*GLOW*(.14+1.30*glint)*(.12+.88*up)*(1.-.30*d)*.66;        // the road the sun lays on the water
    u+=vec3(.55,.85,.88)*exp(-pow((p.x-MOONX)*(9.-5.*d),2.))*glint*.34*STARS*(1.-abs(MOON-.5)*1.6);
    float mi=n2(vec2(p.x*2.6-TIME*.016,d*5.))*.6+.4*n2(vec2(p.x*6.+TIME*.02,d*11.));
    u=mix(u,mix(warm(p.x),cLow,.35),MIST*exp(-d*9.)*.52*mi);                // breath of mist lying on it
    float wv=sin(z*3.6+TIME*.35+2.5*n1(p.x*2.+TIME*.03));
    u=mix(u,cLit*(.35+.6*LIGHT),smoothstep(.93,1.,wv)*smoothstep(.25,.9,d)*(.4+.6*n2(vec2(p.x*46.,z*20.)))*.38*SURF);
    c=mix(c,u,below);`,
    // desert floor after rain: sand bars, and shallow pools holding the sky
    sand: `
    float z=1./(d+.06),n=fbm(vec2(p.x*z*1.5,z*3.)+SEED),f=n2(vec2(p.x*z*11.,z*24.));
    float w=n2(vec2(p.x*z*2.2,z*7.)+vec2(TIME*.06,TIME*.13))-.5;
    vec2 rp=vec2(p.x+w*.010*(.2+d),max(HZ+(HZ-p.y)*.94+w*.026*(.04+d),HZ+.0015));
    c=world(mix(p,rp,below));
    float lie=fbm(vec2(p.x*z*.46+SEED*.7,z*.92+3.))+.05*(f-.5)+.05*(n-.5),pool=smoothstep(.455,.50,lie);
    vec3 b=mix(cNear,cFar,.38); b=mix(b,dot(b,vec3(.34,.52,.14))*vec3(1.78,.95,.62),.88)*(.74+.52*n+.14*f)*mix(1.,.66,smoothstep(.33,.47,lie));
    b+=cGlow*exp(-pow((p.x-SUN.x)*(1.6+1.4*d),2.))*GLOW*.15*(.5+.8*n)*(1.-.55*d)*LIGHT;
    vec3 u=mix(cWater*.85,c,mix(.94,.66,d));
    u+=cGlow*exp(-pow((p.x-SUN.x)*(6.-3.4*d),2.))*GLOW*(.10+.55*smoothstep(.56,.80,w+.5))*smoothstep(HZ-.06,HZ+.10,SUN.y)*.6;
    b=mix(b,u,pool);
    c=mix(c,mix(b,mix(warm(p.x),cLow,.25),exp(-d*7.)*.46*(.6+.4*n)),below);`,
    // a sea of cloud: rows of round tops, far to near, each lit from above and dark where it sinks behind the next
    cloud: `
    c=world(p);
    if(p.y<HZ+.03)for(int i=0;i<7;i++){
      float f=float(i)/6.,k=.026+.150*f*f+.03*f,top=HZ*(1.-.98*pow(f,1.45))-.004-k*.25;
      vec2 q=vec2(p.x+TIME*.0011*(.3+f),(p.y-top)*1.25)/k*.42+vec2(f*47.+SEED,f*31.);
      vec3 b=abs(2.*vec3(n2(q),n2(q*2.1+5.),n2(q*4.7+9.))-1.);
      float puff=b.x*.95+b.y*.42+b.z*.18,h=(top+k*puff-p.y)/k;
      float l=clamp(1.02-h*.62+(b.y-.4)*.30+(b.z-.4)*.16,0.,1.);
      vec3 u=mix(mix(cShade,cLow,.30),cLit,l);
      u+=cGlow*exp(-pow((p.x-SUN.x)*2.2,2.))*GLOW*.20*l;
      u=mix(u,warm(p.x),.80*exp(-f*4.5));
      c=mix(c,u,smoothstep(0.,.16+.10*f,h));
    }`,
  };

  // Your own finished tasks, as brighter stars.
  const STAR_VERT = `
  attribute vec2 a; attribute float b; attribute vec3 k; uniform float SIZE,TIME,TWINKLE; varying float B; varying vec3 K;
  void main(){gl_Position=vec4(a*2.-1.,0.,1.);gl_PointSize=SIZE*(.75+.45*b);K=k;B=b*(1.-TWINKLE+TWINKLE*sin(TIME*1.3+a.x*570.));}`;
  const STAR_FRAG = `
  precision mediump float; uniform float STARS,CROSS,HZ; uniform vec2 R; uniform sampler2D LANDTEX; varying float B; varying vec3 K;
  void main(){vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);
    float k=exp(-r*46.)*1.2+(exp(-abs(q.x)*46.)*exp(-abs(q.y)*4.2)+exp(-abs(q.y)*46.)*exp(-abs(q.x)*4.2))*.55+exp(-r*5.)*.13;
    float dot_=exp(-r*13.)*1.5+exp(-r*3.)*.22;k=mix(dot_,k,CROSS)*smoothstep(1.,.5,r);
    k*=1.-CROSS*texture2D(LANDTEX,vec2(gl_FragCoord.x/R.x,clamp((gl_FragCoord.y/R.y-HZ)/(1.-HZ),.001,.999))).a;      // stars go behind the land
    gl_FragColor=vec4(K*k*B*STARS,0.);}`;

  // ---------------------------------------------------------------- the picture itself
  const placeOf = id => PLACES.find(p => p.id === id) || PLACES[0];
  const BASE = { T: 0, date: '2026-01-01', place: 'lake', home: 0, pulse: 0, page: [0.02, 0.09, 0.12], horizon: 0.34, sunAt: 0.72, moonAt: 0.86, cabin: 0.58, fade: 0.10, calm: 1, bow: 0, own: [], night: 0, lift: 1, moonY: 0.80, crop: null };

  /* A computer that has shown the whole picture before keeps its shaders, so it can wait a moment and show everything at once.
     This note in the browser only says that. No storage, no note: then we wait, as if it had been here. */
  const SEEN = 'day-scene-seen';
  const firstVisit = () => { try { return !localStorage.getItem(SEEN); } catch (e) { return false; } };
  const visited = () => { try { localStorage.setItem(SEEN, '1'); } catch (e) { /* only costs a little time */ } };

  function create(canvas, opts) {
    opts = opts || {};
    const sync = !!(opts.sync || window.DAY_SCENE_SYNC);
    const st = Object.assign({}, BASE, { still: false });
    const attrs = { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'low-power', preserveDrawingBuffer: false };
    let gl = opts.flat ? null : (canvas.getContext('webgl', attrs) || canvas.getContext('experimental-webgl', attrs));
    if (gl) { const f = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT); if (!f || !f.precision) gl = null; }
    let flat = gl ? null : canvas.getContext('2d'), par = null, noise = null, fbo = null, quad = null, starBuf = null, programs = {}, lands = {};
    let running = false, raf = 0, last = 0, painted = 0, clock = 0, dead = false, lost = false, shown = false;
    let anim = null, pulseTo = 0, homeTo = null, cost = 0, wait = null, pace = 1, paceTo = 1, soft = null;
    let rich = 1, asked = 0, liftTo = null;                                        // how far the clouds, stars, birds and snow have faded in
    let bare = false, up = 1, looked = 0, landed = 0, noted = false, staged = false, since = 0;                    // bare: the sky is showing and the land isn't drawn yet. up: how far the land has faded in
    let markReady; const ready = new Promise(r => { markReady = r; });

    // ---- programs, compiled in the background where the browser allows it
    function program(name, vert, frag) {
      if (programs[name]) return programs[name];
      const mk = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
      const p = gl.createProgram(), v = mk(gl.VERTEX_SHADER, vert), f = mk(gl.FRAGMENT_SHADER, frag);
      gl.attachShader(p, v); gl.attachShader(p, f); gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p);
      return (programs[name] = { name, p, v, f, u: null, t: performance.now() });
    }
    function done(pr) {
      if (pr.u) return true;
      if (par && !sync && !gl.getProgramParameter(pr.p, par.COMPLETION_STATUS_KHR)) return false;
      if (!gl.getProgramParameter(pr.p, gl.LINK_STATUS)) throw new Error(pr.name + ': ' + (gl.getShaderInfoLog(pr.f) || gl.getShaderInfoLog(pr.v) || gl.getProgramInfoLog(pr.p)));
      pr.u = {};
      for (let i = 0, n = gl.getProgramParameter(pr.p, gl.ACTIVE_UNIFORMS); i < n; i++) { const a = gl.getActiveUniform(pr.p, i); pr.u[a.name.replace('[0]', '')] = { at: gl.getUniformLocation(pr.p, a.name), type: a.type }; }
      return true;
    }
    function mainFor(place, quick) {
      return program((quick ? 'quick:' : 'main:') + place.ground, VERT, (quick ? QUICK : MAIN).replace('GROUND', GROUNDS[place.ground]).replace('SEAOFCLOUD', place.ground === 'cloud' ? '1.' : '0.'));
    }
    /** Is the full picture ready? Asked at most eight times a second, because every question waits for the graphics process. */
    function whole(place) {
      const pr = mainFor(place); if (pr.u || !par || sync) return done(pr);
      const now = performance.now(); if (now - asked < 120) return false; asked = now; return done(pr);
    }
    function needs(place, all) {
      if (bare && !all) { const l = [mainFor(place, true)].concat(landNeeds(place)); mainFor(place); return l; }      // the sky is asked for first and the full picture last
      const full = mainFor(place), early = programs['quick:' + place.ground], quick = !(all || full.u || !par || sync || (!(early && early.u) && performance.now() - full.t < 150));      // only computers that haven't seen this page before need the quick one
      if (quick) whole(place);
      return [quick && !full.u ? mainFor(place, true) : full].concat(landNeeds(place));
    }
    function landNeeds(place) {
      return [program('stars', STAR_VERT, STAR_FRAG), program('sprite', VERT, LAND.sprite)].concat(place.layers.some(l => l[0] === 'mount') ? program('relief', VERT, LAND.relief) : [], place.layers.map(l => program(l[0], VERT, LAND[l[0]])));
    }
    /** True once everything this place needs has compiled. Without background compiling, does one program per call. */
    function prepared(place, all) {
      for (const pr of needs(place, all)) { if (pr.u) continue; if (!done(pr)) return false; if (!par && !sync) return false; }
      return true;
    }
    function put(pr, name, v) {
      const u = pr.u[name]; if (!u) return;
      if (u.type === gl.FLOAT) gl.uniform1f(u.at, v);
      else if (u.type === gl.FLOAT_VEC2) gl.uniform2f(u.at, v[0], v[1]);
      else if (u.type === gl.FLOAT_VEC3) gl.uniform3f(u.at, v[0], v[1], v[2]);
      else if (u.type === gl.FLOAT_VEC4) gl.uniform4f(u.at, v[0], v[1], v[2], v[3]);
      else gl.uniform1i(u.at, v);
    }
    function init() {
      par = gl.getExtension('KHR_parallel_shader_compile'); programs = {}; lands = {};
      quad = gl.createBuffer(); starBuf = gl.createBuffer(); fbo = gl.createFramebuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0);
      const n = 256, px = new Uint8Array(n * n * 4), dots = new Uint8Array(n * n); let x = 2463534242;
      for (let i = 0; i < dots.length; i++) { x ^= x << 13; x ^= x >>> 17; x ^= x << 5; dots[i] = (x >>> 9) & 255; }
      for (let i = 0; i < dots.length; i++) { const a = i % n, b = (i - a) / n, a1 = (a + 1) % n, b1 = (b + 1) % n; px.set([dots[i], dots[b * n + a1], dots[b1 * n + a], dots[b1 * n + a1]], i * 4); }   // each spot with its three neighbours, so one look gives all four corners
      noise = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, noise);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, n, n, 0, gl.RGBA, gl.UNSIGNED_BYTE, px);
      for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, w, gl.REPEAT);
      for (const f of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, f, gl.LINEAR);
    }
    function giveUp(e) {                                            // the picture failed: fall back to plain colours, never break the page
      console.warn('Day winner scene: ' + (e && e.message || e)); gl = null; api.gpu = false;
      const c = canvas.cloneNode(false); if (canvas.parentNode) canvas.parentNode.replaceChild(c, canvas); canvas = c; api.canvas = c; flat = c.getContext('2d'); draw(); reveal();
    }
    function reveal() { if (!shown) { shown = true; since = performance.now(); markReady(api); } }
    const canFill = () => rich > 0 || !anim || (staged && performance.now() - since < 3000);      // let the first clouds fade in during sunrise
    const early = () => staged && performance.now() - since < 400;      // the page is still fading the picture in, so whatever arrives now needs no fade of its own

    // ---- drawing
    function triangle() {
      gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    /** The land as a texture. With `some`, draws one more layer each time it's asked, so the page never waits for all of them at once. */
    function landFor(slot, s, w, h, some) {
      const place = placeOf(s.place), guest = visitorFor(s.date, s.place), who = s.night && guest && VISITORS[guest.id].y > 0.2 ? null : guest, tall = s.calm > 1.5, key = [w, h, s.place, s.horizon, s.cabin, s.sunAt, who && who.id, tall].join('|');
      let L = lands[slot]; if (L && L.key === key && L.whole) return L.tex;
      if (!L) L = lands[slot] = { tex: gl.createTexture() };
      const lh = Math.max(2, Math.round(h * (1 - s.horizon))), fresh = L.key !== key;
      if (fresh) { L.key = key; L.next = 0; L.whole = false; }
      gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, L.tex);
      if (fresh) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, lh, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      for (const t of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, t, gl.CLAMP_TO_EDGE);
      for (const t of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, t, gl.LINEAR);
      gl.bindTexture(gl.TEXTURE_2D, null);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, noise);
      gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, L.tex, 0);
      gl.viewport(0, 0, w, lh); if (fresh) { gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); }
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      for (const [name, u] of place.layers.slice(L.next, some ? L.next + 1 : undefined)) {
        let map = null, size = null;
        if (name === 'mount') {                                     // the ground first, as a map
          size = [Math.min(2048, Math.round(w * 1.15)), 512]; map = gl.createTexture(); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, map);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, size[0], size[1], 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
          for (const t of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, t, gl.CLAMP_TO_EDGE);
          for (const t of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, t, gl.LINEAR);
          gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, map, 0); gl.viewport(0, 0, size[0], size[1]); gl.disable(gl.BLEND);
          const pr = programs.relief; gl.useProgram(pr.p); put(pr, 'NOISE', 0); put(pr, 'R', [w, h]); put(pr, 'SIZE', size); put(pr, 'SUNX', (s.sunAt - 0.5) * w / h); for (const k in u) put(pr, k, u[k]); triangle();
          gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, L.tex, 0); gl.viewport(0, 0, w, lh); gl.enable(gl.BLEND);
        }
        const pr = programs[name]; gl.useProgram(pr.p); if (map) { put(pr, 'RELIEF', 3); put(pr, 'SIZE', size); }
        put(pr, 'NOISE', 0); put(pr, 'R', [w, h]); put(pr, 'CABIN', s.cabin); put(pr, 'SUNX', (s.sunAt - 0.5) * w / h);
        for (const k in u) put(pr, k, u[k]);
        triangle(); if (map) gl.deleteTexture(map); L.next++;
      }
      L.whole = L.next >= place.layers.length;
      if (who && L.whole) {
        const pr = programs.sprite, v = VISITORS[who.id], art = document.createElement('canvas'); art.width = art.height = 128;
        const c = art.getContext('2d'); c.scale(1.28, 1.28); v.draw(c);
        const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, t);
        gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, art); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
        for (const x of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, x, gl.CLAMP_TO_EDGE);
        for (const x of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, x, gl.LINEAR);
        gl.useProgram(pr.p); put(pr, 'R', [w, h]); put(pr, 'SPRITE', 3); put(pr, 'DEP', v.dep); const low = tall && v.y > 0.2;      // where the words sit at the top, whatever flies stays under them
        put(pr, 'BOX', [((low ? 0.30 : v.x(s)) - 0.5) * w / h, low ? 0.14 : v.y, v.size * (low ? 0.8 : 1), v.size * (low ? 0.8 : 1)]);
        triangle(); gl.deleteTexture(t);
      }
      gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      return L.tex;
    }
    function paint(slot, target, s, w, h) {
      const place = placeOf(s.place), land = !target && bare ? null : landFor(slot, s, w, h), sky = skyFor(s.date), kind = SKIES[sky.sky], pal = paletteAt(s.T, sky.mood);
      const full = target ? done(mainFor(place)) : !bare && canFill() && whole(place), pr = mainFor(place, !full), asp = w / h, day = clamp(pal.light * 1.4, 0, 1), crop = !target && s.crop;
      if (!target) rich = !full ? 0 : st.still || (rich === 0 && early()) ? 1 : rich; const extras = target ? 1 : rich, risen = target ? 1 : up; if (full && !target && !bare && !noted) { noted = true; visited(); }
      gl.bindFramebuffer(gl.FRAMEBUFFER, target); gl.viewport(0, 0, w, h); gl.useProgram(pr.p);
      if (crop) { gl.enable(gl.SCISSOR_TEST); gl.scissor(0, Math.floor(crop[0] * h), w, Math.ceil((crop[1] - crop[0]) * h)); }   // only the part that shows
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, noise); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, land || noise);
      put(pr, 'NOISE', 0); put(pr, 'LANDTEX', 1);
      put(pr, 'R', [w, h]); put(pr, 'HZ', s.horizon); put(pr, 'TIME', clock % 1800); put(pr, 'SEED', sky.seed % 97);
      put(pr, 'SUN', [(s.sunAt + pal.sunX - 0.5) * asp, s.horizon + pal.sunY * (1 - s.horizon) * s.lift]);
      const map = { zen: 'cZen', up: 'cUp', low: 'cLow', hor: 'cHor', glow: 'cGlow', lit: 'cLit', shade: 'cShade', far: 'cFar', near: 'cNear', water: 'cWater' };
      for (const k in map) put(pr, map[k], lin(pal[k]));
      put(pr, 'cPage', lin(s.page));
      put(pr, 'STARS', pal.stars); put(pr, 'GLOW', pal.glowAmt); put(pr, 'LIGHT', pal.light); put(pr, 'MIST', clamp(pal.mist * kind.mist, 0, 1.6));
      put(pr, 'RICH', extras); put(pr, 'CLOUD', kind.cloud * (0.62 + 0.38 * day)); put(pr, 'STREAK', kind.streak); put(pr, 'HOME', s.home); put(pr, 'PULSE', s.pulse);
      put(pr, 'MOON', moonPhase(s.date)); put(pr, 'MOONX', (s.moonAt - 0.5) * asp); put(pr, 'MOONY', s.moonY); put(pr, 'FADE', s.fade); put(pr, 'RARE', sky.rare ? 1 : 0);
      put(pr, 'CALM', s.calm); put(pr, 'CABINX', (s.cabin - 0.5) * asp); put(pr, 'SMOKE', place.id === 'lake' ? s.home * risen : 0); put(pr, 'UP', risen); put(pr, 'BOW', s.bow || 0);
      const sea = seasonFor(s.date, place.id); put(pr, 'WHITE', sea.white); put(pr, 'SNOWF', sea.falling * extras); put(pr, 'LEAF', sea.leaf);
      put(pr, 'SURF', place.surf ? 1 : 0); put(pr, 'RED', place.id === 'desert' ? 1 : 0); put(pr, 'TOWN', place.id === 'city' ? 1 : 0);
      triangle();
      if (pal.stars > 0.02 && s.own.length && programs.stars && programs.stars.u) points(s.own.map(o => [o[0], o[1], o[2] == null ? 0.7 : o[2], 1, 0.95, 0.80]), Math.max(12, h * 0.062), pal.stars, 1, 0.16, [w, h, s.horizon]);
      if (place.id === 'lake' && holiday(s.date) && s.home > 0.02 && risen > 0) {
        const cols = [[1, 0.30, 0.22], [0.35, 0.95, 0.45], [1, 0.78, 0.30], [0.40, 0.70, 1]], list = [], cx = s.cabin, per = h / w;
        for (let i = 0; i <= 12; i++) { const u = i / 6 - 1; list.push([cx + u * 0.040 * per, s.horizon + 0.004 + 0.0475 - Math.abs(u) * 0.0245, 0.75 * s.home].concat(cols[i % 4])); }
        points(list, Math.max(5, h * 0.0135), risen, 0, 0.30, [w, h, s.horizon]);
      }
      if (crop) gl.disable(gl.SCISSOR_TEST);
    }
    function points(list, size, strength, cross, twinkle, view) {
      const sp = programs.stars, data = new Float32Array(list.flat()), at = n => gl.getAttribLocation(sp.p, n), b = at('b'), k = at('k');
      gl.useProgram(sp.p); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
      gl.bindBuffer(gl.ARRAY_BUFFER, starBuf); gl.bufferData(gl.ARRAY_BUFFER, data, gl.DYNAMIC_DRAW);
      gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(b); gl.vertexAttribPointer(b, 1, gl.FLOAT, false, 24, 8); gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, 3, gl.FLOAT, false, 24, 12);
      put(sp, 'SIZE', size); put(sp, 'TIME', clock % 1800); put(sp, 'STARS', strength); put(sp, 'CROSS', cross); put(sp, 'TWINKLE', twinkle); put(sp, 'LANDTEX', 1); put(sp, 'R', [view[0], view[1]]); put(sp, 'HZ', view[2]);
      gl.drawArrays(gl.POINTS, 0, list.length); gl.disableVertexAttribArray(b); gl.disableVertexAttribArray(k); gl.disable(gl.BLEND);
    }
    function draw() {
      if (dead || lost || canvas.width < 2 || canvas.height < 2) return;
      if (!gl) { drawFlat(flat, st, canvas.width, canvas.height); reveal(); return; }
      try {
        const place = placeOf(st.place);
        if (bare && shown && landing(place)) return;
        if (bare) needs(place);                                          // everything compiles side by side, the sky first in line
        if (bare ? !done(mainFor(place, true)) : !prepared(place)) { if (!wait) wait = setTimeout(() => { wait = null; draw(); }, par ? 60 : 16); return; }
        paint('screen', null, st, canvas.width, canvas.height); reveal();
        if ((bare || rich < 1) && !wait && (st.still || !running || pace <= 0.03)) wait = setTimeout(() => { wait = null; draw(); }, bare ? 60 : 200);      // nothing is moving, so come back for the full picture
      } catch (e) { giveUp(e); }
    }

    /** Behind the first sky: draws the next layer of land if it's ready. The sky holds still for that one frame, so the land costs nothing extra. */
    function landing(place) {
      const now = performance.now();
      if (now - looked < 50) return false;
      if (!landNeeds(place).every(done)) { looked = now; return false; }
      const w = canvas.width, h = canvas.height; landFor('screen', st, w, h, true);
      if (!lands.screen.whole) { if (!wait && !running) wait = setTimeout(() => { wait = null; draw(); }, 16); return true; }
      bare = false; if (st.still || !running || early()) up = 1; return false;
    }

    // ---- motion
    function step(now) {
      const dt = Math.min(0.1, (now - last) / 1000 || 0); last = now; pace += (paceTo - pace) * Math.min(1, dt * (paceTo ? 3 : 0.8)); if (!st.still) clock += dt * pace;
      if (soft != null && !anim) { st.T += (soft - st.T) * Math.min(1, dt * 1.2); if (Math.abs(soft - st.T) < 0.0004) { st.T = soft; soft = null; } }
      if (anim) {
        const a = anim, k = clamp((now - a.t0) / a.ms, 0, 1); st.T = lerp(a.from, a.to, ease(k)); if (a.onframe) a.onframe(st.T);
        if (k >= 1 && anim === a) { anim = null; a.done(); }
      }
      if (liftTo != null) { if (Math.abs(st.lift - liftTo) > 0.002) st.lift += (liftTo - st.lift) * Math.min(1, dt * 2.2); else { st.lift = liftTo; liftTo = null; } }
      if (!bare && up < 1 && !landed) landed = now;
      if (!bare && up < 1) up = st.still ? 1 : clamp((now - landed) / 900, 0.02, 1);      // by the clock, so a slow computer doesn't stretch it
      if (filling()) rich = Math.min(1, rich + dt / (staged && anim ? 0.65 : 1.8));
      st.pulse = Math.abs(st.pulse - pulseTo) > 0.004 ? st.pulse + (pulseTo - st.pulse) * Math.min(1, dt * 5) : pulseTo;
      if (homeTo != null) { if (Math.abs(st.home - homeTo) > 0.004) st.home += (homeTo - st.home) * Math.min(1, dt * 1.6); else { st.home = homeTo; homeTo = null; } }
    }
    const filling = () => !bare && rich < 1 && canFill() && mainFor(placeOf(st.place)).u;
    const busy = () => anim || bare || up < 1 || filling() || liftTo != null || homeTo != null || Math.abs(st.pulse - pulseTo) > 0.004;
    function loop() {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(function frame(now) {
        if (!running || dead) { raf = 0; return; }
        const b = busy();
        if (now - painted >= 1000 / (b ? 60 : opts.fps || 30) - 2) {
          const gap = now - painted; painted = now; step(now);
          if (b || (gl && !st.still && (pace > 0.03 || soft != null))) { draw(); if (gap < 400) cost = cost * 0.94 + gap * 0.06; }
        }
        raf = requestAnimationFrame(frame);
      });
    }

    if (gl) {
      canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); lost = true; });
      canvas.addEventListener('webglcontextrestored', () => { lost = false; init(); draw(); });
      init(); if (par && !sync && firstVisit()) { bare = staged = true; up = 0; }      // only worth it where shaders compile side by side
    }

    const api = {
      canvas, gpu: !!gl, state: st, ready,
      set(next) {
        for (const k in next) if (next[k] !== undefined && k !== 'ease') {
          if (k === 'T') { if (anim) { const a = anim; anim = null; a.done(); } soft = null; st.T = clamp(next.T, 0, 2); }
          else if (k === 'home' && next.ease && !st.still) homeTo = next.home;
          else if (k === 'lift' && shown && running && !st.still) liftTo = next.lift;                             // the sun glides to its new height
          else { if (k === 'home') homeTo = null; if (k === 'lift') liftTo = null; st[k] = next[k]; }
        }
        if (!running || st.still || !gl || pace <= 0.03) draw();
        return api;
      },
      /** Move the day along, e.g. go(.42, 4000). Resolves when it gets there. */
      go(T, ms, onframe) {
        T = clamp(T, 0, 2); soft = null;
        if (anim) { const a = anim; anim = null; a.done(); }
        if (st.still || !ms || !running) { st.T = T; draw(); if (onframe) onframe(T); return Promise.resolve(); }
        return new Promise(done => { anim = { from: st.T, to: T, t0: performance.now(), ms, done, onframe }; });
      },
      pulse(v) { pulseTo = st.still ? 0 : clamp(v, 0, 1); },
      /** Ease quietly toward a time of day, for light that creeps up while someone works. */
      toward(T) { T = clamp(T, 0, 2); if (anim) return; if (st.still || !running || pace <= 0.03) { if (Math.abs(st.T - T) > 0.0008) { st.T = T; draw(); } } else soft = T; },
      /** Let the water and clouds come to rest, or wake them again. */
      rest(v) { paceTo = v ? 0 : 1; if (!v && pace <= 0.03) pace = 0.05; },
      size(cssW, cssH, ratio) {
        const w = Math.max(2, Math.round(cssW * ratio)), h = Math.max(2, Math.round(cssH * ratio));
        if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; draw(); }
      },
      start() { if (running || dead) return; running = true; last = performance.now(); painted = 0; loop(); },
      stop() { running = false; cancelAnimationFrame(raf); raf = 0; },
      draw,
      at(seconds) { clock = seconds; return api; },
      cost: () => cost,
      palette: T => paletteAt(T == null ? st.T : T, skyFor(st.date).mood),
      /** Compile what a place needs ahead of time. */
      prepare(place) {
        return new Promise(r => { (function go() { if (!gl || dead) return r(); try { if (prepared(placeOf(place), true)) return r(); } catch (e) { giveUp(e); return r(); } setTimeout(go, par ? 60 : 16); })(); });
      },
      /** A still picture of any day, as a canvas: for the week strip, the collection and share cards. */
      async snap(s, w, h) {
        const out = document.createElement('canvas'); out.width = w; out.height = h; const c = out.getContext('2d'); s = Object.assign({}, BASE, { fade: 0, calm: 0, home: 1 }, s);
        await api.prepare(s.place);
        if (!gl || lost || dead) { drawFlat(c, s, w, h); return out; }
        const t = gl.createTexture(), fb = gl.createFramebuffer();
        gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
        paint('snap', fb, s, w, h);
        const raw = new Uint8Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, raw);
        gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(fb); gl.deleteTexture(t);
        const img = c.createImageData(w, h); for (let y = 0; y < h; y++) img.data.set(raw.subarray((h - 1 - y) * w * 4, (h - y) * w * 4), y * w * 4);
        c.putImageData(img, 0, 0); return out;
      },
      destroy() { dead = true; api.stop(); clearTimeout(wait); const x = gl && gl.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); },
    };
    return api;
  }

  // Plain-canvas version for browsers without WebGL: same colours, simpler land, drawn only when something changes.
  function drawFlat(c, s, w, h) {
    if (!c) return;
    const pal = paletteAt(s.T, skyFor(s.date).mood), hz = h * (1 - s.horizon), rnd = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
    const sky = c.createLinearGradient(0, 0, 0, hz);
    sky.addColorStop(0, css(pal.zen)); sky.addColorStop(0.45, css(pal.up)); sky.addColorStop(0.8, css(pal.low)); sky.addColorStop(1, css(pal.hor));
    c.globalAlpha = 1; c.fillStyle = sky; c.fillRect(0, 0, w, hz + 1);
    const sx = w * (s.sunAt + pal.sunX), sy = hz - pal.sunY * hz * s.lift, tone = pal.glow.map(v => Math.round(v * 255)).join(',');
    if (pal.stars > 0.02) {
      c.fillStyle = '#eafcff';
      for (let i = 0; i < 140; i++) { c.globalAlpha = pal.stars * (0.25 + 0.7 * rnd(i + 9)); c.beginPath(); c.arc(rnd(i) * w, rnd(i + 0.5) * hz * 0.8, (rnd(i + 5) > 0.9 ? 1.5 : 0.8) * Math.max(1, w / 1400), 0, 7); c.fill(); }
      c.globalAlpha = pal.stars; for (const o of s.own) { c.beginPath(); c.arc(o[0] * w, h * (1 - o[1]), Math.max(1.6, h * 0.005), 0, 7); c.fill(); }
    }
    c.globalAlpha = 1;
    const g = c.createRadialGradient(sx, Math.min(sy, hz), 0, sx, Math.min(sy, hz), h * 0.8);
    g.addColorStop(0, `rgba(${tone},${0.75 * pal.glowAmt})`); g.addColorStop(0.3, `rgba(${tone},${0.28 * pal.glowAmt})`); g.addColorStop(1, `rgba(${tone},0)`);
    c.fillStyle = g; c.fillRect(0, 0, w, hz);
    c.fillStyle = '#fff3d6'; c.beginPath(); c.arc(sx, sy, h * 0.05, 0, 7); c.fill();
    const hill = (seed, base, amp, f, col) => {
      c.fillStyle = col; c.beginPath(); c.moveTo(0, hz + 1);
      for (let x = 0; x <= w + 3; x += 3) { let q = x / h * f + seed, y = 0, a = 0.5; for (let i = 0; i < 5; i++) { const k = Math.floor(q), t = q - k, m = t * t * (3 - 2 * t), n = lerp(rnd(k + seed), rnd(k + 1 + seed), m); y += a * (1 - Math.abs(2 * n - 1)); q *= 2.07; a *= 0.5; } c.lineTo(x, hz - (base + amp * y) * h); }
      c.lineTo(w, hz + 1); c.closePath(); c.fill();
    };
    const mixc = (a, b, k) => css(a.map((v, i) => lerp(v, b[i], k)));
    hill(3, 0.02, 0.30, 1.0, mixc(pal.far, pal.hor, 0.45)); hill(9, 0.01, 0.19, 1.4, mixc(pal.far, pal.hor, 0.18)); hill(14, 0, 0.11, 2.2, mixc(pal.near, pal.far, 0.55)); hill(21, 0, 0.055, 3.4, css(pal.near));
    const wa = c.createLinearGradient(0, hz, 0, h);
    wa.addColorStop(0, mixc(pal.hor, pal.water, 0.35)); wa.addColorStop(0.35, css(pal.water)); wa.addColorStop(1, s.fade ? css(s.page) : css(pal.water));
    c.fillStyle = wa; c.fillRect(0, hz, w, h - hz);
    if (pal.sunY > 0) { c.fillStyle = css(pal.glow); for (let i = 0; i < 26; i++) { const k = i / 26, ww = h * (0.03 + 0.10 * k) * (0.5 + rnd(i)); c.globalAlpha = 0.5 * (1 - k); c.fillRect(sx - ww + (rnd(i + 3) - 0.5) * 14, hz + (h - hz) * k * 0.8 + 2, ww * 2, 1.6); } }
    c.globalAlpha = 1;
  }

  window.DayScene = { create, skyFor, moonPhase, seasonFor, visitorFor, paletteAt, css, PLACES: PLACES.map(p => ({ id: p.id, name: p.name, need: p.need })) };
})();
