import io,re
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
s=io.open('app/coach.js',encoding='utf-8').read()
i=s.index("  const DANGER = /"); j=s.index("  const HEAVY = /")
s=s[:i]+r"""  // Read after tidying the spelling: "I don't wanna" and "i dont want to" are the same sentence.
  const plain = t => String(t || '').toLowerCase().replace(/[’'`]/g, '').replace(/\b(wanna|wana|wanting to|want too)\b/g, 'want to').replace(/\bdo not\b/g, 'dont').replace(/\b(can not|cannot)\b/g, 'cant').replace(/\b(gonna|gunna)\b/g, 'going to').replace(/\bany more\b/g, 'anymore').replace(/\s+/g, ' ');
  const DANGER = [
    /\bkill(ing|ed)? my ?self\b/, /(?<!\d)(?<!\d )\bkms\b/, /\bsuicid/, /\bunaliv/, /\bself[- ]?harm/, /\boverdos/, /\b(took|take|taking|swallow\w*) (all|too many|a bunch|a lot) (of )?(my |the |these )?(pills|meds|tablets)\b/,
    /\b(hurt|hurting|harm|harming|cut|cutting) my ?self\b(?! (shaving|a slice|some|on ))/, /\b(end|ending|ended|take|taking) my (own )?life\b/, /\bend(ing)? it all\b/, /\bend(ing)? my ?self\b/,
    /\b(want to|wish i could|wish i would|ready to|rather|hope i|deserve to|going to|should) (just )?(die\b|be dead|not wake up|never wake up|stop existing|not exist|disappear (forever|for good|completely))/,
    /\bwish i (was|were) (dead|gone|never born|not here|not alive)\b/, /\bwish i (wasnt|werent) (alive|here|born)\b/, /\bwish i(d| had) never been born\b/,
    /\bbetter off (dead|without me|if i (was|were|wasnt|werent|died|didnt))/, /\bdont want to (be alive|live\b(?! (in|with|at|on|near|here)\b)|exist|be here anymore|be on this earth|go on living|wake up( tomorrow| again| anymore)?(?! (early|at|for|so|this|before))\b)/,
    /\b(no|any|a|the) (reason|point) (to|in|of) (live|living|being alive|going on)\b/, /\bcant go on (living|anymore)\b/, /\b(care|notice|miss me|cry|sad) if i (died|was dead|were dead|was gone|were gone|disappeared|killed)/,
    /\b(he|she|they|dad|father|mom|mother|stepdad|stepmom|brother|boyfriend|girlfriend|bf|gf|ex|husband|wife|partner|roommate|someone|somebody) (is |are |keeps |keep |was |just |always )?(hit|hits|hitting|beat|beats|beating|choke\w*|choking|abus\w+|raped|threaten\w*) me\b/, /\bnot safe (at home|here|with (him|her|them))\b/,
  ];
"""+s[j:]
assert s.count("danger: t => DANGER.test(t)")==1; s=s.replace("danger: t => DANGER.test(t)","danger: t => { const p = plain(t); return DANGER.some(r => r.test(p)); }")
io.open('app/coach.js','w',encoding='utf-8',newline='\n').write(s)
sub('app/app.js',[
 # only a fresh press cuts a moment short: letting go of the hold button doesn't
 ("    if (skip) { skip(); return; } if (","    if (skip) { if (!e.detail || downAt > began + 500) skip(); return; } if ("),
 ("  let skip = null;\n","  let skip = null, began = 0, downAt = 0;\n  document.addEventListener('pointerdown', () => { downAt = performance.now(); }, true);\n"),
 ("    showing = true; UI.close(true);","    showing = true; began = performance.now(); UI.close(true);"),
 ("Nothing picked for tomorrow yet.', mine > 1 ? `${mine} of those stars are things you finished.` : mine ? 'One of those stars is something you finished.' : ''].filter(Boolean).join(' '));","Nothing picked for tomorrow yet.'].filter(Boolean).join(' '));"),
 ("p = C.day(to).plan || {}, mine = stars().length; key += q ? q.id : '';","p = C.day(to).plan || {}; key += q ? q.id : '';"),
 ("${d.closed ? 'Everything’s put away.' : d.off","${d.closed ? 'Everything’s put away.' + starLine() : d.off"),
 ("  function todayCard() {\n","  const starLine = () => { const n = stars().length; return n > 1 ? ` ${n} of the stars up there are things you finished.` : n ? ' One of the stars up there is something you finished.' : ''; };\n  function todayCard() {\n"),
 ("return [x, 0.46 + 0.24 * ((h >>> 10) % 991) / 991,","return [x, (innerWidth < 640 ? 0.42 : 0.46) + (innerWidth < 640 ? 0.17 : 0.24) * ((h >>> 10) % 991) / 991,"),
 ("    one: f => { const v = f.querySelector('input').value.trim(); if (!v) { f.querySelector('input').focus(); return; }","    one: f => { const v = f.querySelector('input').value.trim(); if (!v) { f.querySelector('input').focus(); return; } if (Ray.danger(v)) return UI.open('safe');"),
 ("    add: f => { const i = f.querySelector('input'), v = i.value.trim(); if (!v) return i.focus(); i.value = '';","    add: f => { const i = f.querySelector('input'), v = i.value.trim(); if (!v) return i.focus(); i.value = ''; if (Ray.danger(v)) return UI.open('safe');"),
 ("    park: f => { const v = f.querySelector('input').value.trim(); noting = false; if (v) {","    park: f => { const v = f.querySelector('input').value.trim(); noting = false; if (Ray.danger(v)) UI.open('safe'); else if (v) {"),
 ("    parkit: f => { const i = f.querySelector('input'), v = i.value.trim(); if (!v) return i.focus(); i.value = '';","    parkit: f => { const i = f.querySelector('input'), v = i.value.trim(); if (!v) return i.focus(); i.value = ''; if (Ray.danger(v)) return UI.open('safe');"),
])
sub('app/sheets.js',[
 ("  function planIdeas(a) {","  function planIdeas(a, all) {"),
 ("filter(x => !drop.has(x.t.id)).slice(0, 5);\n","filter(x => !drop.has(x.t.id)).slice(0, all ? 9 : 5);\n"),
 ("    const list = planIdeas(a), chosen = a.pick,","    const whole = planIdeas(a, a.all), at = whole.findIndex(x => x.t.id === a.pick), list = a.all ? whole : whole.slice(0, Math.max(3, at + 1)), chosen = a.pick,"),
 ("title: `What’s ${off ? esc(C.near(a.to)) + '’s' : 'tomorrow’s'} one thing?`,","title: `${off ? esc(C.near(a.to, true)) + '’s' : 'Tomorrow’s'} one thing`,"),
 ("</span></button>`).join('')}\n          <div class=\"mix\"><label class=\"vh\" for=\"fother\">","</span></button>`).join('')}${whole.length > list.length ? b('fall', 'Show more', { cls: 'link' }) : ''}\n          <div class=\"mix\"><label class=\"vh\" for=\"fother\">"),
 ("placeholder=\"${list.length ? 'Something else' : 'The one thing that would make it a win'}\" autocomplete=\"off\">${mic('fother')}","placeholder=\"${list.length ? 'Something else' : 'What would make it a win?'}\" autocomplete=\"off\">${mic('fother')}"),
 ("  ACT.fpiece = () =>","  ACT.fall = el => set(el, 'all', true);\n  ACT.fpiece = () =>"),
 ("    const a = UI.args; a.step = 2;","    const a = UI.args; if (Ray.danger(a.mind)) return UI.open('safe'); a.step = 2;"),
 ("title: `What’s ${k === C.today() ? 'today’s' : at === 'tomorrow' ? 'tomorrow’s' : esc(at) + '’s'} one thing?`,","title: `${esc(C.near(k, true))}’s one thing`,"),
 ("placeholder=\"${list.length ? 'Something new' : 'The one thing that would make it a win'}\"","placeholder=\"${list.length ? 'Something new' : 'What would make it a win?'}\""),
])
