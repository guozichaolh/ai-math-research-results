"""SAT-guided proof discovery for DEFECTS with a short P-cycle (P = L_0).
Encoding = the minimal one (left quasigroup + E677 + H), a defect at 0, and the P-cycle 0 -> 1 -> ... -> k-1 -> 0 fixed.
Every E677 instance (x,y) and every H instance (a,b) sits behind a selector; the UNSAT core (then deletion-minimised)
lists which instances are needed -- a blueprint for a hand proof.
Usage: python core_defect.py <n> <k> [glucose42]
"""
import sys, itertools, time
sys.path.insert(0, "E:/oma/pylibs")
from pysat.solvers import Solver

n, k = int(sys.argv[1]), int(sys.argv[2])
name = sys.argv[3] if len(sys.argv) > 3 else "cadical195"
var = {}; c = [0]
def V(i, j, t):
    key = (i, j, t)
    if key not in var:
        c[0] += 1; var[key] = c[0]
    return var[key]
groups = {}
def sel(g):
    if g not in groups:
        c[0] += 1; groups[g] = c[0]
    return groups[g]
cls = []; add = cls.append
for i in range(n):                                   # one-hot table, every row a permutation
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
        s = sel("E(%d,%d)" % (x, y))
        for a in range(n):
            for b in range(n):
                for d in range(n):
                    add([-s, -V(y, x, a), -V(a, y, b), -V(x, b, d), V(y, d, x)])
for a in range(n):
    for b in range(n):
        s = sel("H(%d,%d)" % (a, b))
        for p in range(n):
            for q in range(n):
                for r in range(n):
                    add([-s, -V(a, b, p), -V(a, p, q), -V(q, a, r), V(p, r, b)])
for i in range(n):
    add([-V(i, 0, 0)])                               # defect at 0
for i in range(k):
    add([V(0, i, (i + 1) % k)])                      # P-cycle 0 -> 1 -> ... -> k-1 -> 0


def solve_with(active):
    s = Solver(name=name, bootstrap_with=cls)
    r = s.solve(assumptions=[groups[g] for g in active])
    core = [l for l in (s.get_core() or [])]
    s.delete()
    inv = {v: g for g, v in groups.items()}
    return r, sorted(inv[l] for l in core if l in inv)


def nm(i):
    return "x%d" % i if i < k else "z%d" % i


t0 = time.time()
r, core = solve_with(sorted(groups))
print("n=%d k=%d %s: all instances -> %s ; core has %d instances  [%.1fs]" % (n, k, name, r, len(core), time.time() - t0), flush=True)
cur = list(core)
for g in ([] if len(sys.argv) > 4 and sys.argv[4] == "nomim" else list(core)):
    trial = [h for h in cur if h != g]
    r2, _ = solve_with(trial)
    if r2 is False:
        cur = trial
r3, _ = solve_with(cur)
print("MINIMAL (%d instances), check %s  [%.1fs]" % (len(cur), r3, time.time() - t0), flush=True)
for g in cur:
    kind, args = g[:1], g[2:-1].split(",")
    print("  %s(%s)" % (kind, ",".join(nm(int(t)) for t in args)))
print("elements used:", sorted({nm(int(t)) for g in cur for t in g[2:-1].split(",")},
                               key=lambda s: (s[0], int(s[1:]))), flush=True)
