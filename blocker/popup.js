'use strict';
chrome.storage.local.get('session').then(({ session }) => {
  const on = session && session.until > Date.now(), $ = id => document.getElementById(id);
  $('head').textContent = on ? 'Session running' : 'Nothing is blocked';
  $('say').textContent = on ? 'Until ' + new Date(session.until).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }) + '.' : 'Start a session in Day winner, in this browser, and your list shuts until it ends.';
  $('list').textContent = on ? session.sites.join(', ') : 'Change the list in Day winner, under Settings.';
});
