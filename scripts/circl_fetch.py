"""Print new messages in the two Circl testing channels since the last handled id (Discord REST, bot token from the plugin .env).
usage: python3 scripts/circl_fetch.py            -> prints new messages as JSON lines (oldest first), does NOT advance state
       python3 scripts/circl_fetch.py --ack CH ID -> marks message ID in channel CH as handled"""
import json, os, sys, subprocess
CH = {"general": "1579961848596533248", "mod": "1579961668643848283"}
SP = "/home/user/discordbot/config/circl-state.json"
st = json.load(open(SP)) if os.path.exists(SP) else {"last": {}}
tok = dict(l.strip().split("=", 1) for l in open(os.path.expanduser("~/.claude/channels/discord/.env")) if "=" in l)["DISCORD_BOT_TOKEN"]
if sys.argv[1:2] == ["--ack"]:
    # SAFE ACK: never advance the watermark past a human message that hasn't been acked itself
    # (acking my own post id used to skip unseen human messages posted before it).
    ch, mid = sys.argv[2], sys.argv[3]
    handled = set(st.setdefault("handled", {}).setdefault(ch, []))
    handled.add(mid)
    last = st["last"].get(ch, "0")
    q = f"?limit=100&after={last}" if last != "0" else "?limit=100"
    out = subprocess.run(["curl", "-sS", "-K", "-", f"https://discord.com/api/v10/channels/{ch}/messages{q}"],
                         input=f'header = "Authorization: Bot {tok}"\n', capture_output=True, text=True).stdout
    try:
        msgs = sorted(json.loads(out), key=lambda m: int(m["id"]))
    except Exception:
        msgs = []
    new_last = last
    for m in msgs:
        if m["author"]["id"] == "1565126862714175620" or m["id"] in handled or int(m["id"]) <= int(last):
            if int(m["id"]) > int(new_last): new_last = m["id"]
            continue
        break   # first unacked human message stops the watermark
    if int(mid) > int(new_last) and not msgs: new_last = mid
    st["last"][ch] = new_last
    st["handled"][ch] = [h for h in handled if int(h) > int(new_last)]
    json.dump(st, open(SP, "w"), indent=1); sys.exit()
me = None
for name, ch in CH.items():
    q = f"?limit=50&after={st['last'][ch]}" if st["last"].get(ch) else "?limit=50"
    out = subprocess.run(["curl", "-sS", "-K", "-", f"https://discord.com/api/v10/channels/{ch}/messages{q}"],
                         input=f'header = "Authorization: Bot {tok}"\n', capture_output=True, text=True).stdout
    msgs = json.loads(out)
    if isinstance(msgs, dict): print(json.dumps({"channel": name, "error": msgs})); continue
    for m in sorted(msgs, key=lambda m: int(m["id"])):
        if m["author"]["id"] == "1565126862714175620" or m["id"] in st.get("handled", {}).get(ch, []): continue
        print(json.dumps({"channel": name, "channel_id": ch, "id": m["id"], "ts": m["timestamp"], "author": m["author"]["username"],
                          "author_id": m["author"]["id"], "content": m["content"], "reply_to": (m.get("referenced_message") or {}).get("id"),
                          "attachments": len(m.get("attachments", []))}, ensure_ascii=False))
