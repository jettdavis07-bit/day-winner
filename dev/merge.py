"""Word-by-word three-way merge.   python dev/merge.py <base dir> <theirs dir> [file ...]   merges theirs into app/. Conflicts are listed and that file is left alone (see .merge file)."""
import io, os, re, subprocess, sys, tempfile
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); base, theirs = sys.argv[1], sys.argv[2]; files = sys.argv[3:] or sorted(os.listdir(os.path.join(theirs, 'app')))
TOK = re.compile(r'\w+|[^\S\n]+|\n|[^\w\s]'); rd = lambda p: io.open(p, encoding='utf-8', newline='').read().replace('\r\n', '\n') if os.path.exists(p) else ''
enc = lambda s: ''.join(('\\n' if t == '\n' else t.replace('\\', '\\\\')) + '\n' for t in TOK.findall(s)); dec = lambda L: ''.join('\n' if t == '\\n' else t.replace('\\\\', '\\') for t in L)
for f in files:
    b, m, t = (rd(os.path.join(d, 'app', f)) for d in (base, root, theirs))
    if t == b: continue
    if m == b or m == t: io.open(os.path.join(root, 'app', f), 'w', encoding='utf-8', newline='\n').write(t); print(f'{f}: taken as is'); continue
    d = tempfile.mkdtemp(); P = []
    for n, x in (('mine', m), ('base', b), ('theirs', t)): p = os.path.join(d, n); io.open(p, 'w', encoding='utf-8', newline='\n').write(enc(x)); P.append(p)
    r = subprocess.run(['git', 'merge-file', '-p', '--diff3', '--histogram' if False else '-q', *P], capture_output=True); out = r.stdout.decode('utf-8').split('\n')[:-1]
    if r.returncode == 0: io.open(os.path.join(root, 'app', f), 'w', encoding='utf-8', newline='\n').write(dec(out)); print(f'{f}: merged'); continue
    print(f'{f}: {r.returncode} conflicts'); io.open(os.path.join(root, 'dev', f + '.merge'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out)); part = None; buf = {}
    for i, l in enumerate(out):
        if l.startswith('<<<<<<< '): part = 'mine'; buf = {'mine': [], 'base': [], 'theirs': []}; pre = dec(out[max(0, i - 25):i])
        elif l.startswith('||||||| ') and part: part = 'base'
        elif l == '=======' and part: part = 'theirs'
        elif l.startswith('>>>>>>> ') and part: print('  after …' + pre[-90:].replace('\n', '⏎')); [print(f'    {k:6}: {dec(v)[:400]!r}') for k, v in buf.items()]; part = None
        elif part: buf[part].append(l)
