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

### Dispatcher rules (user's order, 2026-12-18)
1. **Main session = dispatcher only.** It reads Discord, keeps job files, starts subagents and posts results. It never edits, renders or grades video itself.
2. **One subagent per editing style** in `.claude/agents/` (model sonnet, each loads its one skill only): `tvc-vsl-editor` (VSL, 16:9), `tvc-motion-graphic-editor` (Motion Graphic), `tvc-green-screen-editor` (Green Screen), `tvc-editorial-editor` (Editorial). A newly installed editing skill gets its own agent file the same way.
3. **One job = one thread.** A new request in #video-editing → open a public thread on that message named `STYLE: short job name` (`discord.py thread MSG_ID "..."`) and reply there with what is starting. Style unclear → ask in the thread before starting. All later talk about the job happens in that thread (`DISCORD_CHANNEL=<thread id> python3 video-editor/discord.py ...`).
4. **One job file per thread:** `jobs/<THREAD_ID>.md` (template in `jobs/README.md`): style, source files, drafts with links, every piece of feedback with its date. When a message lands in a thread, open only that thread's job file.
5. **Every round** (first draft or revision) runs in a **fresh subagent of that style** (Agent tool, subagent_type = the style's agent), briefed with the job file path, what the round is, a scratchpad work folder and the output path. Then the dispatcher posts the draft .mp4 in the thread (attach it when it is under the server limit, `discord.py upload-limit`, 10 MB now; otherwise upload to R2 with `r2_upload.sh` and post the direct .mp4 link, which plays inside Discord) and adds it to the job file. Questions from the subagent go to the thread, one at a time.
6. **The user's ✅ in the thread = approved** (a ✅ message or a ✅ reaction from moazzam.golra; the listener queues reactions as `kind: "reaction"`). Then: post the final in #approvals (1581380562978086955), upload it to the Drive folder "Claude Edits - JBB/TVC", mark the job `done` in its file, commit, and archive the thread (`discord.py archive`; a #jobs post opened by someone else can't be archived without Manage Threads, so say so instead). If any of these steps can't be done, say which in the thread. Never post or upload a final before ✅.
7. **Skills that learn.** Feedback that is about the style in general (not just this video) → suggest the exact change to that skill's SKILL.md in the thread (quote the old and new lines) and log it in the job file. Edit the skill only after the user's ✅ on that suggestion. The skills are synced plugins under `~/.claude/plugins/synced/` that a sync can overwrite, so every approved change is also saved in `video-editor/skill-changes/<skill>.md` and re-applied after a restart; tell the user to publish it to the plugin too.
8. **Discord rules stay:** the bot's own gateway connection (`video-editor/listener/`), yellow (idle) when not working, an activity line while working (`status.sh online "<step>"`, `status.sh idle` when done), listen-only (one `wait.sh` waiter, no polling or crons). In #jobs the bot wakes only when the lead bot (1563326253874942032) or moazzam.golra tags it; a #jobs post counts as a thread and uses the same job-file and subagent flow.
9. Jobs from before 2026-12-18 (`video-editor/jobs.json`) stay in that file and finish in their old place.
