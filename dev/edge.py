"""The one shared headless browser every test uses. Started once by the integrator; tests attach to it (see cdp.py).

Windows uses Edge. Mac and Linux use Chrome, Chromium or Edge, whichever is found first. To choose one yourself, put its full path in DW_BROWSER."""
import os, shutil, signal, subprocess, sys, tempfile
PORT = 9377
WIN, MAC = sys.platform == 'win32', sys.platform == 'darwin'
def places():
    if WIN:
        roots = [r'C:\Program Files (x86)'] + [os.environ[k] for k in ('ProgramFiles(x86)', 'ProgramFiles', 'LOCALAPPDATA') if os.environ.get(k)]
        return [os.path.join(r, x) for x in (r'Microsoft\Edge\Application\msedge.exe', r'Google\Chrome\Application\chrome.exe') for r in roots]
    if MAC: return [os.path.join(r, f'{n}.app/Contents/MacOS/{n}') for n in ('Google Chrome', 'Chromium', 'Microsoft Edge') for r in ('/Applications', os.path.expanduser('~/Applications'))]
    return [shutil.which(n) for n in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'microsoft-edge')]
def find():
    mine = os.environ.get('DW_BROWSER')
    if mine: return shutil.which(mine) or sys.exit('DW_BROWSER is not a program on this computer: ' + mine)
    return next((x for x in places() if x and os.path.isfile(x)), None) or sys.exit('No browser found. Install Chrome, Chromium or Edge, or put the full path of one in DW_BROWSER.')
def extra():
    """What each system needs to draw the scene and to start without asking anything."""
    if WIN: return ['--use-angle=d3d11']
    if MAC: return ['--use-mock-keychain']
    return ['--enable-unsafe-swiftshader', '--disable-dev-shm-usage', '--password-store=basic'] + (['--no-sandbox'] if os.geteuid() == 0 else [])      # WebGL without a graphics card. Chrome refuses to start as root with its sandbox on
exe = find(); d = tempfile.mkdtemp(prefix='dw-edge-')
p = subprocess.Popen([exe, '--headless=new', f'--remote-debugging-port={PORT}', '--remote-allow-origins=*', f'--user-data-dir={d}', '--no-first-run', '--disable-extensions', '--disable-sync', '--disable-background-networking',
    '--disable-component-update', '--disable-features=msEdgeSidebarV2,msHubApps,Translate', '--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required', '--mute-audio', '--window-size=1500,1000',
    '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', *extra(), '--ignore-gpu-blocklist', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))      # so the browser goes too when this is stopped from outside
print('shared browser up on', PORT, 'pid', p.pid, exe, flush=True)
try: code = p.wait()
finally:
    p.terminate(); shutil.rmtree(d, ignore_errors=True)
sys.exit(code)
