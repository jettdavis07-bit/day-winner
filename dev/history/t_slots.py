import sys, time; sys.path.insert(0, 'dev'); from cdp import Browser, free_mb
n = sys.argv[1]; t = time.time()
with Browser() as b:
    a = time.time() - t; p = b.page(390, 844, mobile=True, dpr=2); p.open('data=lived&now=2026-12-26T08:10'); p.wait(3)
    q = b.page(1280, 720); q.open('data=user&now=2026-12-26T08:10'); q.wait(2)
    f = 'await new Promise(r=>{let n=0,t=performance.now();(function s(){n++;if(performance.now()-t<1000)requestAnimationFrame(s);else r(n)})()})'
    print(n, 'slot %.1fs' % a, 'fps', p.js(f), q.js(f), 'hidden', p.js('document.hidden'), 'focus', p.js('document.hasFocus()'), 'T', round(p.js('SCENE.state.T'), 2), 'touch', p.js('navigator.maxTouchPoints'), 'errors', p.errors, q.errors, 'free MB', round(free_mb()))
    p.click('[data-a=stuck]'); p.wait(until='UI.sheet==="coach"'); p.wait(0.6); p.shot('slot%sa' % n); q.shot('slot%sb' % n); b.montage('slot' + n, ['slot%sa' % n, 'slot%sb' % n], 0.5)
print(n, 'done %.1fs' % (time.time() - t))
