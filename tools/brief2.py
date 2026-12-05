"""brief2.py <substr>... : compact statement+lean for catalog ids containing ALL/ANY substrings."""
import json, sys, re
d = json.load(open("E:/oma/open-math-agents/data/catalog.json", encoding="utf-8"))
items = d["problems"] if isinstance(d, dict) and "problems" in d else d
n = int(sys.argv[1]); subs = sys.argv[2:]
for it in items:
    if any(s in it["id"] for s in subs):
        st = re.sub(r"\s+", " ", it.get("statement", ""))
        ln = re.sub(r"\s+", " ", it.get("lean", ""))
        print("=" * 100)
        print("ID:", it["id"], "| diff", it.get("difficulty"), "| kind", it.get("kind"), "| solved", it.get("solved"))
        print("ST:", st[:n])
        print("LN:", ln[:n])
