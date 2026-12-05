"""The decisive instance for the family  (F7, x*y = 4x+3y) x M (|M| = 5), scaling-equivariant fibre ops.
WLOG: the op A at the diagonal orbit (0,0) is an E677 magma on 5 points, hence isomorphic to u*v = 2u - v, which is
invariant under all affine permutations of the fibre; so we may fix A := 2u - v and put the defect at fibre point 0.
The remaining symmetry is the multiplicative group F5* acting by conjugation (u -> c*u); it is broken by lex-leader.
E255 fails at (x,0) iff the fixer op F = D5 has column 0 free of 0.
Usage: python e677_ext_fixed.py <seconds> <solver> [SB]
"""
import sys, itertools, time, pickle
sys.path.insert(0, "E:/oma/pylibs")
sys.path.insert(0, "E:/oma/scratch")
import e677_ext as E
from pysat.solvers import Solver

secs = int(sys.argv[1]); name = sys.argv[2]
use_sb = len(sys.argv) > 3 and sys.argv[3] == "SB"
base, m = (sys.argv[4] if len(sys.argv) > 4 else "43"), 5
cnf, var, ops, roles, F = E.build(base, m, True)      # fail = True
cls = [list(c) for c in cnf.clauses]
def nv(key):
    if key not in var:
        var[key] = len(var) + 1
    return var[key]
v = lambda o, i, j, k: var[(o, i, j, k)]
Aop = (2 * 0 - 0)
for i in range(m):                                    # A := 2u - v
    for j in range(m):
        for k in range(m):
            cls.append([v("A", i, j, k)] if k == (2 * i - j) % m else [-v("A", i, j, k)])
if use_sb:                                            # lex-leader under u -> 2u  (order 4 on F5*)
    pi = [(2 * k) % m for k in range(m)]
    cells = [(o, i, j) for o in ops for i in range(m) for j in range(m)]
    prev = None
    for (o, i, j) in cells:
        if o == "A":
            continue
        i2, j2 = pi[i], pi[j]
        if prev is not None:
            for k1 in range(m):
                for k2 in range(m):
                    if k1 > pi[k2]:
                        cls.append([-prev, -v(o, i, j, k1), -v(o, i2, j2, k2)])
        ds = []
        for k in range(m):
            d = nv(("SBD", o, i, j, k)); ds.append(d)
            yk = v(o, i2, j2, pi[k])
            cls.append([-d, v(o, i, j, k)]); cls.append([-d, yk]); cls.append([d, -v(o, i, j, k), -yk])
        e = nv(("SBE", o, i, j))
        if prev is None:
            cls.append([-e] + ds)
            for d in ds:
                cls.append([e, -d])
        else:
            cls.append([-e, prev]); cls.append([-e] + ds)
            for d in ds:
                cls.append([e, -prev, -d])
        prev = e
print("ops", ops, "fixer", F, "vars", len(var), "clauses", len(cls), "SB", use_sb, flush=True)
s = Solver(name=name)
for cl in cls:
    s.add_clause(cl)
t0 = time.time()
r = s.solve()
print("RESULT ext_fixed %s m5 fail%s: %s in %.1fs" % (base, "SB" if use_sb else "", "SAT" if r else "UNSAT", time.time() - t0), flush=True)
if r:
    model = s.get_model(); posv = set(l for l in model if l > 0)
    tabs = {o: [[next(k for k in range(m) if var[(o, i, j, k)] in posv) for j in range(m)] for i in range(m)] for o in ops}
    for o in ops:
        print(o, tabs[o])
    n, T = E.full_table(base, tabs, m)
    bad, e255 = E.verify(n, T)
    print("VERIFY n=%d: E677 violations %d, E255 failures %d %s" % (n, len(bad), len(e255), e255[:8]), flush=True)
    if not bad and e255:
        pickle.dump(T, open("E:/oma/dl/e677_COUNTERMODEL_n%d.pkl" % n, "wb"))
        print("!!!! COUNTERMODEL FOUND")
s.delete()
