#!/usr/bin/env bash
# status.sh online "Editing the coaching teaser"  -> green + custom status line
# status.sh idle                                   -> yellow, line cleared
# The listener sends the change at once; a line left on clears itself after 2 h.
D="${VIDEO_EDITOR_RUNTIME:-$HOME/.tvc-video-editor}"
case "$1" in
  online) printf 'online\n%s\n' "${2:-}" > "$D/status.tmp" && mv "$D/status.tmp" "$D/status";;
  idle)   echo idle > "$D/status.tmp" && mv "$D/status.tmp" "$D/status";;
  *) echo 'usage: status.sh online ["what I am doing"] | idle'; exit 1;;
esac
