"""Direct countermodel search for finite E677 -/-> E255 at order n (defect at 0, L_0 cycle structure fixed),
with optional REDUNDANT implied clauses to speed up the solver.

Base encoding as e677_order_n.py.  Redundant additions (all valid in every finite E677 magma):
  H   H(a,b): (a*b)*((a*(a*b))*a) = b            [cancel L_a in E677]
  RR  row rigidity: rows a, a' sharing two successive arrows p->q->r coincide: a = a'
      (H(a,p) and H(a',p) give r*a = r*a', then H(r,a), H(r,a') give a = a')
  INJ for a defect x: y -> (y*x, (y*x)*y) is injective   (special case of RR with p = x)
Usage: python e677_order_n2.py <n> <k> <partition|""> <seconds> <solver> <flags: H,R,I or -> [seed-tag]
"""
import sys, itertools, time, pickle
sys.path.insert(0, "E:/oma/pylibs")
from pysat.solvers import Solver

n, k = int(sys.argv[1]), int(sys.argv[2])
part = [int(x) for x in sys.argv[3].split(",") if x] if len(sys.argv) > 3 and sys.argv[3] else []
secs, name = int(sys.argv[4]), sys.argv[5]
flags = sys.argv[6] if len(sys.argv) > 6 else "-"
assert sum(part) == n - k and part == sorted(part, reverse=True)
var = {}; c = [0]
def V(i, j, kk):
    key = (i, j, kk)
    if key not in var:
        c[0] += 1; var[key] = c[0]
    return var[key]
cls = []
def add(cl):
    cls.append(cl)
for i in range(n):
    for j in range(n):
        add([V(i, j, kk) for kk in range(n)])
        for a, b in itertools.combinations(range(n), 2):
            add([-V(i, j, a), -V(i, j, b)])
    for kk in range(n):
        add([V(i, j, kk) for j in range(n)])
        for j1, j2 in itertools.combinations(range(n), 2):
            add([-V(i, j1, kk), -V(i, j2, kk)])
for x in range(n):
    for y in range(n):
        for a in range(n):
            for b in range(n):
                for d in range(n):
                    add([-V(y, x, a), -V(a, y, b), -V(x, b, d), V(y, d, x)])
if "H" in flags:
    for a in range(n):
        for b in range(n):
            for p in range(n):
                for q in range(n):
                    for r in range(n):
                        add([-V(a, b, p), -V(a, p, q), -V(q, a, r), V(p, r, b)])
if "R" in flags:
    for a in range(n):
        for a2 in range(a + 1, n):
            for p in range(n):
                for q in range(n):
                    for r in range(n):
                        add([-V(a, p, q), -V(a2, p, q), -V(a, q, r), -V(a2, q, r)])
if "I" in flags:
    for y in range(n):
        for y2 in range(y + 1, n):
            for v in range(n):
                for w in range(n):
                    add([-V(y, 0, v), -V(y2, 0, v), -V(v, y, w), -V(v, y2, w)])
# fix L_0: cycle 0->1->...->k-1->0, then blocks of the partition
cyc = list(range(k)); pos = k
for L in part:
    cyc += list(range(pos, pos + L)); pos += L
for i in range(k):
    add([V(0, i, (i + 1) % k)])
pos = k
for L in part:
    for i in range(L):
        add([V(0, pos + i, pos + (i + 1) % L)])
    pos += L
for i in range(n):
    add([-V(i, 0, 0)])                       # defect: no fixer
for i in range(k):
    add([-V(i, 0, (i - 1) % k)])             # S2
for y in range(n):
    for a in range(n):
        add([-V(0, y, a), -V(a, 0, y)])      # S3
        add([-V(y, 0, a), -V(0, a, y)])      # S4
if "G" in flags:
    # 1-generated (WLOG for a minimal counterexample): the head of every extra L_0-cycle is a product of two earlier elements
    pos = k
    for L in part:
        earlier = list(range(pos))
        add([V(a, b, pos) for a in earlier for b in earlier])
        pos += L
for v1, v2 in itertools.combinations(range(n), 2):   # S5 column has >= 3 values
    add([V(i, 0, v) for i in range(n) for v in range(n) if v != v1 and v != v2])
s = Solver(name=name)
for cl in cls:
    s.add_clause(cl)
t0 = time.time()
r = s.solve()
dt = time.time() - t0
tag = "n%d_k%d_%s_%s" % (n, k, "-".join(map(str, part)) if part else "full", flags)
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
