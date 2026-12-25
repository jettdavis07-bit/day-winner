"""python dev/sheet.py list.txt   each line: name | WxH query | WxH query ...   Saves dev/shots/<name>.png with exact-size views side by side. Runs lines in parallel."""
import subprocess, sys, os, urllib.parse as U, concurrent.futures as F, time
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bash = r'C:\Program Files\Git\bin\bash.exe'
def run(line):
    parts = [p.strip() for p in line.strip().split(' | ')]; name = parts[0]; budget = '8000'; W = H = 0; q = []
    if name.count('@'): name, budget = name.split('@')
    for p in parts[1:]:
        size, _, query = p.partition(' '); w, h = map(int, size.split('x')); W += w + 14; H = max(H, h)
        kv = [x.split('=', 1) for x in query.split(' & ')] if ' & ' in query else [x.split('=', 1) for x in query.split('&')]
        q.append('f=' + U.quote(f'{size}|' + '&'.join(k + '=' + U.quote(v, safe='') for k, v in kv), safe=''))
    t = time.time(); r = subprocess.run([bash, 'dev/shot.sh', 'dev/frames.html?' + '&'.join(q), f'dev/shots/{name}.png', str(max(W - 14, 520)), str(H + 95), 'gpu', budget], cwd=root, capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = [l for l in (r.stdout + r.stderr).splitlines() if not any(s in l for s in ('ProtocolLaunch', 'bytes written', 'AudioContext'))]
    return f'{name} {time.time()-t:.0f}s' + ''.join('\n   ' + l[:400] for l in out)
lines = [l for l in open(sys.argv[1], encoding='utf-8') if l.strip() and not l.startswith('#')]
with F.ThreadPoolExecutor(4) as ex:
    for r in ex.map(run, lines): print(r, flush=True)
try:
    from PIL import Image
    for l in lines:
        n = l.split(' | ')[0].split('@')[0].strip(); p = f'{root}/dev/shots/{n}.png'; H = max(int(x.strip().split(' ')[0].split('x')[1]) for x in l.split(' | ')[1:]); im = Image.open(p); im.crop((0, 0, im.width, H)).save(p)
except Exception as e: print('no crop:', e)
