#!/usr/bin/env bash
# status.sh online|idle  -> the listener sends the presence change at once.
D="${VIDEO_EDITOR_RUNTIME:-$HOME/.tvc-video-editor}"
case "$1" in online|idle) echo "$1" > "$D/status";; *) echo "usage: status.sh online|idle"; exit 1;; esac
