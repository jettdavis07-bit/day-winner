#!/bin/sh
# Every check, three at a time so none of them starves. Start the shared test browser first: python dev/edge.py
#   sh dev/all.sh                 everything, 10 to 15 minutes
#   sh dev/all.sh t_pop t_ext     only these
# One line per script, plus a line for each failure. A timing check can fail on a busy computer: run it again alone before believing it.
export PYTHONIOENCODING=utf-8
cd "$(dirname "$0")/.." || exit 1
[ -f dev/harness.html ] || python dev/harness.py --example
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
t_days1.py
t_days2.py
t_days3.py
t_pop.py
t_cal.py
t_plan.py
t_lock.py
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
t_read.py 390x844 day
t_read.py 390x844 late
t_read.py 390x844 work
t_read.py 1280x800 day
t_read.py 1280x800 late
t_read.py 1280x800 work
t_read.py 1280x800 skies
t_monkey.py 101
t_monkey.py 102
LIST
fi; } | xargs -P 3 -I{} sh -c 'python dev/{} 2>&1 | grep -v "waiting for a free" | cut -c1-560'
