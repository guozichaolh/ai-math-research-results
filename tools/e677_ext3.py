"""Extension CSP (encoding v1, see e677_ext.py) solved from the product-solution phases; optionally enumerate solutions.
Usage: e677_ext3.py <base> <m> <ok|fail> <seconds> <solver> <maxsol> [nfix]"""
import sys, time, json, itertools
sys.path.insert(0, "E:/oma/pylibs"); sys.path.insert(0, "E:/oma/scratch")
import e677_ext as E
from pysat.solvers import Solver
base, m, mode = sys.argv[1], int(sys.argv[2]), sys.argv[3]
secs, name, maxsol = int(sys.argv[4]), sys.argv[5], int(sys.argv[6])
nfix = int(sys.argv[7]) if len(sys.argv) > 7 else -1   # fix the first nfix ops (alphabetical) to A
cnf, var, ops, roles, F = E.build(base, m, mode == "fail")
A = lambda u, v: (2 * u - v) % m
pos = {}
for o in ops:
    for i in range(m):
        for j in range(m):
            for k in range(m):
                pos[var[(o, i, j, k)]] = (A(i, j) == k)
phases = [l if pos[abs(l)] else -l for l in pos]
s = Solver(name=name)
for cl in cnf.clauses:
    s.add_clause(cl)
if nfix >= 0:
    for o in ops[:nfix]:
        for i in range(m):
            for j in range(m):
                s.add_clause([var[(o, i, j, A(i, j))]])
s.set_phases(phases)
t0 = time.time(); sols = []
while len(sols) < maxsol:
    r = s.solve()
    if not r:
        break
    mdl = s.get_model(); ps = set(l for l in mdl if l > 0)
    tabs = {o: [[next(k for k in range(m) if var[(o, i, j, k)] in ps) for j in range(m)] for i in range(m)] for o in ops}
    prod = all(tabs[o][i][j] == A(i, j) for o in ops for i in range(m) for j in range(m))
    sols.append((prod, tabs))
    if mode == "fail":
        n, T = E.full_table(base, tabs, m); bad, e255 = E.verify(n, T)
        print("SOLUTION: full table n=%d E677 violations %d, E255 failures %d %s" % (n, len(bad), len(e255), e255[:4]), flush=True)
        for o in ops: print(o, tabs[o])
        json.dump({"base": base, "m": m, "tabs": tabs, "T": T}, open("E:/oma/dl/e677_ext_COUNTERMODEL_%s_%d.json" % (base, m), "w"))
        break
    s.add_clause([-var[(o, i, j, tabs[o][i][j])] for o in ops for i in range(m) for j in range(m)])
print("mode", mode, "nfix", nfix, "solutions found", len(sols), "product-like", sum(1 for p, _ in sols if p), "time %.1f" % (time.time() - t0), flush=True)
s.delete()
