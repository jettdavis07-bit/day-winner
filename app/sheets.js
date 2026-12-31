/* Everything that pops up. Each one is a function from what's known to what's shown; the presses it needs sit right under it. */
(function () {
  'use strict';
  const C = window.Core, S = C.S, { esc, icon, SHEETS } = UI, { short, low, cut } = Ray;
  const b = (a, label, o) => { o = o || {}; return `<button type="button" class="b ${o.cls || ''}" data-a="${a}"${o.x != null ? ` data-x="${esc(o.x)}"` : ''}${o.n ? ` data-n="${o.n}"` : ''}${o.on != null ? ` aria-pressed="${!!o.on}"` : ''}${o.focus ? ' data-focus' : ''}${o.off ? ' disabled' : ''}>${o.icon ? icon(o.icon) : ''}<span>${label}</span></button>`; };
  const chips = (a, list, on) => `<div class="chips">${list.map(([v, l]) => b(a, esc(l), { x: v, cls: 'chip', on: on == null ? null : String(v) === String(on) })).join('')}</div>`;
  const mic = (id, send) => Voice.mic ? `<button type="button" class="ib mic" data-a="mic" data-x="${id}"${send ? ' data-send="1"' : ''} aria-label="Speak instead of typing" aria-pressed="${Voice.hearing === id}">${icon('mic')}</button>` : '';
  const set = (el, k, v) => { UI.args[k] = v; UI.draw(); };
  const lens = [5, 10, 15, 25, 45, 60, 90];

  // ================================================================ Ray
  let ctl = null, live = null, waiting = null;      // waiting: the question Ray is still thinking about, as a function that answers it at once
  const talkTask = () => { const T = C.current(); return (T && T.taskId && (C.find(T.taskId) || {}).t) || C.pick(); };
  const recent = () => S.coach.msgs.filter(m => C.now() - m.t < 3 * C.HOUR);
  const lastRay = () => recent().filter(m => m.who === 'ray').pop();
  function actLabel(a, t) {
    const T = C.current(), on = T && T.kind !== 'rest';
    if (a.do === 'start') return on ? 'Back to it' : esc(a.label || `Start ${a.mins} ${+a.mins === 1 ? 'minute' : 'minutes'}`);
    if (a.do === 'smaller') return a.title ? 'Make today just that' : 'Make it smaller';
    if (a.do === 'rest') return `Take ${esc(a.mins)} minutes off`;
    if (a.do === 'later') return `Move it to ${esc(C.near(C.nextOpen()))}`;
    return { finish: 'Finish the day', dump: 'Tell Ray everything', pick: 'Pick one myself' }[a.do] || 'Okay';
  }
  const actIcon = { start: 'play', rest: 'pause', finish: 'moon', dump: 'talk' };
  const wallGrid = () => `<div class="walls">${Ray.WALLS.map(w => b('wall', w.chip, { x: w.id, cls: w.id === 'push' ? 'wall push' : 'wall' })).join('')}</div>`;

  SHEETS.coach = a => {
    const t = talkTask(), list = recent(), end = lastRay(), show = !list.length || a.more;
    const say = m => `<div class="msg ${esc(m.who)}"><span class="vh">${m.who === 'ray' ? Ray.NAME : 'You'} said: </span>${esc(m.text)}${m.who === 'ray' && Voice.can ? `<button type="button" class="ib tiny" data-a="speak" data-x="${esc(m.id)}" aria-label="Hear it">${icon('sound')}</button>` : ''}</div>`;
    const first = end && !live && (end.acts || []).map(x => x.first || x.title).find(Boolean);
    return {
      cls: 'side coach' + (list.length ? ' full' : ''), title: Ray.NAME, lead: '<span class="orb" aria-hidden="true"></span>',
      tools: `<button type="button" class="ib" data-a="voice" aria-label="How ${Ray.NAME} sounds">${icon('tune')}</button>` + (Voice.can ? `<button type="button" class="ib" data-a="aloud" aria-pressed="${!!S.main.set.speak}" aria-label="Read every answer out loud">${icon('sound')}</button>` : ''),
      body: `<div class="talk" id="talk">${list.length ? list.map(say).join('') : `<p class="ask">What’s in the way${t ? ` of “${esc(short(t.title))}”` : ''}?</p>`}
        ${live ? `<div class="msg ray live" id="livemsg" aria-busy="true">${live.text ? esc(live.text) : '<span class="dots">Thinking about yours</span>'}</div>` : ''}
        ${end && end.acts && end.acts.length ? `<div class="acts">${first ? `<p class="fm">First move: ${esc(low(first))}</p>` : ''}${end.acts.map((x, i) => b('ract', actLabel(x, t), { x: i, cls: i ? 'soft' : 'go', icon: actIcon[x.do] })).join('')}</div>` : ''}
        ${show ? wallGrid() : b('walls', 'Something else is in the way', { cls: 'link' })}
        ${live ? '' : b('walk', 'Walk me through it, one question at a time', { cls: 'link' })}</div>`,
      foot: `<form class="say-row" data-f="talk"><label class="vh" for="say">Tell ${Ray.NAME} what’s going on</label><textarea id="say" rows="1" maxlength="2000" placeholder="${Voice.mic ? 'Say it or type it' : 'Tell me what’s going on'}" autocomplete="off"></textarea>${mic('say', true)}${live ? `<button type="button" class="ib send" data-a="hush" aria-label="Stop">${icon('stop')}</button>` : `<button class="ib send" aria-label="Send">${icon('send')}</button>`}</form>
        <p class="fine">${Ray.live ? `${Ray.NAME} is an AI. Longer answers use your own Claude account.` : `${Ray.NAME} is an AI helper with a short list of good moves.`}</p>`,
      gone: () => { if (ctl) { ctl.abort(); ctl = null; App.thinking(false); if (waiting) { waiting(); C.save(); } } live = null; if (Voice.talking) Voice.hush(); if (Voice.hearing === 'say') Voice.done(); const T = S.main.timer; if (T && T.asked) { delete T.asked; if (!C.stale(T)) C.resume(); C.save(); } },      // left open overnight, it's last night's session: that one waits to be asked about
      end: !!list.length,
    };
  };
  function paintLive() { const n = UI.$('#livemsg'); if (n && live && live.text) { n.textContent = live.text; const q = UI.$('.sheet .bd'); if (q && q.scrollHeight - q.scrollTop - q.clientHeight < 260) q.scrollTop = q.scrollHeight; } }
  const redraw = () => { if (UI.sheet === 'coach') UI.draw(); };

  /** One turn with Ray. The quick answer lands at once; Claude's own follows when it's ready. */
  async function talk(text, o) {
    o = o || {}; text = String(text).trim(); if (!text) return;
    if (UI.sheet !== 'coach') openCoach(); UI.args.more = false;
    if (ctl) { ctl.abort(); ctl = null; live = null; App.thinking(false); if (waiting) waiting(); }      // a second question before the first was answered: the first gets the short answer
    if (Voice.talking) Voice.hush();
    if (Ray.danger(text)) return UI.open('safe');                          // never stored, never sent
    const t = talkTask(), loud = q => { if (o.spoken || S.main.set.speak || o.wall === 'push') Voice.say(q); };
    Ray.say('you', text, { wall: o.wall || '' });
    const answer = o.wall ? Ray.quick(o.wall, t) : null;
    if (answer && (!Ray.live || !t || o.wall !== 'push')) Ray.say('ray', answer.text, { acts: answer.acts, quick: true, wall: o.wall });
    if (!Ray.live || (o.wall && !t)) {
      const q = answer || Ray.offline(text, t); if (!answer) Ray.say('ray', q.text, { acts: q.acts, quick: true, wall: q.wall || '' });
      C.save(); redraw(); UI.announce(q.text); loud(q.text); return;
    }
    const short_ = () => { waiting = null; const l = S.coach.msgs, m = l[l.length - 1]; if (!m || m.who !== 'you') return; const q = answer || Ray.offline(text, t); Ray.say('ray', q.text, { acts: q.acts, quick: true, wall: q.wall || o.wall || '' }); };
    const mine = ctl = new AbortController(); live = { text: '' }; waiting = short_; C.save(); redraw(); App.thinking(true);
    try {
      const r = await Ray.ask(S.coach.msgs, t, { wall: o.wall, signal: mine.signal, onText: s => { if (ctl === mine) { live.text = s; paintLive(); } } });
      if (ctl !== mine) return; ctl = null; live = null; waiting = null; App.thinking(false);
      if (r.safe) return UI.open('safe');
      Ray.say('ray', r.say, { acts: r.acts, wall: o.wall || '' }); const kept = r.told && Ray.keep(r.told); if (kept) setTimeout(() => UI.toast(`I’ll remember that: ${low(kept.text)}`, { label: 'Don’t', run: () => { Ray.unkeep(kept.id); C.save(); UI.draw(); } }), 700); UI.announce(r.say); loud(r.say);
    } catch (e) {
      if (ctl !== mine) return; const part = live && live.text; ctl = null; live = null; waiting = null; App.thinking(false);
      if (e.code === 'cancelled') { if (part) Ray.say('ray', part, { acts: [{ do: 'start', mins: 5 }], quick: true }); else short_(); }
      else if (!answer || o.wall === 'push') { const q = answer || Ray.offline(text, t); Ray.say('ray', Ray.sorry(e.code, q.text), { acts: q.acts, quick: true }); loud(q.text); }
    }
    C.save(); redraw();
  }
  function openCoach() { const T = C.current(); if (T && T.run && T.kind !== 'rest' && !C.locked()) { C.hold(); T.asked = 1; C.save(); } UI.open('coach'); }      // a locked session keeps its clock while they talk
  ACT.stuck = () => openCoach();
  ACT.wall = el => talk((Ray.wall(el.dataset.x) || {}).chip || 'I’m stuck', { wall: el.dataset.x });
  ACT.walls = () => { UI.args.more = true; UI.draw(); };
  ACT.hush = () => { if (ctl) ctl.abort(); };
  ACT.speak = el => { if (Voice.talking) return Voice.hush(); const m = S.coach.msgs.find(q => q.id === el.dataset.x); if (m) Voice.say(m.text); };
  ACT.aloud = () => { S.main.set.speak = !S.main.set.speak; if (!S.main.set.speak) Voice.hush(); C.save(); UI.draw(); UI.toast(S.main.set.speak ? `${Ray.NAME} will read answers out loud.` : `${Ray.NAME} stays quiet unless you ask.`); };
  ACT.mic = el => { const f = document.getElementById(el.dataset.x), send = el.dataset.send; Voice.listen(f, send ? said => { f.value = ''; talk(said, { spoken: true }); } : null, send ? 1700 : 4000); };
  FORM.talk = f => { const i = f.querySelector('textarea,input'), v = i.value; i.value = ''; talk(v); };
  ACT.ract = el => {
    const m = lastRay(), a = m && m.acts && m.acts[+el.dataset.x]; if (!a) return; const t = talkTask(), T = C.current();
    if (a.do === 'start') {
      if (a.first && t) t.first = a.first;
      if (T && T.kind !== 'rest') { delete T.asked; T.wall = m.wall || T.wall || ''; const left = T.target - C.elapsed(T); if (T.target && left < a.mins * C.MIN && !C.locked()) T.target = C.elapsed(T) + a.mins * C.MIN; T.rung = false; C.resume(); C.save(true); UI.close(); return App.refresh(); }
      UI.close(true); return t ? App.start(t, a.mins, m.wall) : UI.open('pick');
    }
    if (a.do === 'smaller') { if (!t) return UI.open('pick'); if (a.title) { App.shrink(t, a.title, 15); UI.close(); return UI.toast('Today just got smaller.'); } return UI.open('shrink', { id: t.id }); }
    if (a.do === 'rest') { UI.close(true); return App.rest(a.mins); }
    if (a.do === 'later') { if (T) delete T.asked; UI.close(true); return t && App.postpone(t); }
    if (a.do === 'finish') return ACT.finish();
    UI.open(a.do === 'pick' ? 'pick' : 'dump');
  };

  // ================================================================ getting unstuck, one question at a time
  /** Each one ends with a first move and a start. `first` marks the answer that becomes the first move. */
  const WALKS = [
    { id: 'big', name: 'It’s too big', mins: 5, ask: [
      { q: 'Which part of it do you keep picturing when you put it off?', ph: 'The part I keep picturing' },
      { q: 'Forget that part for today. What’s one piece you could finish in five minutes?', ph: 'One small piece' },
      { q: 'What do your hands do first?', ph: 'Open, find, write, click…', first: true }] },
    { id: 'want', name: 'I don’t want to', mins: 10, ask: [
      { q: 'What does it feel like when you think about starting?', chips: ['Boring', 'Stressful', 'Tiring', 'Annoying', 'Confusing'], ph: 'Or in your own words' },
      { q: 'What gets easier tonight if ten minutes of it are done?', ph: 'Tonight I could…' },
      { q: 'What do your hands do first?', ph: 'Open, find, write, click…', first: true }] },
    { id: 'bad', name: 'It might turn out bad', mins: 5, ask: [
      { q: 'What would a bad version of it look like? Be specific.', ph: 'It would have…' },
      { q: 'Good, that’s the plan. A bad version can be fixed, a blank one can’t. What’s the roughest first line of it?', ph: 'The roughest first line' },
      { q: 'Where are you going to put that line?', ph: 'Open the document and write it at the top', first: true }] },
    { id: 'phone', name: 'I keep drifting off', mins: 10, ask: [
      { q: 'What pulls you away most?', chips: ['My phone', 'Videos', 'Messages', 'Other tabs', 'My own head'], ph: 'Or something else' },
      { q: 'Where can it be for the next ten minutes?', ph: 'In another room, closed, switched off' },
      { q: 'And if it pulls anyway, what’s the one line or step you come back to?', ph: 'I come back to…', first: true }] },
  ];
  SHEETS.walk = a => {
    const t = talkTask(), w = WALKS.find(x => x.id === a.id), n = a.n || 0, on = C.current() && C.current().kind !== 'rest';
    if (!t) return { cls: 'mid', title: 'What’s it about?', body: '<p class="big">Pick the one thing first, and then we’ll take it apart.</p>', foot: b('swap', 'Pick one', { cls: 'go' }) };
    if (!w) return { cls: 'mid', title: 'What’s it like right now?', body: `<p class="dim">Three short questions about “${esc(short(t.title))}”, then you start.</p><div class="walls">${WALKS.map(x => b('walkpick', x.name, { x: x.id, cls: 'wall' })).join('')}</div>` };
    if (n >= w.ask.length) return {
      cls: 'mid', step: 'end', title: 'That’s all you need', body: `<ul class="lines">${w.ask.map((q, i) => (a.said[i] ? `<li><span>${esc(q.q)}</span><b>${esc(a.said[i])}</b></li>` : '')).join('')}</ul>`,
      foot: b('walkback', 'Back', { cls: 'link' }) + b('walkgo', on ? 'Back to it' : `Start ${w.mins} minutes`, { cls: 'go', icon: 'play', focus: true }),
    };
    const q = w.ask[n], v = a.said[n] || '';
    return {
      cls: 'mid', step: 'q' + n, title: esc(w.name), body: `<p class="dim">Question ${n + 1} of ${w.ask.length}</p><p class="ask" id="walkq">${esc(q.q)}</p>${q.chips ? chips('walkchip', q.chips.map(c => [c, c]), v) : ''}
        <form class="mix" data-f="walk"><input id="walk${n}" data-m="now" data-focus maxlength="200" value="${esc(v)}" placeholder="${esc(q.first ? Ray.guess(t.title) : q.ph)}" aria-labelledby="walkq" autocomplete="off">${mic('walk' + n)}</form>`,
      foot: b('walkback', 'Back', { cls: 'link' }) + b('walknext', n + 1 < w.ask.length ? 'Next' : 'Done', { cls: 'go' }),
    };
  };
  const walkAt = n => { const a = UI.args; a.n = n; a.now = null; UI.draw(); const f = UI.$('#walk' + n) || UI.$('#pane .go'); if (f) f.focus({ preventScroll: true }); };
  ACT.walk = () => UI.open('walk', { said: [] });
  ACT.walkpick = el => { UI.args.id = el.dataset.x; UI.args.said = []; walkAt(0); };
  ACT.walkchip = el => { UI.args.said[UI.args.n] = el.dataset.x; walkAt(UI.args.n + 1); };
  ACT.walkback = () => { const a = UI.args; if (a.n) return walkAt(a.n - 1); a.id = ''; UI.draw(); };
  ACT.walknext = () => {
    const a = UI.args, q = WALKS.find(x => x.id === a.id).ask[a.n], v = (a.now != null ? a.now : a.said[a.n] || '').trim();
    careful(v, () => { const t = talkTask(); a.said[a.n] = v || (q.first && t ? Ray.guess(t.title) : ''); walkAt(a.n + 1); });      // nothing typed is fine: the last one falls back on a guess
  };
  FORM.walk = () => ACT.walknext();
  ACT.walkgo = () => {
    const a = UI.args, w = WALKS.find(x => x.id === a.id), t = talkTask(), T = C.current(); if (!t) return; t.first = a.said[w.ask.length - 1] || t.first; const last = C.lastBlock(t.id); if (last && last.next) last.next = t.first;
    C.edit().drills.push({ id: C.uid(), t: C.now(), type: w.id, taskId: t.id });
    if (T && T.kind !== 'rest') { delete T.asked; C.resume(); C.save(true); UI.close(); return App.refresh(); }
    UI.close(true); App.start(t, w.mins, w.id);
  };

  /** Danger words open the safe screen before anything else happens, whatever box they were in. If it only sounded like danger, they come back to where they were and `go` carries on:
      nothing typed is lost, and that pop-up doesn't ask about the same words twice. `v` is one box, or a list of boxes that are each read by themselves. */
  const careful = (v, go) => {
    const name = UI.sheet, a = UI.args || {}, bad = [].concat(v).map(x => String(x || '').trim()).filter(x => worry(x, a.fine).length); if (!bad.length) return go();
    UI.open('safe', { back: () => { a.fine = (a.fine || []).concat(bad); if (name) UI.open(name, a); go(); } });
  };
  /** The signs in one box that nobody has answered for yet. `fine` is the exact words they said were fine: those are taken out first, so anything new or changed around them is read again. */
  const worry = (v, fine) => {
    const all = Ray.signs(v), had = all.length ? (fine || []).filter(t => v.includes(t)).sort((x, y) => y.length - x.length) : []; if (!had.length) return all;
    const old = had.flatMap(t => Ray.signs(t)); return all.filter(n => !old.includes(n)).concat(Ray.signs(had.reduce((s, t) => s.split(t).join('\n'), v)));
  };
  /** `back` picks up where they were, for a task that only sounded like danger: nothing typed is lost. The lock comes off the session that was running when this opened, once, and not off one that starts later. */
  SHEETS.safe = a => (a.freed || (a.freed = 1, App.release()), {
    cls: 'mid safe', title: 'I’m really glad you told me',
    body: `<p class="big">I’m an AI, so I can’t keep you safe, and you matter more than anything on this page. Are you in danger right now?</p>
      <ul class="lines"><li><b>In the US, call or text 988.</b><span>Free, any hour, a real person. You can just say “I’m not okay.”</span></li><li><b>If you’re about to be hurt, call 911.</b><span>Anywhere else, your local emergency number. findahelpline.com lists lines by country.</span></li><li><b>Tell one person near you.</b><span>A parent, a friend, a roommate, anyone awake.</span></li></ul>`,
    foot: `<a class="b go" href="tel:988">Call 988</a><a class="b soft" href="sms:988">Text 988</a>${b('unsafe', a.back ? 'I’m safe. Keep what I wrote' : 'I’m safe. I was venting', { cls: 'link' })}`,
  });
  ACT.unsafe = () => { const f = UI.args && UI.args.back; if (f) { UI.close(); return f(); } Ray.say('ray', 'Okay. Thanks for telling me straight. Vent as much as you like. The task can wait, or we can do two quiet minutes of it. Your call.', { quick: true, acts: [{ do: 'start', mins: 2 }, { do: 'rest', mins: 20 }] }); C.save(); UI.open('coach'); };

  // ================================================================ the first thing they see each day
  const said = (q, cls) => `<figure class="quote ${cls || ''}"><blockquote>${esc(q.text)}</blockquote><figcaption>${q.url ? `<a href="${esc(q.url)}" target="_blank" rel="noopener noreferrer">${esc(q.by)}</a>` : esc(q.by)}</figcaption></figure>`;
  const greeting = () => { const m = C.minuteOf(C.now(), C.today()), n = Ray.me(); return `${m < 720 ? 'Good morning' : m < 1020 ? 'Good afternoon' : 'Good evening'}${n ? ', ' + esc(n) : ''}`; };
  /** Their own line, big, then what Ray saw them do, then the day's quote. One press and they're working. */
  SHEETS.morning = a => {
    const t = C.pick(), own = Ray.line(0), n = (t && C.bigOf(C.day()) === t && +(C.day().plan || {}).len) || S.main.set.len;
    return {
      cls: 'mid morning', title: greeting(), lead: '<span class="orb" aria-hidden="true"></span>',
      tools: Voice.can ? `<button type="button" class="ib" data-a="hearday" aria-label="Hear it">${icon('sound')}</button>` : '',
      body: `${own ? `<p class="mine">${esc(own)}</p>` : ''}<p class="big">${esc(Ray.morning())}</p>${said(Ray.quoteFor())}
        ${t ? `<p class="dim">Today: ${esc(cut(t.title, 90))}<br>First move: ${esc(low(cut(Ray.firstMove(t), 130)))}</p>` : ''}
        ${a.ask ? `<form class="mix" data-f="callme"><label class="vh" for="callme">What do you go by?</label><input id="callme" maxlength="40" placeholder="What do you go by?" autocomplete="given-name"><button class="ib" aria-label="That’s me">${icon('check')}</button></form>` : ''}`,
      foot: (t ? b('startthis', `Start ${n} minutes`, { x: t.id, n, cls: 'go', icon: 'play', focus: true }) : b('swap', 'Pick today’s one thing', { cls: 'go', focus: true })) + b('close', 'Look around first', { cls: 'soft' }),
      gone: () => { if (Voice.talking) Voice.hush(); const i = UI.$('#callme'); if (i && i.value.trim() && !Ray.danger(i.value)) S.main.set.me = i.value.trim().slice(0, 40); else if (a.past) return; if (!a.past) C.edit(a.k).greeted = C.now(); C.save(); },
    };
  };
  ACT.hearday = () => { if (Voice.talking) return Voice.hush(); const n = Ray.me(), q = Ray.quoteFor(); Voice.say([greetingPlain(n), Ray.line(0), Ray.morning(), q.by === 'Your playbook' ? `From your playbook. ${q.text}` : `${q.by} said: ${q.text}`].filter(Boolean).join(' ')); };
  const greetingPlain = n => (n ? `Hey ${n}.` : 'Hey.');
  FORM.callme = f => { const v = f.querySelector('input').value.trim(); if (!v) return; careful(v, () => { S.main.set.me = v.slice(0, 40); UI.args.ask = false; C.save(); UI.draw(); App.refresh(); }); };

  // ================================================================ how Ray sounds
  const HELLO = { warm: 'One thing today, and I’ll keep the time. I like your chances.', straight: 'One thing today. Start it, then we’ll talk.', hype: 'This is your day. One thing, five minutes, let’s go get it!', hard: 'You know what today’s thing is. So do I. Start it.' };
  const sample = () => Voice.say(`Hey${Ray.me() ? ' ' + Ray.me() : ''}. ${HELLO[S.main.set.tone] || HELLO.warm}`);
  const rayVoice = () => {
    const s = S.main.set;
    return `<div class="fld"><span class="lab" id="stone">Style</span><div role="group" aria-labelledby="stone">${chips('settone', [['warm', 'Warm'], ['straight', 'Straight'], ['hype', 'Loud'], ['hard', 'Tough love']], s.tone)}</div></div>
      ${Voice.can ? `<div class="fld"><span class="lab" id="svo">Voice. Tap one to hear it</span><div role="group" aria-labelledby="svo">${chips('setvoice', [['', 'My Claude voice'], ['buttery', 'Buttery'], ['airy', 'Airy'], ['glassy', 'Glassy'], ['rounded', 'Rounded']], s.voice)}</div></div>
      <div class="fld"><span class="lab" id="spa">Pace</span><div role="group" aria-labelledby="spa">${chips('setpace', [[0.85, 'Slow'], [1, 'Normal'], [1.15, 'Quick'], [1.3, 'Fast']], s.pace)}</div></div>
      <label class="sw"><span><b>Read answers out loud</b></span><input type="checkbox" role="switch" data-s="speak"${s.speak ? ' checked' : ''}><i></i></label>` : Voice.none ? `<p class="dim">${Ray.NAME} can’t talk out loud here. Open this page in Chrome or Edge on a computer to pick a voice.</p>` : ''}`;
  };
  SHEETS.voice = () => ({ cls: 'mid', title: `How ${Ray.NAME} sounds`, body: rayVoice(), foot: b('stuck', `Back to ${Ray.NAME}`, { cls: 'go' }), gone: () => { if (Voice.talking) Voice.hush(); } });
  ACT.voice = () => UI.open('voice');
  ACT.setpace = el => { S.main.set.pace = +el.dataset.x; C.save(); UI.draw(); sample(); };

  // ================================================================ the bell
  SHEETS.time = a => {
    const T = S.main.timer; if (!T) return { title: '', body: '' };
    const mins = Math.max(1, Math.round((T.target || 0) / C.MIN)), real = a.count || Math.round(C.elapsed(T) / C.MIN), over = real - mins, f = C.find(T.taskId), next = a.next != null ? a.next : '', len = a.len || (mins <= 10 ? 10 : 25);
    const total = C.worked(C.day(T.day)) + real;
    if (over > 15 && !a.count) return {      // before anything else, or stopping would count the lot
      cls: 'mid lock', lock: true, step: 'late', title: `The bell went ${C.dur(over)} ago`, body: `<p class="big">Were you still at it${T.title ? ` on “${esc(short(T.title))}”` : ''}?</p>`,
      foot: b('tcount', `Yes, count all ${C.dur(real)}`, { x: real, cls: 'go' }) + b('tcount', `No, just the ${mins}`, { x: mins, cls: 'soft' }),
    };
    if (a.step === 'note') return {
      cls: 'mid lock', lock: true, step: 'note', title: 'Leave yourself a way back in',
      body: `<p class="dim">So next time starts with a move, not a decision.</p><div class="mix"><label class="vh" for="tnext">Next time, start with</label><input id="tnext" data-m="next" data-focus maxlength="200" value="${esc(next)}" placeholder="Next time, start with…" autocomplete="off">${mic('tnext')}</div>`,
      foot: b('tstop', 'Save and stop', { cls: 'go' }) + b('tskip', 'Skip', { cls: 'link' }),
    };
    return {
      cls: 'mid lock', lock: true, title: mins === 5 && total < 8 ? 'Five minutes. The sun’s up.' : `That’s ${C.dur(a.count || mins)}.`,
      body: `<p class="big">${total < 8 ? 'Starting was the hard part, and it’s behind you.' : `${esc(C.dur(total))} on the day so far.`}</p>
        <div class="fld"><span class="lab" id="klab">Keep going for</span><div role="group" aria-labelledby="klab">${chips('tlen', [5, 10, 15, 25, 45].map(n => [n, n + ' min']), len)}</div></div>`,
      foot: b('tmore', `Keep going`, { x: len, cls: 'go', icon: 'play', focus: true }) + (f && !f.t.done ? b('tdone', 'I finished it', { cls: 'soft', icon: 'check' }) : '') + b('tnote', 'Stop here, that counts', { cls: 'soft' }),
    };
  };
  /** A soft lock: they can always leave, two minutes after asking to. */
  const WAIT = 2 * C.MIN;
  SHEETS.wait = () => {
    const T = S.main.timer; if (!T) return { title: '', body: '' }; const left = Math.max(0, Math.ceil((WAIT - (C.now() - (T.quit || C.now()))) / 1000));
    return {
      cls: 'mid', title: left ? 'Two minutes first' : 'Still want to stop?',
      body: `<p class="big">${left ? 'You set a soft lock, so stopping early takes a short wait. The clock is still running, and going back is one tap.' : 'You waited it out, so it’s your call. Either way, the time you put in counts.'}</p>${left ? `<p class="clock mini" role="timer"><b>${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')}</b></p>` : ''}`,
      foot: b('close', 'Back to it', { cls: 'go', icon: 'play', focus: true }) + b('waitgo', 'Stop now', { cls: 'soft', off: !!left }),
      gone: () => { const t = S.main.timer; if (t && t.quit) { delete t.quit; C.save(); } },
    };
  };
  ACT.waitgo = () => { const T = S.main.timer; if (!T || !T.quit || C.now() - T.quit < WAIT) return; App.release(); UI.close(true); ACT.halt(); };

  const counted = () => UI.args && UI.args.count ? { count: UI.args.count } : {};
  ACT.tcount = el => { UI.args.count = +el.dataset.x; const T = S.main.timer; if (T) { C.hold(); } UI.draw(); };
  ACT.tlen = el => set(el, 'len', +el.dataset.x);
  ACT.tmore = el => { const T = S.main.timer, n = +el.dataset.x, c = counted().count; UI.close(true); if (!T) return; const at = c ? Math.min(C.elapsed(T), c * C.MIN) : C.elapsed(T); if (c) T.segs = [[T.t0, T.t0 + at]]; T.target = at + n * C.MIN; T.rung = false; C.resume(); App.moved(T, true); C.save(true); App.refresh(); Sound.start(); };
  ACT.tdone = () => { const T = S.main.timer, c = counted(); UI.close(true); App.moved(T, true); App.complete(T.taskId, c); };
  ACT.tnote = () => { const T = S.main.timer; C.hold(); C.save(); const l = T && C.lastBlock(T.taskId); set(null, 'step', 'note'); UI.args.old = l && l.next; const f = UI.$('#tnext'); if (f) f.focus(); };
  ACT.tstop = () => { const T = S.main.timer, o = Object.assign({ next: (UI.args.next || '').trim() }, counted()); careful(UI.args.next, () => (T && (S.main.timer || {}).t0 !== T.t0 ? elsewhere(T, o.next) : App.stop(o))); };
  /** They answered for a session that another device has ended since, while the safe screen was up. Whatever runs now is left alone. The note goes where that session was written down, or into Later. */
  const elsewhere = (T, next) => {
    const bl = next && C.edit(T.day).blocks.find(x => x.s === T.t0), kept = bl && (!bl.next || bl.next === next); if (kept) bl.next = next; else if (next) C.park(next);
    UI.close(true); C.save(); App.refresh(); UI.toast('That session was stopped on another device.' + (next ? kept ? ' Your note is saved with it.' : ' Your note is in Later.' : ''));
  };
  ACT.tskip = () => App.stop(counted());

  SHEETS.rested = () => ({ cls: 'mid', title: 'Break’s over', body: `<p class="big">Ready when you are. Five minutes to get back in.</p>`, foot: b('restgo', 'Start 5 minutes', { cls: 'go', icon: 'play', focus: true }) + b('restmore', '5 more minutes off', { cls: 'soft' }) + b('close', 'Leave it there', { cls: 'link' }),
    gone: () => { const T = S.main.timer; if (T && T.kind === 'rest' && C.elapsed(T) >= T.target) { C.end(); C.save(); App.refresh(); } } });      // however they close it, the break is over, or it would only ring again
  ACT.restgo = () => { C.end(); UI.close(true); const t = C.pick(); if (t) App.start(t, 5); else { C.save(); App.refresh(); UI.open('pick'); } };
  ACT.restmore = () => { const T = S.main.timer; if (T) { T.target = C.elapsed(T) + 5 * C.MIN; T.rung = false; C.save(); } UI.close(true); App.refresh(); };

  // ================================================================ finishing the day
  const WHY = [['big', 'Too big'], ['tired', 'Too tired'], ['phone', 'Got distracted'], ['life', 'Something came up'], ['want', 'Didn’t want to']];
  const BECAUSE = { big: 'Then next time starts with two minutes of it, not all of it.', tired: 'Then it goes first next time, while you’re fresh.', phone: 'Then the phone sleeps in another room tonight.', life: 'That’s life, not you. It moves over.', want: 'Fair. Next time you owe it ten minutes, and then you can quit.' };
  const CUES = ['I wake up', 'breakfast', 'coffee', 'my shower', 'I sit at my desk', 'class', 'lunch'];
  const facts = d => { const w = C.worked(d), n = d.tasks.filter(t => t.done).length; return [w >= 1 ? C.dur(w) + ' of focus' : '', n ? C.many(n, 'thing') + ' finished' : ''].filter(Boolean).join(', '); };

  SHEETS.nudge = a => { const d = C.day(), f = facts(d), open = C.openOf(d).length; return { cls: 'mid', title: 'Ready to finish the day?', body: `<p class="big">${f ? esc(f[0].toUpperCase() + f.slice(1)) + '.' : 'However it went, it closes the same way.'} ${open ? `${C.many(open, 'thing')} still open, and I’ll help you put ${open === 1 ? 'it' : 'them'} somewhere.` : ''}</p><p class="dim">About a minute, then tomorrow’s decided and tonight’s yours.</p>`, foot: b('finish', 'Finish the day', { cls: 'go', icon: 'moon', focus: true }) + b('notyet', 'Not yet', { cls: 'soft' }), gone: () => { C.edit(a.k).nudged = C.now(); C.save(); } }; };      // however they close it, it was asked: the X and Escape mean "not yet" too
  ACT.notyet = () => UI.close();

  /** Everything unfinished, and where it goes unless told otherwise: today's to the next day, older things to Later. */
  const toPlace = () => { const d = C.day(), big = C.bigOf(d), a = UI.args, done = a.how === 'done' && big ? big.id : ''; return C.remains(d, done).concat(C.openOf(d).filter(t => t.id !== done)).map(t => ({ t, k: C.today(), to: a.left[t.id] || 'next' })).concat(C.leftovers().map(x => ({ t: x.t, k: x.k, to: a.left[x.t.id] || (x.t.big && C.dueIn(x.t) < 7 ? 'next' : 'later') }))); };
  ACT.finish = () => {
    if (App.held()) return;
    const d = C.day(), big = C.bigOf(d), last = big && C.lastBlock(big.id);
    UI.open('finish', { k: C.today(), also: '', step: 1, how: '', why: '', next: (last && last.next) || '', left: {}, each: false, mind: '', to: C.nextOpen(), pick: null, other: '', piece: null, cue: S.main.set.cue || '', first: null });
  };
  SHEETS.finish = a => {
    const k = a.k || C.today(), d = C.day(k), big = C.bigOf(d), when = C.near(a.to), off = a.to !== C.plus(k, 1);
    const gone = () => { const q = C.edit(k); if (!q.closed && C.minuteOf(C.now(), k) >= C.setting('wind')) { q.nudged = C.now(); C.save(); } };      // closing this in the evening is an answer too, so nothing pops up a minute later to ask again
    if (a.step === 1) {
      const done = d.tasks.filter(t => t.done), ask = big && !big.done, all = toPlace(), rest = all.filter(x => !(ask && x.t.id === big.id)), f = facts(d), seg = (t, w) => `<div class="seg" role="group" aria-label="${esc(cut(t.title, 60))}">${[['next', C.near(a.to, true)], ['later', 'Later'], ['drop', 'Let it go']].map(([v, l]) => b('fleft', esc(l), { x: t.id + '|' + v, on: v === w })).join('')}</div>`, one = l => `“${esc(short(l[0].t.title))}”${l.length > 1 ? ' and ' + (l.length - 1) + ' more' : ''}`, go = rest.filter(x => x.to === 'next'), wait = rest.filter(x => x.to === 'later');
      return {
        cls: 'mid tall', step: 'today', title: 'How did today go?',
        body: `${done.length || f ? `<p class="big">${f ? esc(f[0].toUpperCase() + f.slice(1)) + '.' : ''}</p>${done.length ? `<ul class="ticks">${done.map(t => `<li>${icon('check')}<span>${esc(t.title)}</span></li>`).join('')}</ul>` : ''}` : `<p class="big">A quiet one. It closes like any other day.</p>`}
          <form class="mix" data-f="alsodid"><label class="vh" for="also">Something else you did today</label><input id="also" data-m="also" maxlength="200" value="${esc(a.also || '')}" placeholder="Something else you did" autocomplete="off"><button class="ib" aria-label="Add it">${icon('plus')}</button></form>
          ${ask ? `<div class="fld"><span class="lab" id="hlab">“${esc(cut(big.title, 90))}”</span><div role="group" aria-labelledby="hlab">${chips('fhow', [['done', 'Finished it'], ['part', 'Got partway'], ['not', 'Not today']], a.how)}</div>
            ${a.how === 'part' ? `<div class="mix"><label class="vh" for="fnext">Next time, start with</label><input id="fnext" data-m="next" maxlength="200" value="${esc(a.next)}" placeholder="Next time, start with…" autocomplete="off">${mic('fnext')}</div>` : ''}
            ${a.how === 'not' ? `<div class="sub"><span class="lab" id="wlab">What got in the way?</span><div role="group" aria-labelledby="wlab">${chips('fwhy', WHY, a.why)}</div>${a.why ? `<p class="then">${esc(BECAUSE[a.why])}</p>` : ''}</div>` : ''}
            ${a.how === 'part' || a.how === 'not' ? `<div class="sub">${seg(big, a.left[big.id] || 'next')}</div>` : ''}</div>` : ''}
          ${rest.length ? `<div class="fld"><span class="lab">Still open</span>${rest.length > 2 && !a.each ? `<p>${[go.length ? `${one(go)} ${go.length > 1 ? 'move' : 'moves'} to ${esc(when)}.` : '', wait.length ? `${one(wait)} ${wait.length > 1 ? 'wait' : 'waits'} in Later.` : ''].filter(Boolean).join(' ')}</p>${b('feach', 'Choose one by one', { cls: 'link' })}` : `<ul class="place">${rest.map(({ t, k: q, to: w }) => `<li><div class="pt"><b>${esc(t.title)}</b><span class="dim">${esc([C.dueText(t), q !== k ? 'from ' + C.near(q) : '', t.slips >= 3 ? `moved ${t.slips} times` : ''].filter(Boolean).join(', '))}</span></div>${seg(t, w)}</li>`).join('')}</ul>`}</div>` : ''}
          <div class="fld"><label class="lab" for="fmind">Anything still on your mind?</label><div class="mix"><textarea id="fmind" data-m="mind" rows="2" maxlength="4000" placeholder="Put it here so it can wait until tomorrow. One per line.">${esc(a.mind)}</textarea>${mic('fmind')}</div></div>`,
        foot: b('fnextstep', `Next: ${esc(when)}`, { cls: 'go' }), gone,
      };
    }
    const whole = planIdeas(a, a.all), at = whole.findIndex(x => x.t.id === a.pick), list = a.all ? whole : whole.slice(0, Math.max(3, at + 1)), chosen = a.pick, t = list.find(x => x.t.id === chosen), rush = list.find(x => x.t.id !== chosen && C.dueIn(x.t) <= C.between(k, a.to) + 1 && C.dueIn(x.t) >= 0 && (!t || C.dueIn(t.t) > C.dueIn(x.t)));
    const first = a.first != null ? a.first : t ? (t.t.first || Ray.guess(t.t.title)) : a.other ? Ray.guess(a.other) : '';
    return {
      cls: 'mid tall', title: `${off ? esc(C.near(a.to, true)) + '’s' : 'Tomorrow’s'} one thing`,
      body: `${off ? `<p class="dim">Tomorrow’s a day off, so this is for when you’re back.</p>` : ''}
        <div class="opts" role="radiogroup" aria-label="The one thing">${list.map(x => `<button type="button" class="opt" role="radio" aria-checked="${x.t.id === chosen}" data-a="fpick" data-x="${esc(x.t.id)}"><i></i><span><b>${esc(x.t.title)}</b><small>${esc([C.dueText(x.t), x.from === a.to ? 'already planned' : ''].filter(Boolean).join(', '))}</small></span></button>`).join('')}${whole.length > list.length ? b('fall', 'Show more', { cls: 'link' }) : ''}
          <div class="mix"><label class="vh" for="fother">Something else</label><input id="fother" data-m="other" maxlength="200" value="${esc(a.other)}" placeholder="${list.length ? 'Something else' : 'What would make it a win?'}" autocomplete="off">${mic('fother')}</div></div>
        ${rush && chosen ? `<p class="then">“${esc(short(rush.t.title))}” is ${esc(low(C.dueText(rush.t)))}. ${b('fpick', 'Make it that one', { x: rush.t.id, cls: 'link inl' })}</p>` : ''}
        ${t && t.t.slips >= 2 && !t.t.whole ? `<div class="then">That one has moved ${t.t.slips} times. A smaller piece of it might actually happen.${a.piece == null ? ' ' + b('fpiece', 'Pick a piece', { cls: 'link inl' }) : `<div class="mix"><label class="vh" for="fpiece">Just this part of it</label><input id="fpiece" data-m="piece" maxlength="200" value="${esc(a.piece)}" placeholder="Just this part of it" autocomplete="off">${mic('fpiece')}</div>`}</div>` : ''}
        ${chosen || a.other ? `<div class="fld plan"><label class="lab" for="fcue">After…</label><div class="mix"><input id="fcue" data-m="cue" maxlength="60" value="${esc(a.cue)}" placeholder="breakfast" autocomplete="off"></div>${chips('fcue', CUES.map(c => [c, c]), a.cue)}
          <label class="lab" for="ffirst">I’ll start with…</label><div class="mix"><textarea id="ffirst" data-m="first" rows="2" maxlength="200">${esc(first)}</textarea></div>${Ray.live ? b('ffirst', a.busy ? 'Thinking' : 'Suggest a smaller one', { cls: 'link', off: a.busy }) : ''}
          </div>` : ''}`,
      foot: b('fback', 'Back', { cls: 'link' }) + (chosen || a.other.trim() ? `<button type="button" class="b go hold" data-hold="closeday" data-a="held">${icon('sun')}<span>Hold to set ${off ? esc(C.near(a.to)) + '’s' : 'tomorrow’s'} sun</span></button>${b('closeday', 'or just tap here', { cls: 'link' })}` : b('closeday', 'Decide in the morning', { cls: 'go', icon: 'moon' })),
    };
  };
  function planIdeas(a, all) {
    const drop = new Set(Object.keys(a.left).filter(id => a.left[id] !== 'next')), big = C.bigOf(C.day());
    if (a.how === 'done' && big) drop.add(big.id);
    const more = a.how === 'done' && big && !big.done ? C.remains({ tasks: [big] }, big.id).map(t => ({ t, from: C.today() })) : [];      // finished a piece of it: the rest is the likeliest next thing
    return more.concat(C.ideas(a.to, 9)).filter(x => !drop.has(x.t.id)).slice(0, all ? 9 : 5);
  }
  ACT.fhow = el => { UI.args.why = ''; set(el, 'how', UI.args.how === el.dataset.x ? '' : el.dataset.x); };      // the reason belonged to the last answer
  ACT.fwhy = el => set(el, 'why', el.dataset.x);
  ACT.feach = el => set(el, 'each', true);
  ACT.fleft = el => { const [id, v] = el.dataset.x.split('|'); UI.args.left[id] = v; UI.draw(); };
  FORM.alsodid = f => { const i = f.querySelector('input'), v = i.value.trim(); if (!v) return; careful(v, () => { const n = UI.$('#also'); if (n) n.value = ''; did(v); C.save(); UI.draw(); Sound.done(); }); };
  const did = v => { const a = UI.args; a.also = ''; C.add(v, a.k || C.today(), { mins: 15, type: 'prep' }).done = C.now(); };
  ACT.fnextstep = () => {
    const a = UI.args; careful([a.also, a.mind, a.next], () => {
      if (gone(a)) return; if ((a.also || '').trim()) { did(a.also.trim()); C.save(); }      // typed, but the plus was never pressed
      a.step = 2; const l = planIdeas(a), big = C.bigOf(C.day(a.to));
      if (a.pick == null || !l.some(x => x.t.id === a.pick)) a.pick = big && l.some(x => x.t.id === big.id) ? big.id : l.length ? l[0].t.id : ''; a.first = null; UI.draw(); UI.$('#sheet-h').focus();
    });
  };
  /** The day turned over while they were answering: these answers were about the day before, so they don't close this one. */
  const gone = a => { if (!a.k || a.k === C.today()) return false; overnight(a.k); return true; };
  ACT.fback = () => set(null, 'step', 1);
  ACT.fpick = el => { const a = UI.args; a.pick = a.pick === el.dataset.x ? '' : el.dataset.x; a.typed = false; a.first = null; a.other = ''; a.piece = null; UI.draw(); };
  ACT.fall = el => set(el, 'all', true);
  ACT.fpiece = () => { set(null, 'piece', ''); const n = UI.$('#fpiece'); if (n) n.focus(); };
  ACT.fcue = el => set(el, 'cue', el.dataset.x);
  ACT.ffirst = async () => {
    const a = UI.args, x = planIdeas(a).find(q => q.t.id === a.pick), t = x ? x.t : { title: a.other };
    careful(x ? '' : a.other, async () => {      // this one hasn't been saved yet, so nobody has read it
      const was = [a.first, a.pick, a.other].join('\n'); a.busy = true; UI.draw();
      try { const s = await Ray.suggestFirst(t); if ([a.first, a.pick, a.other].join('\n') === was) a.first = s; } catch (e) { /* keep what's there */ } a.busy = false; if (UI.args === a) UI.draw();      // written or chosen meanwhile: theirs stays
    });
  };
  ACT.held = el => { if (el.dataset.held) { delete el.dataset.held; return; } if (el.matches(':focus-visible')) return ACT.closeday(); UI.toast('Keep holding until the sun fills up.'); };
  ACT.closeday = () => { const a = UI.args; if (a && !a.shut) careful([a.next, a.mind, a.other, a.piece, a.cue, a.first], closeDay); };
  const closeDay = () => {
    const a = UI.args; if (!a || a.shut || App.held() || gone(a)) return; a.shut = true;
    C.aside(); if (S.main.timer) C.end(); const k = C.today(), d = C.edit(k), big = C.bigOf(d), before = C.snapshot(), rest = toPlace();
    if (big && !big.done && a.how === 'done') big.done = C.now();
    if (big && a.how === 'part' && a.next.trim()) { const bl = d.blocks.filter(q => q.taskId === big.id).pop(); if (bl) bl.next = a.next.trim(); else big.first = a.next.trim(); d.up = 1; }
    for (const { t, to: w } of rest) { if (t.id === a.pick) continue; if (w === 'drop') C.drop(t.id); else C.move(t.id, w === 'later' ? 'later' : a.to); }
    Ray.split(a.mind, 500).forEach(C.park);
    const t = a.other.trim() ? C.add(a.other.trim(), a.to, { big: true, mins: 45 }) : a.pick ? C.setBig(a.pick, a.to) : null, to = C.edit(a.to);
    if (t) { const f = (a.first || '').trim(); if (f) t.first = f; else if (!t.first) t.first = Ray.guess(t.title); if ((a.piece || '').trim() && !a.other.trim()) { t.whole = t.title; t.title = cut(a.piece, 200); t.mins = 15; t.first = Ray.guess(t.title); } }
    if (t) { to.plan = { cue: a.cue.trim(), len: { big: 2, want: 10 }[a.why] || 0, id: t.id }; to.ready = C.now(); } if (a.cue.trim()) S.main.set.cue = a.cue.trim();
    d.closed = C.now(); const lv = C.level(d); d.result = lv === 2 ? 'won' : lv ? 'part' : 'miss'; d.review = Object.assign({}, d.review, { done: lv === 2, fell: a.why });
    if (a.why) d.fix = { seed: a.why, change: BECAUSE[a.why] };
    C.save(true); UI.close(true); App.sunset(before);
  };
  /** A new day began while this was still open. It was about the day that's over, so it goes, or its buttons would close the new one. What they'd typed waits in Later. */
  function overnight(k) {
    const a = UI.args; if (!/^(nudge|finish)$/.test(UI.sheet)) return; if (UI.sheet === 'nudge') return UI.close(true);
    const tr = v => (v || '').trim(), next = a.how === 'part' ? tr(a.next) : '', first = tr(a.first), cue = tr(a.cue) === (S.main.set.cue || '') ? '' : tr(a.cue), raw = [a.also, a.other, a.piece, a.mind, next, first, cue].map(tr).filter(Boolean), bad = raw.filter(v => worry(v, a.fine).length);      // read as they were typed, each box by itself
    const keep = () => {      // looked up now and not before the safe screen: another device may have moved things since
      const big = C.bigOf(C.day(k)), last = big && C.lastBlock(big.id), on = first && !tr(a.other) && (C.find(a.pick) || {}).t, draft = next && !big && !Object.keys(S.days).some(q => (S.days[q].blocks || []).some(x => x.next === next));
      const held = v => worry(tr(v), a.fine).length;      // exact words already answered for stay kept; anything still unread as danger is never stored, even after "I'm safe"
      const mind = Ray.split(a.mind, 500).filter(s => !held(a.mind) || !Ray.danger(s) && !held(s));      // a hot box is split, so a safe line beside a warning is still kept
      const words = [held(a.also) ? '' : a.also, held(a.other) ? '' : a.other, held(a.piece) ? '' : a.piece, on || held(first) ? '' : first, draft && !held(next) ? next : ''].map(tr).concat(mind).filter(Boolean);
      if (next && big && !held(next)) { if (last) last.next = next; else big.first = next; } if (on && !held(first)) on.first = first; if (cue && !held(cue)) S.main.set.cue = cue; words.forEach(C.park); C.save(); App.refresh(); if (words.length) UI.toast('It’s a new day. What you typed is in Later.');
    };
    UI.close(true); if (bad.length) UI.open('safe', { back: keep }); else if (raw.length) keep();
  }

  // ================================================================ choosing and changing tasks
  const mins = (a, list, on) => chips(a, list.map(n => [n, n < 60 ? n + ' min' : C.dur(n)]), on);
  SHEETS.pick = a => {
    const k = a.k || C.today(), now = C.pick(k), list = C.ideas(k, 7), at = C.near(k);
    return {
      cls: 'mid', title: `${esc(C.near(k, true))}’s one thing`,
      body: `<div class="opts">${list.map(x => `<button type="button" class="opt" data-a="choose" data-x="${esc(x.t.id)}" aria-pressed="${!!(now && x.t.id === now.id)}"><i></i><span><b>${esc(x.t.title)}</b><small>${esc([C.dueText(x.t), x.from === k ? '' : x.from === 'later' ? 'from Later' : x.from === 'project' ? 'from a project' : 'from ' + C.near(x.from)].filter(Boolean).join(', '))}</small></span></button>`).join('')}</div>
        <form class="mix" data-f="choosenew"><label class="vh" for="pnew">Something new</label><input id="pnew" maxlength="200" placeholder="${list.length ? 'Something new' : 'What would make it a win?'}" autocomplete="off"${list.length ? '' : ' data-focus'}>${mic('pnew')}<button class="ib send" aria-label="Make it the one">${icon('check')}</button></form>`,
      foot: b('dump', `Too much in my head`, { cls: 'soft', icon: 'talk' }),
    };
  };
  ACT.swap = () => UI.open('pick'); ACT.pickfor = el => UI.open('pick', { k: el.dataset.x });
  ACT.choose = el => { const k = UI.args.k || C.today(), before = C.snapshot(); C.setBig(el.dataset.x, k); C.save(); UI.close(); UI.toast(k === C.today() ? 'That’s the one.' : `Set for ${C.near(k)}.`, App.back(before)); App.refresh(); };
  FORM.choosenew = f => { const v = f.querySelector('input').value.trim(); if (!v) return; const k = UI.args.k || C.today(); careful(v, () => { C.add(v, k, { big: true, mins: 45 }); C.save(); UI.close(); App.refresh(); }); };

  SHEETS.shrink = a => { const t = (C.find(a.id) || {}).t; if (!t) return { title: 'Gone', body: '' }; const n = a.mins || Math.max(5, Math.min(15, t.mins)); return {
    cls: 'mid', title: 'Make it smaller', body: `<p class="dim">All of it: ${esc(t.whole || t.title)}</p><div class="fld"><label class="lab" for="piece">Just this part, today</label><div class="mix"><textarea id="piece" data-m="piece" rows="2" maxlength="200" data-focus placeholder="One piece you could finish">${esc(a.piece || '')}</textarea>${mic('piece')}</div>${Ray.live ? b('piece', a.busy ? 'Thinking' : 'Suggest a piece', { cls: 'link', off: a.busy }) : b('piece', 'Use the first move', { cls: 'link' })}</div><div class="fld"><span class="lab" id="mlab">About</span><div role="group" aria-labelledby="mlab">${mins('smins', [5, 10, 15, 25], n)}</div></div>`,
    foot: b('shrinkto', 'Make today this', { cls: 'go' }) }; };
  ACT.shrink = el => { const t = C.pick(); if (t) UI.open('shrink', { id: t.id }); };
  ACT.smins = el => set(el, 'mins', +el.dataset.x);
  ACT.piece = async () => { const a = UI.args, t = (C.find(a.id) || {}).t, was = a.piece || ''; if (!t) return; a.busy = true; UI.draw(); let s; try { s = await Ray.suggestFirst(t); } catch (e) { s = Ray.firstMove(t); } a.busy = false; if (UI.args === a) { const mine = (a.piece || '') !== was; if (!mine) a.piece = s; UI.draw(); const n = UI.$('#piece'); if (n && !mine) n.value = s; } };
  ACT.shrinkto = () => { const a = UI.args, t = (C.find(a.id) || {}).t, v = (a.piece || '').trim(); if (!t) return UI.close(); if (!v) { const n = UI.$('#piece'); n.focus(); return UI.toast('Name one piece of it first.'); } careful(v, () => { const before = C.snapshot(), now = (C.find(a.id) || {}).t; if (!now) return UI.close(); App.shrink(now, v, a.mins || 15); UI.close(); UI.toast('Today just got smaller.', App.back(before)); }); };

  SHEETS.task = a => {
    const f = C.find(a.id); if (!f) return { title: 'It’s been moved', body: '' }; const t = f.t, k = f.k, now = C.today(), T = C.current();
    const mine = f.p || C.projOf(t), spots = [...new Set([now, C.plus(now, 1), C.nextOpen(now)])].filter(q => q !== k);
    return {
      cls: 'side', title: t.done ? 'Finished' : t.big ? `${C.near(k || now, true)}’s one thing` : k ? `For ${C.near(k)}` : 'A task',
      body: `<div class="fld"><label class="lab" for="tt">What</label><textarea id="tt" data-t="title" rows="2" maxlength="300">${esc(t.title)}</textarea></div>
        <div class="fld"><label class="lab" for="tf">First move, small enough to do half awake</label><textarea id="tf" data-t="first" rows="2" maxlength="300" placeholder="${esc(Ray.guess(t.title))}">${esc(t.first)}</textarea>${b('tfirst', a.busy ? 'Thinking' : 'Suggest one', { cls: 'link', off: a.busy })}</div>
        <div class="fld"><span class="lab">Steps</span>${t.subs.length ? `<ul class="lines own steps">${t.subs.map(x => `<li class="${x.done ? 'ok' : ''}"><button type="button" class="tick" data-a="subtick" data-x="${esc(x.id)}" aria-label="${x.done ? 'Not finished after all' : 'Mark finished'}: ${esc(cut(x.text, 80))}"><i>${icon('check')}</i></button><span>${esc(x.text)}</span><button type="button" class="ib tiny" data-a="subdrop" data-x="${esc(x.id)}" aria-label="Remove: ${esc(cut(x.text, 60))}">${icon('x')}</button></li>`).join('')}</ul>` : ''}<form class="mix" data-f="sub"><label class="vh" for="tsub">Add a step</label><input id="tsub" maxlength="200" placeholder="Add a step" autocomplete="off">${mic('tsub')}<button class="ib" aria-label="Add the step">${icon('plus')}</button></form></div>
        <div class="fld"><label class="lab" for="td">Finished when</label><textarea id="td" data-t="finish" rows="2" maxlength="300">${esc(t.finish)}</textarea></div>
        <div class="fld"><span class="lab" id="tmlab">About how long</span><div role="group" aria-labelledby="tmlab">${mins('tmins', [...new Set([10, 15, 25, 45, 60, 90, +t.mins])].sort((x, y) => x - y), t.mins)}</div></div>
        <div class="two"><div class="fld"><label class="lab" for="ta">Around</label><input id="ta" type="time" data-t="at" value="${esc(t.at)}"></div><div class="fld"><label class="lab" for="tdue">Due</label><input id="tdue" type="date" data-t="dueday" value="${esc((t.due || '').slice(0, 10))}"></div></div>
        <div class="fld"><label class="lab" for="tn">Note</label><textarea id="tn" data-t="note" rows="2" maxlength="2000">${esc(t.note)}</textarea></div>
        <div class="fld"><span class="lab">Links</span>${t.links.length ? `<ul class="lines own">${t.links.map((l, i) => { const u = l.url || l, n = l.name || u; return /^https?:\/\//.test(u) ? `<li><span><a class="out" href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(n)}</a></span><button type="button" class="ib tiny" data-a="linkdrop" data-x="${i}" aria-label="Remove: ${esc(cut(n, 60))}">${icon('x')}</button></li>` : ''; }).join('')}</ul>` : ''}<form class="mix" data-f="link"><label class="vh" for="tlink">Add a link</label><input id="tlink" maxlength="2000" placeholder="Name, then the link" autocomplete="off" autocapitalize="off" spellcheck="false"><button class="ib" aria-label="Add the link">${icon('plus')}</button></form></div>
        <div class="fld"><span class="lab">Project</span>${chips('tproj', [['', 'None'], ...S.main.projects.filter(p => !p.archived || p === mine).map(p => [p.id, p.name])], mine ? mine.id : '')}<form class="mix" data-f="tproj"><label class="vh" for="tpnew">New project</label><input id="tpnew" maxlength="80" placeholder="New project" autocomplete="off"><button class="ib" aria-label="Make the project">${icon('plus')}</button></form></div>
        ${t.done ? '' : `<div class="fld"><span class="lab">Move it</span><div class="chips">${spots.map(q => b('tmove', esc(C.near(q, true)), { x: q, cls: 'chip' })).join('')}${b('tmove', 'Later', { x: 'later', cls: 'chip' })}<label class="chip day">${icon('cal')}<span>Pick a day</span><input type="date" id="tday" data-t="move" aria-label="Pick a day"></label></div></div>`}
        <div class="row">${t.big || t.done ? '' : b('tbig', 'Make it the one thing', { cls: 'link', x: t.id })}${b('tdrop', 'Let it go', { cls: 'link', x: t.id })}</div>`,
      foot: t.done ? b('untick', 'Not finished after all', { x: t.id, cls: 'soft' }) : (T ? '' : b('startthis', `Start ${S.main.set.len} minutes`, { x: t.id, cls: 'go', icon: 'play' })) + b('tick', 'It’s done', { x: t.id, cls: 'soft', icon: 'check' }),
    };
  };
  ACT.task = el => UI.open('task', { id: el.dataset.x });
  ACT.tfirst = async () => { const a = UI.args, t = (C.find(a.id) || {}).t; if (!t) return; const was = t.first; a.busy = true; UI.draw(); try { const s = await Ray.suggestFirst(t), f = C.find(a.id); if (f && f.t.first === was) { f.t.first = s; C.save(); } } catch (e) { /* unchanged */ } a.busy = false; if (UI.args === a) UI.draw(); };
  ACT.tmins = el => { const t = (C.find(UI.args.id) || {}).t; if (t) { t.mins = +el.dataset.x; C.save(); UI.draw(); } };
  const theTask = () => (C.find(UI.args.id) || {}).t, redo = () => { C.save(); UI.draw(); App.refresh(); };
  FORM.sub = f => { const i = f.querySelector('input'), v = i.value.trim(), t = theTask(); if (!v || !t) return i.focus(); careful(v, () => { const now = theTask(); if (!now) return; i.value = ''; now.subs.push({ id: C.uid(), text: v, done: null }); redo(); }); };
  ACT.subtick = el => { const t = theTask(), x = t && t.subs.find(q => q.id === el.dataset.x); if (!x) return; x.done = x.done ? null : C.now(); if (x.done) { Sound.done(); C.stepped(t); } redo(); };
  ACT.subdrop = el => { const t = theTask(); if (!t) return; const before = C.snapshot(); t.subs = t.subs.filter(q => q.id !== el.dataset.x); redo(); UI.toast('Step removed.', App.back(before)); };
  /** "Essay outline docs.google.com/…": the last word is the link, whatever comes before it is the name. */
  FORM.link = f => {
    const i = f.querySelector('input'), w = i.value.trim().split(/\s+/), raw = w.pop() || '', t = theTask(); if (!raw || !t) return i.focus(); let u;
    try { u = new URL(/^https?:\/\//i.test(raw) ? raw : 'https://' + raw); if (!/^https?:$/.test(u.protocol) || !u.hostname.includes('.')) throw 0; } catch (e) { return UI.toast('That doesn’t look like a link, like example.com/page.'); }
    careful(w.join(' '), () => { const now = theTask(); if (!now) return; i.value = ''; now.links.push({ id: C.uid(), url: u.href, name: w.join(' ') || (u.hostname.replace(/^www\./, '') + u.pathname.replace(/\/$/, '')).slice(0, 80) }); redo(); });
  };
  ACT.linkdrop = el => { const t = theTask(); if (!t) return; const before = C.snapshot(); t.links = t.links.filter((q, i) => i !== +el.dataset.x); redo(); UI.toast('Link removed.', App.back(before)); };
  ACT.tproj = el => { const before = C.snapshot(); C.assign(UI.args.id, el.dataset.x); if (!C.find(UI.args.id)) { UI.close(); C.save(); App.refresh(); return UI.toast('Parked in Later.', App.back(before)); } redo(); };
  FORM.tproj = f => { const i = f.querySelector('input'), v = i.value.trim(); if (!v) return i.focus(); careful(v, () => { i.value = ''; C.assign(UI.args.id, named(v).id); redo(); }); };
  ACT.tmove = el => App.send(UI.args.id, el.dataset.x);
  ACT.tbig = el => { const f = C.find(el.dataset.x); C.setBig(el.dataset.x, (f && f.k) || C.today()); C.save(); UI.draw(); App.refresh(); };
  ACT.tdrop = el => { const before = C.snapshot(); C.drop(el.dataset.x); C.save(); if (UI.sheet === 'task') UI.close(); UI.toast('Let go.', App.back(before)); App.refresh(); };

  // ================================================================ projects
  /** The project with this name, made if there isn't one. */
  const named = v => S.main.projects.find(p => !p.archived && p.name.toLowerCase() === v.toLowerCase()) || C.addProject(v);
  SHEETS.projects = () => {
    const sp = C.spent('0000-00-00').projects, card = p => { const l = C.inProject(p), open = l.filter(x => !x.t.done).length, m = (sp.find(x => x.id === p.id) || {}).n; return `<li><button type="button" data-a="project" data-x="${esc(p.id)}"><span class="dt"><b>${esc(p.name || 'No name')}</b><small>${esc([open ? open + ' to do' : l.length ? 'All done' : 'Nothing in it yet', m ? C.dur(m) + ' of focus' : ''].filter(Boolean).join(', '))}</small></span>${icon('chev')}</button></li>`; };
    const l = S.main.projects.filter(p => !p.archived), old = S.main.projects.filter(p => p.archived);
    return {
      cls: 'mid', title: 'Projects',
      body: `${l.length ? `<ol class="days solo">${l.map(card).join('')}</ol>` : '<p class="big">A project is a place for everything that belongs together, like a class, a job or a move.</p>'}
        <form class="mix" data-f="newproject"><label class="vh" for="pname">New project</label><input id="pname" maxlength="80" placeholder="New project" autocomplete="off"${l.length ? '' : ' data-focus'}><button class="ib" aria-label="Make it">${icon('plus')}</button></form>
        ${old.length ? `<details id="oldp"><summary>${C.many(old.length, 'project')} put away${icon('down')}</summary><ol class="days solo">${old.map(card).join('')}</ol></details>` : ''}`,
    };
  };
  SHEETS.project = a => {
    const p = S.main.projects.find(x => x.id === a.id); if (!p) return { title: 'It’s gone', body: '' };
    const l = C.inProject(p), open = l.filter(x => !x.t.done), done = l.filter(x => x.t.done), m = (C.spent('0000-00-00').projects.find(x => x.id === p.id) || {}).n;
    const line = ({ t, k }) => `<li><button type="button" class="tt" data-a="${k === 'later' ? 'plan' : 'task'}" data-x="${esc(t.id)}"><b>${esc(t.title)}</b><small>${esc([k === 'later' ? 'In Later' : k ? C.near(k, true) : 'Waiting here', t.subs && t.subs.length ? `${t.subs.filter(x => x.done).length} of ${t.subs.length} steps` : '', low(C.dueText(t))].filter(Boolean).join(', '))}</small></button>${k === C.today() ? '' : b('plan', 'Today', { x: t.id, cls: 'link' })}</li>`;
    return {
      cls: 'side', title: esc(p.name || 'No name'),
      body: `<p class="dim">${esc([open.length + ' to do', done.length + ' done', m ? C.dur(m) + ' of focus' : ''].filter(Boolean).join(', '))}</p>
        ${open.length ? `<ul class="later">${open.map(line).join('')}</ul>` : ''}
        ${p.archived ? '' : `<form class="mix" data-f="ptask"><label class="vh" for="ptask">Add a task to it</label><input id="ptask" maxlength="200" placeholder="Add a task to it" autocomplete="off">${mic('ptask')}<button class="ib" aria-label="Add it">${icon('plus')}</button></form>`}
        ${done.length ? `<details id="pdone"><summary>${C.many(done.length, 'thing')} done${icon('down')}</summary><ul class="ticks">${done.slice().reverse().map(x => `<li>${icon('check')}<span>${esc(x.t.title)}</span></li>`).join('')}</ul></details>` : ''}
        <div class="fld"><label class="lab" for="prename">Name</label><input id="prename" data-p="name" maxlength="80" value="${esc(p.name)}" autocomplete="off"></div>`,
      foot: b('projects', 'All projects', { cls: 'soft' }) + b('putaway', p.archived ? 'Bring it back' : 'Put it away', { x: p.id, cls: 'link' }),
    };
  };
  ACT.projects = () => UI.open('projects');
  ACT.project = el => UI.open('project', { id: el.dataset.x });
  ACT.plan = el => { const before = C.snapshot(), t = C.move(el.dataset.x, C.today(), { big: !C.bigOf(C.day()) }); if (!t) return; C.save(); UI.draw(); App.refresh(); UI.toast('On today.', App.back(before)); };
  FORM.newproject = f => { const i = f.querySelector('input'), v = i.value.trim(); if (!v) return i.focus(); careful(v, () => { i.value = ''; const p = named(v); C.save(); App.refresh(); UI.open('project', { id: p.id }); }); };
  FORM.ptask = f => { const i = f.querySelector('input'), v = i.value.trim(), p = S.main.projects.find(x => x.id === UI.args.id); if (!v || !p) return i.focus(); careful(v, () => { const now = S.main.projects.find(x => x.id === p.id); if (!now) return; i.value = ''; now.tasks.push(C.newTask(v.slice(0, 300), { proj: p.id })); redo(); }); };
  ACT.putaway = el => { const p = S.main.projects.find(x => x.id === el.dataset.x), before = C.snapshot(); if (!p) return; p.archived = !p.archived; C.save(); UI.open('projects'); App.refresh(); UI.toast(p.archived ? 'Put away. Nothing in it is lost.' : 'It’s back.', App.back(before)); };

  // ================================================================ where the time went
  SHEETS.hours = a => {
    const r = a.r || '7', x = C.spent(r === 'all' ? '0000-00-00' : C.plus(C.today(), 1 - r)), bars = (l, sub) => { const top = l[0] ? l[0].n : 1; if (l.length > 12) l = l.slice(0, 11).concat({ name: 'Everything else', n: l.slice(11).reduce((n, q) => n + q.n, 0) }); return `<ul class="bars">${l.map(q => `<li><span class="bl"><span>${esc(q.name)}${sub && q.proj ? ` <small class="dim">${esc(q.proj)}</small>` : ''}</span><b>${esc(C.dur(q.n))}</b></span><span class="bar"><i style="width:${Math.min(100, Math.max(2, Math.round(100 * q.n / top)))}%"></i></span></li>`).join('')}</ul>`; };
    const tried = x.pulls.filter(q => q.site), said = x.pulls.filter(q => !q.site), count = l => `<ul class="counts">${l.slice(0, 8).map(q => `<li><span>${esc(q.name)}</span><b>${q.n}</b></li>`).join('')}</ul>`, proj = x.projects.some(q => q.id);
    return {
      cls: 'mid tall', title: 'Where your time went',
      body: `${chips('hrange', [['7', 'Last 7 days'], ['30', 'Last 30 days'], ['all', 'All of it']], r)}
        <p class="big">${x.mins ? `${esc(C.dur(x.mins))} of focus.` : 'No sessions in this stretch yet. Start one and it shows up here.'}</p>
        ${proj ? `<h3>By project</h3>${bars(x.projects)}` : ''}${x.tasks.length ? `<h3>By task</h3>${bars(x.tasks, true)}` : ''}
        ${tried.length ? `<h3>Blocked sites you tried to open</h3>${count(tried)}` : ''}${said.length ? `<h3>Times you said you drifted</h3>${count(said)}` : ''}`,
    };
  };
  ACT.hours = () => UI.open('hours', {});
  ACT.hrange = el => set(el, 'r', el.dataset.x);

  SHEETS.day = a => {
    const k = a.k, d = C.day(k), list = C.live(d), past = k < C.today();
    return {
      cls: 'mid', title: esc(C.longDay(k)),
      body: `${d.off ? `<p class="big">Day off.</p><div class="fld"><label class="lab" for="dfun">What’s it for?</label><input id="dfun" data-d="fun" maxlength="200" value="${esc(d.fun)}" placeholder="Nothing at all is fine"></div>` : ''}
        ${list.length ? `<ul class="tasks">${list.sort((x, y) => (y.big ? 1 : 0) - (x.big ? 1 : 0) || C.byTime(x, y)).map(t => App.row(t, k)).join('')}</ul>` : d.off ? '' : '<p class="dim">Nothing here yet.</p>'}
        ${past ? '' : `<form class="mix" data-f="dayadd"><label class="vh" for="dadd">Add something</label><input id="dadd" maxlength="200" placeholder="${list.length ? 'Add something small' : 'The one thing for that day'}" autocomplete="off">${mic('dadd')}<button class="ib" aria-label="Add it">${icon('plus')}</button></form>`}`,
      foot: past ? '' : d.off ? b('dayoff', 'Not a day off after all', { x: k, cls: 'soft' }) : b('dayoff', 'Make it a day off', { x: k, cls: 'soft' }),
    };
  };
  ACT.day = el => UI.open('day', { k: el.dataset.x });
  ACT.dayoff = el => { const d = C.edit(el.dataset.x); d.off = !d.off; C.save(); UI.draw(); App.refresh(); };
  FORM.dayadd = f => { const i = f.querySelector('input'), v = i.value.trim(), k = UI.args.k; if (!v) return; careful(v, () => { i.value = ''; C.add(v, k, C.bigOf(C.day(k)) ? { mins: 15 } : { big: true, mins: 45 }); C.save(); UI.draw(); App.refresh(); }); };

  // ================================================================ everything on your mind, sorted
  let sorting = null;
  SHEETS.dump = a => {
    const k = a.k || C.today(), when = C.near(k), it = a.items;
    if (!it) return {
      cls: 'mid', title: 'Put it all down', body: `<p class="dim">Any order, half sentences are fine. ${Ray.live ? `${Ray.NAME} finds the one that matters and parks the rest.` : 'One per line, then you pick the one that matters.'}</p><div class="mix tallbox"><label class="vh" for="dump">Everything on your mind</label><textarea id="dump" data-m="text" rows="6" maxlength="6000" data-focus placeholder="Everything on your mind">${esc(a.text || '')}</textarea>${mic('dump')}</div>${a.err ? `<p class="then">${esc(a.err)}</p>` : ''}`,
      foot: a.busy ? `<span class="dots">Sorting it out</span>${b('dumpstop', 'Stop', { cls: 'soft' })}` : b('dumpgo', 'Sort it out', { cls: 'go' }), gone: () => { if (sorting) sorting.abort(); sorting = null; },
    };
    const one = it.find(x => x.to === 'one'), rest = it.filter(x => x !== one), n = i => it.indexOf(i);
    return {
      cls: 'mid tall', step: 'sorted', title: one ? `${C.near(k, true)}’s one thing` : 'Which one would make it a win?',
      body: `${one ? `${a.say ? `<p class="dim">${esc(a.say)}</p>` : ''}<div class="opt big" ><i class="lit"></i><span><b>${esc(one.title)}</b><small>${esc([one.first ? 'First: ' + low(one.first) : '', C.dur(one.mins || 45)].filter(Boolean).join(', '))}</small></span></div>` : ''}
        ${rest.length ? `<ul class="place">${rest.map(x => `<li><div class="pt"><b>${esc(x.title)}</b></div><div class="seg" role="group" aria-label="${esc(cut(x.title, 60))}">${[['one', 'The one'], ['small', when === 'today' ? 'Today' : 'That day'], ['later', 'Later'], ['no', 'Skip']].map(([v, l]) => b('dumpto', l, { x: n(x) + '|' + v, on: x.to === v })).join('')}</div></li>`).join('')}</ul>` : ''}`,
      foot: b('dumpuse', 'Use this plan', { cls: 'go', off: !one }) + b('dumpback', 'Start over', { cls: 'link' }),
    };
  };
  ACT.dump = el => UI.open('dump', { k: UI.sheet === 'pick' ? UI.args.k : undefined });
  ACT.dumpstop = () => { if (sorting) sorting.abort(); };
  ACT.dumpback = () => { UI.args.items = null; UI.draw(); };
  ACT.dumpto = el => { const [i, v] = el.dataset.x.split('|'), it = UI.args.items; if (v === 'one') it.forEach(x => { if (x.to === 'one') x.to = 'small'; }); it[+i].to = v; UI.draw(); };
  ACT.dumpgo = () => {
    const a = UI.args, text = (a.text || '').trim(); a.err = ''; if (!text) { UI.$('#dump').focus(); return UI.toast('Say or type a few things first.'); }
    careful(text, () => sortOut(a, text));
  };
  const sortOut = async (a, text) => {
    const plain = why => { const l = Ray.split(text); a.err = why || ''; a.items = l.map(title => ({ title, to: l.length === 1 ? 'one' : 'later', mins: 30 })); };
    if (!Ray.live) { plain(); return UI.draw(); }
    a.busy = true; sorting = new AbortController(); UI.draw();
    try { const p = await Ray.sort(text, a.k || C.today(), sorting.signal); if (p && p.safe) { a.busy = false; sorting = null; if (UI.args === a) UI.open('safe', { back: () => { plain(); UI.open('dump', a); } }); return; } if (p) { a.say = p.say; a.items = [Object.assign({ to: 'one' }, p.one)].concat(p.small.map(x => Object.assign({ to: 'small' }, x)), p.later.map(title => ({ title, to: 'later', mins: 30 }))); } else plain(); } catch (e) { if (e && e.code !== 'cancelled') plain(); }
    a.busy = false; sorting = null; if (UI.args === a) UI.draw();
  };
  ACT.dumpuse = () => { const a = UI.args, k = a.k || C.today(), before = C.snapshot(); for (const x of a.items) { if (x.to === 'one') C.add(x.title, k, { big: true, first: x.first || Ray.guess(x.title), mins: x.mins || 45, due: x.due || '' }); else if (x.to === 'small') C.add(x.title, k, { mins: x.mins || 15 }); else if (x.to === 'later') C.park(x.title); } C.save(); UI.close(); App.refresh(); UI.toast('That’s the plan.', App.back(before)); };

  // ================================================================ your suns
  SHEETS.suns = () => {
    const l = C.suns(), sum = C.totals(), k = C.today(), n = C.notes(), here = S.main.set.place, sky = DayScene.skyFor(k), who = DayScene.visitorFor(k, here);
    return {
      cls: 'wide', title: l.length ? C.many(l.length, 'sun') : 'Your suns',
      body: `<p class="big">${l.length ? 'One for every day you showed up. A full sun means the one thing got done.' : 'Each day you start, that day’s sky joins this page. A full sun means the one thing got done.'}</p>
        ${l.length ? `<ul class="marbles big">${l.slice().reverse().slice(0, 120).map(q => `<li>${App.marble(q, C.level(S.days[q]) === 2 ? 'won' : 'up')}<span>${esc(C.fmt(q, { month: 'short', day: 'numeric' }))}</span></li>`).join('')}</ul>` : ''}
        <p class="dim">Today’s sky is “${esc(sky.name)}”. Everyone who opens Day winner today gets the same one.${who ? ' ' + esc(who.name) + '.' : ''}</p>
        <h3>Places</h3><ul class="places">${DayScene.PLACES.map(p => { const open = l.length >= p.need, on = p.id === here; return `<li><button type="button" class="spot${on ? ' on' : ''}" data-a="place" data-x="${p.id}"${open ? '' : ' disabled'} aria-pressed="${on}"><span class="pic" data-pic="${p.id}"></span><b>${esc(p.name)}</b><small>${on ? 'You’re here' : open ? 'Go there' : C.many(p.need - l.length, 'more sun')}</small></button></li>`; }).join('')}</ul>
        ${sum.mins || sum.done ? `<h3>So far</h3><dl class="sums"><div><dt>Full suns</dt><dd>${sum.won}</dd></div><div><dt>Focus</dt><dd>${esc(C.dur(sum.mins))}</dd></div><div><dt>Finished</dt><dd>${sum.done}</dd></div></dl>${n.length ? `<ul class="notes">${n.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}` : ''}`,
      foot: b('hours', 'Where your time went', { cls: 'soft' }) + b('share', 'Share today’s sunrise', { cls: 'soft', icon: 'share' }), after: () => App.pics(),
    };
  };
  ACT.suns = () => UI.open('suns');
  ACT.place = el => { S.main.set.place = el.dataset.x; C.save(); UI.close(); App.travel(); UI.toast(`Welcome to ${DayScene.PLACES.find(p => p.id === el.dataset.x).name}.`); };

  SHEETS.share = a => ({
    cls: 'mid', title: 'Today’s sunrise', body: `<div class="card-pic" id="card-pic">${a.url ? `<img src="${a.url}" alt="${esc(a.alt)}" width="1080" height="1350">` : '<span class="dots">Painting it</span>'}</div><p class="dim">Your task isn’t on it.</p>`,
    foot: (App.canSave ? b('savepic', 'Save the picture', { cls: 'go', off: !a.url }) : '') + b('copyline', 'Copy a line to post', { cls: 'soft' }) + (App.canSave ? '' : '<p class="fine">Press and hold the picture to save it.</p>'),
  });
  ACT.share = async () => { const a = {}; UI.open('share', a); const p = await App.card(); if (UI.args === a && p) { a.url = p.url; a.alt = p.alt; a.blob = p.blob; UI.draw(); } };
  ACT.savepic = () => { const a = UI.args; App.saveFile('sunrise-' + C.today() + '.png', a.blob); };
  ACT.copyline = () => { const n = C.suns().length; App.copy(`${DayScene.skyFor(C.today()).name} this morning${n ? `, sun number ${n}` : ''}. Do one real thing and the sun comes up.`); };

  // ================================================================ settings
  SHEETS.settings = () => {
    const s = S.main.set, sw = (k, label, sub, on) => `<label class="sw"><span><b>${label}</b>${sub ? `<small>${sub}</small>` : ''}</span><input type="checkbox" role="switch" data-s="${k}"${on ? ' checked' : ''}><i></i></label>`, time = (k, l) => `<div class="fld"><label class="lab" for="s-${k}">${l}</label><input id="s-${k}" type="time" data-s="${k}" value="${esc(s[k])}"></div>`;
    const inst = App.install;
    return {
      cls: 'side', title: 'Settings',
      body: `<section><h3>Getting you here every morning</h3>
          <p class="dim">A page can’t wake you. Your phone’s calendar can, and it opens this with one tap.</p>
          <div class="row">${b('remind', 'Set a daily reminder', { cls: 'soft', icon: 'cal' })}${inst === 'available' ? b('install', 'Keep it as an app', { cls: 'soft' }) : inst === 'installed' ? b('install', 'Open the app', { cls: 'soft' }) : ''}</div></section>
        <section><h3>Your hours</h3><div class="three">${time('wake', 'Up around')}${time('wind', 'Winding down')}${time('bed', 'In bed by')}</div></section>
        <section><h3>Sessions</h3><span class="lab" id="slen">Start with</span><div role="group" aria-labelledby="slen">${mins('setlen', lens, s.len)}</div>
          <span class="lab" id="slock">If you try to quit early</span><div role="group" aria-labelledby="slock">${chips('setlock', LOCKS, s.lock)}</div><p class="dim">${LOCKSAY[s.lock] || LOCKSAY['']}${C.locked() ? ' The session you’re in keeps the lock it started with.' : ''}</p>${sw('sound', 'Bells', 'When you start, when time’s up, when you win', s.sound)}</section>
        <section><h3>${Ray.NAME}</h3><div class="fld"><label class="lab" for="s-me">What ${Ray.NAME} calls you</label><input id="s-me" data-s="me" maxlength="40" value="${esc(s.me)}" autocomplete="given-name"></div>${rayVoice()}
          <div class="fld"><label class="lab" for="s-why">Why this matters to you. ${Ray.NAME} will remind you.</label><textarea id="s-why" data-s="why" rows="2" maxlength="300">${esc(s.why || s.line)}</textarea></div>
          ${S.coach.about.length ? `<div class="fld"><span class="lab">What ${Ray.NAME} remembers about you</span><ul class="lines own">${S.coach.about.map(x => `<li><span>${esc(x.text)}</span><button type="button" class="ib tiny" data-a="unkeep" data-x="${esc(x.id)}" aria-label="Forget: ${esc(cut(x.text, 60))}">${icon('x')}</button></li>`).join('')}</ul></div>` : ''}
          ${S.coach.msgs.length ? b('forget', 'Clear our conversations', { cls: 'link' }) : ''}</section>
        <section><h3>Your lines</h3><p class="dim">Who you are, in your words. The first one greets you every day, and they come back when you finish something.</p><ul class="lines own">${s.lines.map((x, i) => `<li><span>${esc(x)}</span>${i ? b('topline', 'Make it first', { x: i, cls: 'link' }) : ''}<button type="button" class="ib tiny" data-a="noline" data-x="${i}" aria-label="Remove: ${esc(cut(x, 60))}">${icon('x')}</button></li>`).join('')}</ul><form class="mix" data-f="line"><label class="vh" for="s-line">Add a line</label><input id="s-line" maxlength="140" placeholder="I’m the type of person who…" autocomplete="off"><button class="ib" aria-label="Add it">${icon('plus')}</button></form></section>
        <section><h3>The view</h3>${sw('calm', 'Calm scene', 'A still picture, no movement', s.calm)}${sw('dark', 'Keep the page dark', 'Otherwise it brightens with the sun', s.theme === 'dark')}</section>
        <section><h3>What pulls you away</h3><p class="dim">${App.blocker ? 'The Day winner blocker is on in this browser. These stay shut while a session runs, and it counts each time you try one.' : 'For the drift button, and for the Day winner blocker. It’s a small add-on for Chrome or Edge on a computer, and it isn’t in this browser yet. Without it, nothing here is blocked.'}</p>${sw('block', 'Block these while a session runs', '', s.block)}<ul class="tags">${s.sites.map(x => `<li>${esc(x)}<button type="button" class="ib tiny" data-a="nosite" data-x="${esc(x)}" aria-label="Remove ${esc(x)}">${icon('x')}</button></li>`).join('')}</ul><form class="mix" data-f="site"><label class="vh" for="s-site">Add a site</label><input id="s-site" maxlength="80" placeholder="example.com" autocomplete="off" autocapitalize="off" spellcheck="false"><button class="ib" aria-label="Add it">${icon('plus')}</button></form>${s.sites.length ? b('copysites', 'Copy the list', { cls: 'link' }) : ''}</section>
        <section><h3>Someone to tell</h3><p class="dim">Nothing is ever sent for you. This writes the message, you send it.</p><div class="fld"><label class="lab" for="s-pName">Who</label><input id="s-pName" data-s="pName" maxlength="60" value="${esc(s.pName)}" autocomplete="off"></div><div class="fld"><label class="lab" for="s-pMail">Their email</label><input id="s-pMail" type="email" data-s="pMail" maxlength="200" value="${esc(s.pMail)}" autocomplete="off"></div>${b('report', 'See today’s report', { cls: 'soft' })}</section>
        <section><h3>Your days</h3><p class="dim">${C.saver.mode === 'local' ? 'Kept in this browser only.' : 'Saved privately to your account. Nobody else can read them.'}</p><div class="row">${App.canSave ? b('backup', 'Save a copy', { cls: 'soft' }) : b('copyall', 'Copy everything', { cls: 'soft' })}<label class="b soft file"><span>Bring a copy back</span><input type="file" id="s-file" accept=".json,application/json" data-file="1"></label></div></section>`,
    };
  };
  const LOCKS = [['', 'No lock'], ['soft', 'Soft lock'], ['hard', 'Hard lock']], LOCKSAY = { '': 'Pause or stop any time.', soft: 'Stopping early takes a two-minute wait.', hard: 'No pausing and no stopping until the time is up.' };
  ACT.setlock = el => { S.main.set.lock = el.dataset.x; C.save(); UI.draw(); App.refresh(); };
  ACT.settings = () => UI.open('settings');
  ACT.setlen = el => { S.main.set.len = +el.dataset.x; C.save(); UI.draw(); App.refresh(); };
  ACT.settone = el => { S.main.set.tone = el.dataset.x; C.save(); UI.draw(); sample(); };
  ACT.setvoice = el => { S.main.set.voice = el.dataset.x; C.save(); UI.draw(); sample(); };
  const relines = l => { const old = S.main.set.lines; S.main.set.lines = l; C.save(); UI.draw(); App.refresh(); return { run: () => { S.main.set.lines = old; C.save(); UI.draw(); App.refresh(); } }; };
  ACT.noline = el => { const n = +el.dataset.x; UI.toast('Taken out.', relines(S.main.set.lines.filter((x, i) => i !== n))); };
  ACT.topline = el => { const l = S.main.set.lines, n = +el.dataset.x; relines([l[n], ...l.filter((x, i) => i !== n)]); };
  FORM.line = f => { const i = f.querySelector('input'), v = i.value.trim(); if (v) careful(v, () => { i.value = ''; if (!S.main.set.lines.includes(v)) relines([...S.main.set.lines, v].slice(-20)); }); };
  ACT.unkeep = el => { const old = S.coach.about; Ray.unkeep(el.dataset.x); C.save(); UI.draw(); UI.toast('Forgotten.', { run: () => { S.coach.about = old; C.save(); UI.draw(); } }); };
  ACT.forget = () => { const old = C.clone(S.coach.msgs); S.coach.msgs = []; C.save(); UI.draw(); UI.toast('Cleared.', { run: () => { S.coach.msgs = old; C.save(); UI.draw(); } }); };
  ACT.nosite = el => { if (C.locked()) return UI.toast('The list is locked until this session ends.'); S.main.set.sites = S.main.set.sites.filter(x => x !== el.dataset.x); C.save(); UI.draw(); App.refresh(); };
  FORM.site = f => { const i = f.querySelector('input'), v = i.value.trim().toLowerCase().replace(/^https?:\/\//, '').replace(/^www\./, '').split('/')[0]; if (!/^[a-z0-9-]+(\.[a-z0-9-]+)+$/.test(v)) return UI.toast('That doesn’t look like a site, like example.com.'); if (/(^|\.)(claude\.ai|claudeusercontent\.com)$/.test(v)) return UI.toast('Day winner lives there, so that one stays open.'); i.value = ''; if (!S.main.set.sites.includes(v)) S.main.set.sites.push(v); C.save(); UI.draw(); App.refresh(); };
  ACT.copysites = () => App.copy(S.main.set.sites.join('\n'), 'List copied.');
  /** Today in a few plain lines. They read it, change it and send it. Nothing here can send anything. */
  function reportText() {
    const k = C.today(), d = C.day(), n = S.main.set.pName, big = C.bigOf(d), x = C.spent(k), done = C.live(d).filter(t => t.done && t !== big), open = C.openOf(d).filter(t => t !== big), to = C.nextOpen(), next = C.bigOf(C.day(to)), why = !d.closed || !d.review || !d.review.fell ? '' : (WHY.find(w => w[0] === d.review.fell) || [])[1], tries = x.pulls.filter(q => q.site).reduce((s, q) => s + q.n, 0), list = l => l.map(q => '- ' + q).join('\n'), end = s => (/[.!?…]$/.test(s) ? s : s + '.');
    return [`${n ? 'Hi ' + n + ',\n\nHere’s' : 'Here’s'} my ${C.fmt(k, { weekday: 'long' })}.`, big ? `The one thing: ${end(big.title)} ${big.done ? 'Done.' : 'Not finished yet.'}` : '', why ? `What got in the way: ${low(why)}.` : '',
      done.length ? 'Also finished:\n' + list(done.map(t => t.title)) : '', open.length ? 'Still open:\n' + list(open.map(t => t.title)) : '', x.mins ? `Focus time: ${C.dur(x.mins)}\n` + list(x.tasks.map(q => `${q.name}, ${C.dur(q.n)}`)) : '', tries ? `Blocked sites I tried to open: ${tries}` : '', next ? `Next up, ${C.near(to)}: ${end(next.title)}` : ''].filter(Boolean).join('\n\n');
  }
  SHEETS.report = a => ({
    cls: 'mid tall', title: 'Today’s report', body: `<p class="dim">Read it, change anything, then send it yourself. Nothing goes out from here.</p>
      <div class="fld"><label class="lab" for="rto">To</label><input id="rto" type="email" data-m="to" maxlength="200" value="${esc(a.to)}" placeholder="name@example.com" autocomplete="off"></div>
      <div class="fld"><label class="lab" for="rsub">Subject</label><input id="rsub" data-m="sub" maxlength="150" value="${esc(a.sub)}" autocomplete="off"></div>
      <div class="fld"><label class="lab" for="rbody">Message</label><textarea id="rbody" data-m="text" rows="10" maxlength="6000">${esc(a.text)}</textarea></div>`,
    foot: `<a class="b go" data-a="mailgo" href="https://mail.google.com/mail/" target="_blank" rel="noopener noreferrer">${icon('send')}<span>Open it in Gmail</span></a>${b('mailcopy', 'Copy it', { cls: 'soft' })}`,
  });
  ACT.report = () => UI.open('report', { to: S.main.set.pMail, sub: `My day, ${C.fmt(C.today(), { weekday: 'long', month: 'long', day: 'numeric' })}`, text: reportText() });
  /** The link is filled in as it's pressed, so it always carries what's on the screen. Their address is remembered for tomorrow. */
  ACT.mailgo = el => {
    const a = UI.args, q = s => encodeURIComponent(s.replace(/\p{Cs}/gu, '')), to = a.to.trim(); if (to && to !== S.main.set.pMail) { S.main.set.pMail = to; C.save(); }
    let text = a.text; while (q(text).length > 6000) text = text.slice(0, Math.floor(text.length * 0.9)); if (text !== a.text) UI.toast('That’s a long one, so the end got cut. Copy it instead to keep all of it.');
    el.href = `https://mail.google.com/mail/?view=cm&fs=1&to=${q(to)}&su=${q(a.sub)}&body=${q(text)}`;
  };
  ACT.mailcopy = () => App.copy(UI.args.text, 'Copied. Paste it into an email.');
  ACT.copyall = () => App.copy(App.backup(), 'Everything’s copied. Keep it somewhere safe.');
  ACT.backup = () => App.saveFile('day-winner-' + C.today() + '.json', App.backup());

  let remBusy = false;
  SHEETS.remind = a => {
    const eve = a.when === 'eve', on = App.inCal(eve ? 'eve' : 'morn'), busy = remBusy, at = a.at || (on && on.at) || (eve ? S.main.set.wind : S.main.set.wake), file = App.canSave ? b('remfile', 'Make a calendar file', { cls: App.canCal ? 'link' : 'go', icon: App.canCal ? '' : 'cal' }) : '';
    const how = App.canCal ? 'It goes in through Google Calendar and repeats every day. To see it in Apple’s Calendar app, add your Google account on your iPhone once: Settings, Apps, Calendar, Calendar Accounts, Add Account. Leave Calendars switched on.'
      : App.canSave ? 'This makes a small calendar file. Open it on your phone or computer, say yes to the event, and it repeats every day. Delete the event any time.' : 'Files can’t be saved from here, so copy the link and make a daily event or alarm with it.';
    return {
      cls: 'mid', title: 'A daily reminder', body: `<div role="group" aria-label="When">${chips('remwhen', [['morn', 'In the morning'], ['eve', 'In the evening']], eve ? 'eve' : 'morn')}</div><p class="dim">${eve ? 'To close the day and set the next one. Tomorrow gets easier from tonight.' : 'One tap from your calendar and the day’s one thing is already on the screen.'}</p><div class="fld"><label class="lab" for="rat">At</label><input id="rat" type="time" data-m="at" value="${esc(at)}"></div>
        ${App.canCal && on ? `<p>It’s in your calendar, every day at ${esc(C.hmText(on.at))}.</p>` : ''}${a.oops ? `<div class="then">${esc(a.oops)}${App.canCal && !on ? ' ' + file : ''}</div>` : ''}<p class="fine">${how}</p>`,
      foot: App.canCal ? b('remcal', busy ? 'One moment' : on ? 'Change the time' : 'Put it in my calendar', { cls: 'go', icon: 'cal' }) + (on ? b('remoff', 'Take it off', { cls: 'soft' }) : '')
        : App.canSave ? file + b('copylink', 'Copy the link', { cls: 'soft' }) : b('copylink', 'Copy the link', { cls: 'go' }),
    };
  };
  ACT.remind = () => UI.open('remind', { when: 'morn' });
  ACT.remwhen = el => { if (remBusy) return; UI.args.when = el.dataset.x; UI.args.at = ''; UI.args.oops = ''; UI.draw(); };
  const remAt = a => a.at || (App.inCal(a.when) || {}).at || (a.when === 'eve' ? S.main.set.wind : S.main.set.wake);
  /** One press, one event: nothing else goes out until the calendar has answered, even if this is closed and opened again. The buttons stay live so the keyboard keeps its place. */
  const remAsk = async (job, said) => {
    if (remBusy) return; const a = UI.args; if (!C.saver.sure) { a.oops = 'Your saved days are still loading. Give it a few seconds.'; UI.announce(a.oops); return UI.draw(); }
    remBusy = true; a.oops = ''; UI.draw(); let r; try { r = await job(a); } catch (e) { r = { ok: false, say: 'That didn’t work. Look in your calendar before you try again.' }; }
    remBusy = false; a.oops = r.say; if (r.ok) a.at = ''; if (UI.sheet === 'remind') UI.draw(); if (UI.args === a) UI.announce(r.say || said); else UI.toast(r.say || said);      // on the pop-up itself the words are already there, and a toast would sit on the buttons
  };
  ACT.remcal = () => remAsk(a => App.calendar(a.when === 'eve', remAt(a)), 'It’s in your calendar.');
  ACT.remoff = () => remAsk(a => App.uncalendar(a.when === 'eve'), 'Taken off your calendar.');
  ACT.copylink = () => App.copy(App.LINK, 'Link copied.');
  ACT.remfile = () => App.reminder(UI.args.when === 'eve', remAt(UI.args));

  window.Sheets = { talk, careful, openCoach, overnight, b, chips, mic, wallGrid, facts, BECAUSE, LOCKS };
})();
