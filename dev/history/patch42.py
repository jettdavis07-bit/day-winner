import io


def sub(f, pairs):
    s = io.open(f, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:110])
        s = s.replace(a, b)
    io.open(f, 'w', encoding='utf-8', newline='\n').write(s)


sub('app/app.js', [
    ("  /** Colours that depend on the sky: the page turns from night to day as the sun comes up. */\n  function paint(T) {\n",
     "  let seen = false;                                                         // is the picture behind the words yet? Until then they stay light, because what's there is dark\n"
     "  /** Colours that depend on the sky: the page turns from night to day as the sun comes up. */\n  function paint(T) {\n"),
    ("const bright = T >= 0.9 && T <= 1.3 ? 'bright' : 'deep';", "const bright = seen && T >= 0.9 && T <= 1.3 ? 'bright' : 'deep';"),
    ("scene.ready.then(() => { root.classList.add('seen'); });",
     "scene.ready.then(() => { root.classList.add('seen'); setTimeout(() => { seen = true; if (scene) paint(scene.state.T); }, App.still ? 0 : 450); });"),
])
print('patched')
