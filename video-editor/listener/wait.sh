#!/usr/bin/env bash
# One-shot waiter. Prints queued messages that haven't been handled yet and exits.
# If there are none, it blocks on the queue file (tail -F, no timer, no channel
# reads) until one lands, or prints TIMEOUT after 2 hours.
D="${VIDEO_EDITOR_RUNTIME:-$HOME/.tvc-video-editor}"; Q="$D/queue.jsonl"; C="$D/cursor"
touch "$Q"; cur=$(cat "$C" 2>/dev/null || echo 0); total=$(wc -l < "$Q")
if [ "$total" -gt "$cur" ]; then tail -n +"$((cur+1))" "$Q" | head -n "$((total-cur))"; echo "$total" > "$C"; exit 0; fi
coproc T { exec tail -n0 -F "$Q" 2>/dev/null; }
if read -r -t 7200 line <&"${T[0]}"; then
  kill "$T_PID" 2>/dev/null
  sleep 0.3   # let a burst of messages land together
  total=$(wc -l < "$Q"); tail -n +"$((cur+1))" "$Q" | head -n "$((total-cur))"; echo "$total" > "$C"
else
  kill "$T_PID" 2>/dev/null; echo TIMEOUT
fi
