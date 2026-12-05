"""Audit of the hand-derived defect clauses, using the MINIMAL encoding (left quasigroup + E677 + H only; no S2..S5).

  s5   <n> <secs>   defect at 0 AND column 0 contained in {1,2}          -> must be UNSAT if S5 is true
  k    <k> <n> <secs> defect at 0 AND the L_0-cycle of 0 has length k     -> must be UNSAT for k = 4, 5
  pos  <n>           no defect constraint                                 -> must be SAT (control)
  neg  <n> <secs>    defect at 0 (nothing else)                           -> expect UNSAT for n <= 7 (known)
Any SAT answer of the first two modes is a COUNTEREXAMPLE to E677 -> E255 (verified and saved).
Usage: python audit_defect.py <mode> ...
"""
import sys, itertools, time, pickle
sys.path.insert(0, "E:/oma/pylibs")
from pysat.solvers import Solver

mode = sys.argv[1]
n = int(sys.argv[3]) if mode == "k" else int(sys.argv[2])
k = int(sys.argv[2]) if mode == "k" else 0
secs = float(sys.argv[4]) if mode == "k" else (float(sys.argv[3]) if len(sys.argv) > 3 else 600.0)
var = {}; c = [0]
def V(i, j, t):
    key = (i, j, t)
    if key not in var:
        c[0] += 1; var[key] = c[0]
    return var[key]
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
extra = 0
if mode != "pos":
    for i in range(n):
        add([-V(i, 0, 0)]); extra += 1                  # defect at 0
if mode == "s5":
    for i in range(n):
        add([V(i, 0, 1), V(i, 0, 2)]); extra += 1       # column 0  subset of {1,2}
if mode == "k":
    for i in range(k):
        add([V(0, i, (i + 1) % k)]); extra += 1         # 0 -> 1 -> ... -> k-1 -> 0 under L_0 (other points free)
s = Solver(name="cadical195", bootstrap_with=cls)
t0 = time.time()
r = s.solve()
dt = time.time() - t0
tag = "AUDIT %s n=%d%s: %s in %.1fs (vars %d clauses %d extra %d)" % (mode, n, " k=%d" % k if k else "",
      "SAT" if r is True else ("UNSAT" if r is False else "UNKNOWN"), dt, c[0], len(cls), extra)
print(tag, flush=True)
if r is True:
    m = s.get_model(); posv = set(l for l in m if l > 0)
    T = tuple(tuple(next(t for t in range(n) if var[(i, j, t)] in posv) for j in range(n)) for i in range(n))
    bad = [(x, y) for x in range(n) for y in range(n) if T[y][T[x][T[T[y][x]][y]]] != x]
    e255 = [x for x in range(n) if T[T[T[x][x]][x]][x] != x]
    print("VERIFY E677 violations %d, E255 failures %s, column 0 = %s" % (len(bad), e255, sorted(set(T[i][0] for i in range(n)))), flush=True)
    for row in T:
        print("  ", row)
    if not bad and e255 and mode != "pos":
        pickle.dump(T, open("E:/oma/dl/e677_COUNTERMODEL_n%d.pkl" % n, "wb"))
        print("!!!! COUNTERMODEL FOUND (order %d) saved to E:/oma/dl/e677_COUNTERMODEL_n%d.pkl" % (n, n), flush=True)
s.delete()
