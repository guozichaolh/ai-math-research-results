"""Enumerate right-affine E677 magmas over F_q (y*x = A(y)x + B(y)) and report which slope-vectors A occur.
Usage: python e677_affine_enum.py <q> <maxsol> <seconds> [solver]
"""
import sys, time, pickle, collections
sys.path.insert(0, "E:/oma/pylibs"); sys.path.insert(0, "E:/oma/scratch")
from pysat.solvers import Solver
import importlib.util
spec_ = importlib.util.spec_from_file_location("e677_affine", "E:/oma/scratch/e677_affine.py")

# reuse build_field by exec'ing the module source without running main
src = open("E:/oma/scratch/e677_affine.py", encoding="utf-8").read().replace("\nmain()\n", "\n")
g = {}
exec(src, g)
build_field = g["build_field"]

def main():
    spec, maxsol, secs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    name = sys.argv[4] if len(sys.argv) > 4 else "cadical195"
    q, add, mul, neg, inv = build_field(spec)
    sub = lambda a, b: add(a, neg(b))
    F = range(q); Fs = range(1, q)
    var = {}; cnt = [0]
    def V(key):
        if key not in var:
            cnt[0] += 1; var[key] = cnt[0]
        return var[key]
    A = lambda y, a: V(("A", y, a)); B = lambda y, b: V(("B", y, b))
    CJ = lambda x, s, r, a: V(("CJ", x, s, r, a)); OK = lambda x, s, r: V(("OK", x, s, r)); U = lambda y, x, u: V(("U", y, x, u))
    cls = []
    for y in F:
        cls.append([A(y, a) for a in Fs])
        for a1, a2 in itertools.combinations(Fs, 2):
            cls.append([-A(y, a1), -A(y, a2)])
        cls.append([B(y, b) for b in F])
        for b1, b2 in itertools.combinations(F, 2):
            cls.append([-B(y, b1), -B(y, b2)])
    for x in F:
        for s in F:
            for r in F:
                cjs = []
                for a in Fs:
                    c = CJ(x, s, r, a); cjs.append(c)
                    cls.append([-c, A(x, a)]); cls.append([-c, B(x, sub(r, mul(s, a)))]); cls.append([c, -A(x, a), -B(x, sub(r, mul(s, a)))])
                cls.append([-OK(x, s, r)] + cjs)
                for c in cjs:
                    cls.append([OK(x, s, r), -c])
    for y in F:
        for x in F:
            for a in Fs:
                for b in F:
                    cls.append([-A(y, a), -B(y, b), U(y, x, add(mul(a, x), b))])
                for u in F:
                    cls.append([-U(y, x, u), -A(y, a), B(y, sub(u, mul(a, x)))])
                if x != 0:
                    for b in F:
                        cls.append([-U(y, x, add(mul(a, x), b)), -B(y, b), A(y, a)])
    s = Solver(name=name)
    for cl in cls:
        s.add_clause(cl)
    for y in F:
        for x in F:
            for u in F:
                l1 = -U(y, x, u)
                for r in F:
                    l2 = -U(y, r, x)
                    for ss in F:
                        s.add_clause([l1, l2, -U(u, y, ss), OK(x, ss, r)])
    sols = []; slopes = collections.Counter(); t0 = time.time()
    for it in range(maxsol):
        if time.time() - t0 > secs:
            print("time limit"); break
        r = s.solve()
        if not r:
            print("exhausted after", it); break
        m = s.get_model(); posv = set(l for l in m if l > 0)
        Av = tuple(next(a for a in Fs if A(y, a) in posv) for y in F)
        Bv = tuple(next(b for b in F if B(y, b) in posv) for y in F)
        # verify
        T = [[add(mul(Av[y], x), Bv[y]) for x in F] for y in F]
        assert all(T[y][T[x][T[T[y][x]][y]]] == x for x in F for y in F)
        e255 = [x for x in F if T[T[T[x][x]][x]][x] != x]
        nA = len(set(Av))
        slopes[nA] += 1
        sols.append((Av, Bv, len(e255)))
        if nA > 1 or e255:
            print("solution with %d distinct slopes, e255 failures %d: A=%s B=%s" % (nA, len(e255), Av, Bv), flush=True)
        s.add_clause([-l for l in (list(A(y, Av[y]) for y in F) + list(B(y, Bv[y]) for y in F))])
    print("q=%s: %d solutions, histogram of (#distinct slopes): %s, e255-failing: %d, %.1fs" % (
        spec, len(sols), dict(slopes), sum(1 for z in sols if z[2]), time.time() - t0), flush=True)
    pickle.dump(sols, open("E:/oma/dl/e677_affine_sols_%s.pkl" % spec, "wb"))
    s.delete()

import itertools
main()
