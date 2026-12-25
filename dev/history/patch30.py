import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/scene.js',[
 ("vec3(1.,.97,.88)*(.92-.40*sea-.10*pit)","vec3(1.,.98,.92)*(1.12-.46*sea-.10*pit)"),
 ("let rich = 1, asked = 0; ","let rich = 1, asked = 0, liftTo = null; "),
 ("          else { if (k === 'home') homeTo = null; st[k] = next[k]; }","          else if (k === 'lift' && shown && running && !st.still) liftTo = next.lift;                             // the sun glides to its new height\n          else { if (k === 'home') homeTo = null; if (k === 'lift') liftTo = null; st[k] = next[k]; }"),
 ("      if (filling()) rich","      if (liftTo != null) { if (Math.abs(st.lift - liftTo) > 0.002) st.lift += (liftTo - st.lift) * Math.min(1, dt * 2.2); else { st.lift = liftTo; liftTo = null; } }\n      if (filling()) rich"),
 ("    const busy = () => anim || filling() ||","    const busy = () => anim || filling() || liftTo != null ||"),
])
sub('app/app.js',[
 ("    const v = { sunAt: phone ? 0.70 : 0.72,","    // on a phone the words sit right above the picture, so the sky darkens only behind them, and the sun stays below them\n    const top = $('.top'), words = phone && top ? top.offsetTop + top.offsetHeight : 0, lift = focus && layout.lift ? layout.lift : clamp((calmLine - Math.max(120, words + 64)) / (0.4356 * H), phone ? 0.12 : 0.4, 1);\n    if (!focus) layout.lift = lift; if (words) root.style.setProperty('--words', words + 'px');\n    const v = { sunAt: phone ? 0.70 : 0.72,"),
 ("lift: clamp((calmLine - 120) / (0.4356 * H), 0.4, 1), moonY:","lift, moonY:"),
 ("    const k = C.today(); if (paint.k !== k)","    if (scene && innerWidth < 640) {                                         // and it opens a window around the sun or the moon\n      const s = scene.state, sun = T > 0.3 && T < 1.7, H = Math.max(480, innerHeight), at = sun ? sunSpot(T) : null, x = sun ? at[0] : innerWidth * s.moonAt, y = sun ? at[1] + scrollY : (parseFloat(root.style.getPropertyValue('--tilt')) || 0) + H * (1 - s.moonY);\n      if (!paint.at || Math.abs(paint.at[0] - x) + Math.abs(paint.at[1] - y) > 2) { paint.at = [x, y]; root.style.setProperty('--wx', Math.round(x) + 'px'); root.style.setProperty('--wy', Math.round(y) + 'px'); }\n    }\n    const k = C.today(); if (paint.k !== k)"),
])
sub('app/app.css',[
 ("  .scrim { background: linear-gradient(180deg, rgba(4, 20, 27, .66), rgba(4, 20, 27, .46) 30%, rgba(4, 20, 27, 0) 56%), linear-gradient(0deg, rgba(4, 20, 27, .5), rgba(4, 20, 27, 0) 40%); }",
  "  .scrim { background: linear-gradient(180deg, rgba(4, 20, 27, .62), rgba(4, 20, 27, .46) calc(var(--words, 250px) - 24px), rgba(4, 20, 27, 0) calc(var(--words, 250px) + 96px)), linear-gradient(0deg, rgba(4, 20, 27, .5), rgba(4, 20, 27, 0) 40%);\n    -webkit-mask-image: radial-gradient(circle at var(--wx, 70%) var(--wy, 50%), transparent 28px, #000 78px); mask-image: radial-gradient(circle at var(--wx, 70%) var(--wy, 50%), transparent 28px, #000 78px); }"),
 ("  .mist { background: linear-gradient(180deg, rgba(241, 249, 251, .74), rgba(241, 249, 251, .5) 30%, rgba(241, 249, 251, 0) 54%),","  .mist { background: linear-gradient(180deg, rgba(241, 249, 251, .74), rgba(241, 249, 251, .5) calc(var(--words, 250px) - 24px), rgba(241, 249, 251, 0) calc(var(--words, 250px) + 96px)),"),
])
