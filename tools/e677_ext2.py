"""E677 -> E255 (finite): countermodel search in the equivariant-extension family, encoding v2 (Tseitin aux + symmetry breaking).

See e677_ext.py for the math.  Usage:
   python e677_ext2.py <base 43|41> <m 5|7> <ok|fail> <seconds> <solver> [seed]
Symmetry breaking: A is fixed to the (unique) linear E677 magma on M up to iso (m=5: 2u-v; m=7: 4u+3v),
the E255-failure point is 0, and one more binary choice is broken.
"""
import sys
import time
import json
import itertools

sys.path.insert(0, "E:/oma/pylibs")
sys.path.insert(0, "E:/oma/scratch")
import e677_ext as E
from pysat.solvers import Solver

AMAGMA = {5: lambda u, v: (2 * u - v) % 5, 7: lambda u, v: (4 * u + 3 * v) % 7}


def build2(base, m, fail):
    p, op = E.BASES[base]
    pr = E.pairs(base)
    ops = sorted({l for t in pr.values() for l in t})
    F = E.fixer_op(base)
    roles = {}
    for (x, y), t in pr.items():
        key = "zero" if (x, y) == (0, 0) else ("inf" if y == 0 else str(x * pow(y, -1, p) % p))
        assert roles.get(key, t) == t
        roles[key] = t
    A = AMAGMA[m]
    for u in range(m):
        for v in range(m):
            for s in range(m):
                for t in range(m):
                    assert A(t, A(s, A(A(t, s), t))) == s, "A must be E677"
    cnf = []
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

    def cell_exo(cl, o, i, j):
        cl.append([v(o, i, j, k) for k in range(m)])
        for a, b in itertools.combinations(range(m), 2):
            cl.append([-v(o, i, j, a), -v(o, i, j, b)])

    for o in ops:
        for i in range(m):
            for j in range(m):
                cell_exo(cnf, o, i, j)
            for k in range(m):
                cnf.append([v(o, i, j, k) for j in range(m)])
                for j1, j2 in itertools.combinations(range(m), 2):
                    cnf.append([-v(o, i, j1, k), -v(o, i, j2, k)])
    # symmetry breaking: A fixed
    for i in range(m):
        for j in range(m):
            cnf.append([v("A", i, j, A(i, j))])

    # equations with aux:  w4 = op4(t,s) (reuse cell), w3 = op3(w4,t), w2 = op2(s,w3), then op1(t,w2) = s
    for key, (o1, o2, o3, o4) in roles.items():
        for t in range(m):
            w2s = []
            for s in range(m):
                w3 = [new() for _ in range(m)]
                w2 = [new() for _ in range(m)]
                for k in range(m):
                    for j in range(m):
                        cnf.append([-v(o4, t, s, j), -v(o3, j, t, k), w3[k]])
                cnf.append(w3)
                for a, b in itertools.combinations(range(m), 2):
                    cnf.append([-w3[a], -w3[b]])
                for l in range(m):
                    for k in range(m):
                        cnf.append([-w3[k], -v(o2, s, k, l), w2[l]])
                cnf.append(w2)
                for a, b in itertools.combinations(range(m), 2):
                    cnf.append([-w2[a], -w2[b]])
                for l in range(m):
                    cnf.append([-w2[l], v(o1, t, l, s)])
                    cnf.append([-v(o1, t, l, s), w2[l]])
                w2s.append(w2)
            # row t of op1 is injective, so s -> w2(s,t) is injective
            for a, b in itertools.combinations(range(m), 2):
                for l in range(m):
                    cnf.append([-w2s[a][l], -w2s[b][l]])
    if fail:
        for t in range(m):
            cnf.append([-v(F, t, 0, 0)])
        # break the residual symmetry u -> -u (A automorphism fixing 0): B(0,0) <= m//2
        cnf.append([-v("B", 0, 0, k) for k in range(m // 2 + 1, m)])
    return cnf, var, ops, roles, F


if __name__ == "__main__":
    base = sys.argv[1]
    m = int(sys.argv[2])
    fail = sys.argv[3] == "fail"
    secs = int(sys.argv[4])
    name = sys.argv[5]
    seed = sys.argv[6] if len(sys.argv) > 6 else None
    cnf, var, ops, roles, F = build2(base, m, fail)
    print("base", base, "m", m, "fail", fail, "fixer", F, "vars", max(var.values()), "clauses", len(cnf), flush=True)
    kw = {}
    if seed:
        kw["seed"] = int(seed)
    s = Solver(name=name, **kw)
    for cl in cnf:
        s.add_clause(cl)
    import signal
    t0 = time.time()
    def handler(signum, frame):
        raise TimeoutError()
    try:
        res = s.solve()
    except Exception as e:
        res = None
        print("exception", e)
    dt = time.time() - t0
    print("result", res, "time %.1fs" % dt, flush=True)
    if res:
        model = s.get_model()
        pos = set(l for l in model if l > 0)
        tabs = {o: [[next(k for k in range(m) if var[(o, i, j, k)] in pos) for j in range(m)] for i in range(m)] for o in ops}
        for o in ops:
            print(o, tabs[o])
        n, T = E.full_table(base, tabs, m)
        bad, e255 = E.verify(n, T)
        print("full table n=%d: E677 violations %d, E255 failures %d %s" % (n, len(bad), len(e255), e255[:5]), flush=True)
        json.dump({"base": base, "m": m, "tabs": tabs, "T": T}, open("E:/oma/dl/e677_ext_sol_%s_%d_%s.json" % (base, m, "fail" if fail else "ok"), "w"))
    s.delete()
