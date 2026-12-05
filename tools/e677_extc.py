"""Extension CSP over an affine base (F_p, x*y = A x + B y + C) that is translation-invariant (A+B = 1):
fibre ops are indexed by the difference delta = second - first (since translations are automorphisms).
Labels: lab(u,v) = (v-u) mod p.   Equations: for every (x,y) in F_p^2, s,t in M:
    s = op[y,q]( t, op[x,r]( s, op[y',y]( op[y,x](t,s), t ) ) )
with q = L_y^{-1}x, r = (y*x)*y, y' = y*x.  Fixer op F = op[h(x),x], h(x) = (x*x)*x (independent of x).
E255 fails at (x,s) iff column s of F misses s.  Usage:
    python e677_extc.py <p> <A> <B> <C> <m> <ok|fail> <seconds> <solver>
"""
import sys, itertools, time, json
sys.path.insert(0, "E:/oma/pylibs")
from pysat.solvers import Solver

def main():
    p, A, B, C, m = (int(a) for a in sys.argv[1:6])
    mode, secs, name = sys.argv[6], int(sys.argv[7]), sys.argv[8]
    op = lambda x, y: (A * x + B * y + C) % p
    assert all(op(y, op(x, op(op(y, x), y))) == x for x in range(p) for y in range(p)), "base not E677"
    assert all(op(x + t, y + t) == (op(x, y) + t) % p for x in range(p) for y in range(p) for t in range(p)), "not translation invariant"
    lab = lambda u, v: (v - u) % p
    hs = {lab(op(op(x, x), x), x) for x in range(p)}
    assert len(hs) == 1, hs
    F = hs.pop()
    ops = list(range(p))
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
            roles.add((lab(y, q), lab(x, r), lab(yp, y), lab(y, x)))
    print("base p=%d op=%dx+%dy+%d  roles %d  fixer op %d  (base fixer ok: %s)" % (
        p, A, B, C, len(roles), F, all(op(op(op(x, x), x), x) == x for x in range(p))), flush=True)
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
    print("vars %d clauses %d mode %s" % (len(var), len(cls), mode), flush=True)
    s = Solver(name=name)
    for cl in cls:
        s.add_clause(cl)
    t0 = time.time()
    r = s.solve()
    print("RESULT p%d_%d_%d_%d_m%d_%s: %s in %.1fs" % (p, A, B, C, m, mode, "SAT" if r else "UNSAT", time.time() - t0), flush=True)
    if r:
        model = s.get_model(); posv = set(l for l in model if l > 0)
        tabs = {o: [[next(k for k in range(m) if v(o, i, j, k) in posv) for j in range(m)] for i in range(m)] for o in ops}
        for o in ops:
            print(o, tabs[o])
        n = p * m
        def mul(a, b):
            x, s_ = divmod(a, m); y, t_ = divmod(b, m)
            return op(x, y) * m + tabs[lab(x, y)][s_][t_]
        T = [[mul(a, b) for b in range(n)] for a in range(n)]
        bad = [(x, y) for x in range(n) for y in range(n) if T[y][T[x][T[T[y][x]][y]]] != x]
        e255 = [x for x in range(n) if T[T[T[x][x]][x]][x] != x]
        print("VERIFY n=%d: E677 violations %d, E255 failures %d %s" % (n, len(bad), len(e255), e255[:8]), flush=True)
        json.dump({"p": p, "A": A, "B": B, "C": C, "m": m, "tabs": {str(k): t for k, t in tabs.items()}},
                  open("E:/oma/dl/e677_extc_sol_%d_%d_%d_%d_%d_%s.json" % (p, A, B, C, m, mode), "w"))
    s.delete()

main()
