"""Audit runs for the order-11 campaign: a type (n, k, partition) with the MINIMAL encoding and optional extras.

Base: left quasigroup + E677 + H + defect at 0 + L_0 cycle structure (as e677_cube.py), NO S-clauses.
Flags (append to the 5th argument):
  S   add S2, S3, S4 (hand-proved 2026-12-05: each forbids a left fixer of 0)
  C2  add "column 0 has at most 2 values" (selector variables; this is the S5 hypothesis)
  S5  add the S5 clause family itself (for timing comparisons only)
Usage: python audit_type.py <n> <k> <part|""> <secs> <solver> <flags>
Any SAT model is verified and saved as E:/oma/dl/e677_COUNTERMODEL_n<n>.pkl.
"""
import sys, itertools, time, pickle, threading
sys.path.insert(0, "E:/oma/pylibs")
from pysat.solvers import Solver

n, k = int(sys.argv[1]), int(sys.argv[2])
part = [int(x) for x in sys.argv[3].split(",") if x]
secs, name, flags = float(sys.argv[4]), sys.argv[5], (sys.argv[6] if len(sys.argv) > 6 else "")
assert sum(part) == n - k and part == sorted(part, reverse=True)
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
if "S" in flags:
    for i in range(k):
        add([-V(i, 0, (i - 1) % k)])
    for y in range(n):
        for a in range(n):
            add([-V(0, y, a), -V(a, 0, y)])
            add([-V(y, 0, a), -V(0, a, y)])
if "S5" in flags:
    for v1, v2 in itertools.combinations(range(n), 2):
        add([V(i, 0, v) for i in range(n) for v in range(n) if v != v1 and v != v2])
if "C2" in flags:
    # column 0 has at most 2 values:  0*0 = 1 is always one of them, value 0 is excluded by the defect, so every
    # further value v >= 2 forces its selector and at most one selector may hold (all false = single value 1)
    sel = {}
    for v in range(2, n):
        c[0] += 1; sel[v] = c[0]
    for v in range(2, n):
        for i in range(n):
            add([-V(i, 0, v), sel[v]])
    for v, w in itertools.combinations(range(2, n), 2):
        add([-sel[v], -sel[w]])
s = Solver(name=name, bootstrap_with=cls)
timer = threading.Timer(secs, s.interrupt); timer.daemon = True; timer.start()
t0 = time.time()
r = s.solve()
dt = time.time() - t0
if timer: timer.cancel()
tag = "AUDIT n%d_k%d_%s_%s_%s" % (n, k, "-".join(map(str, part)) if part else "full", name, flags)
print("RESULT %s: %s in %.1fs (vars %d clauses %d)" % (tag, "SAT" if r is True else ("UNSAT" if r is False else "UNKNOWN"), dt, c[0], len(cls)), flush=True)
if r is True:
    m = s.get_model(); posv = set(l for l in m if l > 0)
    T = tuple(tuple(next(t for t in range(n) if var[(i, j, t)] in posv) for j in range(n)) for i in range(n))
    bad = [(x, y) for x in range(n) for y in range(n) if T[y][T[x][T[T[y][x]][y]]] != x]
    e255 = [x for x in range(n) if T[T[T[x][x]][x]][x] != x]
    print("VERIFY E677 violations %d, E255 failures %s, column 0 = %s" % (len(bad), e255, sorted(set(T[i][0] for i in range(n)))), flush=True)
    for row in T:
        print("  ", row)
    if not bad and e255:
        pickle.dump(T, open("E:/oma/dl/e677_COUNTERMODEL_n%d.pkl" % n, "wb"))
        print("!!!! COUNTERMODEL FOUND (order %d) saved to E:/oma/dl/e677_COUNTERMODEL_n%d.pkl" % (n, n), flush=True)
s.delete()
