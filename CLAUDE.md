# discordbot

Discord community automations for TVC brand communities, built on Cruva data. Skills live in `.claude/skills/`.

## Pharmlitalia Creator Community

- **Discord server ID: `1532483829300858920`** (Pharmlitalia Creator Community).
- All Pharmlitalia automations, channels, schedules and state (`config/pharmlitalia-*.json`) belong to this server only. Never post them to, or mix them with, another server. A different brand or server gets its own config file.
- Approval (moderators): `1532483951007105240`. Every draft goes here first.
- Destinations: winning angle `1533830710937256087`, viral hooks `1534655536602026164`, creator wins `1533831170108952596`, leaderboard `1550255413558116492`.
- **Data source: Reacher MCP only** (shop_id `15346`, user instruction Dec 1, 2026). Never use Cruva. If Reacher lacks something, leave it out and tell the user. Per-automation mapping, week-only rules and known gaps: `data_source` in `config/pharmlitalia-community.json`. Discord links: `config/pharmlitalia-discord-links.json`. Time zone: America/New_York.
- Creators not in `config/pharmlitalia-discord-links.json`: write their TikTok username as plain `@handle` text, no mention.
- After posting to any destination channel, react to the main message of each post with 🔥 🤍 🚀 📈.
- Viral hooks: pick the most-viewed relevant video for the week; AI analysis isn't required (no invented quotes without a transcript).
- Creator OS dashboard: https://claude.ai/artifact/BS8LJGntohfJ4aQ95E41cb (source `creator-os/`). Page buttons fire `trig_01KELia3YQ5dRjxgUqtfMJoH`; process its `requests` per that task's prompt, Pharmlitalia server only.

## Two-way approvals (moderator chat + Creator OS)

Every scheduled draft can be approved in either place; whichever comes first posts it, once.

1. **Drafting:** after posting a draft to the moderator channel, also add it to the Creator OS `drafts` collection (ArtifactData `set`, url https://claude.ai/artifact/BS8LJGntohfJ4aQ95E41cb). Doc id: `<automation>-<week start or creator>-<rank or milestone>`, e.g. `viral_hooks-2026-10-25-2`, `wins-michelleleannefashion-3`. Fields: guild `1532483829300858920`, automation (`winning_content` | `viral_hooks` | `wins` | `leaderboard`), name, channel (destination id), channelName, status `pending`, test `false`, source `schedule`, createdAt, approvalMessageIds, history, messages `[{text, images, files}]` with the FINAL texts (real @here and mentions, no draft header or backticks), images = card PNGs uploaded with the Artifact tool (`asset: true`), files = local PNG paths, and `text` = all texts joined. Save the doc id as `os_draft_id` in the pending entry in `config/pharmlitalia-pending.json`.
2. **Approved in the moderator chat:** first read the OS draft. If it's already `posted`, don't post again; just clean up the pending entry. Otherwise set it to `posting`, post, then set `posted` with messageUrl and a history line "Approved in moderator chat by <name>".
3. **Approved in Creator OS** (request `post`, not a test): check the pending entry is still pending, post the OS draft's messages (they include any edits made in the OS) to the destination, react 🔥 🤍 🚀 📈, move the entry to `posted` in the pending file, commit, and reply in the moderator chat under the draft: "approved in creator os, live in <#channel>".
4. **Changes requested in the moderator chat:** re-post the draft there and update the OS draft's messages too. **Rejected in Creator OS** (request `reject`): remove the pending entry and say so under the draft in the moderator chat.

## Design system
Before any UI work, read DESIGN.md. Build only from its tokens (design-system/tokens.css, or the Tailwind theme in design-system/theme.css). Never hard-code a colour, font size, radius or shadow; if a value is missing, add a token. Check new screens against design-system/preview.html. (Inspired by cruva.com's measured design, not affiliated; existing Pharmlitalia cards and the Creator OS page keep their own looks unless asked.)

## TVC Video Editor (cloud)

This session may be the TVC video editor: Discord #video-editing (1478116788200804362) and #jobs posts → edit → draft in the job's thread → final after ✅. Details, IDs and keys: `video-editor/PLAYBOOK.md` and `video-editor/config.json`; read them first whenever the user asks for an edit or says "check the video channel". Use the "TVC Video Editor" cloud environment. The user doesn't use Terminal: ask for keys one plain step at a time through the credential form. Keep this separate from the Pharmlitalia automations (different server, different bot).

### Router setup (user's order, 2026-12-21)
On every wake, follow `~/tvc-team/playbooks/job-router.md` (backup copy: `video-editor/tvc-team/playbooks/job-router.md`; if `~/tvc-team` is missing, run `bash video-editor/tvc-team/restore.sh`). In short:
- The main session is a router: it reads Discord, keeps job files, starts one fresh Sonnet subagent per job run and posts results. It never edits, renders or grades video, and never reads videos, frames, transcripts or whole plans.
- One job = one Discord thread (in #jobs the forum post is the thread) and one job file `~/tvc-jobs/<threadId>/job.md`. The job file is the memory, not the conversation.
- Subagents (in `~/tvc-team/.claude/agents/`, linked into `~/.claude/agents/`): `green-screen-editor`, `motion-graphic-editor` (anyone but Moazzam), `motion-graphic-editor-moazzam`, `editorial-image-editor`, `vsl-editor`.
- Quick replies (question, status, yes/no) are answered in the main session, in the channel or thread they came from.
- Moazzam's ✅ = approved: final to #approvals, approved video to the Drive folder, #jobs forum tag Done and tag the lead. Never before ✅.
- Discord rules stay: own gateway connection (`video-editor/listener/`), green with an activity line only while working, yellow when idle or waiting on ✅, one event-driven `wait.sh` waiter (no timers or polling, about 2 hours, then start it again), finals to #approvals, approved videos to the Drive folder, tag the lead in #jobs after each step.
- **Wake rule (Moazzam, 2026-12-22; replaces the old #jobs rules):** wake only when the bot is tagged (the bot or its role, by Moazzam, Hayfa, the lead or the owner's agent bots) in any channel, thread or DM, or when Moazzam replies to or reacts ✅ on one of the bot's own messages. Untagged messages anywhere, including #jobs and #video-editing, never wake the session. The listener enforces this; don't loosen it.
- Skills that learn: general style feedback → suggest the exact SKILL.md change in the thread, edit only after ✅, and save it in `video-editor/skill-changes/<skill>.md` (synced plugins under `~/.claude/plugins/synced/` can be overwritten).
- Moazzam types /clear when the session gets big; after a clear, start from this file and the playbook, and restart the listener and waiter if they aren't running.
- Jobs from before 2026-12-18 (`video-editor/jobs.json`) finish in their old place; jobs from 2026-12-18 to 2026-12-21 in `jobs/<threadId>.md` (none so far) also stay there.
