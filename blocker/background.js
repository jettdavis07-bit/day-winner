/* Keeps the session, sends blocked tabs to blocked.html, and remembers each try until Day winner has written it down. */
'use strict';
importScripts('rules.js');
const local = chrome.storage.local, KEEP = 200;

/** One change at a time, so two tabs opened together don't overwrite each other's count. */
let line = Promise.resolve();
const inTurn = job => (line = line.then(job, job));

const pageFor = (url, site) => chrome.runtime.getURL('blocked.html') + '#' + new URLSearchParams({ site, url });
const shut = (tabId, url, site) => chrome.tabs.update(tabId, { url: pageFor(url, site) }).catch(() => {});      // the tab may be gone already

const last = new Map();                                                       // an address and where it forwards to are one try
async function look({ tabId, frameId, url }) {
  if (frameId !== 0 || !/^https?:/.test(url)) return;
  const { session } = await local.get('session'), now = Date.now(), site = Rules.siteOf(url, session, now); if (!site) return;
  shut(tabId, url, site);
  const key = tabId + '|' + site, was = last.get(key) || 0; last.set(key, now); if (now - was < 3000) return;
  await inTurn(async () => { const { tries = [] } = await local.get('tries'); await local.set({ tries: tries.concat({ id: crypto.randomUUID(), t: now, site }).slice(-KEEP) }); });
}
chrome.webNavigation.onBeforeNavigate.addListener(look);
chrome.webNavigation.onCommitted.addListener(look);                           // a short link or an old address that forwarded to a blocked site

/** Tabs that were open already close their doors too, without counting as a try. */
async function sweep(session) {
  for (const tab of await chrome.tabs.query({})) { const site = tab.url && Rules.siteOf(tab.url, session, Date.now()); if (site) shut(tab.id, tab.url, site); }
}

chrome.runtime.onMessage.addListener((note, from) => {
  if (from.id !== chrome.runtime.id || !note) return;
  if (note.ack) return void inTurn(async () => { const { tries = [] } = await local.get('tries'); await local.set({ tries: tries.filter(x => !note.ack.includes(x.id)) }); });
  inTurn(async () => { const session = Rules.clean(note, Date.now()); await local.set({ session }); if (session) await sweep(session); });
});
