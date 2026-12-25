"""The one shared headless browser every test uses. Started once by the integrator; tests attach to it (see cdp.py)."""
import os, shutil, subprocess, sys, tempfile
PORT = 9377
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
d = tempfile.mkdtemp(prefix='dw-edge-')
p = subprocess.Popen([EDGE, '--headless=new', f'--remote-debugging-port={PORT}', '--remote-allow-origins=*', f'--user-data-dir={d}', '--no-first-run', '--disable-extensions', '--disable-sync', '--disable-background-networking',
    '--disable-component-update', '--disable-features=msEdgeSidebarV2,msHubApps,Translate', '--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required', '--mute-audio', '--window-size=1500,1000',
    '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--use-angle=d3d11', '--ignore-gpu-blocklist', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print('shared browser up on', PORT, 'pid', p.pid, flush=True)
try: p.wait()
finally:
    p.terminate(); shutil.rmtree(d, ignore_errors=True)
