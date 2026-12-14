"""Discord REST helper for #video-editing. The bot token is injected by the cloud proxy
(network secret on the "TVC Video Editor" environment), so no token is read here.
usage:
  python3 video-editor/discord.py read [N]                 -> last N messages (default 20), oldest first, as JSON lines
  python3 video-editor/discord.py post "text" [REPLY_TO_ID] -> posts, prints the new message id
  python3 video-editor/discord.py react MSG_ID EMOJI
  python3 video-editor/discord.py get MSG_ID               -> one message as JSON
  python3 video-editor/discord.py post-approvals "text"    -> posts in #approvals (finals only, after approval)"""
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
    elif a[0] == "get":
        print(json.dumps(brief(call("GET", f"/channels/{CH}/messages/{a[1]}")), ensure_ascii=False))
