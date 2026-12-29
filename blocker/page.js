/* Runs inside Day winner's own frame and carries short notes both ways. The page's side is in app/app.js, under "the blocker".
   Other claude.ai pages load this too. It does nothing there, because none of them send the note it waits for. */
(function () {
  'use strict';
  let met = false;
  const tell = note => document.dispatchEvent(new CustomEvent('daywinner:blocker', { detail: JSON.stringify(note) }));
  const here = () => !!(chrome.runtime && chrome.runtime.id);                 // false once the add-on was updated or removed under an open page
  const pass = tries => { if (met && tries && tries.length) tell({ tries }); };

  document.addEventListener('daywinner:page', async e => {
    let note; try { note = JSON.parse(e.detail); } catch (x) { return; } if (!note || typeof note !== 'object' || !here()) return;
    try {
      if (Array.isArray(note.ack)) return void chrome.runtime.sendMessage({ ack: note.ack.map(String) }).catch(() => {});
      if (typeof note.on !== 'boolean') return;
      chrome.runtime.sendMessage({ on: note.on, until: +note.until || 0, lock: String(note.lock || ''), sites: Array.isArray(note.sites) ? note.sites.map(String) : [] }).catch(() => {});
      if (!met) { met = true; tell({}); pass((await chrome.storage.local.get('tries')).tries); }
    } catch (x) { /* the add-on is going away */ }
  });
  chrome.storage.onChanged.addListener((c, area) => { if (area === 'local' && c.tries) pass(c.tries.newValue); });
  const hello = () => tell({ hello: true });                                  // if the page was here first, this makes it send its note again
  if (document.readyState === 'complete') hello(); else addEventListener('load', hello);
})();
