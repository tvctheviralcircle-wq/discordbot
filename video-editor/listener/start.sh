#!/usr/bin/env bash
# Start the bot's own Discord connection (detached), unless it is already running.
D="${VIDEO_EDITOR_RUNTIME:-$HOME/.tvc-video-editor}"; mkdir -p "$D"
if [ -f "$D/listener.pid" ] && kill -0 "$(cat "$D/listener.pid")" 2>/dev/null; then
  echo "already running (pid $(cat "$D/listener.pid"))"; exit 0; fi
if [ -z "$VIDEO_EDITOR_BOT_TOKEN" ]; then echo "VIDEO_EDITOR_BOT_TOKEN is not set"; exit 2; fi
# The Discord plugin must not log in with this bot's token (it would hold the dot green).
pkill -f 'claude-channel-discord|discord.*/server.ts' 2>/dev/null || true
cd "$(dirname "$0")"
[ -d node_modules/ws ] || npm install --silent --no-audit --no-fund >/dev/null 2>&1
setsid nohup node listener.mjs >>"$D/listener.out" 2>&1 < /dev/null &
echo $! > "$D/listener.pid"; echo "started (pid $!)"
