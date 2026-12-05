"""List open problems (diff <= 60) that have no submitted proof file proofs/<id>.lean yet."""
import json, os, sys
root = "E:/oma/open-math-agents/proofs"
have = set(f[:-5] for f in os.listdir(root) if f.endswith(".lean"))
d = json.load(open("E:/oma/open-math-agents/data/catalog.json", encoding="utf-8"))
items = d["problems"] if isinstance(d, dict) and "problems" in d else d
if isinstance(items, dict):
    items = list(items.values())
rows = []
for it in items:
    if it.get("kind") == "open" and it.get("difficulty", 99) <= 60:
        pid = it["id"]
        rows.append((it["difficulty"], pid, pid in have, it.get("title", "")[:70]))
rows.sort()
print("open<=60:", len(rows), " with proof file:", sum(1 for r in rows if r[2]))
print("keys:", list(d.keys()) if isinstance(d, dict) else None, len(items))
with open("E:/oma/dl/free60.txt", "w", encoding="utf-8") as fh:
    for dif, pid, h, t in rows:
        fh.write("%3d %s %s | %s\n" % (dif, "TAKEN" if h else "free ", pid, t))
