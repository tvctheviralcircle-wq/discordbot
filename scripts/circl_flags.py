"""Track Circl flags awaiting mod action, for the follow-up schedule (mods at 2h, again +4h, then the creator note +1h = 7h total).
usage: circl_flags.py add <flag_msg_id> <creator_msg_id> <creator> "<summary>"   (call right after posting a flag)
       circl_flags.py close <flag_msg_id>                                          (a mod acted on it)
       circl_flags.py due                                                          (prints flags needing a follow-up now)
       circl_flags.py step <flag_msg_id> <followup_msg_id>                         (record a follow-up / final ack)"""
import json, sys, datetime as dt
P = "/home/user/discordbot/config/circl-state.json"; st = json.load(open(P)); F = st.setdefault("open_flags", [])
now = dt.datetime.now(dt.timezone.utc); cmd = sys.argv[1]
def save(): json.dump(st, open(P, "w"), indent=1, ensure_ascii=False)
if cmd == "add":
    F.append({"flag": sys.argv[2], "creator_msg": sys.argv[3], "creator": sys.argv[4], "summary": sys.argv[5], "at": now.isoformat(), "steps": []}); save()
elif cmd == "close":
    st["open_flags"] = [f for f in F if f["flag"] != sys.argv[2]]; save()
elif cmd == "step":
    for f in F:
        if f["flag"] == sys.argv[2]: f["steps"].append({"msg": sys.argv[3], "at": now.isoformat()})
    st["open_flags"] = [f for f in F if len(f["steps"]) < 3]; save()
elif cmd == "due":
    for f in F:
        last = dt.datetime.fromisoformat(f["steps"][-1]["at"] if f["steps"] else f["at"]); n = len(f["steps"])
        wait = [2, 4, 1][n]  # mods at 2h and 6h; creator note 1h after the 2nd follow-up (moazzam 2026-12-08)
        if now - last >= dt.timedelta(hours=wait):
            action = ["follow up with mods (1st)", "follow up with mods (2nd)", "acknowledge creator: escalated"][n]
            print(json.dumps({**f, "action": action}, ensure_ascii=False))
