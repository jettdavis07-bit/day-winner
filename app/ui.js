/* The working parts of the page: drawing into it safely, pop-ups (one at a time), undo, voice, the hold button, sparks. */
(function () {
  'use strict';
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  /** Everything a person, Claude or the store wrote goes through this before it joins the page. */
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  const ICONS = {
    play: '<path d="M8.5 5.5v13l10-6.5z" fill="currentColor" stroke-linejoin="round"/>',
    pause: '<path d="M8.5 6v12M15.5 6v12" stroke-width="2.6"/>',
    check: '<path d="M5 12.8l4.4 4.4L19 7.6"/>',
    mic: '<rect x="9" y="3.5" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v2.8"/>',
    send: '<path d="M12 19V5.6M6.2 11.2L12 5.4l5.8 5.8"/>',
    tune: '<path d="M4 7.5h8.6M18.4 7.5H20M4 16.5h1.6M11.4 16.5H20"/><circle cx="15.5" cy="7.5" r="2.6"/><circle cx="8.5" cy="16.5" r="2.6"/>',
    x: '<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>',
    plus: '<path d="M12 5.5v13M5.5 12h13"/>',
    share: '<path d="M12 14.5V4.2M7.8 8L12 3.8 16.2 8M7 11H5.2v9h13.6v-9H17"/>',
    sun: '<circle cx="12" cy="12" r="4.2"/><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6L7 7M17 17l1.4 1.4M5.6 18.4L7 17M17 7l1.4-1.4"/>',
    moon: '<path d="M19.6 14.4A8 8 0 0 1 9.6 4.4a8 8 0 1 0 10 10z"/>',
    cloud: '<path d="M7.2 18h9.6a4 4 0 0 0 .5-7.96A5.5 5.5 0 0 0 6.9 9.2 4.4 4.4 0 0 0 7.2 18z"/>',
    chev: '<path d="M9.5 6l6 6-6 6"/>', down: '<path d="M6 9.5l6 6 6-6"/>',
    sound: '<path d="M4 9.6v4.8h3.4L12 18.3V5.7L7.4 9.6z"/><path d="M15.4 9.2a4.3 4.3 0 0 1 0 5.6M17.9 6.6a8 8 0 0 1 0 10.8"/>',
    stop: '<rect x="7" y="7" width="10" height="10" rx="2" fill="currentColor"/>',
    cal: '<rect x="4" y="5.5" width="16" height="14.5" rx="2.6"/><path d="M4 10.2h16M8.5 3.5v4M15.5 3.5v4"/>',
    talk: '<path d="M20 11.6c0 4-3.6 7.2-8 7.2-1 0-2-.2-2.9-.5L4.5 20l1.3-3.7A6.8 6.8 0 0 1 4 11.6c0-4 3.6-7.2 8-7.2s8 3.2 8 7.2z"/>',
    note: '<path d="M5 6.5h14M5 12h14M5 17.5h8"/>',
    lock: '<rect x="5.5" y="10.5" width="13" height="9.5" rx="2.5"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
  };
  const icon = n => `<svg class="i" viewBox="0 0 24 24" aria-hidden="true">${ICONS[n] || ''}</svg>`;

  // ---------------------------------------------------------------- drawing
  const drawn = new WeakMap(), owes = new WeakSet(); let swapping = false;
  // taking a box away while someone types in it makes the browser say they've moved on. They haven't: the new box says so when they do
  window.addEventListener('change', e => { if (swapping) e.stopImmediatePropagation(); else owes.delete(e.target); }, true);
  window.addEventListener('blur', e => { const i = e.target; if (!swapping && owes.has(i)) { owes.delete(i); i.dispatchEvent(new Event('change', { bubbles: true })); } }, true);
  /** Rewrite part of the page only if it changed. Half-typed words, focus and open drawers survive it. */
  function put(el, html) {
    if (!el || drawn.get(el) === html) return false;
    const a = document.activeElement, inside = a && a !== el && el.contains(a);
    const mark = inside ? (a.id ? '#' + CSS.escape(a.id) : a.dataset && a.dataset.a ? `[data-a="${CSS.escape(a.dataset.a)}"]${a.dataset.x ? `[data-x="${CSS.escape(a.dataset.x)}"]` : ''}` : '') : '';
    const sel = inside && a.selectionStart != null ? [a.selectionStart, a.selectionEnd] : null, typed = {}, wide = {}, top = el.scrollTop, deep = inside ? a.scrollTop : 0, mid = inside && /^text/.test(a.type) && (owes.has(a) || a.value !== a.defaultValue);
    $$('input,textarea', el).forEach(i => { if (i.id && i.type !== 'checkbox' && i.type !== 'radio' && i.type !== 'file' && i.value !== i.defaultValue) typed[i.id] = [i.value, i.defaultValue]; });
    $$('details[id]', el).forEach(d => { wide[d.id] = d.open; });
    swapping = true; try { el.innerHTML = html; } finally { swapping = false; } drawn.set(el, html);
    for (const id in typed) { const i = document.getElementById(id); if (i && i.defaultValue === typed[id][1]) i.value = typed[id][0]; }
    for (const id in wide) { const d = document.getElementById(id); if (d) d.open = wide[id]; }
    if (mark) { const b = $(mark, el) || (box && box.contains(el) ? $('#sheet-h', el) : null); if (b) {      // the thing they were on is gone: land on the pop-up's title
      b.focus({ preventScroll: true }); if (mid && b.id === a.id) owes.add(b); if (sel && b.setSelectionRange) try { b.setSelectionRange(sel[0], sel[1]); } catch (e) { /* not a text field */ } b.scrollTop = deep; } }
    el.scrollTop = top; return true;
  }
  const fresh = el => drawn.delete(el);

  // ---------------------------------------------------------------- pop-ups: one box, one at a time
  const SHEETS = {}; let box = null, pane = null, cur = null, back = null;      // pane is ours alone: browser extensions add things of their own to the box
  function open(name, args) {
    if (!box) build();
    if (cur && cur.name !== name && cur.gone) cur.gone();
    if (!cur) back = document.activeElement;
    cur = { name, args: args || {}, gone: null }; fresh(pane); draw();
    if (!box.open) { const r = document.documentElement; r.style.setProperty('--bar', innerWidth - r.clientWidth + 'px'); box.showModal(); r.classList.add('sheeted'); }      // keep the scrollbar's space, or the page behind slides sideways
    place();
    const f = $('[data-focus]', box) || $('h2', box); if (f) f.focus({ preventScroll: true });
    App.sheet(name);
  }
  /** Where the pop-up is scrolled to: a talk sits at its newest words, everything else stays where they left it. */
  function place() { const b = $('.bd', pane); pane.scrollTop = 0; if (b) b.scrollTop = cur.end ? b.scrollHeight : cur.top; }
  /** Draw it again without moving them. Only a new step starts at its top. */
  function draw() {
    if (!cur) return; const s = SHEETS[cur.name](cur.args) || {}, was = $('.bd', pane), step = s.step || ''; cur.top = cur.step === step && was ? was.scrollTop : 0; cur.step = step; cur.end = !!s.end; box.className = 'sheet ' + (s.cls || ''); box.dataset.name = cur.name; cur.lock = !!s.lock; if (s.gone) cur.gone = s.gone;
    box.setAttribute('aria-labelledby', 'sheet-h');
    const moved = put(pane, `<header class="hd" role="none">${s.lead || ''}<h2 id="sheet-h" tabindex="-1">${s.title}</h2>${s.tools || ''}${s.lock ? '' : `<button type="button" class="ib" data-a="close" aria-label="Close">${icon('x')}</button>`}</header><div class="bd">${s.body || ''}</div>${s.foot ? `<footer class="ft" role="none">${s.foot}</footer>` : ''}`);
    for (const t of pane.querySelectorAll('textarea')) for (const k of ['data-gramm', 'data-gramm_editor', 'data-enable-grammarly']) t.setAttribute(k, 'false');      // its badge covers the microphone and the send button
    if (moved) place(); if (s.after) s.after(box);
  }
  function close(quiet) {
    if (!cur) return; const g = cur.gone; cur = null; if (g) g();
    if (box.open) box.close(); document.documentElement.classList.remove('sheeted');
    if (!quiet && back && document.contains(back)) back.focus({ preventScroll: true }); back = null; App.sheet('');
  }
  function build() {
    box = $('#sheet'); pane = $('#pane');
    box.addEventListener('cancel', e => { e.preventDefault(); if (Voice.talking) return Voice.hush(); if (cur && !cur.lock) close(); });
    box.addEventListener('keydown', e => { if (e.key === 'Escape') { e.preventDefault(); if (Voice.talking) Voice.hush(); else if (cur && !cur.lock) close(); } });
    let down = null; box.addEventListener('pointerdown', e => { down = e.target; });
    box.addEventListener('click', e => { if (e.target === box && down === box && cur && !cur.lock) close(); });
    box.addEventListener('close', () => { if (cur && !box.open) close(); });      // this arrives late: by then another pop-up may already be open
  }

  // ---------------------------------------------------------------- a short word at the bottom, with undo
  let gone = 0;
  function toast(text, act) {
    const t = $('#toast'); clearTimeout(gone); t.replaceChildren();
    const s = document.createElement('span'); s.textContent = text; t.append(s);
    if (act) { const b = document.createElement('button'); b.type = 'button'; b.textContent = act.label || 'Undo'; b.onclick = () => { t.classList.remove('on'); act.run(); }; t.append(b); }
    const host = box && box.open ? box : document.body; if (t.parentNode !== host) host.append(t);
    void t.offsetWidth; t.classList.add('on'); gone = setTimeout(() => t.classList.remove('on'), act ? 8000 : 3800);
  }
  /** For screen readers: things that happen without a press. */
  const announce = text => { const n = $('#live'); n.textContent = ''; setTimeout(() => { n.textContent = text; }, 60); };

  // ---------------------------------------------------------------- voice, both ways
  let asked = false, tts = null, ears = null, hear = null, quiet = 0;
  const Voice = {
    talking: false, get can() { return !!tts; }, get none() { return asked && !tts; }, get mic() { return !!ears; }, get hearing() { return hear ? hear.el.id : ''; },
    async connect() {
      const use = window.claude && window.claude.use; if (!use) return;
      Promise.resolve(use.call(window.claude, 'tts')).then(t => { tts = t; asked = true; if (!t) return App.voice(true); t.onState(({ state }) => { Voice.talking = state === 'speaking'; App.voice(); }); App.voice(true); }).catch(() => {});
      Promise.resolve(use.call(window.claude, 'dictation')).then(d => {
        ears = d; if (!d) return;
        d.onPartial(({ text }) => { if (hear) { hear.el.value = hear.got + text; clearTimeout(quiet); } });
        d.onFinal(({ text }) => { if (!hear) return; hear.got += text; hear.el.value = hear.got; clearTimeout(quiet); quiet = setTimeout(() => Voice.done(), hear.wait); });
        d.onState(({ state }) => { if (state !== 'listening' && hear && hear.on) finish(); else if (hear && state === 'listening') { hear.on = true; App.voice(); } });
        App.voice(true);
      }).catch(() => {});
    },
    say(text) {
      if (!tts) return false; const o = { language: 'en', rate: Core.S.main.set.pace || 1 }; const v = Core.S.main.set.voice; if (v) o.voice = v;
      tts.speak(String(text).slice(0, 1900), o).catch(e => { Voice.talking = false; if (e && e.code === 'not_granted') { tts = null; App.voice(true); } else App.voice(); }); return true;
    },
    hush() { if (tts) try { tts.stop(); } catch (e) { /* already quiet */ } Voice.talking = false; App.voice(); },
    /** Straight from a click. Words land in the field as they're said; `then` runs when they stop. */
    listen(el, then, wait) {
      if (!ears || !el) return; if (hear) return Voice.done(); if (Voice.talking) Voice.hush();
      hear = { el, then, wait: wait || 1700, got: el.value.trim() ? el.value.replace(/\s*$/, ' ') : '', on: false }; App.voice();
      ears.start().catch(e => { hear = null; App.voice(); if (e && e.code === 'not_granted') { ears = null; App.voice(true); toast('No microphone here, so typing it is.'); } });
    },
    async done() { clearTimeout(quiet); if (!hear) return; try { await ears.stop(); } catch (e) { /* it had already stopped */ } finish(); },
  };
  function finish() { clearTimeout(quiet); if (!hear) return; const h = hear; hear = null; h.el.dispatchEvent(new Event('input', { bubbles: true })); App.voice(); const said = h.el.value.trim(); if (h.then && said) h.then(said); }

  // ---------------------------------------------------------------- press and hold
  document.addEventListener('pointerdown', e => {
    const b = e.target.closest('[data-hold]'); if (!b || e.button) return;
    const ms = 950, t0 = performance.now(); let live = true; b.classList.add('holding');
    const stop = () => { live = false; b.classList.remove('holding'); b.style.removeProperty('--held'); window.removeEventListener('pointerup', stop); window.removeEventListener('pointercancel', stop); };
    window.addEventListener('pointerup', stop); window.addEventListener('pointercancel', stop);
    (function step(n) { if (!live) return; const k = Math.min(1, (n - t0) / ms); b.style.setProperty('--held', k); if (k < 1) return requestAnimationFrame(step); stop(); b.dataset.held = '1'; App.act(b.dataset.hold, b); })(t0);
  });

  document.addEventListener('contextmenu', e => { if (e.target.closest && e.target.closest('[data-hold]')) e.preventDefault(); });      // a long press on a phone is the hold, not a menu

  // ---------------------------------------------------------------- sparks off the water
  function sparks(x, y) {
    if (App.still) return; const c = $('#sparks'), g = c.getContext('2d'); if (!g) return; const r = Math.min(2, devicePixelRatio || 1), W = innerWidth, H = innerHeight; c.width = W * r; c.height = H * r; c.hidden = false; g.scale(r, r);
    const dot = document.createElement('canvas'); dot.width = dot.height = 32; const q = dot.getContext('2d'), f = q.createRadialGradient(16, 16, 0, 16, 16, 16); f.addColorStop(0, 'rgba(255,250,228,1)'); f.addColorStop(0.25, 'rgba(255,214,120,.9)'); f.addColorStop(1, 'rgba(255,190,80,0)'); q.fillStyle = f; q.fillRect(0, 0, 32, 32);
    const L = Array.from({ length: W < 600 ? 70 : 120 }, () => { const a = Math.random() * 6.283, v = 30 + Math.random() * 190; return { x: x + Math.cos(a) * 26, y: y + Math.sin(a) * 26, vx: Math.cos(a) * v, vy: Math.sin(a) * v * 0.6 - 60, s: 3 + Math.random() * 11, d: Math.random() * 0.7, l: 2.2 + Math.random() * 1.7, w: Math.random() * 6 }; });
    const t0 = performance.now(); let last = t0;
    (function step(n) {
      const t = (n - t0) / 1000, dt = Math.min(0.05, (n - last) / 1000); last = n; g.clearRect(0, 0, W, H); g.globalCompositeOperation = 'lighter'; let left = 0;
      for (const p of L) { const k = (t - p.d) / p.l; if (k >= 1) continue; left++; if (k < 0) continue; p.vx *= 1 - dt * 1.1; p.vy += (-34 - p.vy) * dt * 0.9; p.x += (p.vx + Math.sin(t * 2 + p.w) * 12) * dt; p.y += p.vy * dt; g.globalAlpha = Math.sin(Math.min(1, k * 4) * 1.571) * (1 - k); const s = p.s * (1 - k * 0.4); g.drawImage(dot, p.x - s, p.y - s, s * 2, s * 2); }
      if (left) requestAnimationFrame(step); else { c.hidden = true; c.width = c.height = 1; }
    })(t0);
  }

  window.ACT = {};    // what a press on [data-a] does
  window.FORM = {};   // what submitting [data-f] does
  window.UI = { $, $$, esc, icon, put, fresh, open, draw, close, toast, announce, sparks, SHEETS, get sheet() { return cur ? cur.name : ''; }, get args() { return cur ? cur.args : null; } };
  window.Voice = Voice;
})();
