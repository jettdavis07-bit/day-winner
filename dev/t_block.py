"""The blocker add-on, loaded for real: a session shuts the sites, each try counts once, and everything opens again when it's over.

The shared browser runs with add-ons off, so this starts one of its own, headless with a throwaway profile, and closes it again. Nothing leaves the computer:
every page is made up here, whatever its address says, and no name can be looked up. It needs a recent Chrome, Chromium or Edge: 159 works, 109 is too old. It tries each one it finds, the one in DW_BROWSER first."""
import base64, os, queue, re, shutil, subprocess, tempfile, threading, time, urllib.parse
from t_lib import *
WIN, MAC = sys.platform == 'win32', sys.platform == 'darwin'; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DW = 'https://day.claudeusercontent.com/dev/harness.html?nogl=1&'

def browsers():
    if WIN: l = [os.path.join(os.environ.get(k, ''), x) for x in (r'Google\Chrome\Application\chrome.exe', r'Microsoft\Edge\Application\msedge.exe') for k in ('ProgramFiles', 'ProgramFiles(x86)', 'LOCALAPPDATA')]
    elif MAC: l = [os.path.join(r, f'{n}.app/Contents/MacOS/{n}') for n in ('Google Chrome', 'Chromium', 'Microsoft Edge') for r in ('/Applications', os.path.expanduser('~/Applications'))]
    else: l = [shutil.which(n) for n in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'microsoft-edge')]
    return [x for x in dict.fromkeys([shutil.which(os.environ.get('DW_BROWSER', ''))] + l) if x and os.path.isfile(x)]

def answer(url):
    """The whole made-up internet: Day winner from this folder, two addresses that forward, and a plain page for everything else."""
    u = urllib.parse.urlparse(url); host = u.hostname or ''
    if host.startswith('fonts.'): return None
    if host == 'day.claudeusercontent.com':
        f = os.path.normpath(os.path.join(ROOT, urllib.parse.unquote(u.path).lstrip('/')))
        if not f.startswith(ROOT + os.sep) or not os.path.isfile(f): return 404, [], b''
        return 200, [('Content-Type', {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css'}.get(os.path.splitext(f)[1], 'text/plain') + '; charset=utf-8')], open(f, 'rb').read()
    to = {'short.test': 'http://listed.test/from-short', 'twitter.com': 'https://x.com' + u.path}.get(host)
    if to: return 302, [('Location', to)], b''
    return 200, [('Content-Type', 'text/html; charset=utf-8')], f'<title>{host}</title><h1>{host}</h1>'.encode()

class Own:
    """A browser of our own, spoken to through a pipe. That's the only way a browser takes an add-on without anyone clicking."""
    def __init__(self, exe):
        self.dir = tempfile.mkdtemp(prefix='dw-block-'); self.n = 0; self.wait = {}; self.lock = threading.Lock(); self.asked = []
        r1, self.w = os.pipe(); self.r, w2 = os.pipe(); o = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        flags = ['--headless=new', '--remote-debugging-pipe', '--enable-unsafe-extension-debugging', f'--user-data-dir={self.dir}', '--no-first-run', '--no-default-browser-check', '--disable-sync', '--disable-background-networking', '--disable-component-update',
                 '--mute-audio', '--window-size=1000,800', '--host-resolver-rules=MAP * ~NOTFOUND', '--ignore-gpu-blocklist'] + ([] if WIN else ['--use-mock-keychain'] if MAC else ['--disable-dev-shm-usage', '--password-store=basic', '--enable-unsafe-swiftshader'] + (['--no-sandbox'] if os.geteuid() == 0 else []))
        if WIN:
            import msvcrt
            h = [msvcrt.get_osfhandle(r1), msvcrt.get_osfhandle(w2)]
            for x in h: os.set_handle_inheritable(x, True)
            flags.append(f'--remote-debugging-io-pipes={h[0]},{h[1]}'); o['startupinfo'] = subprocess.STARTUPINFO(lpAttributeList={'handle_list': h})
        else: o.update(pass_fds=(3, 4), preexec_fn=lambda: (os.dup2(r1, 3), os.dup2(w2, 4)))      # there it always reads from 3 and writes to 4
        self.p = subprocess.Popen([exe, *flags, 'about:blank'], **o); os.close(r1); os.close(w2)
        self.dog = threading.Timer(150, self.p.kill); self.dog.daemon = True; self.dog.start(); threading.Thread(target=self._read, daemon=True).start()
    def _send(self, method, params, session=None):
        with self.lock:
            self.n += 1; me = self.n; q = self.wait[me] = queue.Queue(); d = json.dumps(dict(id=me, method=method, params=params, **({'sessionId': session} if session else {}))).encode() + b'\0'
            while d: d = d[os.write(self.w, d):]
        return q
    def _read(self):
        buf = b''
        try:
            while True:
                c = os.read(self.r, 1 << 16)
                if not c: break
                *whole, buf = (buf + c).split(b'\0')
                for m in map(json.loads, whole):
                    if 'id' in m: q = self.wait.pop(m['id'], None); q and q.put(m)
                    elif m['method'] == 'Fetch.requestPaused': self._serve(m['params'], m['sessionId'])
        except OSError: pass
        for q in list(self.wait.values()): q.put({'error': {'message': 'the browser is gone'}})
    def _serve(self, r, s):
        url = r['request']['url']; a = answer(url); self.asked.append(url)
        if a is None: self._send('Fetch.failRequest', dict(requestId=r['requestId'], errorReason='BlockedByClient'), s)
        else: self._send('Fetch.fulfillRequest', dict(requestId=r['requestId'], responseCode=a[0], responseHeaders=[dict(name=k, value=v) for k, v in a[1]], body=base64.b64encode(a[2]).decode()), s)
    def do(self, method, session=None, **params):
        m = self._send(method, params, session).get(timeout=20)
        if 'error' in m: raise RuntimeError(method + ': ' + m['error']['message'])
        return m['result']
    def tab(self, url=''):
        t = Tab(self); return t.go(url) if url else t
    def close(self):
        self.dog.cancel()
        try: self.do('Browser.close'); self.p.wait(8)
        except Exception: self.p.kill(); self.p.wait(8)
        for _ in range(20):
            shutil.rmtree(self.dir, ignore_errors=True)
            if not os.path.exists(self.dir): break
            time.sleep(.25)

class Tab:
    def __init__(self, b):
        self.b = b; self.id = b.do('Target.createTarget', url='about:blank')['targetId']; self.s = b.do('Target.attachToTarget', targetId=self.id, flatten=True)['sessionId']
        self.do('Fetch.enable', patterns=[{'urlPattern': 'http://*'}, {'urlPattern': 'https://*'}])
    def do(self, method, **k): return self.b.do(method, self.s, **k)
    def go(self, url):
        """Like typing the address. A blocked one never finishes loading, so don't wait for it here."""
        self.b._send('Page.navigate', {'url': url}, self.s); return self
    def js(self, code):
        r = self.do('Runtime.evaluate', expression=code, awaitPromise=True, returnByValue=True, userGesture=True, replMode=True)
        if 'exceptionDetails' in r: raise RuntimeError(str(r['exceptionDetails'].get('exception', {}).get('description'))[:400] + '\n  in: ' + code[:200])
        return r['result'].get('value')
    def until(self, code, s=8):
        """Did it come true in time? A page on its way out can't answer, so ask again."""
        t = time.time()
        while time.time() - t < s:
            try:
                if self.js(code): return True
            except RuntimeError: pass
            time.sleep(.08)
        return False
    def at(self, host, s=8): return self.until(f'document.readyState==="complete" && location.hostname==={json.dumps(host)} && !!document.querySelector("h1")', s)
    def shut(self, s=8): return self.until('location.protocol==="chrome-extension:" && /can wait/.test(document.body.innerText)', s)
    def where(self): return self.js('location.href.slice(0,160) + " | " + (document.body ? document.body.innerText.slice(0,120) : "")')
    def close(self): self.b.do('Target.closeTarget', targetId=self.id)

def main(b, ext):
    c = Check('the blocker, for real'); SITES = ['listed.test', 'twitter.com', 'claude.ai']
    notes = 'const NOTE = n => document.dispatchEvent(new CustomEvent("daywinner:page", {detail: typeof n === "string" ? n : JSON.stringify(n)}));'
    peek = b.tab(f'chrome-extension://{ext}/popup.html'); peek.until('!!document.querySelector("#say").textContent'); kept = lambda k: peek.js(f'(await chrome.storage.local.get({json.dumps(k)}))[{json.dumps(k)}]')
    dw = b.tab(DW + 'data=lived&claude=db,user'); c.ok(dw.until('window.App && App.blocker && Core.saver.sure', 15), 'Day winner and the add-on find each other'); c.ok(kept('session') is None and 'Nothing is blocked' in peek.js('document.body.innerText'), 'nothing is blocked before a session', kept('session'))
    old = b.tab('http://listed.test/half-read?page=2#here'); other = b.tab('http://other.test/'); c.ok(old.at('listed.test') and other.at('other.test'), 'every site opens before a session')
    tries = 'Core.day().logs.filter(l => l.type === "block").map(l => l.src)'

    # a session, started in the real page
    dw.js('Core.S.main.set.sites = %s; Core.S.main.set.lock = ""; App.start(Core.pick() || Core.add("Something", Core.today(), {big: true}), 25)' % json.dumps(SITES))
    c.ok(old.shut(), 'a tab that was already open is shut', old.where()); s = kept('session'); c.ok(s and s['sites'] == ['listed.test', 'twitter.com', 'x.com'] and 24 * 60000 < s['until'] - time.time() * 1000 < 25.1 * 60000, 'it keeps the list and when the session ends, and never claude.ai', s)
    c.ok(other.at('other.test', 1), 'other tabs are left alone', other.where()); time.sleep(.5); c.ok(dw.js(tries) == [], 'a tab that was already open is not a try', dw.js(tries))
    new = b.tab('https://www.listed.test/a'); c.ok(new.shut() and 'listed.test can wait' in new.where(), 'opening one shows that it can wait', new.where()); c.ok(dw.until(tries + '.length === 1'), 'and Day winner writes the try down', dw.js(tries))
    fwd = b.tab('http://short.test/abc'); c.ok(fwd.shut() and 'listed.test' in fwd.where(), 'an address that forwards to one is shut too', fwd.where()); time.sleep(1); c.ok(dw.js(tries) == ['listed.test'] * 2, 'each try counts once', dw.js(tries))
    moved = b.tab('https://x.com/home'); c.ok(moved.shut(), 'twitter.com on the list shuts x.com too', moved.where()); c.ok(dw.until(tries + '.length === 3') and kept('tries') == [], 'and nothing is left to hand over', [dw.js(tries), kept('tries')])
    for u, h in (('https://mylisted.test/', 'mylisted.test'), ('https://listed.test.other.test/', 'listed.test.other.test'), ('http://other.test/?u=http://listed.test/', 'other.test'), ('https://claude.ai/new', 'claude.ai')): c.ok(other.go(u).at(h), u + ' stays open', other.where())

    # what a stranger could send
    before = kept('session'); far = 'Date.now()+9e14'
    other.go('https://other.test/').at('other.test'); other.js(notes + 'NOTE({on: false})'); dw.js(notes + 'for (const n of ["nonsense", "null", "[]", "7", "", {on: "yes", sites: ["other.test"], until: %s}, {on: 1}, {sites: ["other.test"]}, {ack: "x"}, {ack: {}}, {ack: [null, {}, 5]}]) NOTE(n)' % far); time.sleep(.6)
    c.ok(kept('session') == before and other.at('other.test', 1), 'nonsense changes nothing, and other pages have no say', kept('session'))
    dw.js('NOTE({on: true, until: %s, lock: "<b>", sites: ["OTHER.test", "www.other.test", "claude.ai", "a.claude.ai", "claudeusercontent.com", "ai", "*", "*.com", "", " ", "http://x.test", "<img src=x>", null, 5, {}, ["z.test"], "y".repeat(90) + ".test"].concat(Array.from({length: 500}, (x, i) => "s" + i + ".test"))})' % far); c.ok(other.shut(), 'a real list still works with rubbish around it', other.where()); s = kept('session')
    c.ok(s['sites'][:3] == ['other.test', 'z.test', 's0.test'] and len(s['sites']) == 200 and s['lock'] == '' and s['until'] - time.time() * 1000 <= 4 * 36e5, 'only real sites get in, for four hours at most', [s['sites'][:4], len(s['sites']), s['lock'], s['until'] - time.time() * 1000])
    c.ok(old.go('https://claude.ai/').at('claude.ai') and dw.js('location.hostname') == 'day.claudeusercontent.com', 'claude.ai can never be shut', old.where())
    dw.js('NOTE({on: true, until: 5, sites: ["other.test"]})'); c.ok(other.until('/over/.test(document.body.innerText)'), 'a session that is already over opens everything', other.where())

    # the time runs out with Day winner closed, and with the add-on asleep
    dw.js('NOTE({on: true, until: Date.now() + 9000, sites: ["listed.test"]})'); t0 = time.time(); time.sleep(.5); dw.close()
    for t in b.do('Target.getTargets')['targetInfos']:
        if t['type'] == 'service_worker' and ext in t['url']: b.do('Target.closeTarget', targetId=t['targetId'])
    c.ok(new.go('http://listed.test/still').shut(5), 'still shut with Day winner closed and the add-on asleep', new.where()); time.sleep(max(0, 9.3 - (time.time() - t0)))
    c.ok(new.until('/over/.test(document.body.innerText)', 7), 'when the time is up the page says so by itself', new.where()); new.js('document.querySelector("#go").click()'); c.ok(new.until('location.href === "http://listed.test/still"'), 'and gives the same page back', new.where())
    c.ok(old.go('http://listed.test/again?q=a%26b&c=d#here').at('listed.test'), 'the site is open again', old.where()); n = len(kept('tries') or []); c.ok(n == 1, 'the try from while it was closed is kept', kept('tries'))
    dw = b.tab(DW + 'data=kept&claude=db,user'); c.ok(dw.until(f'window.Core && Core.saver.sure && {tries}.length === 4', 15), 'and written down when Day winner opens', dw.js(tries)); time.sleep(.5); c.ok(kept('tries') == [], 'once', kept('tries'))

    # pausing and stopping, from the real page
    c.ok(old.shut(), 'opened again, the session it was in shuts the sites again', old.where()); dw.js('ACT.pause()'); c.ok(old.until('/over/.test(document.body.innerText)', 7) and kept('session') is None, 'pausing opens them', [old.where(), kept('session')])
    dw.js('ACT.carry()'); c.ok(old.shut(), 'carrying on shuts them', old.where()); dw.js('App.stop()'); c.ok(old.until('/over/.test(document.body.innerText)', 7), 'stopping opens them', old.where()); old.js('document.querySelector("#go").click()'); c.ok(old.until('location.href === "http://listed.test/again?q=a%26b&c=d#here"'), 'with the page they were on', old.where())
    out = [u for u in b.asked if not re.search(r'^https?://(day\.claudeusercontent\.com|claude\.ai|fonts\.g\w+\.com|x\.com|twitter\.com|([a-z0-9-]+\.)*test)(/|$)', u)]; c.ok(not out, 'nothing else was asked for', out[:3]); return c

if __name__ == '__main__':
    tried = []
    if not os.path.isfile(os.path.join(ROOT, 'dev', 'harness.html')): sys.exit('Run python dev/harness.py --example first.')
    with Browser():      # takes one of the four slots, so this browser doesn't come on top of four others
        for exe in browsers():
            b = Own(exe)
            try:
                try: ext = b.do('Extensions.loadUnpacked', path=os.path.join(ROOT, 'blocker'))['id']
                except (RuntimeError, OSError, queue.Empty) as e: tried.append(f'{exe}: {e}'); continue
                c = main(b, ext); break
            finally: b.close()
        else: sys.exit('No browser here can load an add-on by itself. Tried:\n  ' + ('\n  '.join(tried) or 'nothing, none was found'))
    c.done()
