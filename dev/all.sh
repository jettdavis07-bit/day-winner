#!/bin/sh
# Every check, three at a time so none of them starves. Start the shared test browser first: python dev/edge.py
#   sh dev/all.sh                 everything, 20 to 30 minutes
#   sh dev/all.sh t_pop t_ext     only these
# One line per script, plus a line for each failure, and the failed scripts again at the end. Exits with 1 if anything failed.
#   JOBS=2 sh dev/all.sh          two at a time, for a small computer
# A timing check can fail on a busy computer: run it again alone before believing it.
export PYTHONIOENCODING=utf-8
PY=$(command -v python || command -v python3) || { echo 'Python 3 is not installed'; exit 1; }; export PY
cd "$(dirname "$0")/.." || exit 1
[ -f dev/harness.html ] || "$PY" dev/harness.py --example || exit 1
OUT=$(mktemp -d) || exit 1; export OUT; trap 'rm -rf "$OUT"' EXIT
{ if [ $# -gt 0 ]; then printf '%s.py\n' "$@"; else cat <<'LIST'
t_save1.py
t_save2.py
t_save3.py
t_save4.py
t_undo.py
t_focus.py
t_focus2.py
t_focus3.py
t_stray.py
t_even1.py
t_even2.py
t_coach1.py
t_coach2.py
t_coach3.py
t_ray.py
t_talk.py
t_words.py
t_danger.py
t_safe1.py a
t_safe1.py b
t_safe2.py
t_safe3.py
t_safe4.py
t_safe5.py
t_morning.py
t_morning2.py
t_morning3.py
t_early.py
t_night1.py
t_night2.py
t_night3.py
t_night4.py
t_won.py
t_loop1.py
t_loop2.py
t_loop3.py
t_loop4.py
t_found.py a
t_found.py b
t_found.py c
t_found.py d
t_found.py e
t_two1.py
t_two2.py
t_kept1.py
t_kept2.py
t_back1.py
t_back2.py
t_back3.py
t_older.py
t_projects.py
t_dates.py
t_days1.py
t_days2.py
t_days3.py
t_pop.py
t_cal.py
t_plan.py
t_lock.py
t_block.py
t_scroll.py 1280x631
t_jump.py 1280x631
t_ext.py
t_double.py 390x844 .08
t_double.py 390x844 .22
t_double.py 390x844 .36
t_double.py 1280x631 .08
t_double.py 1280x631 .22
t_press.py 390x844
t_first.py 1280x631
t_fit.py 390x844
t_fit.py 1280x800
t_calm.py
t_calm2.py
t_long.py
t_targets.py 390x844
t_targets.py 1280x800
t_short.py 844x390 640x360
t_short.py 667x375 1280x500
t_short.py 640x400 1024x540
t_focus4.py
t_contrast.py day
t_ring.py
t_tints.py
t_kbd.py hero
t_read.py 390x844 day
t_read.py 390x844 late
t_read.py 390x844 work
t_read.py 1280x800 day
t_read.py 1280x800 late
t_read.py 1280x800 work
t_read.py 1280x800 skies
t_read.py 1280x800 skies2
t_places.py 390x844
t_places.py 1280x800
t_heads.py
t_toast.py 390x844
t_toast.py 1280x800
t_monkey.py 101
t_monkey.py 102
LIST
fi; } | xargs -P "${JOBS:-3}" -I{} sh -c '
  # the script goes in as $1, because a Mac only fills in short arguments
  f=$(mktemp "$OUT/run.XXXXXX"); "$PY" dev/$1 >"$f" 2>&1; code=$?
  grep -v "waiting for a free" "$f" | cut -c1-560
  [ $code -eq 0 ] || { echo "  FAILED $1 (exit $code)"; echo "$1" >> "$OUT/failed"; }' _ {} || echo 'the runner itself, so some tests may not have run' >> "$OUT/failed"
if [ -s "$OUT/failed" ]; then echo; echo "$(wc -l < "$OUT/failed" | tr -d ' ') failed:"; sort "$OUT/failed" | sed 's/^/  /'; exit 1; fi
echo; echo 'All passed.'
