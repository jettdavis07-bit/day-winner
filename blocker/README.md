# Day winner blocker

A small add-on for Chrome or Edge on a computer. While a Day winner session runs, the sites on your list stay shut, and each time you try one it's counted in Day winner. A web page can't do this by itself.

## Put it in your browser

1. Download this `blocker` folder and keep it somewhere it can stay. The browser reads it from there every time it starts.
2. Open `chrome://extensions` in Chrome, or `edge://extensions` in Edge.
3. Turn on **Developer mode**, press **Load unpacked** and pick the folder.
4. Reload Day winner in that same browser. Under Settings, "What pulls you away" now says the blocker is on.

## What it does

- Sites on the list, and anything under them, are replaced by a "can wait" page until the bell. Tabs that were already open are covered too, and get their page back afterwards. Anything half typed in one of those tabs may be lost.
- Pausing or stopping a session opens the sites again. A soft lock makes stopping take two minutes. A hard lock has no pause or stop.
- A session closed in the middle keeps the sites shut until its time is up, and never longer than 4 hours.

## What it can't do

- It only covers the browser it's in. Not phones, other browsers, apps, the Claude desktop app, or private windows unless you allow it there.
- You can still turn it off on the extensions page. No add-on can stop that, so a hard lock is a promise with a good fence around it.

## What it can see

It checks the address of each page you open against the list, on your computer. It saves only the current session and the tries Day winner hasn't written down yet (which site and when), and sends nothing anywhere else.

## Files

`rules.js` decides what's blocked, `background.js` does the blocking, `page.js` talks to Day winner, `blocked.*` and `popup.*` are what you see. The test is `dev/t_block.py`: it loads this folder into a real browser, with made-up sites. `dev/t_lock.py` checks Day winner’s side.
