"""Enumerate all E677 magmas of small order n (rows bijective), classify up to isomorphism, check E255.
Usage: python e677_small.py <n> [max_models]
"""
import sys, itertools
sys.path.insert(0, "E:/oma/pylibs")
from pysat.solvers import Solver

n = int(sys.argv[1])
cap = int(sys.argv[2]) if len(sys.argv) > 2 else 10**9
var = {}
c = [0]
def V(i, j, k):
    if (i, j, k) not in var:
        c[0] += 1
        var[(i, j, k)] = c[0]
    return var[(i, j, k)]

def base_clauses():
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
    # E677: x = y*(x*((y*x)*y));  clause over table entries
    for x in range(n):
        for y in range(n):
            for a in range(n):      # y*x = a
                for b in range(n):  # a*y = b
                    for d in range(n):  # x*b = d
                        # y*d = x
                        cls.append([-V(y, x, a), -V(a, y, b), -V(x, b, d), V(y, d, x)])
    return cls

def e255_fail(T):
    return [x for x in range(n) if T[T[T[x][x]][x]][x] != x]

def canon(T):
    best = None
    for p in itertools.permutations(range(n)):
        q = [p.index(i) for i in range(n)]
        U = tuple(tuple(p[T[q[i]][q[j]]] for j in range(n)) for i in range(n))
        if best is None or U < best:
            best = U
    return best

cls = base_clauses()
print("n=%d vars %d clauses %d" % (n, c[0], len(cls)), flush=True)
s = Solver(name="cadical195")
for cl in cls:
    s.add_clause(cl)
models = []
types = {}
t0 = __import__("time").time()
while len(models) < cap and s.solve():
    m = s.get_model()
    pos = set(l for l in m if l > 0)
    T = tuple(tuple(next(k for k in range(n) if var[(i, j, k)] in pos) for j in range(n)) for i in range(n))
    models.append(T)
    key = canon(T)
    types.setdefault(key, []).append(T)
    s.add_clause([-var[(i, j, T[i][j])] for i in range(n) for j in range(n)])
print("models", len(models), "iso types", len(types), "time %.1f" % (__import__("time").time() - t0), flush=True)
for key, lst in types.items():
    f = e255_fail(key)
    print("type size %d  E255 failures %s" % (len(lst), f))
    for row in key:
        print("   ", row)
    break
import pickle
pickle.dump({"models": models, "types": list(types.keys())}, open("E:/oma/dl/e677_small_%d.pkl" % n, "wb"))
s.delete()
