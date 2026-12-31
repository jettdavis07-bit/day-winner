#!/bin/sh
# Every check, three at a time so none of them starves. Start the shared test browser first: python dev/edge.py
#   sh dev/all.sh                 everything, 20 to 30 minutes
#   sh dev/all.sh t_pop t_ext     only these
# One line per script, plus a line for each failure, and the failed scripts again at the end. Exits with 1 if anything failed.
#   JOBS=2 sh dev/all.sh          two at a time, for a small computer
#   SHARD=2/5 sh dev/all.sh       one fifth, split by how long each check took on CI
# A timing check can fail on a busy computer: run it again alone before believing it.
# When a check is added to LIST, put it on a shard below so CI still runs it.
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
t_safe1.py a 0/2
t_safe1.py a 1/2
t_safe1.py b 0/4
t_safe1.py b 1/4
t_safe1.py b 2/4
t_safe1.py b 3/4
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
t_found2.py a
t_found2.py b
t_found2.py c
t_join1.py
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
fi; } > "$OUT/all" || exit 1
# Five shards, balanced from the linux job timings in Actions run 52625725505.
# SHARD=n/5 keeps only that shard. A check missing from this table fails CI so it cannot be skipped.
if [ $# -eq 0 ] && [ -n "${SHARD:-}" ]; then
  want=${SHARD%/*}; total=${SHARD#*/}
  case "$want$total" in *[!0-9]*|'') echo "SHARD must look like 2/5"; exit 1;; esac
  [ "$want" -ge 1 ] && [ "$want" -le "$total" ] || { echo "SHARD must look like 2/5"; exit 1; }
  cat <<'SHARDS' > "$OUT/shards"
1 t_safe1.py b 0/4
2 t_safe1.py b 1/4
3 t_safe1.py b 2/4
4 t_safe1.py b 3/4
1 t_read.py 1280x800 skies2
1 t_night3.py
1 t_ray.py
1 t_night1.py
1 t_kbd.py hero
1 t_words.py
1 t_double.py 390x844 .36
1 t_early.py
1 t_read.py 390x844 late
1 t_kept1.py
1 t_two2.py
1 t_save2.py
1 t_read.py 390x844 day
1 t_calm2.py
1 t_focus2.py
1 t_coach1.py
1 t_first.py 1280x631
2 t_read.py 1280x800 work
2 t_back2.py
2 t_loop3.py
2 t_safe4.py
2 t_focus4.py
2 t_monkey.py 101
2 t_fit.py 1280x800
2 t_loop1.py
2 t_long.py
2 t_double.py 1280x631 .08
2 t_lock.py
2 t_contrast.py day
2 t_days2.py
2 t_scroll.py 1280x631
2 t_save3.py
2 t_stray.py
2 t_two1.py
2 t_kept2.py
2 t_undo.py
3 t_read.py 1280x800 skies
3 t_loop2.py
3 t_pop.py
3 t_press.py 390x844
3 t_double.py 1280x631 .22
3 t_dates.py
3 t_read.py 390x844 work
3 t_monkey.py 102
3 t_double.py 390x844 .22
3 t_plan.py
3 t_even1.py
3 t_save1.py
3 t_ext.py
3 t_safe2.py
3 t_targets.py 1280x800
3 t_calm.py
3 t_night2.py
3 t_coach3.py
3 t_save4.py
3 t_danger.py
4 t_cal.py
4 t_morning2.py
4 t_read.py 1280x800 late
4 t_coach2.py
4 t_short.py 667x375 1280x500
4 t_short.py 844x390 640x360
4 t_loop4.py
4 t_safe3.py
4 t_fit.py 390x844
4 t_night4.py
4 t_double.py 390x844 .08
4 t_morning.py
4 t_days3.py
4 t_older.py
4 t_found.py d
4 t_block.py
4 t_talk.py
4 t_jump.py 1280x631
4 t_back3.py
5 t_safe1.py a 0/2
2 t_safe1.py a 1/2
5 t_morning3.py
5 t_read.py 1280x800 day
5 t_short.py 640x400 1024x540
5 t_safe5.py
5 t_won.py
5 t_ring.py
5 t_even2.py
5 t_days1.py
5 t_found.py a
5 t_found.py b
5 t_found.py e
5 t_back1.py
5 t_projects.py
5 t_targets.py 390x844
5 t_focus.py
5 t_found.py c
5 t_focus3.py
5 t_tints.py
1 t_heads.py
2 t_toast.py 1280x800
3 t_toast.py 390x844
4 t_places.py 390x844
5 t_places.py 1280x800
1 t_found2.py a
3 t_found2.py b
4 t_found2.py c
2 t_join1.py
SHARDS
  [ "$total" -eq 5 ] || { echo "this tree is split into 5 shards"; exit 1; }
  awk '{ $1=""; sub(/^ /,""); print }' "$OUT/shards" | sort > "$OUT/mapped"
  sort "$OUT/all" > "$OUT/listed"
  if ! cmp -s "$OUT/mapped" "$OUT/listed"; then
    echo 'shard table and LIST do not match:'
    comm -3 "$OUT/mapped" "$OUT/listed" | sed 's/^/  /'
    exit 1
  fi
  awk -v want="$want" '$1==want { $1=""; sub(/^ /,""); print }' "$OUT/shards" > "$OUT/keep"
  grep -Fxf "$OUT/keep" "$OUT/all" > "$OUT/run" || exit 1
else
  [ $# -eq 0 ] || [ -z "${SHARD:-}" ] || { echo 'SHARD is for the full list, not named checks'; exit 1; }
  cp "$OUT/all" "$OUT/run"
fi
xargs -P "${JOBS:-3}" -I{} sh -c '
  # the script goes in as $1, because a Mac only fills in short arguments
  f=$(mktemp "$OUT/run.XXXXXX"); "$PY" dev/$1 >"$f" 2>&1; code=$?
  grep -v "waiting for a free" "$f" | cut -c1-560
  [ $code -eq 0 ] || { echo "  FAILED $1 (exit $code)"; echo "$1" >> "$OUT/failed"; }' _ {} < "$OUT/run" || echo 'the runner itself, so some tests may not have run' >> "$OUT/failed"
if [ -s "$OUT/failed" ]; then echo; echo "$(wc -l < "$OUT/failed" | tr -d ' ') failed:"; sort "$OUT/failed" | sed 's/^/  /'; exit 1; fi
echo; echo 'All passed.'
