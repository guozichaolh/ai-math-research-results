"""Final cross-check of the order-11 cube campaign (run under the ledger).

For every result file E:/oma/jobs/cubes/o11_*_w*.txt:
  * completeness: every cube of the type is solved (UNSAT) or SKIPped to a canonical cube that is solved;
  * independent re-solve of a random sample with ANOTHER solver:
      - solved cubes (UNSAT)  -> must be UNSAT again
      - SKIPped cubes          -> must be UNSAT (checks the symmetry argument implementation)
Results are appended to E:/oma/jobs/crosscheck.txt (resumable: already checked cubes are skipped).
Each cube is solved in a SUBPROCESS with a hard timeout (in-process limits do not work on this machine).

Usage: python crosscheck.py <mode status|all> <solved_per_type> <skipped_per_type> <timeout_secs> <solver>
       python crosscheck.py status                      just the completeness table
       python crosscheck.py all 40 12 900 glucose42     completeness table + re-solve samples (PER TYPE)
Environment: CC_ONLY=<regex>  re-solve only the types whose tag matches (so several copies can run in parallel)
             CC_OUT=<file>    result file (default E:/oma/jobs/crosscheck.txt; resumable per file)
"""
import sys, os, glob, itertools, random, subprocess, time

D = "E:/oma/jobs/cubes"
OUT = "E:/oma/jobs/crosscheck.txt"
mode = sys.argv[1] if len(sys.argv) > 1 else "status"
n_solved = int(sys.argv[2]) if len(sys.argv) > 2 else 40
n_skipped = int(sys.argv[3]) if len(sys.argv) > 3 else 12
timo = int(sys.argv[4]) if len(sys.argv) > 4 else 900
solver = sys.argv[5] if len(sys.argv) > 5 else "glucose42"


def parse_tag(fn):
    base = os.path.basename(fn)                 # o11_k6_3-1-1_6.0-7.0-8.0_w3.txt
    tag = base.rsplit("_w", 1)[0]
    n_s, k_s, part_s, cells_s = tag.split("_", 3)
    n = int(n_s[1:]); k = int(k_s[1:])
    part = [] if part_s == "full" else [int(x) for x in part_s.split("-")]
    cells = [tuple(int(z) for z in c.split(".")) for c in cells_s.split("-")]
    return n, k, part, cells, tag


def load(tag):
    solved, skipped = {}, {}
    for fn in glob.glob("%s/%s_w*.txt" % (D, tag)):
        for line in open(fn):
            z = line.split()
            if len(z) >= 2:
                try:
                    cv = tuple(int(t) for t in z[0].split(","))
                except ValueError:
                    continue
                if z[1] == "SKIP" and len(z) >= 3:
                    skipped[cv] = tuple(int(t) for t in z[2].split(","))
                elif z[1] in ("SAT", "UNSAT", "UNKNOWN"):
                    solved[cv] = z[1]
    return solved, skipped


def cycle_map(n, k, part):
    cyc = [0] * n
    for i in range(k):
        cyc[i] = (i + 1) % k
    pos = k
    for L in part:
        for i in range(L):
            cyc[pos + i] = pos + (i + 1) % L
        pos += L
    return cyc


def all_cubes(n, k, part, cells):
    """the same cube enumeration + filter as e677_cube.py"""
    cyc = cycle_map(n, k, part)
    out = []
    for vals in itertools.product(range(n), repeat=len(cells)):
        ok = True
        for (i, j), v in zip(cells, vals):
            if i == 0 and v != cyc[j]:
                ok = False
            if j == 0 and v == 0:
                ok = False
            if j == 0 and i < k and v in ((i + 1) % k, (i - 1) % k):
                ok = False
        if ok:
            out.append(vals)
    return out


# the clause set of one cube: an exact copy of e677_cube.py's encoding (variables V(i,j,t) = 1 + (i*n+j)*n + t)
SUBPROCESS_CODE = r'''
import sys, itertools, time
sys.path.insert(0, "E:/oma/pylibs")
from pysat.solvers import Solver
n = int(sys.argv[1]); k = int(sys.argv[2]); part = [int(x) for x in sys.argv[3].split(",") if x]
cells = [tuple(int(z) for z in c.split(".")) for c in sys.argv[4].split("-")]
cv = [int(x) for x in sys.argv[5].split(",")]; name = sys.argv[6]
def V(i, j, t): return 1 + (i * n + j) * n + t
cls = []; add = cls.append
for i in range(n):
    for j in range(n):
        add([V(i, j, t) for t in range(n)])
        for a, b in itertools.combinations(range(n), 2):
            add([-V(i, j, a), -V(i, j, b)])
    for t in range(n):
        add([V(i, j, t) for j in range(n)])
        for j1, j2 in itertools.combinations(range(n), 2):
            add([-V(i, j1, t), -V(i, j2, t)])
for x in range(n):
    for y in range(n):
        for a in range(n):
            for b in range(n):
                for d in range(n):
                    add([-V(y, x, a), -V(a, y, b), -V(x, b, d), V(y, d, x)])
for a in range(n):
    for b in range(n):
        for p in range(n):
            for q in range(n):
                for r in range(n):
                    add([-V(a, b, p), -V(a, p, q), -V(q, a, r), V(p, r, b)])
cyc = [0] * n
for i in range(k):
    cyc[i] = (i + 1) % k
pos = k
for L in part:
    for i in range(L):
        cyc[pos + i] = pos + (i + 1) % L
    pos += L
for j in range(n):
    add([V(0, j, cyc[j])])
for i in range(n):
    add([-V(i, 0, 0)])
for i in range(k):
    add([-V(i, 0, (i - 1) % k)])
for y in range(n):
    for a in range(n):
        add([-V(0, y, a), -V(a, 0, y)])
        add([-V(y, 0, a), -V(0, a, y)])
for v1, v2 in itertools.combinations(range(n), 2):
    add([V(i, 0, v) for i in range(n) for v in range(n) if v != v1 and v != v2])
s = Solver(name=name, bootstrap_with=cls)
for (i, j), v in zip(cells, cv):
    s.add_clause([V(i, j, v)])
t0 = time.time(); r = s.solve()
print("VERDICT", "SAT" if r is True else ("UNSAT" if r is False else "UNKNOWN"), "%.1f" % (time.time() - t0))
'''


def solve_subprocess(n, k, part, cells, cv, name, timeout):
    """one cube in a fresh process with a hard timeout -> (status, seconds)"""
    try:
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", "-u", "-c", SUBPROCESS_CODE, str(n), str(k),
                            ",".join(map(str, part)), "-".join("%d.%d" % c for c in cells),
                            ",".join(map(str, cv)), name],
                           capture_output=True, text=True, timeout=timeout)
        out = [l for l in r.stdout.splitlines() if l.startswith("VERDICT")]
        if out:
            z = out[0].split()
            return z[1], float(z[2])
        return "ERROR", 0.0
    except subprocess.TimeoutExpired:
        return "TIMEOUT", float(timeout)


def main():
    tags = sorted(set(parse_tag(fn)[4] for fn in glob.glob("%s/o11_*_w*.txt" % D)))
    out_file = os.environ.get("CC_OUT", OUT)
    if os.environ.get("CC_ONLY"):
        import re
        tags = [t for t in tags if re.search(os.environ["CC_ONLY"], t)]
    done_lines = set()
    if os.path.exists(out_file):
        done_lines = set(l.split("\t")[0] for l in open(out_file) if "\t" in l)
    rnd = random.Random(20261205)
    print("CROSSCHECK %s: %d tags, solver %s, sample %d solved + %d skipped, timeout %ds" % (
        mode, len(tags), solver, n_solved, n_skipped, timo), flush=True)
    pool_solved, pool_skipped = [], []
    summary_ok = True
    for tag in tags:
        n, k, part, cells, _ = parse_tag("%s/%s_w0.txt" % (D, tag))
        solved, skipped = load(tag)
        cubes = all_cubes(n, k, part, cells)
        pend = [cv for cv in cubes if cv not in solved and cv not in skipped]
        bad_skip = [cv for cv, canon in skipped.items() if solved.get(canon) != "UNSAT"]
        sat = [cv for cv, st in solved.items() if st != "UNSAT"]
        ok = not pend and not bad_skip and not sat
        summary_ok &= ok
        print("TYPE %-32s cubes %5d  UNSAT %5d  SKIP %5d  pending %4d  bad-skip %3d  non-UNSAT %2d  %s" % (
            tag, len(cubes), sum(1 for s in solved.values() if s == "UNSAT"), len(skipped), len(pend),
            len(bad_skip), len(sat), "COMPLETE" if ok else "INCOMPLETE"), flush=True)
        if mode == "all":
            per = [cv for cv, st in solved.items() if st == "UNSAT"]
            pool_solved += [(tag, cv) for cv in rnd.sample(per, min(n_solved, len(per)))]
            pool_skipped += [(tag, cv) for cv in rnd.sample(list(skipped), min(n_skipped, len(skipped)))]
    print("SUMMARY: %d types listed; %s" % (len(tags), "ALL LISTED TYPES COMPLETE" if summary_ok else "SOME TYPES INCOMPLETE"), flush=True)
    if mode == "all":
        sample = [("solved", t, cv) for t, cv in pool_solved] + [("skipped", t, cv) for t, cv in pool_skipped]
        rnd.shuffle(sample)
        good = 0; total = 0
        for kind, tag, cv in sample:
            key = "%s|%s|%s" % (kind, tag, ",".join(map(str, cv)))
            if key in done_lines:
                continue
            n, k, part, cells, _ = parse_tag("%s/%s_w0.txt" % (D, tag))
            st, secs = solve_subprocess(n, k, part, cells, cv, solver, timo)
            total += 1; good += (st == "UNSAT")
            with open(out_file, "a") as f:
                f.write("%s\t%s\t%.1f\t%s\n" % (key, st, secs, time.strftime("%H:%M:%S"))); f.flush(); os.fsync(f.fileno())
            print("  %-7s %-28s %-14s %s in %.0fs" % (kind, tag, ",".join(map(str, cv)), st, secs), flush=True)
        print("CROSSCHECK DONE: %d cubes re-solved with %s, %d UNSAT, %d other" % (total, solver, good, total - good), flush=True)


main()
