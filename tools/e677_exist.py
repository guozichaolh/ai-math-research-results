"""Find one E677 magma of order n (rows bijective), optionally idempotent-free, optionally non-linear. Usage: e677_exist.py n [secs] [noidem]"""
import sys, itertools, time, pickle
sys.path.insert(0, "E:/oma/pylibs")
from pysat.solvers import Solver
n = int(sys.argv[1]); secs = int(sys.argv[2]) if len(sys.argv) > 2 else 120
noidem = len(sys.argv) > 3
var = {}; c = [0]
def V(i, j, k):
    if (i, j, k) not in var:
        c[0] += 1; var[(i, j, k)] = c[0]
    return var[(i, j, k)]
cls = []
for i in range(n):
    for j in range(n):
        cls.append([V(i, j, k) for k in range(n)])
        for a, b in itertools.combinations(range(n), 2):
            cls.append([-V(i, j, a), -V(i, j, b)])
    for k in range(n):
        cls.append([V(i, j, k) for j in range(n)])
        for j1, j2 in itertools.combinations(range(n), 2):
            cls.append([-V(i, j1, k), -V(i, j2, k)])
for x in range(n):
    for y in range(n):
        for a in range(n):
            for b in range(n):
                for d in range(n):
                    cls.append([-V(y, x, a), -V(a, y, b), -V(x, b, d), V(y, d, x)])
if noidem:
    for x in range(n):
        cls.append([-V(x, x, x)])
s = Solver(name="cadical195")
for cl in cls: s.add_clause(cl)
t0 = time.time()
r = s.solve()
print("n=%d vars %d clauses %d noidem=%s -> %s in %.1fs" % (n, c[0], len(cls), noidem, r, time.time() - t0), flush=True)
if r:
    m = s.get_model(); pos = set(l for l in m if l > 0)
    T = tuple(tuple(next(k for k in range(n) if var[(i, j, k)] in pos) for j in range(n)) for i in range(n))
    for row in T: print("  ", row)
    f = [x for x in range(n) if T[T[T[x][x]][x]][x] != x]
    print("  E255 failures:", f)
    idem = [x for x in range(n) if T[x][x] == x]
    print("  idempotents:", idem, " column sizes:", [len(set(T[x][y] for x in range(n))) for y in range(n)])
    pickle.dump(T, open("E:/oma/dl/e677_order_%d%s.pkl" % (n, "_noidem" if noidem else ""), "wb"))
s.delete()
