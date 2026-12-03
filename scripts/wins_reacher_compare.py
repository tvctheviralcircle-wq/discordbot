"""Compare Reacher creators_list output with the wins state (reacher_units) and update it.
usage: python3 -I scripts/wins_reacher_compare.py <saved tool-result file> <ISO time>"""
import json, collections, sys
raw = json.load(open(sys.argv[1]))
d = json.loads(raw[0]["text"]) if isinstance(raw, list) else raw
pg = d["pagination"]; assert pg["total_pages"] <= 1, f"more pages: {pg}"
u = collections.Counter()
for r in d["data"]: u[r["creator_handle"].lstrip("@")] += int(r.get("shop_units_sold") or 0)
sp = "/home/user/discordbot/config/pharmlitalia-wins-state.json"; st = json.load(open(sp)); C = st["creators"]
new = []
for h, n in u.items():
    c = C.setdefault(h, {"units_sold": 0, "cruva_units": 0, "handled": [], "reacher_units": 0})
    old = c.get("reacher_units", 0)
    cross = [m for m in (1, 3, 10, 30, 50) if old < m <= n and m not in c.get("handled", [])]
    if n != old: print(h, old, "->", n, "NEW:", cross)
    if cross: new.append((h, cross))
    c["reacher_units"] = n
st["last_check"] = sys.argv[2]; json.dump(st, open(sp, "w"), indent=1, ensure_ascii=False)
print("rows", len(d["data"]), "milestones:", new)
