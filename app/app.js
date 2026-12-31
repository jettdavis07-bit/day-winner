/* Day winner: the page itself. One screen that always shows the one next thing, under a sky that gets lighter as you do it. */
(function () {
  'use strict';
  const C = window.Core, S = C.S, { $, $$, esc, icon, put } = UI, { short, low, cut } = Ray, { b, chips, mic, careful, LOCKS } = Sheets;
  const LINK = 'https://claude.ai/artifact/8QRKRqrhQStJPEJHvqTdCV';
  const root = document.documentElement, body = document.body, clamp = (v, a, z) => Math.min(z, Math.max(a, v));
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let scene = null, showing = false, st = '', heroKey = '', lastDay = '', lastMin = -1, lensOpen = false, drift = null, noting = false, noted = '', rest = null, files = null, cal = null, desk = null, wokeAt = C.now(), opened = false, upAt = 0, settled = false;

  // ================================================================ where we are in the day
  const minute = () => C.minuteOf(C.now(), C.today());
  const evening = () => minute() >= C.setting('wind');
  const late = () => minute() >= C.setting('bed') - 20;
  const empty = () => !Object.keys(S.days).length && !S.main.parked.length;
  function where() {
    const d = C.day(), T = S.main.timer;
    if (C.saver.mode === 'opening' && !(T && T.run)) return 'opening';
    if (T && !C.stale(T)) return T.kind === 'rest' ? 'rest' : 'run';
    if (d.closed) return 'closed';
    const t = C.pick(), lv = C.level(d);
    if (d.off && !C.openOf(d).length && !lv) return 'off';
    if (lv === 2 && !(t && d.now === t.id)) return 'won';
    if (!t) return empty() ? 'welcome' : 'empty';
    return C.away() ? 'back' : 'ready';
  }

  // ================================================================ the light
  /** Seconds of focus today turn into a time of day: the sun clears the ridge within the first minute, then climbs. */
  function climb(sec) {
    const P = [[0, 0.24], [7, 0.33], [60, 0.46], [300, 0.56], [1500, 0.68], [3600, 0.78], [9000, 0.86]];
    for (let i = 1; i < P.length; i++) if (sec <= P[i][0]) { const k = (sec - P[i - 1][0]) / (P[i][0] - P[i - 1][0]); return P[i - 1][1] + (P[i][1] - P[i - 1][1]) * k; }
    return 0.86;
  }
  /** On a day off the sky simply follows the clock. */
  function byClock(m) {
    const w = C.setting('wake'), e = C.setting('wind'), z = C.setting('bed'), P = [[w - 150, 0.04], [w - 50, 0.22], [w + 10, 0.46], [w + 110, 0.72], [Math.max(w + 200, 750), 1], [e - 170, 1.08], [e - 60, 1.38], [e + 10, 1.55], [e + 80, 1.78], [Math.max(e + 160, z - 30), 1.95], [2000, 2]];
    if (m <= P[0][0]) return P[0][1]; for (let i = 1; i < P.length; i++) if (m <= P[i][0]) return P[i - 1][1] + (P[i][1] - P[i - 1][1]) * (m - P[i - 1][0]) / Math.max(1, P[i][0] - P[i - 1][0]); return 2;
  }
  function aim() {
    if (st === 'opening') return 0.14; if (st === 'closed') return 1.95; if (st === 'off') return byClock(minute());
    if (st === 'won' || C.level(C.day()) === 2) return evening() ? 1.36 : 1;
    const d = C.day(), T = C.current(), on = T && T.kind !== 'rest' && T.day === C.today() ? C.elapsed(T) : 0;
    const sec = (d.blocks.reduce((n, x) => n + (+x.raw || (+x.mins || 0) * C.MIN), 0) + on) / 1000, small = C.live(d).filter(t => t.done).length;
    return Math.min(0.88, climb(sec) + (sec < 60 && small ? 0.2 : 0) + small * 0.03);
  }
  let seen = false;                                                         // is the picture behind the words yet? Until then they stay light, because what's there is dark
  /** Colours that depend on the sky: the page turns from night to day as the sun comes up. */
  function paint(T) {
    const force = S.main.set.theme, day = force === 'dark' ? false : force === 'light' ? true : T >= 0.41 && T <= 1.5 && !evening();
    if (root.dataset.light !== (day ? 'day' : 'night')) root.dataset.light = day ? 'day' : 'night';
    const bright = seen && T >= 0.9 && T <= 1.3 ? 'bright' : 'deep'; if (root.dataset.sky !== bright) root.dataset.sky = bright;
    if (scene) {                                                             // the darkening behind the words leaves a window around the sun or the moon
      const s = scene.state, sun = T > 0.3 && T < 1.7, H = Math.max(480, innerHeight), at = sun ? sunSpot(T) : null, x = sun ? at[0] : wide() * s.moonAt, y = sun ? at[1] + scrollY : (parseFloat(root.style.getPropertyValue('--tilt')) || 0) + H * (1 - s.moonY);
      if (!paint.at || Math.abs(paint.at[0] - x) + Math.abs(paint.at[1] - y) > 2) { paint.at = [x, y]; root.style.setProperty('--wx', Math.round(x) + 'px'); root.style.setProperty('--wy', Math.round(y) + 'px'); }
    }
    const k = C.today(); if (paint.k !== k) { paint.k = k; root.style.setProperty('--tint', DayScene.css(DayScene.paletteAt(0.5, DayScene.skyFor(k).mood).hor)); }   // the page borrows its colour from today's sky
  }
  function light(ms) {
    if (!scene || showing) return; const T = aim();
    if (ms) scene.go(T, App.still ? 0 : ms, paint); else { scene.toward(T); paint(scene.state.T); }
    if (App.still) paint(T);
  }
  const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
  /** Every finished task is a star at night, always in the same spot. */
  const stars = () => Object.values(S.days).flatMap(d => d.tasks.filter(t => t.done).map(t => { const h = hash(t.id); let x = 0.04 + 0.92 * (h % 997) / 997; const m = scene ? scene.state.moonAt : 0.86; if (Math.abs(x - m) < 0.13) x = m < 0.9 ? x - 0.3 : x - 0.34; return [x, (innerWidth <= 1040 ? 0.50 : 0.54) + (innerWidth <= 1040 ? 0.16 : 0.26) * ((h >>> 10) % 991) / 991, 0.65 + 0.35 * ((h >>> 20) % 97) / 97]; })).slice(-160);   // and never on top of the moon

  let ratio = 0, cropLater = 0;
  const wide = () => $('#stage').clientWidth || root.clientWidth;             // the picture's width, which a pop-up never changes
  /** Fit the picture to the window. The scene is drawn once for the full window and slid into place, so opening up for focus is only a slide. */
  function layout() {
    const W = wide(), H = Math.max(480, innerHeight), focus = showing || st === 'run' || st === 'rest', phone = W < 640, tall = innerWidth <= 1040, hz = 0.34;      // tall: words on top, picture below, as in app.css
    const box = $('#hero'), was = getComputedStyle(box).minHeight; box.style.transition = 'none';                  // measure where things will end up, not where they are on the way there
    root.style.setProperty('--H', H + 'px'); root.style.setProperty('--hero', Math.round(focus ? H : clamp(H * (phone ? 0.8 : W < 1000 ? 0.66 : 0.62), phone ? 600 : 430, H - 40)) + 'px');
    const hero = focus ? H : Math.max(box.scrollHeight, parseFloat(root.style.getPropertyValue('--hero'))), acts = phone && !focus && $('.act'), line = focus ? H * (1 - hz) : acts ? clamp(acts.offsetTop + 14, hero * 0.48, hero * 0.68) : hero * (phone ? 0.62 : tall ? 0.66 : 0.70), tilt = Math.round(line - H * (1 - hz));
    const top = $('.top'), words = tall && top ? top.offsetTop + top.offsetHeight : 0;
    if (layout.focus !== focus) { if (layout.focus != null) layout.until = performance.now() + 1100; layout.focus = focus; }
    if (performance.now() < layout.until) box.style.minHeight = was;                                                   // glide into and out of focus from where it was, and never move a button otherwise
    void box.offsetHeight; box.style.transition = box.style.minHeight = '';
    root.style.setProperty('--tilt', Math.min(0, tilt) + 'px');
    if (!scene) return;
    if (!ratio) ratio = Math.min(devicePixelRatio || 1, 1.5);
    const px = Math.min(ratio, Math.sqrt(2.1e6 / (W * H))), calmLine = focus ? layout.line || hero * 0.7 : line; if (!focus) layout.line = line;
    // on narrow screens the words sit right above the picture, so the sky darkens only behind them, and the sun stays below them
    const lift = focus && layout.lift ? layout.lift : clamp((calmLine - Math.max(120, words + 64)) / (0.4356 * H), tall ? 0.12 : 0.4, 1);
    if (!focus) layout.lift = lift; if (words) root.style.setProperty('--words', words + 'px');
    const v = { sunAt: phone ? 0.70 : 0.72, cabin: phone ? 0.24 : 0.58, moonAt: phone ? 0.88 : 0.86, calm: tall ? 2 : 1, lift, moonY: Math.min(0.80, hz + (calmLine - (phone && words ? Math.min(words + 46, calmLine - 60) : 100)) / H),      // on a phone the moon hangs just under the words
      crop: null, fade: 0 };
    clearTimeout(cropLater); scene.set(v); scene.size(W, H, px);
    if (!focus) cropLater = setTimeout(() => { if (scene && !(showing || st === 'run' || st === 'rest')) scene.set({ crop: [clamp(1 - (hero - tilt) / H - 0.03, 0, 1), clamp(1 + Math.min(0, tilt) / H, 0, 1)] }); }, 1300);
  }
  function sunSpot(T) { const s = scene.state, p = DayScene.paletteAt(T == null ? s.T : T, 'apricot'), H = Math.max(480, innerHeight), tilt = parseFloat(root.style.getPropertyValue('--tilt')) || 0; return [wide() * (s.sunAt + p.sunX), tilt + H * (1 - (s.horizon + p.sunY * (1 - s.horizon) * s.lift)) - scrollY]; }

  /** The water and clouds move while someone's here, and come to rest while they work. */
  function stir() { if (!scene) return; scene.rest(false); clearTimeout(rest); const T = S.main.timer, young = T && T.run && C.now() - T.run < 70000; rest = setTimeout(() => scene.rest(true), young ? 70000 : 15000); }

  // ================================================================ the one next thing
  const sky = () => DayScene.skyFor(C.today());
  const dateLine = () => `<p class="when"><span>${esc(C.longDay(C.today()))}</span><span class="skyname"><i></i>${esc(sky().name)}</span></p>`;
  const lens = () => lensOpen ? `<div class="lens" id="lens" role="group" aria-label="How long">${[2, 5, 10, 15, 25, 45, 60, 90].map(n => b('len', n + '', { x: n, on: n === S.main.set.len })).join('')}<span>minutes</span></div><div class="lens" role="group" aria-label="If you try to quit early">${LOCKS.map(([v, l]) => b('lock', l, { x: v, on: v === S.main.set.lock })).join('')}</div>` : '';
  const goBtn = (label, id, m) => `<div class="split"><button type="button" class="b go main" data-a="startthis" data-x="${esc(id)}" data-n="${m}">${icon('play')}<span>${label}</span></button><button type="button" class="b go more" data-a="lens" aria-expanded="${lensOpen}" aria-label="Change how long, or lock it">${icon('down')}</button></div>`;
  const ghost = (a, label, ic, x) => b(a, label, { cls: 'ghost', icon: ic, x });
  const links = l => `<p class="links">${l.filter(Boolean).map(([a, t, x]) => b(a, t, { cls: 'link', x })).join('')}</p>`;
  const oneField = (id, ph, label) => `<form class="one" data-f="one"><label class="vh" for="${id}">${ph}</label><input id="${id}" maxlength="200" placeholder="${ph}" autocomplete="off" enterkeyhint="go">${mic(id)}<button class="b go">${label}</button></form>`;

  function firstLine(t, d) {
    const w = C.worked(d, t.id), f = Ray.firstMove(t), p = d.plan || {}, due = C.dueIn(t) < 4 ? C.dueText(t) + '.' : '', on = d.ready ? C.ymd(new Date(d.ready - S.main.set.roll * C.HOUR)) : C.today(), ago = C.between(on, C.today()), chose = ago > 0 && !w && t.big && (!p.id || p.id === t.id) ? `You chose this ${ago > 1 ? 'on ' + C.near(on) : C.minuteOf(d.ready, on) >= 1020 ? 'last night' : 'yesterday'}.` : '';
    const cue = p.cue && t.big && !w ? `After ${/^I\b/.test(p.cue) ? p.cue : low(p.cue)}, ${low(f)}.` : w ? `${C.dur(w)} in. Pick up here: ${low(f)}.` : `First move: ${low(f)}.`;
    return [chose, cue, due].filter(Boolean).join(' ');
  }
  function hero() {
    const d = C.day(), k = C.today(), t = C.pick(), n = S.main.set.len, T = S.main.timer; let top = '', act = '', key = st;
    const title = (s, c) => `<h1 id="h1" class="${String(s).length > 54 ? 'long' : ''} ${c || ''}">${esc(s)}</h1>`, lead = s => (s ? `<p class="lead">${esc(s)}</p>` : '');
    if (st === 'opening') {
      top = dateLine() + title(C.saver.slow ? 'Your days are slow to open' : ['Good morning', 'Good afternoon', 'Good evening'][minute() < 720 ? 0 : minute() < 1020 ? 1 : 2]) + lead(C.saver.slow ? 'You can start now, and it all joins up when they arrive.' : ''); act = C.saver.slow ? `<div class="do">${b('startany', `Start ${n} minutes`, { cls: 'go main', icon: 'play' })}</div>` : '';
    } else if (st === 'run' || st === 'rest') {
      const f = C.find(T.taskId), brk = st === 'rest', lock = brk ? '' : C.locked(), step = !brk && f && f.t.subs.find(x => !x.done), ends = C.clock(C.now() + T.target - C.elapsed(T)); key += T.t0 + (T.run ? '' : 'p') + lock;
      top = `<p class="when"><span>${brk ? 'Properly off. No half-working.' : T.run ? 'Only this' : 'Paused'}</span></p>` + title(brk ? 'Take the break' : T.title || 'One real thing', 'small') + `<p class="clock" id="clock" role="timer"></p>` + (brk ? '' : lead(f && f.t.finish ? `Finished when: ${low(f.t.finish)}.` : '') + lead(step ? `Next step: ${step.text}` : '') + lead(lock === 'hard' ? `Locked until ${ends}.` : ''));
      const row = drift ? `<div class="aside"><span>What was it?</span>${chips('src', [['Phone', 'Phone'], ...S.main.set.sites.slice(0, 3).map(x => [x, x.replace(/\.com$/, '')]), ['A person', 'A person'], ['My own head', 'My own head']])}${b('src', 'Skip', { x: '', cls: 'link' })}</div>`
        : noting ? `<form class="one low" data-f="park"><label class="vh" for="parkit">Out of your head, for later</label><input id="parkit" maxlength="500" placeholder="Out of your head, for later" autocomplete="off">${mic('parkit')}<button class="b go">Park it</button></form>`
          : links(brk ? [] : [step && ['stepdone', 'Step done'], T.run && ['drift', 'I drifted'], ['note', 'Park a thought'], ['hum', 'Sound: ' + (Sound.HUMS.find(h => h[0] === (Sound.humming || '')) || ['', 'Quiet'])[1].split(' ')[0].toLowerCase()]]);
      act = brk ? `<div class="do">${b('restgo', 'I’m back', { cls: 'go main' })}</div>` : `<div class="do">${T.run ? b('did', 'I finished it', { cls: 'go main', icon: 'check' }) + (lock === 'hard' ? '' : lock ? ghost('quit', 'Stop early') : ghost('pause', 'Pause', 'pause')) : b('carry', 'Carry on', { cls: 'go main', icon: 'play' }) + (lock ? '' : ghost('halt', 'Stop here'))}${ghost('stuck', 'I’m stuck', 'talk')}</div>${row}`;
    } else if (st === 'closed') {
      const to = C.nextOpen(), q = C.pick(to), off = to !== C.plus(k, 1), p = C.day(to).plan || {}; key += q ? q.id : '';
      top = dateLine() + title(q ? `${off ? C.near(to, true) : 'Tomorrow'}: ${low1(q.title)}` : 'That’s the day') + lead([off ? 'Tomorrow’s a day off.' : '', q ? (p.cue ? `After ${/^I\b/.test(p.cue) ? p.cue : low(p.cue)}, ${low(Ray.firstMove(q))}.` : `First move: ${low(Ray.firstMove(q))}.`) : 'Nothing picked for tomorrow yet.'].filter(Boolean).join(' '));
      act = `<div class="do">${ghost('goodnight', Voice.talking ? 'Stop' : `Goodnight from ${Ray.NAME}`, Voice.talking ? 'stop' : 'moon')}${ghost('pickfor', q ? 'Change it' : 'Pick one', '', to)}</div>${night ? `<p class="lead said">${esc(night)}</p>` : ''}${links([['dumplater', 'Something’s on my mind'], ['report', 'Today’s report'], ['reopen', 'Reopen today']])}`;
    } else if (st === 'off') {
      top = dateLine() + title('Day off') + lead(d.fun || 'Nothing to do here today. The sky’s only for looking at.'); act = `<div class="do">${b('swap', 'I want to do something anyway', { cls: 'ghost' })}${C.ahead().length ? b('day', 'See what’s next', { cls: 'ghost', x: C.nextOpen() }) : ''}</div>`;
    } else if (st === 'won') {
      const big = C.bigOf(d), w = C.worked(d), more = C.openOf(d).sort(C.byTime)[0]; key += more ? more.id : '';
      top = dateLine() + title('You won today') + (Ray.lineNow() ? `<p class="lead own">${esc(Ray.lineNow())}</p>` : '') + lead([big ? `“${short(big.title)}” is done.` : 'Everything on today is done.', w >= 1 ? `${C.dur(w)} of focus.` : '', more ? 'Anything else is extra.' : ''].filter(Boolean).join(' '));
      const fin = b('finish', 'Finish the day', { cls: more && !evening() ? 'ghost' : 'go main', icon: 'moon' }), ex = more ? b('startthis', `Next: ${esc(cut(short(more.title), 34))}`, { x: more.id, cls: evening() ? 'ghost' : 'go main', icon: 'play' }) : ''; act = `<div class="do">${evening() ? fin + ex : ex + fin}</div>` + links([['share', 'Share this sunrise'], ['swap', 'Pick another one thing']]);
      if (big && big.whole && !big.sorted) act = `<div class="do">${b('restof', `Put the rest on ${esc(C.near(C.nextOpen()))}`, { x: big.id + '|next', cls: 'go main' })}${ghost('restof', 'Later', '', big.id + '|later')}${ghost('restof', 'That was all of it', '', big.id + '|done')}</div>`;
    } else if (st === 'welcome' || st === 'empty') {
      const l = C.ideas(k, 3), gap = C.away();
      top = dateLine() + title(st === 'welcome' ? 'Do one real thing and watch the sun come up' : gap ? 'Good to see you' : 'What would make today a win?') + lead(st === 'welcome' ? 'What have you been putting off? Five minutes of it is enough to start.' : gap ? 'Nothing’s lost. What’s the one thing today?' : '');
      act = oneField('one', 'The one thing', st === 'welcome' ? `Start ${n} min` : 'That’s the one') + (l.length ? `<div class="picks">${l.map(x => b('choose1', esc(cut(x.t.title, 60)), { x: x.t.id, cls: 'chip' })).join('')}</div>` : '') + links([['dump', 'Too much in my head'], ['dayoff1', 'Today’s a day off']]);
    } else {
      const w = C.worked(d, t.id), gap = st === 'back', m = (t.big && !w && +(d.plan || {}).len) || n; key += t.id;
      top = dateLine() + title(gap ? 'Good to see you' : t.title) + lead(gap ? `Nothing’s lost. “${short(t.title)}” is right here. ${firstLine(t, d)}` : firstLine(t, d));
      const start = late() ? b('startthis', `Start ${m} minutes`, { cls: 'ghost', icon: 'play', x: t.id, n: m }) : goBtn(w ? `Carry on, ${m} min` : `Start ${m} minutes`, t.id, m), end = evening() ? b('finish', 'Finish the day', { cls: late() ? 'go main' : 'ghost', icon: 'moon' }) : '';
      act = `<div class="do">${late() ? end + start : start + end}${gap ? ghost('shrink', 'Make it smaller') : ghost('stuck', 'I’m stuck', 'talk')}</div>${late() ? '' : lens()}${links([['swap', 'Something else'], ['tick', 'I already did it', t.id]])}`;
    }
    const el = $('#hero'), html = `<div class="in${key === heroKey || !settled ? '' : ' fresh'}"><div class="top">${top}</div><div class="act">${act}</div></div>`;
    if (key === heroKey) { const now_ = hero.html && hero.html.startsWith('<div class="in fresh"') ? html.replace('class="in"', 'class="in fresh"') : html; if (hero.html !== now_) { put(el, html); } hero.html = now_; } else { put(el, html); hero.html = html; }
    heroKey = key; clockFace();
  }
  const low1 = s => s;                                                        // titles keep their own capitals
  let night = '';

  function clockFace() {
    const T = S.main.timer, n = $('#clock'); if (!T || !n) return; const left = Math.ceil(((T.target || 0) - C.elapsed(T)) / 1000), over = left <= 0, sec = Math.abs(left);
    const big = over ? String(Math.max(1, Math.round((T.target || 0) / C.MIN))) : sec <= 60 ? String(sec) : String(Math.ceil(sec / 60)), unit = over ? (big === '1' ? 'minute done' : 'minutes done') : sec <= 60 ? (sec === 1 ? 'second left' : 'seconds left') : 'minutes left', html = `<b>${big}</b><span>${unit}</span>`;
    if (clockFace.was !== html || !n.firstChild) { clockFace.was = html; n.innerHTML = html; }
    const title = T.run ? (sec <= 60 ? '1 min' : Math.ceil(sec / 60) + ' min') + ' · Day winner' : 'Paused · Day winner'; if (document.title !== title) document.title = title;
  }

  // ================================================================ under the horizon
  function row(t, k) {
    const now = C.today(), w = C.worked(C.day(k), t.id), meta = t.done ? (w ? C.dur(w) : 'Done') : [t.at ? C.hmText(t.at) : '', C.dur(t.mins), t.subs.length ? `${t.subs.filter(x => x.done).length} of ${t.subs.length} steps` : '', low(C.dueText(t)), (C.projOf(t) || {}).name, t.slips >= 3 ? `moved ${t.slips} times` : ''].filter(Boolean).join(', ');
    return `<li class="t${t.big ? ' lead1' : ''}${t.done ? ' ok' : ''}"><button type="button" class="tick" data-a="${t.done ? 'untick' : 'tick'}" data-x="${esc(t.id)}" aria-label="${t.done ? 'Not finished after all' : 'Mark finished'}: ${esc(cut(t.title, 80))}"><i>${icon('check')}</i></button><button type="button" class="tt" data-a="task" data-x="${esc(t.id)}"><b>${esc(t.title)}</b><small>${esc(meta)}</small></button>${t.done || k !== now || C.current() ? '' : `<button type="button" class="ib play" data-a="startthis" data-x="${esc(t.id)}" aria-label="Start: ${esc(cut(t.title, 80))}">${icon('play')}</button>`}</li>`;
  }
  const starLine = () => { const n = stars().length; return n > 1 ? ` ${n} of the stars up there are things you finished.` : n ? ' One of the stars up there is something you finished.' : ''; };
  function todayCard() {
    const k = C.today(), d = C.day(), l = C.live(d).slice().sort((x, y) => (x.done ? 1 : 0) - (y.done ? 1 : 0) || (y.big ? 1 : 0) - (x.big ? 1 : 0) || C.byTime(x, y)), open = l.filter(t => !t.done), plan = open.reduce((n, t) => n + Math.max(5, t.mins - C.worked(d, t.id)), 0), left = C.setting('bed') - 60 - minute(), over = C.leftovers();
    const sub = d.closed ? 'Closed' : !open.length ? '' : plan > left + 20 && left > 30 ? `${C.dur(plan)} planned, about ${C.dur(Math.round(left / 15) * 15)} of day left` : `${C.dur(plan)} planned`;
    return `<header><h2>Today</h2><span class="dim">${esc(sub)}</span></header>
      ${l.length ? `<ul class="tasks">${l.map(t => row(t, k)).join('')}</ul>` : `<p class="dim pad">${d.closed ? 'Everything’s put away.' + starLine() : d.off ? 'Day off. Nothing belongs here.' : st === 'opening' ? 'Your list is on its way.' : 'Pick the one thing up there first. Smaller stuff can sit here beside it.'}</p>`}
      ${d.closed ? '' : `<form class="mix" data-f="add"><label class="vh" for="add">Add something small</label><input id="add" maxlength="200" placeholder="Add something small" autocomplete="off">${mic('add')}<button class="ib" aria-label="Add it">${icon('plus')}</button></form>`}
      ${over.length && !d.off ? (() => { const row = ({ t, k: q }) => `<li><div class="pt"><b>${esc(t.title)}</b><span class="dim">${esc([C.dueText(t), 'from ' + C.near(q)].filter(Boolean).join(', '))}</span></div><div class="seg">${b('bring', 'Today', { x: t.id })}${b('tolater', 'Later', { x: t.id })}${b('tdrop', 'Let it go', { x: t.id })}</div></li>`, more = over.slice(12); return `<details id="left"><summary>${C.many(over.length, 'thing')} still open from before${icon('down')}</summary><ul class="place">${over.slice(0, 12).map(row).join('')}</ul>${more.length ? `<details id="left-more"><summary>${C.many(more.length, 'more thing')}${icon('down')}</summary><ul class="place">${more.map(row).join('')}</ul></details>` : ''}</details>`; })() : ''}
      ${d.closed || d.off || /^(won|opening)$/.test(st) || (evening() && st !== 'empty') ? '' : b('finish', 'Finish the day', { cls: 'soft wide', icon: 'moon' })}`;
  }
  function hello() {
    const t = C.pick(), s = t ? `“${short(t.title)}”` : '', w = C.worked(C.day());
    if (st === 'opening') return 'Give me a second to find your days.';
    if (st === 'closed') return 'Head still going? Say it here and it’s off your plate until tomorrow.';
    if (st === 'off') return 'Nothing on today. I’m around if you want to talk.';
    if (st === 'won') { const to = C.nextOpen(), q = C.pick(to); return q ? `You did the one you said you’d do. ${C.near(to, true)}’s is already waiting: “${short(q.title)}”.` : `You did the one you said you’d do. Want to pick ${C.near(to)}’s while it feels easy?`; }
    if (st === 'welcome' || st === 'empty') return 'Not sure what today’s about? Tell me everything on your mind and I’ll find the one thing in it.';
    if (st === 'back') return 'No catching up to do. One small piece today and you’re back in it.';
    if (late()) return `It’s late. ${s} will go better after sleep, and I can help you put it down.`;
    const n = Ray.me();
    if (w >= 1) return `${C.dur(w)} in${n ? ', ' + n : ''}. Stuck, or do you want a push?`;
    return `${n ? n + ', is ' : ''}${s} not moving? Tap what’s in the way, or just tell me.`;
  }
  /** The day's quote stays put after the pop-up that brought it is gone. */
  const saying = () => { const q = Ray.quoteFor(); return `<p class="saying">“${esc(q.text)}” <span>${esc(q.by)}</span></p>`; };
  const rayCard = () => `<header><span class="orb" aria-hidden="true"></span><h2>${Ray.NAME}</h2></header><p class="hello">${esc(hello())}</p>${/^(opening|welcome|closed)$/.test(st) ? '' : saying()}${st === 'won' ? `<div class="row">${b('pickfor', C.pick(C.nextOpen()) ? 'Change it' : 'Pick it now', { x: C.nextOpen(), cls: 'soft' })}</div>` : st === 'closed' || st === 'off' || !C.pick() ? `<div class="row">${b(st === 'closed' ? 'dumplater' : 'dump', st === 'closed' ? 'Clear my head' : 'Tell Ray everything', { cls: 'soft', icon: 'talk' })}</div>` : Sheets.wallGrid()}
      <form class="mix" data-f="talk"><label class="vh" for="ask">Tell ${Ray.NAME} what’s going on</label><input id="ask" maxlength="2000" placeholder="${Voice.mic ? 'Or say it' : 'Or type it'}" autocomplete="off">${mic('ask', true)}<button class="ib send" aria-label="Send">${icon('send')}</button></form>`;

  function marble(k, type) {
    const p = DayScene.paletteAt(type === 'won' ? 0.6 : 0.4, DayScene.skyFor(k).mood), c = DayScene.css, y = type === 'won' ? 44 : 72;
    return `<i class="marble" style="background:linear-gradient(transparent 73%,${c(p.water)} 73.5%,${c(p.near)}),radial-gradient(circle at 50% ${y}%,#fffdf2 0 ${type === 'won' ? 19 : 17}%,${c(p.glow)} ${type === 'won' ? 21 : 19}%,transparent 58%),linear-gradient(${c(p.zen)},${c(p.up)} 32%,${c(p.low)} 56%,${c(p.hor)} 73%)"></i>`;
  }
  function sunsCard() {
    const w = C.week(), n = C.suns().length, next = DayScene.PLACES.find(p => p.need > n), prev = DayScene.PLACES.filter(p => p.need <= n).pop(), D = ['M', 'T', 'W', 'T', 'F', 'S', 'S'], name = { won: 'full sun', up: 'sun', off: 'day off', cloud: 'cloudy day', now: 'today', next: '', before: '', quiet: 'quiet day' };
    return `<header><h2>${n ? C.many(n, 'sun') : 'Your suns'}</h2>${n ? b('suns', 'See them all', { cls: 'link' }) : ''}</header>
      <ol class="week">${w.days.map((d, i) => `<li class="is-${d.type}"${d.k === C.today() ? ' aria-current="date"' : ''}><span class="vh">${esc(C.fmt(d.k, { weekday: 'long' }))}${name[d.type] ? ', ' + name[d.type] : ''}</span>${d.type === 'won' || d.type === 'up' ? marble(d.k, d.type) : `<i class="spot">${d.type === 'cloud' ? icon('cloud') : d.type === 'off' ? icon('sun') : ''}</i>`}<b aria-hidden="true">${D[i]}</b></li>`).join('')}</ol>
      <p class="dim">${n ? (w.clouds === 2 ? 'Two cloudy days a week cost you nothing.' : w.clouds ? 'One cloudy day left this week. It costs nothing.' : 'Suns only add up. Nothing here ever resets.') : 'Start once today and today’s sky goes in the first spot.'}</p>
      ${next ? `<button type="button" class="next" data-a="suns"><span class="pic" data-pic="${next.id}"></span><span><b>${esc(next.name)}</b><small>${C.many(next.need - n, 'more sun')} and it opens</small><span class="bar"><i style="width:${Math.round(100 * (n - prev.need) / (next.need - prev.need))}%"></i></span></span></button>` : ''}`;
  }
  function aheadCard() {
    const l = C.ahead().slice(0, 10), offer = S.main.starter === 'offer' && l.length;
    return `<header><h2>Coming up</h2></header>${offer ? `<p class="note">These came from your notes on December 23, and the times are guesses. Change anything. ${b('gotit', 'Got it', { cls: 'link inl' })}</p>` : ''}
      ${l.length ? `<ol class="days">${l.map(k => { const d = S.days[k], t = C.pick(k), n = C.openOf(d).length - 1; return `<li><button type="button" data-a="day" data-x="${k}"><span class="dn">${esc(C.near(k, true))}</span><span class="dt"><b>${d.off && !t ? 'Day off' : esc(t ? t.title : 'All done')}</b><small>${esc(d.off && !t ? d.fun : [t && C.dueText(t), n > 0 ? C.many(n, 'more thing') : ''].filter(Boolean).join(', '))}</small></span>${icon('chev')}</button></li>`; }).join('')}</ol>` : '<p class="dim pad">Nothing set yet. When you finish the day, tomorrow’s one thing lands here.</p>'}
      <label class="b soft day"><span>Plan another day</span><input type="date" id="planday" data-plan="1" aria-label="Plan another day"></label>`;
  }
  function laterCard() {
    const l = S.main.parked, p = C.projectTasks(), loops = S.main.loops.filter(x => x && x.what);
    const own = l.slice().reverse().map(x => `<li><span>${esc(x.text)}</span>${b('bring', 'Today', { x: x.id, cls: 'link' })}<button type="button" class="ib tiny" data-a="tdrop" data-x="${esc(x.id)}" aria-label="Let it go: ${esc(cut(x.text, 60))}">${icon('x')}</button></li>`), theirs = p.map(({ t, p: q }) => `<li><span>${esc(t.title)} <small class="dim">${esc(q.name)}</small></span>${b('bring', 'Today', { x: t.id, cls: 'link' })}</li>`), more = own.slice(30).concat(theirs.slice(30));
    return `<header><h2>Later</h2>${b('projects', 'Projects', { cls: 'link' })}</header>${l.length + p.length + loops.length ? `<ul class="later">${own.slice(0, 30).concat(theirs.slice(0, 30)).join('')}${loops.map(x => `<li><span>${esc(x.what)}${x.when ? ` <small class="dim">${esc(x.when)}</small>` : ''}</span></li>`).join('')}</ul>${more.length ? `<details id="later-more"><summary>${C.many(more.length, 'more thing')}${icon('down')}</summary><ul class="later">${more.join('')}</ul></details>` : ''}` : '<p class="dim pad">Anything that pops up mid-task can wait here, out of your way.</p>'}
      <form class="mix" data-f="parkit"><label class="vh" for="later-in">Something for later</label><input id="later-in" maxlength="500" placeholder="Something for later" autocomplete="off">${mic('later-in')}<button class="ib" aria-label="Add it">${icon('plus')}</button></form>`;
  }
  /** A session that never got saved, or trouble saving. One quiet line at a time. */
  function notice() {
    const T = S.main.stray || S.main.timer, tr = C.saver.trouble;
    if (T && T.kind !== 'rest' && (T === S.main.stray || C.stale(T))) { const m = Math.max(1, Math.round(Math.min(C.elapsed(T), T.target || Infinity) / C.MIN)); return `<p><b>${C.dur(m)} on “${esc(short(T.title))}” from ${esc(C.near(T.day))} never got saved.</b> Did you do it?</p><div class="row">${b('oldyes', 'Yes, count it', { x: m, cls: 'go' })}${b('oldno', 'No', { cls: 'soft' })}</div>`; }
    if (tr === 'offline') return '<p>Not saved yet. I’ll keep trying, and nothing’s lost in the meantime.</p>';
    if (tr === 'full') return `<p>There’s no room to save. Keep a copy before you close this.</p><div class="row">${b(App.canSave ? 'backup' : 'copyall', 'Save a copy', { cls: 'soft' })}</div>`;
    if (tr === 'closed') return '<p>Your saved days can’t be reached right now. What you do stays in this browser and joins them later.</p>';
    return '';
  }

  // ================================================================ keeping the page true
  function refresh(ms) {
    if (showing) return;                                                       // a win or a sunset has the screen
    if (!opened && C.saver.mode !== 'opening') { opened = true; upAt = C.now(); ms = 2600; }
    const was = st; st = where(); if (noting && st !== 'run') thought(); body.dataset.st = st; const focus = st === 'run' || st === 'rest', turned = was !== st;
    hero();
    if (!focus) { put($('#today'), todayCard()); put($('#ray'), rayCard()); put($('#suns'), sunsCard()); put($('#ahead'), aheadCard()); put($('#later'), laterCard()); const n = notice(); $('#notice').hidden = !n; put($('#notice'), n); if (document.title !== 'Day winner') document.title = 'Day winner'; }
    tellBlocker(); root.classList.toggle('focus', focus); if (focus && turned) scrollTo(0, 0);
    if (turned || layout.k !== heroKey) { layout.k = heroKey; layout(); stir(); }
    if (scene) scene.set({ date: C.today(), home: st === 'opening' ? 0 : 1, ease: true, bow: st !== 'closed' && C.away(true) ? 1 : 0, own: st === 'closed' || st === 'off' ? stars() : [], night: st === 'closed' || (st === 'off' && evening()) ? 1 : 0, place: placeNow() });
    light(ms || (turned ? 1800 : 0));
  }
  /** They were in the middle of parking something when they pressed something else, or the session ended. It goes where it was going. */
  function thought() { const v = noted.trim(); noting = false; noted = ''; if (v) careful(v, () => { C.park(v); C.save(); refresh(); UI.toast(st === 'run' ? 'Parked. Back to it.' : 'Parked in Later.'); }); }
  const placeNow = () => { const p = DayScene.PLACES.find(x => x.id === S.main.set.place); return p && p.need <= C.suns().length ? p.id : 'lake'; };
  /** Yesterday's morning pop-up would start yesterday's thing. Sheets.overnight and tick() see to the others. */
  function bygone() { if (UI.sheet === 'morning') { UI.args.past = true; UI.close(true); } }
  function tick() {
    const T = S.main.timer, k = C.today(), m = Math.floor(C.now() / C.MIN);
    if (k !== lastDay) { Sheets.overnight(lastDay); lastDay = k; night = ''; heroKey = ''; bygone(); refresh(2000); }
    if (scene && !showing) paint(scene.state.T);
    if (T && T.run > C.now() + 2 * C.MIN) T.run = C.now();                       // the computer's clock was set back: a session, and its lock, can't start in the future
    if (T && !C.stale(T)) { clockFace(); if (T.run) { light(); const up = T.target && C.elapsed(T) >= T.target; if (UI.sheet === 'wait') { if (up) UI.close(true); else UI.draw(); } else if (UI.sheet === 'time') aged(); if (up && !UI.sheet) ring(T); } }
    else if (/^(time|wait|rested)$/.test(UI.sheet) && !answering(T)) { if (T && UI.args.step === 'note') ACT.tstop(); else UI.close(true); }      // nobody came back to it: the page asks about it instead
    hail(); if (m !== lastMin) { lastMin = m; refresh(); nudge(); }
  }
  /** They stopped the clock and are on the last question. Turning into tomorrow at four in the morning doesn't take that away, only three hours without a touch does. */
  let touched = 0; const answering = T => !!T && !T.run && UI.sheet === 'time' && C.now() - Math.max(touched, T.segs.length ? T.segs[T.segs.length - 1][1] : 0) < 3 * C.HOUR;
  for (const n of ['pointerdown', 'keydown', 'input']) document.addEventListener(n, () => { touched = C.now(); }, true);
  /** When a press really happened, even if a busy computer only gets round to it later. */
  const pressed = e => { const n = performance.now(), t = e.timeStamp; return t > 0 && t <= n && n - t < 5000 ? t : n; };
  /** Once what just changed is on the screen. Waits count from here, so a slow computer gets the same care. */
  const onceSeen = f => requestAnimationFrame(() => requestAnimationFrame(f));
  let shield = 0, typedAt = -1e9, hush = 0;                               // a pop-up that opened by itself ignores a tap meant for what was under it
  const cover = () => { if (performance.now() - typedAt < 5000) hush = performance.now() + 1500; shield = performance.now() + 1500; onceSeen(() => { shield = performance.now() + 450; }); };
  /** Time's up. If they came back long after the bell, the box asks before counting anything. */
  function ring(T) {
    const again = T.rung; T.rung = true; C.save(); if (!again || C.elapsed(T) - T.target < 20000) { Sound.time(); if (document.hidden) notify(T.kind === 'rest' ? 'Break’s over. Ready when you are.' : `That’s ${C.dur(T.target / C.MIN)} on “${short(T.title)}”.`); }
    UI.open(T.kind === 'rest' ? 'rested' : 'time'); cover(); UI.announce('Time’s up.');
  }
  /** The bell's pop-up has been up for a while. Once it's long after the bell it turns into the question, and a press meant for the old button doesn't answer it. */
  function aged() { const asks = () => !!$('#pane [data-a=tcount]'), was = asks(); UI.draw(); if (asks() !== was) cover(); }
  /** In the middle of a press, or just after it. A pop-up that opens by itself waits, so the press lands on what they aimed at. */
  let hand = 0, lifted = -1e9; const busy = () => { const n = performance.now(); return (hand && n - hand < 5000) || n - lifted < 400; };
  document.addEventListener('pointerdown', () => { hand = performance.now(); }, true);
  document.addEventListener('keydown', e => { if (!e.repeat && /^(Enter| )$/.test(e.key)) hand = performance.now(); }, true);
  for (const n of ['pointerup', 'pointercancel', 'keyup']) document.addEventListener(n, () => { if (hand) { hand = 0; lifted = performance.now(); } }, true);
  /** At the end of the day the page asks once, on its own, and takes no for an answer. */
  function nudge() {
    const d = C.day(), n = d.nudged || 0, dueAgain = n && late() && C.minuteOf(n, C.today()) < C.setting('bed') - 25 && C.now() - n > 45 * C.MIN;
    if (!opened || showing || UI.sheet || busy() || (S.main.timer && !C.stale(S.main.timer)) || document.hidden || d.closed || d.off || !evening() || (n && !dueAgain) || C.now() - wokeAt < 4500) return;
    if (!C.live(d).length && !C.level(d)) return;                              // nothing happened here today, so nothing to close
    const a = document.activeElement; if (a && /INPUT|TEXTAREA/.test(a.tagName) && a.value) return;
    UI.open('nudge', { k: C.today() }); cover();
  }
  /** The first time they open the page each day, their own line comes to meet them. Once, and never over something they're in the middle of. */
  let hailed = '';
  function hail() {
    const k = C.today(), d = C.day(), T = C.current(); if (hailed === k || !opened || !C.saver.sure || window.DAY_HUSH || (T && T.day !== k)) return;      // still up from last night: this morning's hello waits
    if (st === 'welcome' || d.greeted || d.closed || d.off || T || C.level(d) || evening()) { hailed = k; return; }      // new here, or the day is already under way
    if (showing || UI.sheet || busy() || document.hidden || minute() < 300 || C.now() - wokeAt < 1200 || !upAt || C.now() - upAt < 1200) return;      // a slow open still gets a moment on the page before the greeting
    const a = document.activeElement; if (a && /INPUT|TEXTAREA/.test(a.tagName) && a.value) return;
    hailed = k; UI.open('morning', { k, ask: !Ray.me() }); cover();
  }
  function notify(text) { try { if (desk && desk.notification) Promise.resolve(desk.notification.show({ body: text })).catch(() => {}); } catch (e) { /* only when installed */ } }

  // ================================================================ the blocker, a browser add-on (blocker/ in the repository)
  /* A page can't shut other sites, so the add-on does it. They only pass short notes, as events on this page's own document:
       daywinner:page     from here: { on, until, lock, sites } when a session starts, changes or ends, and { ack: [ids] }
       daywinner:blocker  from the add-on: { hello: true }, and { tries: [{ id, t, site }] } until each one is acknowledged */
  const send = note => document.dispatchEvent(new CustomEvent('daywinner:page', { detail: JSON.stringify(note) }));
  function tellBlocker(again) {
    if (!C.saver.sure) return; const T = C.current(), on = !!(T && T.run && T.kind !== 'rest' && T.target && S.main.set.block && C.elapsed(T) < T.target);
    const note = { on, lock: on ? C.locked() : '', sites: on ? S.main.set.sites : [] }, key = JSON.stringify([note, on && [T.t0, T.target, T.segs.length]]); if (key === tellBlocker.was && !again) return; tellBlocker.was = key;
    note.until = on ? Date.now() + T.target - C.elapsed(T) : 0; send(note);
  }
  document.addEventListener('daywinner:blocker', e => {
    let n; try { n = JSON.parse(e.detail); } catch (x) { return; } if (!n || typeof n !== 'object') return;
    if (!App.blocker) { App.blocker = true; if (UI.sheet === 'settings') UI.draw(); } if (n.hello) tellBlocker(true);
    if (!Array.isArray(n.tries) || !C.saver.sure) return; const ack = []; let fresh = 0;
    for (const x of n.tries.slice(0, 200)) {
      if (!x || typeof x.id !== 'string' || x.id.length > 60) continue; ack.push(x.id);
      if (typeof x.site !== 'string' || typeof x.t !== 'number' || !/^[a-z0-9.-]{3,80}$/.test(x.site) || !(x.t > C.now() - 7 * C.DAY && x.t < C.now() + C.MIN)) continue;
      const d = C.edit(C.ymd(new Date(x.t - S.main.set.roll * C.HOUR))), T = S.main.timer; if (d.logs.some(l => l.id === x.id)) continue;
      d.logs.push({ id: x.id, t: x.t, type: 'block', src: x.site, text: '', taskId: T ? T.taskId : '' }); fresh++;
    }
    if (fresh) C.save(); if (ack.length) send({ ack });
  });

  // ================================================================ the moments
  const pause = ms => new Promise(r => setTimeout(r, ms));
  let skip = null, began = 0, downAt = 0;
  document.addEventListener('pointerdown', e => { downAt = pressed(e); }, true);
  /** Clear the words away, let the sky have the screen, and let any press cut it short. */
  async function moment(run) {
    showing = true; began = performance.now(); UI.close(true); body.classList.add('moment'); body.dataset.st = 'show'; root.classList.add('focus'); scrollTo(0, 0); layout(); stir();
    const cut_ = new Promise(r => { skip = r; }); await Promise.race([run(), cut_]); skip = null; showing = false; layout.k = ''; body.classList.remove('moment');
  }
  const back = (before, ms) => { const f = C.undo(before); return { run: () => { f(); App.refresh(ms); UI.draw(); } }; };
  async function win(before) {
    const undo = before && back(before, 1200); st = 'won'; Sound.win(); $('#shout').textContent = Ray.lineNow(); const to = evening() ? 1.36 : 1;
    await moment(async () => { if (!scene) return; scene.pulse(1); setTimeout(() => { if (scene) UI.sparks(...sunSpot(to)); }, 2100); await scene.go(to, App.still ? 0 : 3400, paint); await pause(App.still ? 0 : 1100); });
    if (scene) { scene.pulse(0); scene.set({ T: to }); } heroKey = ''; refresh(); UI.announce('You won today. ' + Ray.lineNow()); if (undo) UI.toast('Done.', undo); opens();
  }
  async function sunset(before) {
    const undo = before && back(before, 1800);
    Sound.hum(''); Sound.night(); night = ''; $('#shout').textContent = '';
    await moment(async () => { if (!scene) return; const T = scene.state.T; scene.set({ own: stars(), home: 1, night: 1 }); if (T < 1) scene.set({ T: clamp(2 - T, 1.36, 1.78) }); await scene.go(1.95, App.still ? 0 : 5200, paint); });
    if (scene) scene.set({ T: 1.95 }); heroKey = ''; refresh(); UI.announce('Day finished.'); if (undo) UI.toast('Day finished.', undo);
  }
  let had = null;
  /** A new sun can open a new place. Say so once, plainly. */
  function opens() { const n = C.suns().length; if (had != null && n > had) { const p = DayScene.PLACES.find(q => q.need && q.need > had && q.need <= n); if (p) setTimeout(() => UI.toast(`${p.name} is open.`, { label: 'Go there', run: () => { S.main.set.place = p.id; C.save(); App.travel(); } }), 1200); } had = n; }

  const App = window.App = {
    LINK, back, install: '', get canSave() { return !!files; }, get canCal() { return !!cal; }, blocker: false, get still() { return !!S.main.set.calm || reduced.matches; }, row, marble, refresh, sunset,
    act(name, el, e) { const f = ACT[name]; if (f) f(el, e); },
    fit: layout, view: () => scene,
    sheet(name) { if (name) stir(); else setTimeout(tick, 60); },          // after the button that closed it has done its work, or the bell would ring again
    voice(all) { root.classList.toggle('talking', Voice.talking); root.classList.toggle('hearing', !!Voice.hearing); $$('[data-a="mic"]').forEach(n => n.setAttribute('aria-pressed', Voice.hearing === n.dataset.x)); if (scene) scene.pulse(Voice.talking ? 0.8 : 0); if (all) { heroKey && (hero.html = ''); refresh(); UI.draw(); } },
    thinking(v) { root.classList.toggle('thinking', v); },

    /** Is a lock keeping them here? Says so, or starts the two-minute wait. Everything that would end a session early asks this first. */
    held() {
      const l = C.locked(), T = S.main.timer; if (!l) return false;
      if (l === 'hard') { UI.close(true); UI.toast(`Locked until ${C.clock(C.now() + T.target - C.elapsed(T))}. You set it up this way.`); } else { delete T.asked; C.resume(); T.quit = C.now(); C.save(); UI.open('wait'); }
      return true;
    },
    /** Take the lock off this session: they waited it out, or they said something that matters more. */
    release() { const T = S.main.timer; if (T && T.lock) { T.lock = ''; delete T.quit; C.save(); tellBlocker(); } },

    start(t, mins, wall) {
      if (!t) return UI.open('pick'); if (App.held()) return; const k = C.today(), f = C.find(t.id); C.aside(); if (S.main.timer) C.end();
      if (f && f.k !== k) C.move(t.id, k, { big: !C.bigOf(C.day(k)) });
      const d = C.edit(k); d.closed = null; d.now = t.big ? '' : t.id; const T = C.begin(t, mins || S.main.set.len); if (wall) T.wall = wall;
      lensOpen = false; drift = null; noting = false; noted = ''; UI.close(true); Sound.start(); if (S.main.set.hum) Sound.hum(S.main.set.hum); C.save(true); refresh(900); UI.announce(`Started. ${C.dur(mins || S.main.set.len)}.`); const n = $('#h1'); if (n) { n.tabIndex = -1; n.focus({ preventScroll: true }); }
    },
    /** End the session without finishing the task. Any session counts as showing up. */
    stop(o) { const T = S.main.timer; if (T) App.moved(T, C.elapsed(T) >= (T.target || 0) * 0.6); const x = C.end(Object.assign({ status: 'partly' }, o)); Sound.hum(''); UI.close(true); C.edit().now = ''; C.save(true); refresh(1200); if (x) UI.toast(`${C.dur(x.mins)}. Today counts.`); opens(); },
    moved(T, yes) { if (T && T.wall) { Ray.helped(T.wall, yes, Math.round((T.target || 0) / C.MIN)); T.wall = ''; } },
    complete(id, o) {
      const before = C.snapshot(), T = S.main.timer; let f = C.find(id); const k = T && T.taskId === id && f && f.k === T.day && C.current() === T ? T.day : C.today(), had2 = C.level(C.day(k)) === 2;      // finished at ten past four, it still belongs to the night it began
      const hard = T && T.taskId === id && C.locked() === 'hard' ? (T.target - C.elapsed(T)) / C.MIN : 0;      // a hard lock outlasts the task: the time that's left goes to the next one
      if (T && T.taskId === id) { C.end(Object.assign({ status: 'done' }, o)); Sound.hum(''); }
      const onward = () => { const q = C.pick(), t2 = C.begin(q, hard); t2.lock = 'hard'; if (q) { q.big || (C.edit().now = q.id); } else t2.title = 'Anything else that counts'; if (S.main.set.hum) Sound.hum(S.main.set.hum); }, until = hard ? `Locked until ${C.clock(C.now() + hard * C.MIN)}` : '';
      if (!f) { if (hard) onward(); UI.close(true); C.save(true); refresh(); if (hard) UI.toast(until + '. You set it up this way.'); return; }
      if (f.k !== k) { C.move(id, k, { big: f.t.big && !C.bigOf(C.day(k)) }); f = C.find(id); }
      f.t.done = C.now(); const d = C.edit(k); if (d.now === id) d.now = ''; if (hard) onward(); C.save(true);
      if (!had2 && C.level(d) === 2) return win(hard ? null : before);                          // the big moment once a day, not for every small thing after it
      Sound.done(); refresh(1400); UI.draw(); UI.toast(['Done.', hard ? until + ', so here’s the next one.' : Ray.lineNow()].filter(Boolean).join(' '), hard ? null : back(before)); opens();
    },
    rest(mins) { if (App.held()) return; C.aside(); if (S.main.timer) { App.moved(S.main.timer, false); C.end(); } Sound.hum(''); C.begin(null, mins, 'rest'); C.save(true); refresh(1500); },
    postpone(t) { if (App.held()) return; const before = C.snapshot(), to = C.nextOpen(); C.aside(); if (S.main.timer) C.end(); C.move(t.id, to, { big: t.big && !C.bigOf(C.day(to)) }); C.save(true); refresh(); UI.toast(`Moved to ${C.near(to)}.`, back(before)); },
    shrink(t, piece, mins) { if (!t.whole) t.whole = t.title; t.title = cut(piece, 200); t.mins = mins; t.first = ''; t.sorted = 0; const T = S.main.timer; if (T && T.taskId === t.id) T.title = t.title; C.save(); refresh(); },
    send(id, to) { const before = C.snapshot(); C.move(id, to); C.save(); UI.close(); refresh(); UI.toast(to === 'later' ? 'Parked in Later.' : `Moved to ${C.near(to)}.`, back(before)); },
    travel() { if (scene) { scene.prepare(placeNow()).then(() => { body.classList.add('cross'); setTimeout(() => { scene.set({ place: placeNow() }); body.classList.remove('cross'); }, App.still ? 0 : 420); stir(); }); } },

    backup: () => JSON.stringify({ app: 'day-winner', exported: new Date(C.now()).toISOString(), data: C.whole() }, null, 1),
    async copy(text, said) { try { await navigator.clipboard.writeText(text); UI.toast(said || 'Copied.'); } catch (e) { UI.open('copy', { text }); } },
    async saveFile(name, data) { if (!files) return; try { await files.save({ filename: name, data }); UI.toast('Saved.'); } catch (e) { if (!e || !/declin|cancel|dismiss|denied/i.test(e.code || '')) UI.toast('That didn’t save. Try once more.'); } },
    /** A repeating event, put straight into their calendar. Google Calendar is the one a page can write to, and Apple's Calendar app shows it once that account is on the phone.
        Resolves to { ok, say }: whether it's in, and anything they'd want to know. The saved id is looked up again after the wait, because another device may have changed it. */
    async calendar(eve, at) {
      const k = eve ? 'eve' : 'morn', was = App.inCal(k), m = C.hm(at) == null ? 450 : C.hm(at), d = new Date(C.now()); d.setHours(0, m, 0, 0); if (d <= C.now()) { d.setDate(d.getDate() + 1); d.setHours(0, m, 0, 0); }
      const p = n => String(n).padStart(2, '0'), local = x => `${x.getFullYear()}-${p(x.getMonth() + 1)}-${p(x.getDate())}T${p(x.getHours())}:${p(x.getMinutes())}:00`, e = new Date(d); e.setHours(d.getHours(), d.getMinutes() + 10);
      const [what, why] = REMIND[k]; let made;
      try {
        const r = await cal.callTool(CAL, 'create_event', { summary: what, description: `${why}\n${LINK}`, startTime: local(d), endTime: local(e), timeZone: Intl.DateTimeFormat().resolvedOptions().timeZone, recurrenceData: ['RRULE:FREQ=DAILY'], overrideReminders: [{ method: 'popup', minutes: 0 }], availability: 'AVAILABILITY_FREE' });
        made = (r && r.payload) || {}; if (!made.id && made.event) made = made.event;
      } catch (x) { return { ok: false, say: calWords(x) }; }
      const old = [was, App.inCal(k)].filter((x, i, l) => x && (!i || !l[0] || x.id !== l[0].id));
      S.main.set.cal = Object.assign({}, S.main.set.cal, { [k]: { id: String(made.id || ''), at: `${p(d.getHours())}:${p(d.getMinutes())}` } }); C.save(true);
      // the new one is in before the old one goes, so a bad connection never leaves them with none
      let left = ''; for (const o of old) try { if (!o.id) throw 0; await cal.callTool(CAL, 'delete_event', { eventId: o.id }); } catch (x) { if (!gone(x)) left = o.at; }
      return { ok: true, say: left && `The new time is in. The old one at ${C.hmText(left)} might still be there, so delete it in your calendar if you see two.` };
    },
    async uncalendar(eve) {
      const k = eve ? 'eve' : 'morn', was = App.inCal(k); if (!was) return { ok: true, say: '' };
      // blank, not missing: bringing back an old copy of your days then can't claim it's still on
      const forget = () => { const c = App.inCal(k); if (c && c.id === was.id) { S.main.set.cal = Object.assign({}, S.main.set.cal, { [k]: { id: '', at: '' } }); C.save(true); } };
      if (!was.id) { forget(); return { ok: true, say: 'Delete the event in your calendar to finish taking it off.' }; }
      try { await cal.callTool(CAL, 'delete_event', { eventId: was.id }); } catch (x) { if (!gone(x)) return { ok: false, say: calWords(x, true) }; }
      forget(); return { ok: true, say: '' };
    },
    /** The reminder that's in their calendar for 'morn' or 'eve', or null. */
    inCal(k) { const c = (S.main.set.cal || {})[k]; return c && c.at ? c : null; },
    reminder(eve, at) {
      const p = n => String(n).padStart(2, '0'), t = C.hm(at) == null ? 450 : C.hm(at), d = new Date(C.now()), u = new Date(C.now()).toISOString().replace(/[-:]|\.\d+/g, ''), z = s => s.replace(/[\\;,]/g, '\\$&');
      d.setHours(0, t, 0, 0); if (d <= C.now()) d.setDate(d.getDate() + 1); const day = C.ymd(d).replace(/-/g, ''), [what, body_] = REMIND[eve ? 'eve' : 'morn'];      // the next time that hour comes round, like the calendar above
      App.saveFile('day-winner-reminder.ics', ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Day winner//EN', 'BEGIN:VEVENT', `UID:${C.uid()}@daywinner`, `DTSTAMP:${u}`, `DTSTART:${day}T${p(Math.floor(t / 60) % 24)}${p(t % 60)}00`, 'DURATION:PT10M', 'RRULE:FREQ=DAILY', `SUMMARY:${z(what)}`, `DESCRIPTION:${z(body_)}\\n${LINK}`, `URL:${LINK}`, 'BEGIN:VALARM', 'ACTION:DISPLAY', `DESCRIPTION:${z(what)}`, 'TRIGGER:PT0M', 'END:VALARM', 'END:VEVENT', 'END:VCALENDAR', ''].join('\r\n'));
    },
    /** Little pictures of the places. Ones that aren't open yet are still in the dark. */
    async pics() {
      if (!scene) return; const n = C.suns().length;
      for (const el of $$('[data-pic]')) { if (el.firstChild) continue; const id = el.dataset.pic, open = DayScene.PLACES.find(p => p.id === id).need <= n, key = id + open; try { const c = pics[key] || (pics[key] = await scene.snap({ place: id, date: C.today(), T: open ? 0.5 : 0.17, sunAt: 0.68, cabin: 0.4, calm: 0 }, 320, 200)); if (!el.isConnected || el.firstChild) continue; const q = document.createElement('canvas'); q.width = 320; q.height = 200; q.getContext('2d').drawImage(c, 0, 0); el.append(q); } catch (e) { /* the name is enough */ } }
    },
    /** A picture of today's sunrise, made to be posted. */
    async card() {
      const k = C.today(), n = C.suns().length, lv = C.level(C.day()), W = 1080, H = 1350, name = sky().name, place = DayScene.PLACES.find(p => p.id === placeNow()).name;
      try {
        await Promise.all(['700 96px "National Park"', '500 40px "National Park"'].map(f => document.fonts.load(f).catch(() => {})));      // no font, still a picture
        const c = scene ? await scene.snap({ date: k, place: placeNow(), T: lv === 2 ? 0.66 : 0.47, horizon: 0.36, sunAt: 0.62, cabin: 0.26, moonAt: 0.85, calm: 2, lift: 1 }, W, H) : Object.assign(document.createElement('canvas'), { width: W, height: H }), g = c.getContext('2d');
        let q = g.createLinearGradient(0, 0, 0, 460); q.addColorStop(0, 'rgba(4,20,28,.62)'); q.addColorStop(1, 'rgba(4,20,28,0)'); g.fillStyle = q; g.fillRect(0, 0, W, 460);
        q = g.createLinearGradient(0, H - 330, 0, H); q.addColorStop(0, 'rgba(4,20,28,0)'); q.addColorStop(1, 'rgba(4,20,28,.72)'); g.fillStyle = q; g.fillRect(0, H - 330, W, 330);
        g.fillStyle = '#fff'; g.textBaseline = 'alphabetic'; let size = 104; do { g.font = `700 ${size}px "National Park", sans-serif`; size -= 4; } while (g.measureText(name).width > W - 144 && size > 50); g.fillText(name, 72, 176);
        g.font = '500 40px "National Park", sans-serif'; g.fillStyle = 'rgba(255,255,255,.92)'; g.fillText(`${C.fmt(k, { month: 'long', day: 'numeric' })}, ${place}`, 74, 242);
        g.font = '700 64px "National Park", sans-serif'; g.fillStyle = '#fff'; if (n) g.fillText('Sun ' + n, 72, H - 76); g.font = '600 38px "National Park", sans-serif'; g.textAlign = 'right'; g.fillText('Day winner', W - 72, H - 78);
        const blob = await new Promise(r => c.toBlob(r, 'image/png')); return { blob, url: URL.createObjectURL(blob), alt: `${name} over ${place}, ${C.longDay(k)}` };
      } catch (e) { UI.toast('The picture didn’t come out. Try once more.'); return null; }
    },
  };
  const pics = {}, CAL = 'Google Calendar', REMIND = { morn: ['Bring the sun up', 'Your one thing is already on the screen. Five minutes counts.'], eve: ['Finish the day', 'One minute, then tomorrow is decided.'] };
  /** Each way a calendar can refuse has its own fix. Anything unclear may have gone through, so it says to look before trying again. */
  const gone = x => !!x && x.code === 'tool_error' && /not.?found|deleted|gone|\b4(04|10)\b/i.test(x.message || '');
  const calWords = (x, off) => {
    const c = (x && x.code) || '';
    if (/^(server_not_connected|server_not_found|needs_reauth|selection_required)$/.test(c)) return 'Google Calendar isn’t connected to Claude yet. Connect it in claude.ai under Settings, Connectors, then press this again.';
    if (/^(not_in_manifest|approval_required|consent_required|not_granted)$/.test(c)) return 'Claude needs your okay to use your calendar here. Press it again and choose Allow. If nothing asks, reload the page first.';
    if (/^(blocked_by_policy|capability_disabled|capability_removed|held_export)$/.test(c)) return 'Your calendar can’t be reached from here.';
    if (c === 'rate_limited') return 'Too many tries at once. Give it a minute.';
    if (c === 'tool_error') return 'Google Calendar said no to that. Try once more in a minute.';
    if (off) return 'No clear answer came back. Press it again, or delete the event in your calendar.';
    return 'No clear answer came back. Look in your calendar before you try again, it might be there already.';
  };

  // ================================================================ what presses do
  Object.assign(ACT, {
    close: () => UI.close(),
    startthis: el => { const f = C.find(el.dataset.x); if (f) App.start(f.t, +el.dataset.n || 0); },
    startany: () => { const t = C.add('One real thing', C.today(), { big: true }); App.start(t); S.main.timer.any = 1; },
    lens: () => { lensOpen = !lensOpen; hero(); layout(); }, len: el => { S.main.set.len = +el.dataset.x; lensOpen = false; const d = C.edit(); if (d.plan) d.plan.len = 0; C.save(); refresh(); layout(); const n = $('.b.main'); if (n) n.focus({ preventScroll: true }); },
    tick: el => App.complete(el.dataset.x), did: () => { const T = S.main.timer; if (T && C.now() - T.t0 > 1000) App.complete(T.taskId); },      // a tap in the first second was meant for Start
    untick: el => { const f = C.find(el.dataset.x); if (!f) return; f.t.done = null; const d = C.day(f.k); if (d.result === 'won') d.result = ''; C.save(); refresh(1200); UI.draw(); },
    lock: el => { S.main.set.lock = el.dataset.x; C.save(); refresh(); layout(); }, quit: () => { App.held(); },
    stepdone: () => { const T = C.current(), f = T && C.find(T.taskId), x = f && f.t.subs.find(q => !q.done), before = C.snapshot(); if (!x) return; x.done = C.now(); C.stepped(f.t); Sound.done(); C.save(); refresh(); UI.toast('Step done.', back(before)); },
    pause: () => { if (App.held()) return; C.hold(); C.save(); Sound.hum(''); refresh(); }, carry: () => { const T = S.main.timer; if (T) delete T.asked; C.resume(); C.save(); Sound.start(); if (S.main.set.hum) Sound.hum(S.main.set.hum); refresh(); },
    halt: () => { const T = S.main.timer; if (!T || App.held()) return; C.hold(); if (C.elapsed(T) < 60000) return App.stop(); UI.open('time', { step: 'note' }); },
    drift: () => { const T = S.main.timer; if (!T) return; drift = C.uid(); C.edit(T.day).logs.push({ id: drift, t: C.now(), type: 'drift', src: '', text: '', taskId: T.taskId }); C.save(); refresh(); },
    src: el => { const T = S.main.timer, l = T && C.day(T.day).logs.find(x => x.id === drift), v = el.dataset.x; if (l && v) l.src = v; drift = null; C.save(); refresh(); UI.toast(v === 'Phone' ? 'Another room for the phone. Back to it.' : 'Noted. Back to it.'); },
    note: () => { noting = true; hero(); const n = $('#parkit'); if (n) n.focus(); },
    hum: () => { const l = Sound.HUMS.map(h => h[0]), v = l[(l.indexOf(Sound.humming || '') + 1) % l.length]; if (v && !S.main.set.sound) { S.main.set.sound = true; Sound.set(true); } S.main.set.hum = v; Sound.hum(v); C.save(); refresh(); },
    choose1: el => { C.setBig(el.dataset.x, C.today()); C.save(); refresh(); }, dayoff1: () => { C.edit().off = true; C.save(); refresh(1800); UI.toast('Day off. Enjoy it.', { run: () => { C.edit().off = false; C.save(); refresh(); } }); },
    bring: el => { const before = C.snapshot(); C.move(el.dataset.x, C.today(), { big: !C.bigOf(C.day()) }); C.save(); refresh(); UI.toast('On today.', back(before)); }, tolater: el => App.send(el.dataset.x, 'later'),
    dumplater: () => UI.open('dump', { k: C.nextOpen() }), reopen: () => { const d = C.edit(); d.closed = null; d.result = ''; d.nudged = C.now(); C.save(); refresh(2000); },
    restof: el => { const [id, v] = el.dataset.x.split('|'), f = C.find(id); if (!f) return; if (v === 'done') f.t.sorted = 1; else C.move(id + C.REST, v === 'next' ? C.nextOpen() : 'later'); C.save(); heroKey = ''; refresh(); if (v !== 'done') UI.toast(v === 'next' ? `The rest is on ${C.near(C.nextOpen())}.` : 'The rest is in Later.'); },
    oldyes: el => { const before = C.snapshot(), T = S.main.stray || S.main.timer; App.moved(T, true); C.end({ of: T, status: 'partly', count: +el.dataset.x }); C.asked(); C.save(true); refresh(); UI.toast('Counted.', back(before)); opens(); }, oldno: () => { const before = C.snapshot(); if (S.main.stray) C.asked(); else S.main.timer = null; C.save(true); refresh(); UI.toast('Left out.', back(before)); },
    gotit: () => { S.main.starter = 'kept'; C.save(); refresh(); },
    goodnight: async () => { if (Voice.talking) return Voice.hush(); night = 'One second.'; hero(); layout(); App.thinking(true); const text = await Ray.goodnight({ onText: s => { night = s; const n = $('.said'); if (n) n.textContent = s; } }).catch(() => Ray.goodnightPlain()); App.thinking(false); night = text; hero(); layout(); Voice.say(text); },
    install: async () => { try { if (App.install === 'installed') await desk.install.open?.(); else { await desk.install.request(); App.install = await desk.install.state(); UI.draw(); } } catch (e) { /* they said no */ } },
    putback: () => { const before = C.snapshot(), a = UI.args; try { C.bringBack(a.data); C.save(true); UI.close(); had = null; heroKey = ''; refresh(1500); had = C.suns().length; UI.toast('Your days are back.', back(before)); } catch (e) { UI.toast('That file couldn’t be read.'); } },
  });
  Object.assign(FORM, {
    one: f => { const v = f.querySelector('input').value.trim(); if (!v) { f.querySelector('input').focus(); return; } careful(v, () => { const t = C.add(v, C.today(), { big: true, mins: 45 }); if (st === 'welcome') App.start(t); else { C.save(); refresh(); } }); },
    add: f => { const i = f.querySelector('input'), v = i.value.trim(); if (!v) return i.focus(); careful(v, () => { const n = $('#add'); if (n) n.value = ''; C.add(v, C.today(), C.bigOf(C.day()) ? { mins: 15, type: 'prep' } : { big: true, mins: 45 }); C.save(); refresh(); }); },
    park: f => { const v = f.querySelector('input').value.trim(); noting = false; noted = ''; if (v) careful(v, () => { C.park(v); C.save(); UI.toast('Parked. Back to it.'); }); refresh(); hero(); },
    parkit: f => { const i = f.querySelector('input'), v = i.value.trim(); if (!v) return i.focus(); careful(v, () => { const n = $('#later-in'); if (n) n.value = ''; C.park(v); C.save(); refresh(); }); },
  });
  UI.SHEETS.copy = a => ({ cls: 'mid', title: 'Copy this', body: `<div class="mix"><textarea rows="8" readonly data-focus aria-label="Text to copy">${esc(a.text)}</textarea></div>`, after: x => { const n = $('textarea', x); if (n) { n.focus(); n.select(); } } });
  UI.SHEETS.putback = a => ({ cls: 'mid', title: 'Bring these days back?', body: `<p class="big">${C.many(a.n, 'day')} from ${esc(a.from)}.</p><p class="dim">Days in the file replace the same days here. Everything else stays.</p>`, foot: b('putback', 'Bring them back', { cls: 'go' }) + b('close', 'Leave it', { cls: 'soft' }) });

  /** A press by keyboard that redrew its own button leaves focus on nothing. It goes to the same thing in its new place, or the button's other half, or the heading over it. */
  const HALF = { pause: 'carry', carry: 'pause', drift: 'src', src: 'drift' };
  function land(home, was) {
    const x = was.dataset.x, n = (x && $$('[data-x]', home).find(q => q.dataset.x === x)) || $(`[data-a="${HALF[was.dataset.a]}"]`, home) || $('h1, h2', home);
    if (n) { if (n.tagName !== 'BUTTON') n.tabIndex = -1; n.focus({ preventScroll: true }); }
  }
  let press = null, tap = null;
  /** Two quick taps in one place are one tap. A button that only just appeared under the finger waits until it has been seen, and until the tapping stops. */
  function again(el, e, at) {
    const id = (el.dataset.a || el.id || el.className) + '|' + (el.dataset.x || ''), t = tap;
    if (t && t.id !== id && Math.abs(e.clientX - t.x) + Math.abs(e.clientY - t.y) < 24 && at < (t.seen ? t.seen + 450 : t.at + 1500)) { if (t.seen < at && t.seen) t.seen = at; return true; }
    const me = tap = { id, at, x: e.clientX, y: e.clientY, seen: 0 }; onceSeen(() => { me.seen = performance.now(); }); return false;
  }
  document.addEventListener('pointerdown', e => { const el = e.target.closest && e.target.closest('button,[data-a]'); press = { el, x: e.clientX, y: e.clientY, at: pressed(e) }; }, true);
  document.addEventListener('click', e => {                                   // before anything else sees it: was this press meant for what is there now?
    if (skip || !e.detail) return; const at = press ? press.at : pressed(e), hit = e.target.closest('button,[data-a]') || (e.target.id === 'sheet' && e.target);
    if (at < shield || (hit && again(hit, e, at))) { press = null; e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);
  document.addEventListener('click', e => {
    const from = press, hit = e.target.closest('button,[data-a]'), at = from ? from.at : pressed(e); press = null;
    if (skip) { if (!e.detail || downAt > began + 500) skip(); return; }
    if (from && from.el && e.detail && !hit && Math.abs(e.clientX - from.x) + Math.abs(e.clientY - from.y) < 14) {      // the button moved or was redrawn under their finger: the press still counts
      const a = from.el, same = n => n.dataset.a === a.dataset.a && (n.dataset.x || '') === (a.dataset.x || '') && n.offsetParent;
      const now = document.contains(a) ? a : a.dataset.a ? Array.from(document.querySelectorAll('[data-a]')).find(same) : null; if (now && !again(now, e, at)) now.click(); return;
    }
    const el = e.target.closest('[data-a]'); if (!el || el.disabled) return; const home = e.detail ? null : el.closest('#hero, .card'); Sound.wake(); App.act(el.dataset.a, el, e);
    if (el.dataset.a !== 'stuck' && st === 'run' && noting && el.dataset.a !== 'note' && el.dataset.a !== 'mic' && !el.closest('#sheet')) { thought(); hero(); }
    if (home && document.activeElement === body && !document.contains(el)) land(home, el);
  });
  document.addEventListener('submit', e => { e.preventDefault(); const f = FORM[e.target.dataset.f]; if (f) { Sound.wake(); if (Voice.hearing) Voice.done(); f(e.target, e); } });
  document.addEventListener('keydown', e => {
    const at = pressed(e), field = /INPUT|TEXTAREA/.test(e.target.tagName); if (field) typedAt = at;
    if (at < hush) { hush = at + 700; if (!field && /^(Enter| )$/.test(e.key)) return e.preventDefault(); }      // still typing when a pop-up opened by itself: the space bar isn't an answer to it
    if (e.repeat && e.key === 'Enter' && e.target.closest('button,[data-a]')) return e.preventDefault();      // holding Enter is one press
    if (e.key === 'Enter' && !e.shiftKey && !e.isComposing && e.target.id === 'say') { e.preventDefault(); e.target.form.requestSubmit(); }
    if (e.key === 'Escape' && noting) { noting = false; noted = ''; hero(); }
    if (skip && (e.key === 'Escape' || e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); skip(); }
  });
  function bind(e) {
    const el = e.target, D = el.dataset; if (!D) return; if (el.id === 'parkit') noted = el.value; const v = el.type === 'checkbox' ? el.checked : el.value;
    if (e.type === 'change' && (D.t || D.s || D.d || D.p) && /^text/.test(el.type) && UI.sheet !== 'safe') { let ok = false; careful(v, () => { ok = true; }); if (!ok) return cover(); }      // these save as they're typed, so danger words are looked for once they move on
    if (D.m && UI.args) { UI.args[D.m] = v; if (D.m === 'other') { const on = !!v.trim(), flip = on !== !!UI.args.typed; UI.args.typed = on; if (on) UI.args.pick = ''; if (flip || e.type === 'change') { UI.args.first = null; UI.draw(); } } return; }
    if (D.t && UI.args) {
      const f = C.find(UI.args.id); if (!f) return; const t = f.t;
      if (D.t === 'move') { if (e.type === 'change' && C.isDate(v) && +v.slice(0, 4) >= 1000) App.send(t.id, v); return; }      // typed on a keyboard, 2027 passes through the year 2 first; a finished past day is a real move
      if (D.t === 'dueday') { if (e.type !== 'change') return; t.due = C.isDate(v) ? v + 'T' + ((t.due || '').slice(11) || '23:59') : ''; } else if (D.t === 'title') { if (v.trim()) t.title = v.replace(/\s*\n\s*/g, ' '); } else t[D.t] = v;
      return C.save();
    }
    if (D.p && UI.args) { const p = S.main.projects.find(x => x.id === UI.args.id); if (p && v.trim()) { C.rename(p, v.trim()); const h = $('#sheet-h'); if (h) h.textContent = p.name; C.save(); if (e.type === 'change') refresh(); } return; }
    if (D.d && UI.args) { C.edit(UI.args.k)[D.d] = v; return C.save(); }
    if (D.plan) { if (e.type === 'change' && C.isDate(v) && +v.slice(0, 4) >= 1000) { el.value = ''; UI.open('day', { k: v }); } return; }
    if (D.file) { const file = el.files[0]; if (e.type === 'change' && file) { el.value = ''; readFile(file); } return; }      // emptied, so the same file can be picked again once it's fixed
    if (D.s) {
      const s = S.main.set; if (D.s === 'block') { if (C.locked()) { UI.fresh($('#pane')); UI.draw(); return UI.toast('The list is locked until this session ends.'); } s.block = v; C.save(); return tellBlocker(); }
      if (D.s === 'dark') s.theme = v ? 'dark' : ''; else if (/^(wake|wind|bed)$/.test(D.s)) { if (!v) return; s[D.s] = v; } else s[D.s] = v; if (D.s === 'why') s.line = s.line && v ? v : s.line;
      if (D.s === 'sound') Sound.set(v); if (D.s === 'calm' && scene) { scene.set({ still: App.still }); if (!App.still) stir(); } C.save(); if (scene) paint(scene.state.T);
    }
  }
  document.addEventListener('input', bind); document.addEventListener('change', bind);
  async function readFile(file) { try { const o = JSON.parse(await file.text()), data = o && o.data ? o.data : o, ks = Object.keys(data.days || {}).filter(C.isDate).sort(); if (!ks.length) throw 0; UI.open('putback', { data, n: ks.length, from: C.fmt(ks[0], { month: 'long', day: 'numeric' }) + (ks.length > 1 ? ' to ' + C.fmt(ks[ks.length - 1], { month: 'long', day: 'numeric' }) : '') }); } catch (e) { UI.toast('That isn’t a Day winner copy.'); } }

  ['pointermove', 'pointerdown', 'keydown', 'wheel', 'touchstart'].forEach(n => addEventListener(n, () => { if (stir.t && performance.now() - stir.t < 2500) return; stir.t = performance.now(); stir(); }, { passive: true }));
  let size = [0, 0], sizing = 0;
  addEventListener('resize', () => { clearTimeout(sizing); sizing = setTimeout(() => { const w = innerWidth, h = innerHeight; if (w === size[0] && Math.abs(h - size[1]) < 110 && w < 900) return; size = [w, h]; layout(); }, 90); });
  document.addEventListener('visibilitychange', () => { if (!scene) return; if (document.hidden) scene.stop(); else { scene.start(); wokeAt = Math.max(wokeAt, C.now() - 3000); tick(); stir(); } });
  reduced.addEventListener('change', () => { if (scene) scene.set({ still: App.still }); });

  // ================================================================ opening
  /** They started before their days had loaded. Now that the days are here, the session belongs to the real task. */
  function joinUp() {
    const T = S.main.timer; if (!T || !T.any || !C.saver.sure) return; delete T.any;
    const l = C.openOf(C.day()).filter(t => t.id !== T.taskId), real = l.find(t => t.big) || l[0]; if (real) { C.lift(T.taskId); T.taskId = real.id; T.title = real.title; } C.save();
  }
  async function start(data) {
    size = [innerWidth, innerHeight]; lastDay = C.today(); lastMin = Math.floor(C.now() / C.MIN);
    const dawn = DayScene.paletteAt(0.2, sky().mood), c = DayScene.css; $('#stage').style.backgroundImage = `linear-gradient(${c(dawn.zen)}, ${c(dawn.up)} 34%, ${c(dawn.low)} 56%, ${c(dawn.water)} 74%, transparent)`;   // today's colours, before the picture is ready
    refresh();
    // words first: the picture starts once they're on the screen
    requestAnimationFrame(() => setTimeout(() => { try {
      scene = DayScene.create($('#scene'), { fps: 30 }); scene.set({ date: C.today(), T: Math.min(0.14, aim()), home: 0, still: App.still, fade: 0 }); layout(); scene.start(); refresh(App.still ? 0 : 1800);
      scene.ready.then(() => { root.classList.add('seen'); setTimeout(() => { seen = true; if (scene) paint(scene.state.T); }, App.still ? 0 : 450); });
    } catch (e) { console.warn('Day winner scene: ' + (e && e.message)); scene = null; paint(aim()); } }, 0));
    C.onChange(why => { if (why === 'mine') return; if (why === 'theirs') { joinUp(); const T = S.main.timer; if (/^(time|wait|rested)$/.test(UI.sheet) && !(T && (UI.sheet === 'wait' ? T.quit : T.rung || !T.run))) UI.close(true); if (UI.sheet === 'morning' && C.current()) UI.close(true); }      // another device answered it already
      if (scene && scene.state.still !== App.still) scene.set({ still: App.still }); Sound.set(S.main.set.sound); refresh(); if (UI.sheet && why === 'theirs' && !/^(date|time)$/.test((document.activeElement || {}).type)) UI.draw(); });      // drawing it again would send them back to the start of a date they're halfway through
    setInterval(tick, 1000);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => layout());
    // how fast this machine draws decides how sharp the picture is
    let looks = 0; const look = setInterval(() => { if (!scene || ++looks > 5) return clearInterval(look); if (scene.cost() > 42 && ratio > 0.65) { ratio *= 0.78; layout(); } }, 2500);
    Ray.connect().then(ok => { if (ok) { hero.html = ''; refresh(); UI.draw(); } }); Voice.connect();
    const use = window.claude && window.claude.use; if (use) {
      Promise.resolve(use.call(window.claude, 'downloads')).then(d => { files = d; if (d) UI.draw(); }).catch(() => {});
      Promise.resolve(use.call(window.claude, 'mcp')).then(m => { cal = m; if (m) UI.draw(); }).catch(() => {});
      Promise.resolve(use.call(window.claude, 'desktop')).then(async d => { desk = d; if (d && d.install) { App.install = await d.install.state(); UI.draw(); } }).catch(() => {});
    }
    await C.open(); joinUp(); Sound.set(S.main.set.sound); had = C.suns().length; refresh(); setTimeout(hail, Math.max(0, 1210 - (C.now() - wokeAt), 1210 - (C.now() - (upAt || C.now())))); if (data && data.y) scrollTo(0, data.y); setTimeout(() => { settled = true; }, 600);
    setTimeout(() => { if (scene) App.pics(); }, 4200);
  }
  const hot = window.claude && window.claude.hot; if (hot && hot.snapshot) hot.snapshot(() => ({ y: scrollY }));
  if (hot && hot.ready) hot.ready(start); else start(hot && hot.data);
})();
