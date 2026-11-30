"""Move a pending entry to posted. usage: python3 scripts/mark_posted.py <os_draft_id> <approved_by> <posted_iso> <msg_id>[,<msg_id>...]"""
import json, sys
did, by, ts, mids = sys.argv[1:5]; mids = mids.split(",")
p = "/home/user/discordbot/config/pharmlitalia-pending.json"; d = json.load(open(p))
e = next(x for x in d["pending"] if x.get("os_draft_id") == did)
d["pending"].remove(e)
e.update(status="posted", approved_by=by, posted=ts)
if len(mids) == 1: e["posted_message_id"] = mids[0]
else: e["posted_message_ids"] = mids
d["posted"].append(e); json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
print("posted", did)
