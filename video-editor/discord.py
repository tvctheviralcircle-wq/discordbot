"""Discord REST helper for #video-editing. The bot token is injected by the cloud proxy
(network secret on the "TVC Video Editor" environment), so no token is read here.
usage:
  python3 video-editor/discord.py read [N]                 -> last N messages (default 20), oldest first, as JSON lines
  python3 video-editor/discord.py post "text" [REPLY_TO_ID] -> posts, prints the new message id
  python3 video-editor/discord.py react MSG_ID EMOJI
  python3 video-editor/discord.py get MSG_ID               -> one message as JSON
  python3 video-editor/discord.py post-approvals "text"    -> posts in #approvals (finals only, after approval)
  python3 video-editor/discord.py thread MSG_ID "STYLE: job" -> opens a public thread on that message, prints the thread id
  python3 video-editor/discord.py upload FILE ["text"] [REPLY_TO] -> posts a file (server limit: upload-limit)
  python3 video-editor/discord.py upload-limit             -> max attachment size in MB for this server
  python3 video-editor/discord.py archive THREAD_ID        -> archives a thread (works on threads this bot opened)
  python3 video-editor/discord.py forum-tag THREAD_ID "Done"   -> set a #jobs post's status tag (Drafting | Waiting on Moazzam | Done)
Set DISCORD_CHANNEL=<thread id> to read/post/react/upload inside a thread or a #jobs post."""
import json, subprocess, sys, urllib.parse
CFG = json.load(open(__file__.rsplit("/", 1)[0] + "/config.json"))
import os
CH = os.environ.get("DISCORD_CHANNEL") or CFG["discord"]["channel_id"]  # set DISCORD_CHANNEL to work in a #jobs post
API = "https://discord.com/api/v10"

def call(method, path, body=None):
    cmd = ["curl", "-sS", "-X", method, API + path, "-H", "Authorization: Bot proxy-injected",
           "-H", "Content-Type: application/json"]
    if body is not None:
        cmd += ["--data-binary", json.dumps(body)]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    return json.loads(out) if out.strip() else {}

def brief(m):
    return {"id": m["id"], "at": m["timestamp"][:19], "author": m["author"]["username"],
            "bot": m["author"].get("bot", False), "content": m["content"],
            "reply_to": (m.get("message_reference") or {}).get("message_id"),
            "attachments": [a["url"] for a in m.get("attachments", [])],
            "role_mentions": m.get("mention_roles", [])}

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "read":
        n = int(a[1]) if len(a) > 1 else 20
        msgs = call("GET", f"/channels/{CH}/messages?limit={n}")
        if isinstance(msgs, dict): sys.exit(json.dumps(msgs))
        for m in sorted(msgs, key=lambda m: int(m["id"])): print(json.dumps(brief(m), ensure_ascii=False))
    elif a[0] == "post":
        body = {"content": a[1], "allowed_mentions": {"parse": ["users"]}}
        if len(a) > 2: body["message_reference"] = {"message_id": a[2], "fail_if_not_exists": False}
        r = call("POST", f"/channels/{CH}/messages", body); print(r.get("id") or json.dumps(r))
    elif a[0] == "post-approvals":
        ap = CFG["discord"]["approvals_channel_id"]
        r = call("POST", f"/channels/{ap}/messages", {"content": a[1], "allowed_mentions": {"parse": ["users"]}})
        print(r.get("id") or json.dumps(r))
    elif a[0] == "react":
        e = urllib.parse.quote(a[2]); r = call("PUT", f"/channels/{CH}/messages/{a[1]}/reactions/{e}/@me"); print(r or "ok")
    elif a[0] == "thread":
        r = call("POST", f"/channels/{CH}/messages/{a[1]}/threads", {"name": a[2][:100], "auto_archive_duration": 10080})
        print(r.get("id") or json.dumps(r))
    elif a[0] == "upload-limit":
        g = call("GET", f"/guilds/{CFG['discord']['guild_id']}")
        print({0: 10, 1: 10, 2: 50, 3: 100}.get(g.get("premium_tier", 0), 10))
    elif a[0] == "upload":
        body = {"content": a[2] if len(a) > 2 else "", "allowed_mentions": {"parse": ["users"]}}
        if len(a) > 3: body["message_reference"] = {"message_id": a[3], "fail_if_not_exists": False}
        out = subprocess.run(["curl", "-sS", "-X", "POST", f"{API}/channels/{CH}/messages",
                              "-H", "Authorization: Bot proxy-injected",
                              "--form-string", "payload_json=" + json.dumps(body),
                              "-F", "files[0]=@" + a[1]], capture_output=True, text=True).stdout
        r = json.loads(out) if out.strip() else {}; print(r.get("id") or json.dumps(r))
    elif a[0] == "archive":
        r = call("PATCH", f"/channels/{a[1]}", {"archived": True}); print("ok" if r.get("id") else json.dumps(r))
    elif a[0] == "forum-tag":
        # forum-tag THREAD_ID "Done" -> sets that #jobs status tag (Drafting / Waiting on Moazzam / Done) on a forum post
        post = call("GET", f"/channels/{a[1]}")
        tags = call("GET", f"/channels/{post.get('parent_id')}").get("available_tags") or []
        t = [x["id"] for x in tags if x["name"].lower() == a[2].lower()]
        if not t: sys.exit(f"no tag named {a[2]!r}; tags: {[x['name'] for x in tags]}")
        r = call("PATCH", f"/channels/{a[1]}", {"applied_tags": t}); print("ok" if r.get("id") else json.dumps(r))
    elif a[0] == "get":
        print(json.dumps(brief(call("GET", f"/channels/{CH}/messages/{a[1]}")), ensure_ascii=False))
