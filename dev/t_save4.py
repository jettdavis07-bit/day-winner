from t_lib import *
Q = 'now=2026-12-26T08:10'
c = Check('storage full')
with Browser() as b:
    # full: offers a copy. one bad document does not block the rest
    r = b.page(390, 844, mobile=True); r.open('data=lived&' + Q, settle=1); r.js('MOCK.fail="quota_exceeded"; Core.park("x"); Core.save()'); r.wait(1); r.settle('/no room/.test(document.querySelector("#notice").innerText)'); c.ok('no room' in (r.text('#notice') or ''), 'says there is no room', r.text('#notice')); r.click('#notice [data-a=backup]'); r.wait(.4); c.ok(r.js('MOCK.files.length') == 1 and json.loads(r.js('MOCK.files[0].data'))['app'] == 'day-winner', 'saves a copy'); c.page(r, 'full'); r.close()
c.done()
