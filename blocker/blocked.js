/* What a blocked tab shows instead. When the session ends it offers the page back, so no tab is lost. */
'use strict';
const q = new URLSearchParams(location.hash.slice(1)), url = q.get('url') || '', site = q.get('site') || 'This site', $ = id => document.getElementById(id);
const safe = /^https?:\/\//i.test(url); let open = null;
async function draw() {
  const { session } = await chrome.storage.local.get('session'), now = Date.now(), shut = !!Rules.siteOf(url, session, now); if (shut === open && !shut) return; open = shut;
  $('head').textContent = shut ? site + ' can wait' : 'Session’s over';
  $('say').textContent = shut ? 'It opens again at ' + new Date(session.until).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }) + '. Day winner has your next move.' : site + ' is open again, if you still want it.';
  $('go').textContent = shut ? 'Close this tab' : 'Open ' + site; $('go').hidden = !shut && !safe;
}
$('go').addEventListener('click', async () => { if (open) { const t = await chrome.tabs.getCurrent(); if (t) chrome.tabs.remove(t.id); } else if (safe) location.replace(url); });
chrome.storage.onChanged.addListener(draw); setInterval(draw, 5000); draw();
