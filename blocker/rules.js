/* What counts as blocked. No browser calls in here, so it can be tested on its own. */
(function (root) {
  'use strict';
  const HOUR = 36e5, LONGEST = 4 * HOUR;                                       // a mix-up can never keep a site shut longer than this
  const NEVER = /(^|\.)(claude\.ai|claudeusercontent\.com)$/;                  // Day winner lives here
  const SITE = /^[a-z0-9-]+(\.[a-z0-9-]+)+$/;
  const MOVED = { 'twitter.com': 'x.com' };                                    // listed under its old name, shut under the new one too

  /** The note from the page, checked. Null means nothing is blocked. */
  function clean(note, now) {
    if (!note || note.on !== true || !(note.until > now) || !Array.isArray(note.sites)) return null;
    const asked = [...new Set(note.sites.filter(s => typeof s === 'string').map(s => s.toLowerCase().replace(/^www\./, '')).filter(s => s.length <= 80 && SITE.test(s) && !NEVER.test(s)))].slice(0, 200), sites = [...new Set(asked.flatMap(s => MOVED[s] ? [s, MOVED[s]] : [s]))];      // counted before the new names go in, so none of theirs is pushed out
    return sites.length ? { until: Math.min(note.until, now + LONGEST), lock: /^(soft|hard)$/.test(note.lock) ? note.lock : '', sites } : null;
  }
  /** The listed site an address belongs to, or ''. "x.com" covers "www.x.com" but not "netflix.com". */
  function siteOf(url, session, now) {
    if (!session || !(session.until > now)) return '';
    let u; try { u = new URL(url); } catch (e) { return ''; } if (!/^https?:$/.test(u.protocol)) return '';
    const host = u.hostname.toLowerCase().replace(/\.$/, ''); return session.sites.find(s => host === s || host.endsWith('.' + s)) || '';
  }
  root.Rules = { clean, siteOf, LONGEST };
})(typeof self !== 'undefined' ? self : globalThis);
