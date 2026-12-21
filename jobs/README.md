> Superseded on 2026-12-21: job files now live in `~/tvc-jobs/<threadId>/job.md` (template in
> `~/tvc-team/playbooks/job-router.md`). This folder only keeps any job files from 2026-12-18 to 2026-12-21.

# Video job files

One file per job thread: `jobs/<THREAD_ID>.md`. The thread is the Discord thread on the request in
#video-editing, or the #jobs forum post itself. When a message lands in a thread, the dispatcher opens
only that thread's file.

The dispatcher (main session) writes these files. Editing subagents only read them.

## Template

```markdown
# <STYLE>: <short job name>

- thread: <THREAD_ID> (#video-editing thread | #jobs post)
- request: <message id> by <author>, <YYYY-MM-DD>
- style: <VSL | Motion Graphic | Green Screen | Editorial>
- agent: <tvc-vsl-editor | tvc-motion-graphic-editor | tvc-green-screen-editor | tvc-editorial-editor>
- status: <asking | drafting | review | approved | done>
- workdir: <scratchpad folder for this job>

## Source files
- <Discord attachment URL or Drive link> (<what it is>)

## Notes from the request
- <anything asked in the request: length, cut, music, script…>

## Drafts
- v1 <YYYY-MM-DD>: <link or Discord message id> (<length, size>). <one line on what it is>

## Feedback (every note, with the date)
- <YYYY-MM-DD> <author> (msg <id>): "<their words>". Handled in v<N>: <how>

## Style suggestions
- <YYYY-MM-DD> suggested change to <skill>: <one line> (msg <id>). <pending | ✅ applied | dropped>

## Final
- approved: <YYYY-MM-DD> by <author> (msg <id>)
- #approvals: <message id or why not>
- Drive: <link or why not>
```
