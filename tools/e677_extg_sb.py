"""General equivariant-extension CSP over an affine base (F_p, x*y = A x + B y + C).

Fibre ops are indexed by the orbits of pairs (u,v) under the group of AFFINE AUTOMORPHISMS of the base
(x -> a x + b with op(ax+b, ay+b) = a op(x,y) + b).  Using a subgroup of Aut is always valid.
Extension E = G x M,  (x,s)*(y,t) = (x*y, op[orb(y,x)](s,t));  each fibre op bijective in the 2nd argument.
E677 for E  <=>  for all (x,y) in G^2, s,t in M:
        s = op[y,q]( t, op[x,r]( s, op[y',y]( op[y,x](t,s), t ) ) ),   q = L_y^-1 x, r = (y*x)*y, y' = y*x.
E255 fails at (x0, 0)  <=>  column 0 of F = op[orb(h(x0),x0)] misses 0,  h(x) = (x*x)*x.

Usage: python e677_extg.py <p> <A> <B> <C> <m> <ok|fail> <seconds> <solver> [x0]
"""
import sys, itertools, time, json
sys.path.insert(0, "E:/oma/pylibs")
from pysat.solvers import Solver

def main():
    p, A, B, C, m = (int(a) for a in sys.argv[1:6])
    mode, secs, name = sys.argv[6], int(sys.argv[7]), sys.argv[8]
    x0 = int(sys.argv[9]) if len(sys.argv) > 9 else 0
    op = lambda x, y: (A * x + B * y + C) % p
    assert all(op(y, op(x, op(op(y, x), y))) == x for x in range(p) for y in range(p)), "base not E677"
    assert all(op(op(op(x, x), x), x) == x for x in range(p)), "base does not satisfy 255"
    auts = [(a, b) for a in range(1, p) for b in range(p)
            if all(op((a * x + b) % p, (a * y + b) % p) == (a * op(x, y) + b) % p for x in range(p) for y in range(p))]
    def orb(u, v):
        return min(((a * u + b) % p, (a * v + b) % p) for a, b in auts)
    def porb(u):
        return min((a * u + b) % p for a, b in auts)
    hs = {orb(op(op(x, x), x), x) for x in range(p) if porb(x) == porb(x0)}
    assert len(hs) == 1, hs
    F = hs.pop()
    ops = sorted({orb(u, v) for u in range(p) for v in range(p)})
    idx = {o: i for i, o in enumerate(ops)}
    print("base p=%d op=%dx+%dy+%d | Aut(affine) %d maps | pair orbits (=ops) %d | point orbits %d | fixer op %s | defect rep x0=%d" % (
        p, A, B, C, len(auts), len(ops), len({porb(x) for x in range(p)}), F, x0), flush=True)
    var = {}
    def v(o, i, j, k):
        key = (o, i, j, k)
        if key not in var:
            var[key] = len(var) + 1
        return var[key]
    cls = []
    for o in ops:
        for i in range(m):
            for j in range(m):
                cls.append([v(o, i, j, k) for k in range(m)])
                for a, b in itertools.combinations(range(m), 2):
                    cls.append([-v(o, i, j, a), -v(o, i, j, b)])
            for k in range(m):
                cls.append([v(o, i, j, k) for j in range(m)])
                for j1, j2 in itertools.combinations(range(m), 2):
                    cls.append([-v(o, i, j1, k), -v(o, i, j2, k)])
    roles = set()
    for x in range(p):
        for y in range(p):
            q = next(z for z in range(p) if op(y, z) == x)
            yp = op(y, x)
            r = op(yp, y)
            roles.add((orb(y, q), orb(x, r), orb(yp, y), orb(y, x)))
    for (o1, o2, o3, o4) in sorted(roles):
        for s in range(m):
            for t in range(m):
                for j in range(m):
                    for k in range(m):
                        for l in range(m):
                            cls.append([-v(o4, t, s, j), -v(o3, j, t, k), -v(o2, s, k, l), v(o1, t, l, s)])
    if mode == "fail":
        for t in range(m):
            cls.append([-v(F, t, 0, 0)])
    def nv(key):
        if key not in var:
            var[key] = len(var) + 1
        return var[key]
    if "SB" in sys.argv:   # symmetry breaking: conjugation of all fibre ops by a permutation of {1..m-1} (0 fixed)
        cells = [(o, i, j) for o in ops for i in range(m) for j in range(m)]
        LIMIT = int(sys.argv[sys.argv.index("SB") + 1]) if len(sys.argv) > sys.argv.index("SB") + 1 and sys.argv[sys.argv.index("SB") + 1].isdigit() else len(cells)
        for g in range(1, m - 1):                 # transposition (g, g+1)
            pi = list(range(m)); pi[g], pi[g + 1] = g + 1, g
            prev = None
            for (o, i, j) in cells[:LIMIT]:
                i2, j2 = pi[i], pi[j]
                if prev is not None:
                    for k1 in range(m):           # prefix equal  ==>  not (X > Y)
                        for k2 in range(m):
                            if k1 > pi[k2]:
                                cls.append([-prev, -v(o, i, j, k1), -v(o, i2, j2, k2)])
                ds = []
                for k in range(m):                # D_k <-> X = k and Y = k   (Y = pi(value at permuted cell))
                    d = nv(("SBD", g, o, i, j, k)); ds.append(d)
                    yk = v(o, i2, j2, pi[k])      # value at permuted cell equals pi[k]  <=>  Y = k
                    cls.append([-d, v(o, i, j, k)]); cls.append([-d, yk]); cls.append([d, -v(o, i, j, k), -yk])
                e = nv(("SBE", g, o, i, j))        # prefix equal up to this cell
                if prev is None:
                    cls.append([-e] + ds)
                    for d in ds:
                        cls.append([e, -d])
                else:
                    cls.append([-e, prev]); cls.append([-e] + ds)
                    for d in ds:
                        cls.append([e, -prev, -d])
                prev = e
    print("roles %d  vars %d clauses %d mode %s" % (len(roles), len(var), len(cls), mode), flush=True)
    s = Solver(name=name)
    for cl in cls:
        s.add_clause(cl)
    t0 = time.time()
    r = s.solve()
    print("RESULT base(%d,%d,%d,%d) m%d %s x0=%d: %s in %.1fs" % (p, A, B, C, m, mode, x0, "SAT" if r else "UNSAT", time.time() - t0), flush=True)
    if r:
        model = s.get_model(); posv = set(l for l in model if l > 0)
        tabs = {o: [[next(k for k in range(m) if v(o, i, j, k) in posv) for j in range(m)] for i in range(m)] for o in ops}
        for o in ops:
            print(o, tabs[o])
        n = p * m
        def mul(a, b):
            x, s_ = divmod(a, m); y, t_ = divmod(b, m)
            return op(x, y) * m + tabs[orb(x, y)][s_][t_]
        T = [[mul(a, b) for b in range(n)] for a in range(n)]
        bad = [(x, y) for x in range(n) for y in range(n) if T[y][T[x][T[T[y][x]][y]]] != x]
        e255 = [x for x in range(n) if T[T[T[x][x]][x]][x] != x]
        print("VERIFY n=%d: E677 violations %d, E255 failures %d %s" % (n, len(bad), len(e255), e255[:8]), flush=True)
        if mode == "fail" and not bad and e255:
            json.dump({"p": p, "A": A, "B": B, "C": C, "m": m, "ops": ops, "tabs": tabs},
                      open("E:/oma/dl/e677_COUNTERMODEL_extg_%d_%d_%d_%d_%d.json" % (p, A, B, C, m), "w"))
            import pickle
            pickle.dump(T, open("E:/oma/dl/e677_COUNTERMODEL_n%d.pkl" % n, "wb"))
    s.delete()

main()
