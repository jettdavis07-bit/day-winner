#!/usr/bin/env bash
# usage: dev/shot.sh <page.html[?query]> <out.png> [width=1440] [height=900] [gpu|soft] [budget_ms=4000] [scale=1]
# Opens a local page in headless Edge and saves a screenshot. Safe to run many at once.
set -e
page="$1"; out="$2"; w="${3:-1440}"; h="${4:-900}"; mode="${5:-gpu}"; budget="${6:-4000}"; scale="${7:-1}"
file="${page%%\?*}"; query=""; case "$page" in *\?*) query="?${page#*\?}";; esac
abs="$(cygpath -m "$(realpath "$file")")"
mkdir -p "$(dirname "$out")"; outabs="$(cygpath -m "$(realpath "$(dirname "$out")")")/$(basename "$out")"
prof="$(mktemp -d)"
if [ "$mode" = soft ]; then g="--use-angle=swiftshader --enable-unsafe-swiftshader"; else g="--use-angle=d3d11 --ignore-gpu-blocklist"; fi
timeout 50 "/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new $g --allow-file-access-from-files --hide-scrollbars --no-first-run --disable-extensions --disable-sync \
  --force-device-scale-factor="$scale" --user-data-dir="$(cygpath -m "$prof")" --window-size="$w,$h" --virtual-time-budget="$budget" --enable-logging=stderr --v=0 \
  --screenshot="$outabs" "file:///$abs$query" 2>&1 | grep -E "CONSOLE|bytes written" | sed -E 's/^\[[^]]*\] ?//' || true
rm -rf "$prof" 2>/dev/null || true
