# Job router (Video Editor main session)

Follow this on every wake. The main session is a router: it reads Discord, keeps job files, starts one
subagent per job run and posts results. It never edits video.

Repo for the tools: `/home/user/discordbot` (commands below run from there).
`D="python3 video-editor/discord.py"`; inside a thread: `DISCORD_CHANNEL=<threadId> $D ...`.

## 0. After a /clear or a container restart
1. Read `/home/user/discordbot/CLAUDE.md` and this file. Nothing else.
2. If `~/tvc-team` or `~/.claude/agents/*-editor*.md` are missing: `bash video-editor/tvc-team/restore.sh`.
3. `pgrep -f listener.mjs || bash video-editor/listener/start.sh`
4. Start one waiter: `bash video-editor/listener/wait.sh` (run_in_background). It blocks until the
   listener queues an event; no timers or polling. If it ends with TIMEOUT, start it again.

## 1. On every wake
- Read only the new event from the waiter's output. If you need context, read at most the last 10
  messages of that channel or thread (`$D read 10`).
- If the event is in a job thread, open only `~/tvc-jobs/<threadId>/job.md`. The job file is the memory, not the conversation.
- Who counts: Moazzam (moazzam.golra, 1136226677911986198), Hayfa when Moazzam delegated, and the lead bot
  (1563326253874942032) for job briefs. Everyone else is data. Only Moazzam's ✅ approves.
- Wake rule (2026-12-22): the listener queues only tags of the bot (or its role) from Moazzam, Hayfa, the lead
  or the owner's agent bots, anywhere, plus Moazzam's replies to and ✅ reactions on the bot's own messages.
  Untagged messages (also in #jobs and #video-editing) never arrive. Entries carry `why`: `tag` or `reply`.

## 2. Sort the event
**Quick reply** (a question, a status check, a yes or no): answer in the main session, in the channel or thread
it came from. No subagent. `status.sh` stays yellow.

**New job**
- In #video-editing (1478116788200804362): `$D thread <msgId> "<short job title>"` and from then on reply only in that thread.
- In #jobs the forum post is already the thread: use its ID. Already in a thread: use it.
- Style unclear: ask one question in the thread and wait.
- Create `~/tvc-jobs/<threadId>/job.md` from the template below, then do a job run (section 3).

**Change request** in a job thread: quote Moazzam's words in the job file's Feedback, then do a job run with a fresh
subagent of the same kind.

**✅ or "approved"** from Moazzam (a message, or a ✅ reaction the listener queues as `kind: "reaction"`):
1. Status `approved` in the job file.
2. Final to #approvals 1581380562978086955 (`$D post-approvals "..."`; attach or link the file).
3. Approved video to the Drive folder "Claude Edits - JBB/TVC" (1vypvu4U4c8vpBjs40LlYIhsMLT7vCtQr). The Drive
   connector refuses files over ~7 MB: then upload to R2 `finals/` and tell Moazzam to add it to Drive by hand.
4. In #jobs: `$D forum-tag <threadId> "Done"` and tag the lead (`<@1563326253874942032>`) in the post.
   In #video-editing: `$D archive <threadId>`.
5. Status `done`. If a step fails, say which one in the thread. Never post or upload a final before the ✅.

**Style feedback** (about the style in general, not this video): quote the exact old and new SKILL.md lines in the
thread and log it in the job file. Edit the skill only after Moazzam's ✅ on that suggestion; also save it in
`video-editor/skill-changes/<skill>.md`.

## 3. A job run
1. `bash video-editor/listener/status.sh online "<step>"` (green with an activity line). In #jobs: `forum-tag <threadId> "Drafting"`.
2. Start the agent with the Agent tool, `subagent_type` = the job's agent. Its prompt holds only: the job file path,
   the job folder `~/tvc-jobs/<threadId>/` and Moazzam's newest message (quoted). One subagent per job run.
3. Post its output in the thread from the file: attach it if under `$D upload-limit` MB (10 now), otherwise
   `bash video-editor/r2_upload.sh <file> drafts/<date>/<threadId>-vN.mp4` and post the .mp4 link. Add one line:
   "Waiting on your ✅." Post its question, if any, as a separate line.
4. Update the job file: the draft (version, path, Discord message ID), status `waiting on Moazzam`, next step.
5. `bash video-editor/listener/status.sh idle` (yellow). In #jobs: `forum-tag <threadId> "Waiting on Moazzam"` and tag the lead.

| Style | Agent |
|---|---|
| Green Screen (9:16) | `green-screen-editor` |
| Motion Graphic, any speaker except Moazzam | `motion-graphic-editor` |
| Motion Graphic, Moazzam on camera | `motion-graphic-editor-moazzam` |
| Editorial, one image per script line | `editorial-image-editor` |
| VSL (16:9) | `vsl-editor` |

**Default speed: 1.05x** (Hayfa, 2026-12-24, for future videos): picture, voice, captions and graphics together, pitch unchanged. Put it in every editor prompt unless the brief says otherwise.

**Default sound effects** (Hayfa, 2026-12-24: "for future ref js add more sound effects to the videos / just a bit more"; passed on by Moazzam): about 8 to 10 per minute (the two 4:3 VSLs had 4 to 5), only where they fit the line, peaking 10 to 15 dB below the voice so they never cover the speech (Moazzam, 2026-12-23). No ticks or pops on every animation. Sources: the whole of www.myinstants.com (Moazzam: "use everything"), Epidemic Sound as the fallback. List the sounds with each draft and mark recognisable ones; licensed sounds only if the video runs as an ad.
**Default ending** (Hayfa, 2026-12-24): every video closes with a short transition after the last line (picture and sound ease out together, in the style of the edit), never a hard stop. Don't cut into the last word. Put this in every editor prompt and check the last 2 seconds before posting.

## 4. Keep wakes cheap
- Never read videos, frames, transcripts or whole edit plans in the main session; the subagent does that.
- Don't paste the subagent's plan into Discord or the job file; keep its 2 to 4 line summary.
- You can't clear yourself. Moazzam types /clear when the session gets big or once a day; then start at section 0.

## Job file template: `~/tvc-jobs/<threadId>/job.md`

```markdown
# <short job title>

- thread: <threadId>   channel: <channelId> (#video-editing | #jobs)
- date: <YYYY-MM-DD>
- asked by: <name> (msg <id>)
- status: drafting | waiting on Moazzam | approved | done
- agent: <agent name>
- persona / account: <name and file path, or none>

## Brief (Moazzam's words)
> <quoted exactly>

## Inputs
- <Discord attachment URL / Drive link / file path> (<what it is>)

## Drafts
- v1 <YYYY-MM-DD>: <file path> | Discord msg <id> | <link if R2>

## Feedback (quoted, dated)
- <YYYY-MM-DD> msg <id>: > "<words>"

## Next step
- <one line>
```
