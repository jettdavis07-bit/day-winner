import io
def sub(f,pairs):
    s=io.open(f,encoding='utf-8').read()
    for p in pairs:
        a,b=p[0],p[1]; n=p[2] if len(p)>2 else 1
        assert s.count(a)==n,(f,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(f,'w',encoding='utf-8',newline='\n').write(s)
sub('app/app.js',[
 ("    root.style.setProperty('--H', H + 'px'); root.style.setProperty('--hero', Math.round(","    const box = $('#hero'), was = getComputedStyle(box).minHeight; box.style.transition = 'none';                  // measure where things will end up, not where they are on the way there\n    root.style.setProperty('--H', H + 'px'); root.style.setProperty('--hero', Math.round("),
 ("const hero = focus ? H : Math.max($('#hero').scrollHeight,","const hero = focus ? H : Math.max(box.scrollHeight,"),
 ("    root.style.setProperty('--tilt', Math.min(0, tilt) + 'px');\n    if (!scene) return;\n","    const top = $('.top'), words = tall && top ? top.offsetTop + top.offsetHeight : 0;\n    box.style.minHeight = was; void box.offsetHeight; box.style.transition = box.style.minHeight = '';                // then let it glide there from where it was\n    root.style.setProperty('--tilt', Math.min(0, tilt) + 'px');\n    if (!scene) return;\n"),
 ("    const top = $('.top'), words = tall && top ? top.offsetTop + top.offsetHeight : 0, lift = focus","    const lift = focus"),
 ("    sheet(name) { if (name) stir();","    fit: layout, view: () => scene,\n    sheet(name) { if (name) stir();"),
])
