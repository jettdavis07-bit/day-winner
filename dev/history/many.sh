#!/usr/bin/env bash
# usage: dev/many.sh <list file: name|query|w|h|budget>  -- several pictures at once, 4 at a time
i=0
while IFS='|' read -r name q w h b; do [ -z "$name" ] && continue
  ( bash dev/shot.sh "dev/harness.html?sync=1&$q" "dev/shots/$name.png" "$w" "$h" gpu "${b:-7000}" 2>&1 | grep -v ProtocolLaunch | grep -v "bytes written" | grep -v AudioContext | sed "s/^/[$name] /" ) &
  i=$((i+1)); if [ $((i%5)) = 0 ]; then wait; fi
done < "$1"; wait; echo done
