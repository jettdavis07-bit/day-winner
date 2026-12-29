"""Drives the real page in a real browser, in real time. Standard library only. Attaches to one shared headless browser (edge.py).

    import sys; sys.path.insert(0, 'dev'); from cdp import Browser
    with Browser() as b:                                    # waits for a free slot (4 scripts at a time on this computer)
        p = b.page(390, 844, mobile=True, dpr=2)            # each page has its own storage, like a private window
        p.open('data=lived&now=2026-12-26T08:10')           # the query for dev/harness.html, see README
        p.click('.b.main')                                  # a real tap or click; fails if something covers it
        p.wait(1.5); p.wait(until='UI.sheet === "coach"')   # seconds, or until some page code is true
        p.shot('coach')                                     # dev/shots/coach.png
        print(p.text('#hero'), p.js('Core.S.main.timer'), p.errors)   # p.js runs code in the page; write `await x` to wait for a promise
        b.montage('coach-all', ['coach', 'coach2'])         # several shots side by side in one picture, to look at once

Also: p.type('text'), p.key('Tab'|'Enter'|'Escape'|' '|'ArrowDown', shift=False), p.at(x, y, hold=1.2), p.click(sel, hold=1.2),
      p.box(sel), p.later('2026-12-27T07:40') moves the page's clock, p.size(w, h), b.page(..., reduced=True, zoom=2, like=other_page)
Keep each script under about a minute: it is stopped after 4 minutes so nobody hogs a slot. Close pages you're done with: p.close().
Timing something? `with Browser(alone=True)` waits until nobody else is drawing and keeps the others out while it runs. Use it sparingly and briefly."""
import base64, ctypes, json, os, pathlib, socket, struct, sys, tempfile, threading, time, urllib.request, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PORT = 9377; SLOTS = 4
LOCKS = os.path.join(tempfile.gettempdir(), 'dw-slots'); os.makedirs(LOCKS, exist_ok=True)
SHOTS = os.path.join(ROOT, 'dev', 'shots'); os.makedirs(SHOTS, exist_ok=True)

def file_url(path): return pathlib.Path(path).as_uri()
def alive(pid):
    if sys.platform != 'win32':
        try: os.kill(pid, 0); return True
        except ProcessLookupError: return False
        except PermissionError: return True      # somebody else's, but running
    h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not h: return False
    code = ctypes.c_ulong(); ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code)); ctypes.windll.kernel32.CloseHandle(h); return code.value == 259
def free_mb():
    if sys.platform != 'win32':
        try: return next(int(x.split()[1]) for x in open('/proc/meminfo') if x.startswith('MemAvailable')) / 1024
        except (OSError, StopIteration): return float('inf')      # a Mac doesn't say, so don't hold anything back
    class M(ctypes.Structure): _fields_ = [('n', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(x, ctypes.c_ulonglong) for x in 'abcdefg']
    m = M(); m.n = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.b / 1048576

class WS:
    def __init__(self, url):
        u = urllib.parse.urlparse(url); self.s = socket.create_connection((u.hostname, u.port), 15); key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall(f'GET {u.path} HTTP/1.1\r\nHost: {u.netloc}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n'.encode())
        buf = b''
        while b'\r\n\r\n' not in buf: buf += self.s.recv(4096)
        self.buf = buf.split(b'\r\n\r\n', 1)[1]
    def send(self, text):
        d = text.encode(); n = len(d); h = b'\x81' + (bytes([0x80 | n]) if n < 126 else bytes([0x80 | 126]) + struct.pack('>H', n) if n < 65536 else bytes([0x80 | 127]) + struct.pack('>Q', n)); m = os.urandom(4)
        pad = (m * (n // 4 + 1))[:n]; self.s.sendall(h + m + (int.from_bytes(d, 'big') ^ int.from_bytes(pad, 'big')).to_bytes(n, 'big'))
    def _take(self, n, timeout):
        self.s.settimeout(timeout)
        while len(self.buf) < n:
            c = self.s.recv(1 << 18)
            if not c: raise ConnectionError('closed')
            self.buf += c
        r, self.buf = self.buf[:n], self.buf[n:]; return r
    def recv(self, timeout=30):
        out = b''
        while True:
            a, b = self._take(2, timeout); n = b & 127
            if n == 126: n = struct.unpack('>H', self._take(2, 10))[0]
            elif n == 127: n = struct.unpack('>Q', self._take(8, 10))[0]
            d = self._take(n, 30); op = a & 15
            if op == 9: continue
            if op == 8: raise ConnectionError('closed')
            out += d
            if a & 128: return out.decode('utf-8', 'replace')

class Link:
    def __init__(self, url): self.ws, self.n = WS(url), 0
    def _event(self, m): pass
    def do(self, method, **params):
        self.n += 1; me = self.n; self.ws.send(json.dumps({'id': me, 'method': method, 'params': params}))
        while True:
            m = json.loads(self.ws.recv(45))
            if m.get('id') == me:
                if 'error' in m: raise RuntimeError(method + ': ' + m['error']['message'])
                return m['result']
            if 'method' in m: self._event(m)

class Browser:
    def __init__(self, alone=False): self.alone = alone
    def __enter__(self):
        t = time.time(); told = False; self.slots = []; want = SLOTS if self.alone else 1; hold = os.path.join(LOCKS, 'hold')
        while len(self.slots) < want:
            if self.alone: open(hold, 'w').close()
            elif os.path.exists(hold) and time.time() - os.path.getmtime(hold) < 3: time.sleep(0.7); continue      # somebody is measuring
            for i in range(SLOTS):
                f = os.path.join(LOCKS, str(i))
                try:
                    if f in self.slots: continue
                    if os.path.exists(f):
                        pid = int(open(f).read() or 0)
                        if not pid and time.time() - os.path.getmtime(f) < 5: continue
                        if pid and alive(pid) and time.time() - os.path.getmtime(f) < 140: continue
                        os.unlink(f)
                    if free_mb() < 450: break
                    fd = os.open(f, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, str(os.getpid()).encode()); os.close(fd); self.slots.append(f)
                    if len(self.slots) >= want: break
                except (OSError, ValueError): continue
            if len(self.slots) < want:
                if not told: print('(waiting for a free test slot)', flush=True); told = True
                if time.time() - t > 540: self._free(); raise TimeoutError('no test slot came free in 9 minutes')
                time.sleep(0.7)
        def dog(): sys.stdout.flush(); print('STOPPED, NOT FINISHED:', ' '.join(sys.argv), 'held a test slot for 4 minutes. Run it alone, or split it.', flush=True); self._free(); os._exit(3)
        self.dog = threading.Timer(240, dog); self.dog.daemon = True; self.dog.start()
        try: v = json.loads(urllib.request.urlopen(f'http://127.0.0.1:{PORT}/json/version', timeout=10).read())
        except Exception as e: self._free(); raise RuntimeError('The shared test browser is not running (dev/edge.py). Tell the integrator.') from e
        self.link, self.pages, self.ctx = Link(v['webSocketDebuggerUrl']), [], []; return self
    def page(self, w=1440, h=900, mobile=False, dpr=1, like=None, **o):
        c = like.ctx if like else self.link.do('Target.createBrowserContext', disposeOnDetach=True)['browserContextId']
        if not like: self.ctx.append(c)
        t = self.link.do('Target.createTarget', url='about:blank', browserContextId=c, newWindow=True, width=min(w, 1500), height=min(h, 1000))['targetId']
        p = Page(self, t, c, w, h, mobile, dpr, **o); self.pages.append(p); return p
    def montage(self, out, names, scale=1, gap=14, bg='#888'):
        p = self.page(800, 600); src = ''.join(f'<img src="{file_url(os.path.join(SHOTS, n + ".png"))}?{time.time()}">' for n in names)
        f = os.path.join(SHOTS, '_m.html'); open(f, 'w').write(f'<body style="margin:0;background:{bg};display:flex;gap:{gap}px;align-items:flex-start;width:max-content">{src}</body>')
        p.do('Page.navigate', url=file_url(f)); p.wait(until='document.images.length && [...document.images].every(i=>i.complete)')
        w, h = p.js(f'[...document.images].forEach(i=>i.width=i.naturalWidth*{scale}),[document.body.scrollWidth, document.body.scrollHeight]'); p.size(int(w), int(h)); r = p.shot(out); p.close(); return r
    def _free(self):
        for f in self.slots:
            try: os.unlink(f)
            except OSError: pass
        self.slots = []
    def __exit__(self, *a):
        self.dog.cancel()
        for c in getattr(self, 'ctx', []):
            try: self.link.do('Target.disposeBrowserContext', browserContextId=c)
            except Exception: pass
        self._free()

class Page(Link):
    def __init__(self, b, t, ctx, w, h, mobile, dpr, reduced=False, dark=None, zoom=1):
        self.b, self.id, self.ctx, self.errors, self.logs, self.touch, self.zoom, self.last = b, t, ctx, [], [], mobile, zoom, None
        super().__init__(f'ws://127.0.0.1:{PORT}/devtools/page/{t}')
        for m in ('Page.enable', 'Runtime.enable', 'Log.enable'): self.do(m)
        self.do('Emulation.setFocusEmulationEnabled', enabled=True); self.size(w, h, mobile, dpr); f = []
        if reduced: f.append({'name': 'prefers-reduced-motion', 'value': 'reduce'})
        if dark is not None: f.append({'name': 'prefers-color-scheme', 'value': 'dark' if dark else 'light'})
        if f: self.do('Emulation.setEmulatedMedia', features=f)
    def size(self, w, h, mobile=None, dpr=1):
        self.w, self.h = w, h; mobile = self.touch if mobile is None else mobile
        self.do('Emulation.setDeviceMetricsOverride', width=round(w / self.zoom), height=round(h / self.zoom), deviceScaleFactor=dpr * self.zoom, mobile=mobile)
        if mobile: self.do('Emulation.setTouchEmulationEnabled', enabled=True, maxTouchPoints=5)
        return self
    def close(self):
        try: self.b.link.do('Target.closeTarget', targetId=self.id)
        except Exception: pass
    def _event(self, m):
        k, d = m['method'], m['params']
        if k == 'Runtime.exceptionThrown': d = d['exceptionDetails']; self.errors.append((d.get('exception', {}).get('description') or d.get('text', ''))[:600])
        elif k == 'Runtime.consoleAPICalled': t = ' '.join(str(a.get('value', a.get('description', ''))) for a in d['args'])[:600]; self.logs.append(t); (self.errors.append(t) if d['type'] == 'error' else None)
        elif k == 'Log.entryAdded' and d['entry']['level'] == 'error': self.errors.append(d['entry']['text'][:300] + ' ' + d['entry'].get('url', '')[-60:])
    def open(self, query='', page='harness.html', settle=0.0):
        self.errors.clear(); self.logs.clear(); self.last = None; url = file_url(os.path.join(ROOT, 'dev', page)) + ('?' + '&'.join(k + '=' + urllib.parse.quote(v, safe='') for k, _, v in (x.partition('=') for x in query.split('&'))) if query else '')
        self.do('Page.navigate', url=url); t = time.time()
        while time.time() - t < 15 and not self.js('document.readyState==="complete" && (!!window.App || !/harness/.test(location.pathname))'): time.sleep(0.05)
        if settle: self.calm(); self.wait(settle)
        return self
    def calm(self, s=10):
        """Wait until the page keeps up: eight frames in a row without a hitch. Instant with a graphics card. Without one, preparing the scene holds the page up for seconds."""
        self.js('await new Promise(r => { const t0 = performance.now(); let was = t0, n = 0; requestAnimationFrame(function f() { const now = performance.now(); n = now - was < 90 && (!window.App || document.documentElement.classList.contains("seen")) ? n + 1 : 0; was = now; n >= 8 || now - t0 > %d ? r() : requestAnimationFrame(f); }); })' % (s * 1000)); return self
    def js(self, code):
        r = self.do('Runtime.evaluate', expression=code, awaitPromise=True, returnByValue=True, userGesture=True, replMode=True)
        if 'exceptionDetails' in r: raise RuntimeError((r['exceptionDetails'].get('exception', {}).get('description') or str(r['exceptionDetails']))[:500] + '\n  in: ' + code[:200])
        return r['result'].get('value')
    def wait(self, s=None, until=None, timeout=12):
        if until is None: time.sleep(s); self.js('1'); return self
        t = time.time()
        while time.time() - t < timeout:
            if self.js(until): return self
            time.sleep(0.06)
        raise TimeoutError('never true: ' + until)
    def later(self, when): self.js(f'SKIP(new Date({json.dumps(when)}).getTime() - DAY_CLOCK())'); return self
    def box(self, sel):
        r = self.js(f'''(()=>{{const l=[...document.querySelectorAll({json.dumps(sel)})].filter(e=>{{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width&&r.height&&s.visibility!=="hidden"}});const e=l[0];if(!e)return null;const v=e.getBoundingClientRect();if(v.top<0||v.bottom>innerHeight)e.scrollIntoView({{block:"center",behavior:"instant"}});const r=e.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2,t=document.elementFromPoint(x,y);return {{x,y,w:r.width,h:r.height,hit:!!t&&(e.contains(t)||t.contains(e)),top:t?(t.id||String(t.className)||t.tagName):""}}}})()''')
        if not r: raise LookupError('not on the page: ' + sel)
        return r
    def click(self, sel, hold=0.02, ready=True):
        self.settle(f'!!document.querySelector({json.dumps(sel)})', 8); r = self.box(sel)      # a slow computer may not have drawn it yet
        if not r['hit']: self.js(f'document.querySelector({json.dumps(sel)}).scrollIntoView({{block:"center",behavior:"instant"}})'); r = self.box(sel)      # under a sticky footer, say: scroll to it as a person would
        if not r['hit']: raise AssertionError(f'{sel} is covered by {r["top"]}')
        # The app ignores a press for 0.45 s after a new button is seen where the last press was, or in a pop-up. A page that is held up shows it late, so there the fixed waits in the tests aren't enough.
        near = self.last and abs(r['x'] - self.last[0]) + abs(r['y'] - self.last[1]) < 24
        slow = ready and self.js('!!window.NOGPU')      # ready=False presses at once, whatever the page is doing
        if slow and (near or self.js(f'!!document.querySelector({json.dumps(sel)}).closest("#sheet")')): self.calm(); self.wait(.5); r = self.box(sel)
        for _ in range(30 if ready else 0):      # and a button can still be gliding into place: a person would let it land. On any computer, or the press can hit the button that slides in under it
            was = r; self.js('await new Promise(r => { let n = 0; requestAnimationFrame(function f() { ++n < 8 ? requestAnimationFrame(f) : r(); }); })'); r = self.box(sel)      # eight drawn frames apart, because between two frames everything looks still
            if abs(r['x'] - was['x']) + abs(r['y'] - was['y']) < 1: break
        self.last = (r['x'], r['y']); self.at(r['x'], r['y'], hold); return self
    def at(self, x, y, hold=0.02):
        if self.touch: self.do('Input.dispatchTouchEvent', type='touchStart', touchPoints=[{'x': x, 'y': y}]); time.sleep(hold); self.do('Input.dispatchTouchEvent', type='touchEnd', touchPoints=[])
        else:
            self.do('Input.dispatchMouseEvent', type='mouseMoved', x=x, y=y); self.do('Input.dispatchMouseEvent', type='mousePressed', x=x, y=y, button='left', clickCount=1); time.sleep(hold); self.do('Input.dispatchMouseEvent', type='mouseReleased', x=x, y=y, button='left', clickCount=1)
        return self
    def settle(self, until, s=6):
        """Wait for something that should happen, and carry on either way: the check after it decides."""
        try: self.wait(until=until, timeout=s)
        except TimeoutError: pass
        return self
    def saved(self): return self.settle('Core.dirty().length === 0', 8)      # everything has reached the store, or 8 seconds have gone and the check after it decides
    def type(self, text): self.do('Input.insertText', text=text); return self
    def key(self, k, shift=False):
        c = {'Enter': 13, 'Escape': 27, 'Tab': 9, ' ': 32, 'ArrowDown': 40, 'ArrowUp': 38, 'Backspace': 8}.get(k, 0); e = dict(key=k, code='Space' if k == ' ' else k, windowsVirtualKeyCode=c, modifiers=8 if shift else 0)
        self.do('Input.dispatchKeyEvent', type='keyDown', **e, **({'text': '\r'} if k == 'Enter' else {'text': ' '} if k == ' ' else {})); self.do('Input.dispatchKeyEvent', type='keyUp', **e); return self
    def shot(self, name, full=False):
        p = os.path.join(SHOTS, name + '.png'); d = self.do('Page.captureScreenshot', format='png', captureBeyondViewport=full); open(p, 'wb').write(base64.b64decode(d['data'])); return p
    def text(self, sel): return self.js(f'(document.querySelector({json.dumps(sel)})||{{}}).innerText')
