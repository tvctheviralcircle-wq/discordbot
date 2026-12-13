#!/usr/bin/env bash
D="${VIDEO_EDITOR_RUNTIME:-$HOME/.tvc-video-editor}"
[ -f "$D/listener.pid" ] && kill "$(cat "$D/listener.pid")" 2>/dev/null && echo stopped || echo "not running"
rm -f "$D/listener.pid"
