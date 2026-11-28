"""Record a creator-wins draft: OS doc JSON, pending entry, wins state (with creator ids).
usage: python3 scripts/win_record.py <handle> <milestone> <YYYY-MM-DD> <approval_msg_id|-> <blob> <crm.csv> <outdir> <text>"""
import json, csv, sys, os
h, m, day, mid, blob, csvp, out, t = sys.argv[1:9]; m = int(m)
card = f"/home/user/discordbot/drafts/{day}/win-{h}-{m}.png"; assert os.path.exists(card), card
did = f"wins-{h}-{m}"; ts = f"{day}T20:47:00Z"
ordn = {1: "1st", 3: "3rd", 10: "10th", 30: "30th", 50: "50th"}[m]
ids = [] if mid == "-" else [mid]
note = "Drafted by the daily check, also in #moderator-only" if ids else "Drafted by the daily check. Discord was disconnected: not yet posted to #moderator-only"
doc = {"guild": "1532483829300858920", "automation": "wins", "name": f"Creator wins · @{h} {ordn} sale", "channel": "1533831170108952596",
       "channelName": "🏆・share-wins", "status": "pending", "test": False, "source": "schedule", "createdAt": ts,
       "approvalMessageIds": ids, "history": [{"at": ts, "what": note}],
       "messages": [{"text": t, "images": [blob], "files": [card]}], "text": t}
os.makedirs(out, exist_ok=True); json.dump(doc, open(os.path.join(out, "os.json"), "w"), ensure_ascii=False)
p = "/home/user/discordbot/config/pharmlitalia-pending.json"; d = json.load(open(p))
e = {"automation": "creator_wins", "creator": h, "milestone": m, "linked_discord": False, "approval_message_id": mid if ids else None,
     "destination": "1533831170108952596", "final_text": t, "card": card, "os_draft_id": did, "drafted": ts[:16] + "Z"}
if not ids: e["needs_mod_chat_post"] = True
d["pending"].append(e); json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
sp = "/home/user/discordbot/config/pharmlitalia-wins-state.json"; st = json.load(open(sp))
for r in csv.DictReader(open(csvp, encoding="utf-8-sig")):
    c = st["creators"].setdefault(r["handle"].lstrip("@"), {"units_sold": 0, "handled": []})
    c["units_sold"] = int(float(r["units_sold"] or 0)); c["oecuid"] = r.get("creator_oecuid")
c = st["creators"][h]; c["handled"] = sorted(set(c.get("handled", [])) | {x for x in (1, 3, 10, 30, 50) if x <= c["units_sold"]})
st["last_check"] = f"{day}T20:44Z"; json.dump(st, open(sp, "w"), indent=1, ensure_ascii=False)
print("ok", card, c)
