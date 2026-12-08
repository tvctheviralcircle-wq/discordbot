"""Print new messages in the two Circl testing channels since the last handled id (Discord REST, bot token from the plugin .env).
usage: python3 scripts/circl_fetch.py            -> prints new messages as JSON lines (oldest first), does NOT advance state
       python3 scripts/circl_fetch.py --ack CH ID -> marks message ID in channel CH as handled"""
import json, os, sys, subprocess
CH = {"general": "1579961848596533248", "mod": "1579961668643848283"}
SP = "/home/user/discordbot/config/circl-state.json"
st = json.load(open(SP)) if os.path.exists(SP) else {"last": {}}
if sys.argv[1:2] == ["--ack"]:
    st["last"][sys.argv[2]] = sys.argv[3]; json.dump(st, open(SP, "w"), indent=1); sys.exit()
tok = dict(l.strip().split("=", 1) for l in open(os.path.expanduser("~/.claude/channels/discord/.env")) if "=" in l)["DISCORD_BOT_TOKEN"]
me = None
for name, ch in CH.items():
    q = f"?limit=50&after={st['last'][ch]}" if st["last"].get(ch) else "?limit=50"
    out = subprocess.run(["curl", "-sS", "-K", "-", f"https://discord.com/api/v10/channels/{ch}/messages{q}"],
                         input=f'header = "Authorization: Bot {tok}"\n', capture_output=True, text=True).stdout
    msgs = json.loads(out)
    if isinstance(msgs, dict): print(json.dumps({"channel": name, "error": msgs})); continue
    for m in sorted(msgs, key=lambda m: int(m["id"])):
        if m["author"].get("bot"): continue
        print(json.dumps({"channel": name, "channel_id": ch, "id": m["id"], "ts": m["timestamp"], "author": m["author"]["username"],
                          "author_id": m["author"]["id"], "content": m["content"], "reply_to": (m.get("referenced_message") or {}).get("id"),
                          "attachments": len(m.get("attachments", []))}, ensure_ascii=False))
