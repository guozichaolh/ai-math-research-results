"""Direct countermodel search for finite E677 -/-> E255 at order n, with the L_0-cycle through the defect 0 fixed.

Defect at 0: T[i,0] != 0 for all i (255 fails at 0).  L_0 is fixed as: cycle 0->1->...->k-1->0, then the remaining points
k..n-1 in consecutive cycles of the given partition lengths (sorted, descending).  Extra valid clauses for a defect x=0:
  S2  (x_i * x) != x_{i-1}   [L_x R_x has no fixed point: x*(y*x) != y]
  S3  (0*y)*0 != y for all y        [R_x L_x has no fixed point]
  S4  0*(y*0) != y for all y
  S5  column 0 has at least 3 distinct values
Usage: python e677_order_n.py <n> <k> <partition e.g. 3,2 or ""> <seconds> <solver> <seed>
"""
import sys, itertools, time, pickle
sys.path.insert(0, "E:/oma/pylibs")
from pysat.solvers import Solver

n, k = int(sys.argv[1]), int(sys.argv[2])
part = [int(x) for x in sys.argv[3].split(",") if x] if len(sys.argv) > 3 and sys.argv[3] else []
secs, name = int(sys.argv[4]), sys.argv[5]
seed = int(sys.argv[6]) if len(sys.argv) > 6 else 1
assert sum(part) == n - k and part == sorted(part, reverse=True)
var = {}; c = [0]
def V(i, j, kk):
    if (i, j, kk) not in var:
        c[0] += 1; var[(i, j, kk)] = c[0]
    return var[(i, j, kk)]
cls = []
for i in range(n):
    for j in range(n):
        cls.append([V(i, j, kk) for kk in range(n)])
        for a, b in itertools.combinations(range(n), 2):
            cls.append([-V(i, j, a), -V(i, j, b)])
    for kk in range(n):
        cls.append([V(i, j, kk) for j in range(n)])
        for j1, j2 in itertools.combinations(range(n), 2):
            cls.append([-V(i, j1, kk), -V(i, j2, kk)])
for x in range(n):
    for y in range(n):
        for a in range(n):
            for b in range(n):
                for d in range(n):
                    cls.append([-V(y, x, a), -V(a, y, b), -V(x, b, d), V(y, d, x)])
# fix L_0
cyc = list(range(k))
pos = k
for L in part:
    cyc += list(range(pos, pos + L))
    pos += L
# order of application: cycle 0->1->..->k-1->0 ; then each block c->c+1->..->last->c
for i in range(k):
    cls.append([V(0, i, (i + 1) % k)])
pos = k
for L in part:
    for i in range(L):
        cls.append([V(0, pos + i, pos + (i + 1) % L)])
    pos += L
# defect
for i in range(n):
    cls.append([-V(i, 0, 0)])
for i in range(k):
    cls.append([-V(i, 0, (i - 1) % k)])          # S2
for y in range(n):
    for a in range(n):
        cls.append([-V(0, y, a), -V(a, 0, y)])    # S3
        cls.append([-V(y, 0, a), -V(0, a, y)])    # S4
for v1, v2 in itertools.combinations(range(n), 2):  # S5
    cls.append([V(i, 0, v) for i in range(n) for v in range(n) if v != v1 and v != v2])
try:
    s = Solver(name=name)
except TypeError:
    s = Solver(name="cadical195")
for cl in cls:
    s.add_clause(cl)
t0 = time.time()
r = s.solve()
dt = time.time() - t0
tag = "n%d_k%d_%s" % (n, k, "-".join(map(str, part)) if part else "full")
print("RESULT %s: %s in %.1fs (vars %d clauses %d)" % (tag, "SAT" if r else ("UNSAT" if r is False else "UNKNOWN"), dt, c[0], len(cls)), flush=True)
if r:
    m = s.get_model(); posv = set(l for l in m if l > 0)
    T = tuple(tuple(next(kk for kk in range(n) if var[(i, j, kk)] in posv) for j in range(n)) for i in range(n))
    bad = [(x, y) for x in range(n) for y in range(n) if T[y][T[x][T[T[y][x]][y]]] != x]
    e255 = [x for x in range(n) if T[T[T[x][x]][x]][x] != x]
    print("VERIFY n=%d E677 violations %d, E255 failures %s" % (n, len(bad), e255), flush=True)
    for row in T:
        print("  ", row)
    pickle.dump(T, open("E:/oma/dl/e677_COUNTERMODEL_n%d.pkl" % n, "wb"))
s.delete()
