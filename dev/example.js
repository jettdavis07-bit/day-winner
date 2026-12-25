/* Made-up saved days for the tests (`data=user`): someone who used the earlier version for a while, left a ten-minute timer unanswered
   on Wednesday, has three things still open on Thursday, Friday off, and a big thing on each day after that.
   Your own saved days can stand in for these: see `python dev/harness.py <file>`. That makes dev/fixture.js, which is private and never committed. */
(() => {
  const big = 'ex2', name = 'Intro to marketing: chapter 3, plus any of 1 and 2 I skipped';
  const task = (id, title, o) => Object.assign({ at: '09:30', big: true, done: null, due: '', finish: '', first: '', id, kind: 'make', mins: 90, note: '', place: '', setup: [], slips: 0, title, type: 'mover' }, o);
  const day = (tasks, o) => Object.assign({ blocks: [], checks: {}, closed: null, drills: [], energy: [], fix: null, fun: '', logs: [], off: false, ready: null, rests: [], result: '', review: null, setup: {}, skipped: false, tasks }, o);
  window.FIXTURE = {
    'day-2026-12-24': day([
      task('ex1', 'Renew the library card', { at: '09:00', big: false, finish: 'The new card number is on my screen', first: 'Open the library’s account page', kind: 'admin', mins: 15, note: 'Quick, and the desk closes early this week. Do it first.', type: 'prep' }),
      task(big, name, { due: '2026-12-27T23:59', finish: 'The chapter 3 reading, quiz and worksheet are turned in', first: 'Open the course and see which of 1, 2 and 3 show as turned in', kind: 'study', q: {} }),
      task('ex3', 'Housing form: confirm it went through', { at: '15:00', big: false, finish: 'I can see it was received', first: 'Sign in and open the form’s status', kind: 'admin', mins: 20, note: 'Your checklist shows this ticked. Delete it if it’s done.', type: 'prep' }),
    ]),
    'day-2026-12-25': day([], { off: true, fun: 'A whole day off. Leave it empty.' }),
    'day-2026-12-26': day([task('ex4', 'Cover letter edits', { due: '2026-12-30T23:59', finish: 'Read out loud, and every line I wouldn’t say is fixed', first: 'Open the first draft and read it out loud, top to bottom' })]),
    'day-2026-12-27': day([task('ex5', 'Finish anything left in marketing', { due: '2026-12-27T23:59', finish: 'Chapters 1, 2 and 3 all show as turned in', first: 'Open the course and list what’s still missing', kind: 'study' })]),
    'day-2026-12-28': day([task('ex6', 'Rough draft of the portfolio page', { finish: 'Every project is listed with what I did and when', first: 'Open last year’s version and list what it leaves out' })]),
    'day-2026-12-29': day([task('ex7', 'Final check of the internship application', { due: '2026-12-30T23:59', finish: 'Every section is complete and only the submit step is left', first: 'Open the application and go through it section by section', mins: 60 })]),
    'day-2026-12-30': day([task('ex8', 'Submit the internship application', { due: '2026-12-30T23:59', finish: 'The confirmation is on my screen', first: 'Open the application and read it once more', kind: 'admin', mins: 45, note: 'The references are due a day later.' })]),
    main: {
      loops: [], once: [], parked: [], run: { len: 7, start: '2026-12-23' },
      set: { bed: '23:00', checks: {}, dipA: '13:00', dipB: '15:00', roll: 4, sound: true, spots: ['Kitchen table', 'Library'], style: '', wake: '07:30', wind: '19:00' }, starter: 'offer',
      timer: { day: '2026-12-23', kind: 'ten', lock: '', place: '', run: 1798098224222, rung: true, segs: [], t0: 1798098224222, target: 600000, taskId: big, title: name },
      tool: { doubt: {}, drains: {}, h48: {}, idea: {}, push: {}, research: {}, room: {}, stuck: { v: [], why: '' }, this: {} }, v: 1, wiz: 0,
    },
  };
})();
