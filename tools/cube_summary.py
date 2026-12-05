"""Merge the workers' result files of cubed types and report them.
A result line is   "<cube values> UNSAT|SAT|UNKNOWN <secs>"   or   "<cube> SKIP <canonical cube>"
(a cube skipped because a symmetry of the instance maps it to a lexicographically smaller cube that is solved instead).
Usage: python cube_summary.py            (all types under E:/oma/jobs/cubes)
       python cube_summary.py <tag>      (one type, with per-cube timing detail)
"""
import sys, glob, os, collections, re
RESDIR = "E:/oma/jobs/cubes"
want = sys.argv[1] if len(sys.argv) > 1 else None
tags = collections.defaultdict(dict)      # tag -> {cube: (status, secs, target)}
for f in glob.glob(os.path.join(RESDIR, "*_w*.txt")):
    base = os.path.basename(f)
    tag = base[:base.rindex("_w")]
    if want and not tag.startswith(want):
        continue
    for line in open(f):
        z = line.split()
        if len(z) >= 2:
            tags[tag][z[0]] = (z[1], float(z[2]) if len(z) > 2 and z[1] != "SKIP" else 0.0, z[2] if z[1] == "SKIP" else None)
totals = {}                               # tag -> number of cubes (from the worker logs' header lines)
for f in glob.glob(os.path.join(RESDIR, "*_w*.log")):
    base = os.path.basename(f)
    tag = base[:base.rindex("_w")].replace(",", ".")     # worker logs use commas in the tag, result files dots
    try:
        head = open(f).readline()
    except OSError:
        continue
    m = re.search(r": (\d+) cubes, worker", head)
    if m:
        totals[tag] = int(m.group(1))
for tag in sorted(tags):
    res = tags[tag]
    cnt = collections.Counter(st for st, _, _ in res.values())
    tot = sum(dt for st, dt, _ in res.values() if st != "SKIP")
    covered = sum(1 for cv, (st, _, tgt) in res.items() if st == "SKIP" and res.get(tgt, ("?",))[0] == "UNSAT")
    skipped = cnt.get("SKIP", 0)
    total = totals.get(tag)
    pending = (total - cnt.get("UNSAT", 0) - cnt.get("SAT", 0) - cnt.get("UNKNOWN", 0) - skipped) if total else None
    line = "%-40s cubes %5s  UNSAT %5d  SAT %d  UNKNOWN %d  skipped %4d (covered %4d)  pending %s  core-time %.0fs" % (
        tag, total, cnt.get("UNSAT", 0), cnt.get("SAT", 0), cnt.get("UNKNOWN", 0), skipped, covered, pending, tot)
    if cnt.get("SAT", 0):
        line += "   !!!! SAT"
    elif total is not None and pending == 0 and cnt.get("UNKNOWN", 0) == 0 and covered == skipped:
        line += "   ==> ALL UNSAT"
    print(line)
    if want:
        ts = sorted(dt for st, dt, _ in res.values() if st != "SKIP")
        if ts:
            print("    per-cube seconds: median %.1f  max %.1f" % (ts[len(ts) // 2], ts[-1]))
        unk = [cv for cv, (st, _, _) in res.items() if st == "UNKNOWN"]
        if unk:
            print("    UNKNOWN cubes:", unk[:20])
