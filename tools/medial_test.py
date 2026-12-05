"""Is every finite E677 magma MEDIAL?   Test:  E677  ∧  ¬[ (x◇y)◇(z◇w) = (x◇z)◇(y◇w) ]  for one pointed cycle type.

Every known E677 magma is affine over an abelian group (x ◇ y = αx + βy + c), hence medial.  By the
Toyoda-type structure theorem a finite medial left quasigroup with bijective rows is linear over an abelian
group, and linear E677 magmas satisfy E255.  So "finite E677 ⟹ medial" would settle ETP 8.1.
A SAT answer here is a NON-MEDIAL E677 magma (new structure!); it is verified and saved.
Usage: python medial_test.py <n> <k> <part|""> <solver>      (wrap in a shell `timeout`: in-process limits do not work)
"""
import sys, itertools, time, pickle
sys.path.insert(0, "E:/oma/pylibs")
from pysat.solvers import Solver

n, k = int(sys.argv[1]), int(sys.argv[2])
part = [int(x) for x in sys.argv[3].split(",") if x]
name = sys.argv[4]
NO_E677 = len(sys.argv) > 5 and sys.argv[5] == 'noE'
YESMED = len(sys.argv) > 5 and sys.argv[5] == 'yesmed'    # control run: E677 AND mediality (must be SAT where models exist)      # control run without the E677 clauses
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
if not NO_E677:
    for x in range(n):                                  # E677
        for y in range(n):
            for a in range(n):
                for b in range(n):
                    for d in range(n):
                        add([-V(y, x, a), -V(a, y, b), -V(x, b, d), V(y, d, x)])
    for a in range(n):                                  # H(a, b) (redundant, valid)
        for b in range(n):
            for p in range(n):
                for q in range(n):
                    for r in range(n):
                        add([-V(a, b, p), -V(a, p, q), -V(q, a, r), V(p, r, b)])
cyc = [0] * n                                  # L_0 cycle structure (a relabelling, valid for this symmetric property)
for i in range(k):
    cyc[i] = (i + 1) % k
pos = k
for L in part:
    for i in range(L):
        cyc[pos + i] = pos + (i + 1) % L
    pos += L
for j in range(n):
    add([V(0, j, cyc[j])])

def onehot():
    v = []
    for t in range(n):
        c[0] += 1; v.append(c[0])
    add(v)
    for a, b in itertools.combinations(v, 2):
        add([-a, -b])
    return v
def link(P, Q, R):                             # R = "P ◇ Q" where P, Q are one-hot selectors
    for i in range(n):
        for j in range(n):
            for t in range(n):
                add([-P[i], -Q[j], -V(i, j, t), R[t]])
                add([-R[t], -P[i], -Q[j], V(i, j, t)])
X, Y, Z, W = onehot(), onehot(), onehot(), onehot()
A, B, C, D = onehot(), onehot(), onehot(), onehot()
link(X, Y, A); link(Z, W, B); link(X, Z, C); link(Y, W, D)
E, F = onehot(), onehot()
link(A, B, E); link(C, D, F)
if YESMED:                                     # control: require the witnesses to be medial instead
    for t in range(n):
        add([-E[t], F[t]]); add([E[t], -F[t]])
else:
    for t in range(n):                         # (x◇y)◇(z◇w)  ≠  (x◇z)◇(y◇w)
        add([-E[t], -F[t]])

def pick(sel, m):
    return next(t for t in range(n) if m[sel[t] - 1] > 0)
s = Solver(name=name, bootstrap_with=cls)
t0 = time.time(); r = s.solve(); dt = time.time() - t0
tag = "MEDIAL n=%d k=%d %s %s" % (n, k, "-".join(map(str, part)) if part else "full", name)
print("RESULT %s: %s in %.1fs (vars %d clauses %d)" % (tag, "SAT" if r is True else ("UNSAT" if r is False else "UNKNOWN"), dt, c[0], len(cls)), flush=True)
if r is True:
    m = s.get_model(); posv = set(l for l in m if l > 0)
    T = tuple(tuple(next(t for t in range(n) if var[(i, j, t)] in posv) for j in range(n)) for i in range(n))
    bad = [(x, y) for x in range(n) for y in range(n) if T[y][T[x][T[T[y][x]][y]]] != x]
    nonmed = [(x, y, z, w) for x in range(n) for y in range(n) for z in range(n) for w in range(n)
              if T[T[x][y]][T[z][w]] != T[T[x][z]][T[y][w]]]
    e255 = [x for x in range(n) if T[T[T[x][x]][x]][x] != x]
    print("VERIFY E677 violations %d; non-medial quadruples %d (e.g. %s); E255 failures %s" % (len(bad), len(nonmed), nonmed[:3], e255), flush=True)
    print("witness x,y,z,w =", pick(X, m), pick(Y, m), pick(Z, m), pick(W, m), flush=True)
    for row in T:
        print("  ", row)
    if not bad and nonmed:
        pickle.dump(T, open("E:/oma/dl/e677_NONMEDIAL_n%d.pkl" % n, "wb"))
        print("!!!! NON-MEDIAL E677 MAGMA (order %d) saved to E:/oma/dl/e677_NONMEDIAL_n%d.pkl" % (n, n), flush=True)
s.delete()
