"""python dev/copies.py key key ...   Gives each agent its own full copy in swarm/<key>, from the same starting point swarm/_base."""
import os, shutil, subprocess, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = os.path.join(root, 'swarm')
KEEP = ['harness.py', 'mock.js', 'example.js', 'cdp.py', 'scene.html', 'README.md']
def make(to):
    if os.path.exists(to): raise SystemExit(to + ' already exists')
    shutil.copytree(os.path.join(root, 'app'), os.path.join(to, 'app')); os.makedirs(os.path.join(to, 'dev', 'shots'))
    for f in KEEP: shutil.copy2(os.path.join(root, 'dev', f), os.path.join(to, 'dev', f))
    subprocess.run([sys.executable, os.path.join(to, 'dev', 'harness.py'), '--example'], check=True, stdout=subprocess.DEVNULL)
for k in sys.argv[1:]: make(os.path.join(S, k)); print(k, end=' ')
