import io


def sub(f, pairs):
    s = io.open(f, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:110])
        s = s.replace(a, b)
    io.open(f, 'w', encoding='utf-8', newline='\n').write(s)


sub('app/core.js', [
    ("      S.main = out.main;\n      for (const k of new Set([...Object.keys(S.days), ...Object.keys(out.days)])) S.days[k] = out.days[k] || blankDay();\n",
     "      S.main = out.main;\n      for (const k in out.days) oneBig(out.days[k], before.days[k]);      // if the day got another big thing in the meantime, the one put back takes its spot again\n"
     "      for (const k of new Set([...Object.keys(S.days), ...Object.keys(out.days)])) S.days[k] = out.days[k] || blankDay();\n"),
])
print('patched')
