"""Makes docs/screens.jpg, the picture in handoff.md. Made-up days only. Run `python dev/harness.py --example` first.   python dev/pictures.py"""
import base64, os, sys, time
sys.path.insert(0, 'dev'); from cdp import Browser, SHOTS, ROOT

QUIET = '!document.body.classList.contains("moment")'
with Browser() as b:
    p = b.page(1280, 760)
    p.open('data=lived&now=2026-12-26T08:10', settle=2.6); p.shot('doc_morning')
    p.click('.b.main'); p.wait(1.4); p.js('SKIP(190000)'); p.wait(2.2); p.shot('doc_focus')
    p.click('[data-a=stuck]'); p.wait(.6); p.click('#sheet [data-a=wall][data-x=big]'); p.wait(until='document.querySelectorAll("#talk .msg.ray:not(.live)").length>=2'); p.wait(.8); p.shot('doc_coach')
    p.open('data=lived&now=2026-12-26T21:20&e=1', settle=2.2); p.js('UI.close(true); ACT.finish()'); p.wait(.4); p.js('ACT.fnextstep()'); p.wait(.8); p.shot('doc_evening'); p.close()
    m = b.page(390, 844, mobile=True); m.open('data=lived&now=2026-12-27T08:20', settle=2.6); m.shot('doc_phone'); m.close()

    img = lambda n: 'file:///' + os.path.join(SHOTS, 'doc_%s.png' % n).replace('\\', '/') + '?%d' % time.time()
    html = '''<body style="margin:0;background:#0d2630;padding:18px;display:grid;grid-template-columns:640px 640px 351px;gap:18px;width:max-content">
      %s<img src="%s" style="width:351px;height:778px;object-fit:cover;object-position:top;border-radius:14px;grid-column:3;grid-row:1/3"></body>''' % (
        ''.join('<img src="%s" style="width:640px;height:380px;border-radius:14px">' % img(n) for n in ('morning', 'focus', 'coach', 'evening')), img('phone'))
    f = os.path.join(SHOTS, '_doc.html'); open(f, 'w', encoding='utf-8').write(html)
    q = b.page(1703, 814); q.do('Page.navigate', url='file:///' + f.replace('\\', '/')); q.wait(until='document.images.length===5 && [...document.images].every(i=>i.complete)'); q.wait(.4)
    w, h = q.js('[document.body.scrollWidth, document.body.scrollHeight]'); q.size(int(w), int(h)); q.wait(.3)
    os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True); out = os.path.join(ROOT, 'docs', 'screens.jpg')
    open(out, 'wb').write(base64.b64decode(q.do('Page.captureScreenshot', format='jpeg', quality=84)['data'])); print(out, os.path.getsize(out) // 1024, 'KB', w, h)
