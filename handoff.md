# Day winner: handoff

Written December 25, 2026. This is everything needed to pick the project up again, whether that's you or another Claude session.

| | |
|---|---|
| **Live page** | <https://claude.ai/artifact/8QRKRqrhQStJPEJHvqTdCV> (private, only you can open it) |
| **Live version** | `1798224697-795f` |
| **The app** | [`app/`](app/), nine plain files, no build step |
| **On GitHub** | <https://github.com/jettdavis07-bit/day-winner> (private) |
| **Test tools** | [`dev/`](dev/), start with [`dev/README.md`](dev/README.md) |
| **API keys needed** | None |

## What we're building

Day winner is a one-screen page that gets you started on the one thing that matters today, every day. You do one real thing and the sun comes up over a living landscape. If you're stuck, you talk to Ray, the coach. In the evening, things pop up by themselves to close the day and decide tomorrow.

It's for you first. Later it could be for other students who know what they should be doing and haven't started.

![Morning, working, talking to Ray, setting up tomorrow, and the phone view](docs/screens.jpg)

*Made-up tasks. Morning, working, Ray, setting up tomorrow, and the phone view.*

The biggest risk was named at the start: actually opening it every day. So every change gets one test: **does this make tomorrow morning easier or more tempting?** If not, leave it out.

A day in the app:

1. **Morning.** The one thing is already on screen with its first physical move and a single button, "Start 5 minutes".
2. **Working.** The sun rises as the time goes by. After five minutes: "Keep going" or "Stop here, that counts".
3. **Stuck.** One tap opens Ray. Pick what's in the way, type it or say it. Every answer ends in a button.
4. **Done.** The sun comes all the way up and the day is won.
5. **Evening.** A pop-up asks how it went, finds a place for what's left, and picks tomorrow's one thing. About a minute, no typing needed.

## What's done

**The app is live at the same link as before, with your saved days in it.** Opening the page changes nothing you had saved.

- **One screen, no tabs.** The one thing on top, then Today, Ray, Your suns, Coming up and Later. Everything else is a pop-up.
- **A landscape drawn live**, with real light, weather, seasons, moon phase and visitors (a canoe, a deer, a whale). Every date has its own named sky. Six places open up as suns add up: Cabin Lake (0), The Coast (3), Red Mesa (7), High Pines (14), City Water (25), Above the Clouds (40).
- **Ray the coach.** Instant answers for the common walls, then a real answer from Claude that knows today's task, the hour and the due date. Warm, straight or loud. Can listen and read answers out loud.
- **A Ray who knows you.** The first open each day shows your own line (“I’m the type of person who destroys my tasks.”), something you really did, and a quote from Grant Lannin, who taught the productivity course, or from your playbook. Your line fills the sky when you win the day and comes back with every finished task. Ray uses your name and remembers what you tell him. Change your lines, and forget anything he remembers, in Settings.
- **How Ray sounds**: four styles (warm, straight, loud, tough love), five voices and four speeds. Tap one to hear it. Out loud works in Chrome and Edge on a computer, not in Safari, Firefox or the phone apps.
- **Pop-ups that find you**: time's up, break's over, ready to finish the day.
- **Extras**: tell Ray everything on your mind and it sorts it, make a task smaller, park a thought while working, "I drifted", share today's sunrise as a picture, a daily calendar reminder, a copy of all your days you can save and bring back.
- **Projects, steps and links.** Later has a Projects button. A task can belong to a project, have steps to tick off, and carry links.
- **Locks.** Next to the session length, and in Settings. Soft: stopping early takes a two-minute wait. Hard: no pause and no stop until the bell, and finishing early hands the time that's left to the next task. Off unless you choose one. The safe screen always takes it off.
- **A blocker for Chrome and Edge** in [`blocker/`](blocker/). It shuts the sites on your list while a session runs and counts each time you try one. A page can't do that alone, so it has to be put in the browser once: [how](blocker/README.md).
- **Where your time went.** Minutes by project and by task, sites you tried and times you drifted. Open it from Your suns.
- **Walk me through it.** Under "I'm stuck": three short questions, then you start.
- **Today's report.** After you finish the day, or from Settings. It writes the email, you read it, change it and send it from Gmail. The page never sends anything.
- **Works without its extras.** No Claude, no 3D graphics, no connection, no motion: the page still does its job.

**Tested** in a real browser with a pretend claude.ai around it, on phone, tablet and computer sizes: saving and two devices at once, bad connections, evenings and days off, keyboard only, very long titles, words readable against every sky, double taps, a held-down Enter key, random-tapping robots, and a rude browser extension. All of it passes. On a very busy computer a timing check can fail; run it again alone before believing it.

**Checked on the live page**: your real days load, the evening pop-up opens, and Ray answers through the real Claude in about two seconds. The latest update was clicked through there too: pop-ups open and close with a double click, and the page behind them stays still.

**Found on the live page and fixed**: Grammarly put itself inside the pop-up and Ray's answers were drawn where nobody could see them. Pop-ups also jumped back to the top when you pressed something halfway down, and closing the evening pop-up with the X didn't count as "not yet", so it came back. Opening any pop-up slid the page sideways a little. In daylight, the title was dark on dark until the picture arrived. And a quick double tap could press whatever had just appeared under your finger: on "Pause" it ended the session, and on "Carry on" it marked the task finished.

## What's left

**Nobody has checked these yet.** They need a person or a device:

- [ ] Ray's voice, and talking to Ray with the microphone.
- [ ] A real phone. Phone sizes are tested, a phone in a hand isn't.
- [ ] The blocker against the live page. It was tested in a real Chromium with the test copy of the page. The live page's address (`*.claudeusercontent.com`) comes from Claude's documentation, not from trying it.
- [ ] "Open it in Gmail" from the live page.
- [ ] Notifications after "Keep it as an app".
- [ ] The daily reminder on your phone. It goes straight in through Google Calendar: connect Google Calendar in claude.ai, add that Google account on the phone (Settings, Apps, Calendar, Calendar Accounts, Add Account), press "Put it in my calendar", and see that Apple’s Calendar app shows it and alerts.

**Known weak spots:**

- On a first visit the picture takes about 2.5 seconds to appear, and up to 5 when the computer is busy. The words and buttons come first and work right away.
- Chrome shows plain grey where the page goes until claude.ai has loaded it, usually for a second or two. Once the grey also came back for a few seconds in the middle, while the computer was almost out of memory. It hasn't happened since. The page itself never draws it.
- A double click where one is enough can highlight a word, and claude.ai then shows its own "Comment" bubble next to it. The next click clears it.
- The floor of "Above the Clouds" looks a bit like ice, and one or two shoreline visitors read as blobs.

**Next, in this order:**

1. Use it for two weeks. The number that matters is days opened in week two. Four or more means it works.
2. Fix whatever made you skip a day. Don't add features before that.
3. If you want other people on it: pick a public name ("One Sunrise" is the idea, check trademarks first), share the page from claude.ai, and start with 20 students. Go on only if at least 7 of them open it on 4 or more days in week two. That bar is a judgment call, not a published figure.

## Key decisions

| Decision | Why |
|---|---|
| Update the page you had, not a new one | Your link and saved days keep working. Fields saved by the old version are never renamed or dropped. |
| Start with five minutes | Starting is the hard part. A short promise is easier to say yes to, and "Keep going" does the rest. |
| Suns that only add up, no streaks | Seeing a broken streak makes people less likely to go on (about 58% carried on, against 66%, in one experiment). Nothing here resets, turns red or says "missed". Two cloudy days a week are free, and coming back after a gap is the warmest screen. |
| "Showed up" and "won" are separate | Working for even a minute, or finishing anything, earns a sun. Finishing the big thing earns a full one. |
| No coins, badges, leaderboards or fake urgency | Rewards you expect can weaken the wish to do the thing itself. Being told plainly what you did tends to strengthen it. |
| Ray says 45 words at most and ends in a button | Advice you can't act on is another way to put things off. |
| Ray never writes homework and says it's an AI | Trust, and it keeps the work yours. |
| Danger words open a safe screen, not a pep talk | It offers 988 and 911 at once, before any AI answer. |
| The reminder goes straight into the calendar | A page can't wake a phone. Your calendar can. A page can't write to iCloud, but it can write to Google Calendar, which Apple's Calendar app shows. The calendar file is still there for when that can't be reached. |
| Draw the landscape in code | No image files, it changes every day, and it stays sharp on any screen. |
| Plain files, no libraries, no build step | Anyone can open a file, change it and see it. |
| From One Arrow | It has the same bones as the old Day winner (11 tabs, cream paper). Kept: one thing at a time, and walking you through being stuck. Dropped: the tabs. |

The research behind these is in [`dev/research.json`](dev/research.json): 61 findings from five angles (starting, returning, coaching, market, delight), each checked by a second reader. 52 needed a correction and none were thrown out. To read it as text: `python dev/digest.py dev/research.json starting,returning`.

## How to install and run it

### Just use it

Open the [live page](https://claude.ai/artifact/8QRKRqrhQStJPEJHvqTdCV). For every day: open Settings on the page, press "Set a daily reminder", then "Keep it as an app" if it's offered.

### Run it on this computer

You need Python 3. There is nothing to install.

```powershell
python dev/harness.py
```

```powershell
python -m http.server 8123 --bind 127.0.0.1
```

Then open <http://127.0.0.1:8123/dev/harness.html?data=lived&now=2026-12-26T08:10>. That's the real page with made-up days, a pretend Claude and a clock you can set. Nothing you do there touches your real days. More switches are listed in [`dev/README.md`](dev/README.md).

### Run the tests

These work on Windows with Edge, and on Mac and Linux with Chrome, Chromium or Edge. On a Mac, type `python3` instead of `python`. To use another browser, put its full path in `DW_BROWSER`. Leave the first one running in its own window.

```powershell
python dev/edge.py
```

Then one test at a time, for example:

```powershell
python dev/t_pop.py
```

In Git Bash, `sh dev/all.sh` runs all of them, three at a time, in 10 to 15 minutes. Each test prints one line, and says exactly what failed. The failed ones are listed again at the end. If one says it was stopped, run that one alone.

GitHub runs all of them on Linux for every pull request ([`tests.yml`](.github/workflows/tests.yml)). There is no graphics card there, so the moving scenery is drawn with fewer pixels to keep the page at normal speed. How the scenery looks in full still needs a look on a real computer.

### Change the live page

1. Edit files in `app/`, run `python dev/harness.py`, look at it, run the tests.
2. Ask Claude: "Update my Day winner artifact from the app folder." It needs the artifact's id, `3bf5104c-3c3a-4765-88e5-d67469117c5a`, and the version that's live at that moment.
   The page's capabilities must include `mcp: {servers: [{server: "Google Calendar", tools: ["create_event", "delete_event"]}]}` next to the ones it has. Declare that first, then publish.
3. Reload the page.
4. Save it to GitHub: `git add -A`, then `git commit -m "What changed"`, then `git push`.

To go back, open the page's version history on claude.ai. The version before this rebuild is `1798099630-2f47`.

## How the agent swarm is set up

**Status: ready, never launched.** You stopped it before it started, so no agent has written any code. There are no agent branches, no worktrees and nothing unmerged. The app was built in one session. The only agents that ran were seven research helpers, and their results are in `dev/research.json`.

It uses folder copies instead of git branches, because sixteen agents editing the same nine files would mostly be fighting conflicts:

| Piece | What it does |
|---|---|
| [`dev/README.md`](dev/README.md) | The handbook every agent reads first: the goal, the rules, the look, how to test |
| [`dev/copies.py`](dev/copies.py) | Gives each agent its own full copy in `swarm/<area>`, all from one starting point, `swarm/_base` |
| [`dev/edge.py`](dev/edge.py) | One shared test browser, so sixteen agents don't open sixteen |
| [`dev/cdp.py`](dev/cdp.py) | Drives that browser. Four tests at a time, the rest wait their turn |
| [`dev/merge.py`](dev/merge.py) | Merges an agent's copy back into `app/` word by word and lists real conflicts |

The sixteen areas: `opening`, `scenery`, `saving`, `focus`, `evening`, `coach`, `phone`, `wide`, `access` (accessibility), `extras`, `week`, `stranger` (a first-time visitor), `safety`, `sound`, `monkey` (random tapping), `words`.

To launch it:

1. Start the test browser: `python dev/edge.py`
2. Make fresh copies: `python dev/copies.py _base opening scenery saving` and so on. It refuses to overwrite, so delete an old `swarm/` folder first.
3. Tell Claude to run one agent per area. Each one reads the handbook, works only in its own copy, and reports what it fixed and how it proved it.
4. Bring each one back: `python dev/merge.py swarm/_base swarm/opening`
5. Run all the tests, look at the page, then update it.

On this computer, start with two or three agents. It had about 1 GB of memory free while this was built, and tests started failing for lack of time well before sixteen.

## Environment variables and API keys

**None are needed.** There are no keys in the code, and none to set.

- Ray's longer answers use the Claude account of whoever has the page open. claude.ai handles that, so there is no key.
- Saving uses the page's own private storage on claude.ai.
- `PYTHONIOENCODING` is the only variable anything sets: `dev/all.sh` sets it to `utf-8` so test output prints properly on Windows. `DW_BROWSER` is optional, and chooses the test browser. Neither is secret.
- Pushing to GitHub needs you to be signed in to GitHub. That sign-in stays with Git on your computer, never in this folder.

## What's not in this repo, and why

| Left out | Why |
|---|---|
| `dev/fixture.js` | A copy of your real saved days, used for testing. Private. The tests use made-up days from [`dev/example.js`](dev/example.js) instead. |
| `dev/shots/`, `dev/scratch/` | Test pictures, many showing your real tasks, and throwaway files. The tools make new ones. |
| `swarm/` | Seventeen untouched copies of an older version of the app. No agent ever worked in them. |
| `dev/harness.html` | Made by `python dev/harness.py`. |

`dev/history/` holds the one-off scripts from the first build. They're only there for the record.
