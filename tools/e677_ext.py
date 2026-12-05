"""E677 -> E255 (finite): countermodel search in the equivariant-extension family.

Base G = (F_p, base_op) is an E677 magma that is scaling-equivariant (op(cx,cy) = c*op(x,y)).
Extension E = G x M with (x,s)*(y,t) = (x*y, [y,x](s,t)) where [y,x] is a fibre op depending only on the
normalised pair: A=[0,0], B=[0,b], C=[a,0], D_k=[a,k*a] (k = b/a, a,b != 0).
(ext-eq):  s = [y,q]( t, [x,r]( s, [y',y]( [y,x](t,s), t ) ) ),  q = L_y^{-1}x, r = (y*x)*y, y' = y*x.
Each fibre op is a left quasigroup (bijective rows).  E255 fails at (x,0) iff the fixer op F = [h(x),x]
(h(x) = (x*x)*x) has column 0 missing 0:  forall t, F(t,0) != 0.

Usage: python e677_ext.py <base: 43 | 41 | p:..> <m> [fail] [seconds] [solver]
"""
import sys
import itertools

sys.path.insert(0, "E:/oma/pylibs")
from pysat.formula import CNF
from pysat.solvers import Solver

BASES = {  # name -> (p, fn(x,y))
    "43": (7, lambda x, y: (4 * x + 3 * y) % 7),
    "41": (7, lambda x, y: (4 * x + y) % 7),
}


def check_e677(p, op):
    for x in range(p):
        for y in range(p):
            if op(y, op(x, op(op(y, x), y))) != x:
                return False
    return True


def pairs(base):
    """For every (x,y) in G^2 return the four normalised fibre-op labels (op1..op4)."""
    p, op = BASES[base]
    out = {}
    for x in range(p):
        for y in range(p):
            yp = op(y, x)                      # y' = y*x
            q = next(z for z in range(p) if op(y, z) == x)   # L_y^{-1} x
            r = op(yp, y)                      # (y*x)*y
            def lab(a, b):
                if a == 0 and b == 0:
                    return "A"
                if a == 0:
                    return "B"
                if b == 0:
                    return "C"
                return "D%d" % (b * pow(a, -1, p) % p)
            out[(x, y)] = (lab(y, q), lab(x, r), lab(yp, y), lab(y, x))
    return out


def fixer_op(base):
    """Normalised label of the fixer pair (h(x), x), h(x) = (x*x)*x, for x != 0 (must be the same for all x != 0)."""
    p, op = BASES[base]
    labs = set()
    for x in range(1, p):
        h = op(op(x, x), x)
        if h == 0 and x == 0:
            labs.add("A")
        elif h == 0:
            labs.add("B")
        elif x == 0:
            labs.add("C")
        else:
            labs.add("D%d" % (x * pow(h, -1, p) % p))
    assert len(labs) == 1, labs
    return labs.pop()


def build(base, m, fail):
    p, op = BASES[base]
    assert check_e677(p, op), "base is not E677"
    pr = pairs(base)
    ops = sorted({l for t in pr.values() for l in t})
    F = fixer_op(base)
    print("base", base, "p", p, "ops", ops, "fixer op", F)
    # role tables per X = x/y (y != 0) plus X = inf (y = 0)
    roles = {}
    for (x, y), t in pr.items():
        key = "zero" if (x, y) == (0, 0) else ("inf" if y == 0 else str(x * pow(y, -1, p) % p))
        if key in roles:
            assert roles[key] == t, (key, roles[key], t)
        roles[key] = t
    for key in sorted(roles):
        print("  X=%-3s op1..op4 = %s" % (key, roles[key]))
    cnf = CNF()
    nv = [0]

    def new():
        nv[0] += 1
        return nv[0]

    var = {}
    for o in ops:
        for i in range(m):
            for j in range(m):
                for k in range(m):
                    var[(o, i, j, k)] = new()

    def v(o, i, j, k):
        return var[(o, i, j, k)]

    # exactly one value per cell; each value once per row (left quasigroup)
    for o in ops:
        for i in range(m):
            for j in range(m):
                cnf.append([v(o, i, j, k) for k in range(m)])
                for a, b in itertools.combinations(range(m), 2):
                    cnf.append([-v(o, i, j, a), -v(o, i, j, b)])
            for k in range(m):
                cnf.append([v(o, i, j, k) for j in range(m)])
                for j1, j2 in itertools.combinations(range(m), 2):
                    cnf.append([-v(o, i, j1, k), -v(o, i, j2, k)])
    # (ext-eq) for every X and (s,t)
    seen = set()
    for key, (o1, o2, o3, o4) in roles.items():
        for s in range(m):
            for t in range(m):
                for j in range(m):
                    for k in range(m):
                        for l in range(m):
                            cl = (-v(o4, t, s, j), -v(o3, j, t, k), -v(o2, s, k, l), v(o1, t, l, s))
                            if cl not in seen:
                                seen.add(cl)
                                cnf.append(list(cl))
    if fail:
        for t in range(m):
            cnf.append([-v(F, t, 0, 0)])
    return cnf, var, ops, roles, F


def extract(model, var, ops, m):
    pos = set(l for l in model if l > 0)
    tabs = {}
    for o in ops:
        tabs[o] = [[next(k for k in range(m) if var[(o, i, j, k)] in pos) for j in range(m)] for i in range(m)]
    return tabs


def full_table(base, tabs, m):
    """Build the full |G|*m multiplication table of the extension and return (n, table)."""
    p, op = BASES[base]
    pr = pairs(base)
    n = p * m

    def mul(a, b):
        x, s = divmod(a, m)
        y, t = divmod(b, m)
        o1, o2, o3, o4 = pr[(x, y)]
        return op(x, y) * m + tabs[o4][s][t]
    T = [[mul(a, b) for b in range(n)] for a in range(n)]
    return n, T


def verify(n, T):
    bad = [(x, y) for x in range(n) for y in range(n) if T[y][T[x][T[T[y][x]][y]]] != x]
    e255 = [x for x in range(n) if T[T[T[x][x]][x]][x] != x]
    return bad, e255


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "43"
    m = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    fail = len(sys.argv) > 3 and sys.argv[3] == "fail"
    secs = int(sys.argv[4]) if len(sys.argv) > 4 else 600
    name = sys.argv[5] if len(sys.argv) > 5 else "cadical195"
    cnf, var, ops, roles, F = build(base, m, fail)
    print("vars", cnf.nv, "clauses", len(cnf.clauses), "fail", fail, flush=True)
    s = Solver(name=name)
    for cl in cnf.clauses:
        s.add_clause(cl)
    s.conf_budget = None
    import time
    t0 = time.time()
    res = s.solve()
    print("result", res, "time %.1fs" % (time.time() - t0), flush=True)
    if res:
        model = s.get_model()
        tabs = extract(model, var, ops, m)
        for o in ops:
            print(o, tabs[o])
        if "A" in tabs:
            n, T = full_table(base, tabs, m)
            bad, e255 = verify(n, T)
            print("full table n=%d: E677 violations %d, E255 failures %d %s" % (n, len(bad), len(e255), e255[:5]))
            import json
            json.dump({"base": base, "m": m, "tabs": tabs}, open("E:/oma/dl/e677_ext_sol_%s_%d%s.json" % (base, m, "_fail" if fail else ""), "w"))
    s.delete()
