"""For each subset S of the 8 fibre ops (F must be free), fix the others to the product magma and solve with the failure constraint.
Usage: e677_subset.py <base> <seconds> <solver>   -> prints one line per subset."""
import sys, time, itertools
sys.path.insert(0, "E:/oma/pylibs"); sys.path.insert(0, "E:/oma/scratch")
import e677_ext as E
from pysat.solvers import Solver
base, secs, name = sys.argv[1], int(sys.argv[2]), sys.argv[3]
m = 5
cnf, var, ops, roles, F = E.build(base, m, True)
ops2 = [o for o in ops if o != "A"]
A = lambda u, v: (2 * u - v) % m
def phases_for(free):
    pos = {}
    for o in ops:
        for i in range(m):
            for j in range(m):
                for k in range(m):
                    pos[var[(o, i, j, k)]] = (A(i, j) == k)
    return [l if pos[abs(l)] else -l for l in pos]
res = {}
for r in range(1, len(ops2) + 1):
    for S in itertools.combinations(ops2, r):
        if F not in S:
            continue
        s = Solver(name=name)
        for cl in cnf.clauses:
            s.add_clause(cl)
        for o in ops2:
            if o not in S:
                for i in range(m):
                    for j in range(m):
                        s.add_clause([var[(o, i, j, A(i, j))]])
        s.set_phases(phases_for(S))
        t0 = time.time()
        r_ = s.solve()
        dt = time.time() - t0
        tag = "SAT" if r_ else "UNSAT"
        line = "%s free=%s %s %.1fs" % (base, ",".join(S), tag, dt)
        print(line, flush=True)
        if r_:
            mdl = s.get_model(); ps = set(l for l in mdl if l > 0)
            tabs = {o: [[next(k for k in range(m) if var[(o, i, j, k)] in ps) for j in range(m)] for i in range(m)] for o in ops}
            n, T = E.full_table(base, tabs, m); bad, e255 = E.verify(n, T)
            print("   >>> COUNTERMODEL? n=%d E677 violations %d E255 failures %d" % (n, len(bad), len(e255)), flush=True)
            import json
            json.dump({"base": base, "m": m, "tabs": tabs, "T": T}, open("E:/oma/dl/e677_ext_COUNTERMODEL_%s.json" % base, "w"))
        s.delete()
