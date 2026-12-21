#!/usr/bin/env bash
# Rebuilds ~/tvc-team (agents, playbook, scripts) from this repo copy and links the agents into ~/.claude/agents/.
# Run after a container rebuild. Existing files in ~/tvc-team are kept unless you pass --force.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p ~/tvc-team ~/tvc-jobs
if [ "$1" = "--force" ]; then cp -r "$HERE"/.claude "$HERE"/playbooks "$HERE"/scripts ~/tvc-team/
else cp -rn "$HERE"/.claude "$HERE"/playbooks "$HERE"/scripts ~/tvc-team/; fi
bash ~/tvc-team/scripts/link-agents.sh
