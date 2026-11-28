"""Compare a Cruva CRM lifetime CSV with config/pharmlitalia-wins-state.json.
Matches creators by Cruva creator id first, so a handle change is reported as RENAMED, not as new sales.
usage: python3 -I scripts/wins_compare.py <crm.csv>"""
import csv, json, sys
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")))
st = json.load(open("/home/user/discordbot/config/pharmlitalia-wins-state.json"))["creators"]
by_id = {v["oecuid"]: k for k, v in st.items() if v.get("oecuid")}
M = [1, 3, 10, 30, 50]
for r in rows:
    h = r["handle"].lstrip("@"); u = int(float(r["units_sold"] or 0)); oid = r.get("creator_oecuid")
    key = h if h in st else by_id.get(oid)
    if key and key != h: print(f"RENAMED {key} -> {h} (same creator id; carry state over, no new milestone)")
    c = st.get(key, {"units_sold": 0, "handled": []})
    old = c.get("units_sold", 0); hd = set(c.get("handled", []))
    new = [m for m in M if old < m <= u and m not in hd]
    if u != old or new: print(h, old, "->", u, "NEW:", new)
print("rows", len(rows))
