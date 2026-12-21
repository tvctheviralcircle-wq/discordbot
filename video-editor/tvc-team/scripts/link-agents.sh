#!/usr/bin/env bash
# Links every agent file in ~/tvc-team/.claude/agents/ into ~/.claude/agents/ (where Claude Code loads them).
set -e
SRC="$(cd "$(dirname "$0")/.." && pwd)/.claude/agents"
mkdir -p ~/.claude/agents
for f in "$SRC"/*.md; do ln -sf "$f" ~/.claude/agents/"$(basename "$f")"; echo "linked $(basename "$f")"; done
