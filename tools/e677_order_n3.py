"""Monolithic direct search with the short redundant clauses (resumable through the job ledger).
Encoding: e677_enc.build (E677, left quasigroup, H(a,b), defect at 0, row 0 = L_0 cycles, S2..S5)
  + C : on the main L_0-cycle,  T[x_i][ T[x_{i+1}][0] ] = x_{i-1}   (E677 at (x_i, 0) + injectivity of L_0): 2-literal clauses
  + G : H(x_i, 0) on the main cycle as 3-literal clauses
Usage: python e677_order_n3.py <n> <k> <part|""> <flags e.g. C or CG> [nodefect] [solver]
"""
import sys, time, threading, pickle
sys.path.insert(0, "E:/oma/pylibs"); sys.path.insert(0, "E:/oma/scratch")
from pysat.solvers import Solver
import e677_enc as Enc

n, k = int(sys.argv[1]), int(sys.argv[2])
part = [int(x) for x in sys.argv[3].split(",") if x]
flags = sys.argv[4]
nodefect = len(sys.argv) > 5 and sys.argv[5] == "nodefect"
name = sys.argv[6] if len(sys.argv) > 6 else "cadical195"
cls, var, cyc = Enc.build(n, k, part)
if nodefect:       # drop the defect units and S2..S5: satisfiability sanity check
    keep = []
    for cl in cls:
        if len(cl) == 1 and cl[0] < 0 and var.get((abs(cl[0]) - 1, )) is None:
            pass
        keep.append(cl)
    # simpler: identify them by literal: defect units are [-V(i,0,0)]
    drop = {var[(i, 0, 0)] for i in range(n)}
    def is_S(cl):
        # S2: [-V(i,0,i-1)] units ; S3/S4: binary clauses [-V(0,y,a), -V(a,0,y)] / [-V(y,0,a), -V(0,a,y)] ; S5: big clause of column-0 literals
        if len(cl) == 2 and all(l < 0 for l in cl):
            (i1, j1, t1) = next(key for key, v in var.items() if v == -cl[0])
            (i2, j2, t2) = next(key for key, v in var.items() if v == -cl[1])
            return (j1 == 0 and j2 == 0)
        if len(cl) > 6 and all(l > 0 for l in cl) and all(key[1] == 0 for key, v in var.items() if v in cl):
            return True
        return False
    cls = [cl for cl in cls if not (len(cl) == 1 and -cl[0] in drop) and not (len(cl) == 1 and cl[0] < 0 and next(key for key, v in var.items() if v == -cl[0])[1] == 0 and key[0] < k) and not is_S(cl)]
if "C" in flags:
    for i in range(k):
        xi, xn, xp = i, (i + 1) % k, (i - 1) % k
        for g in range(n):
            cls.append([-var[(xn, 0, g)], var[(xi, g, xp)]])
if "G" in flags:
    for i in range(k):
        for g in range(n):
            for h in range(n):
                for m in range(n):
                    cls.append([-var[(i, 0, g)], -var[(i, g, h)], -var[(h, i, m)], var[(g, m, 0)]])
s = Solver(name=name, bootstrap_with=cls)
t0 = time.time(); r = s.solve(); dt = time.time() - t0
tag = "n%d_k%d_%s_%s%s" % (n, k, "-".join(map(str, part)) if part else "full", flags, "_nodefect" if nodefect else "")
print("RESULT %s: %s in %.1fs (clauses %d)" % (tag, "SAT" if r else ("UNSAT" if r is False else "UNKNOWN"), dt, len(cls)), flush=True)
if r:
    m = s.get_model(); posv = set(l for l in m if l > 0)
    T = tuple(tuple(next(t for t in range(n) if var[(i, j, t)] in posv) for j in range(n)) for i in range(n))
    bad = [(x, y) for x in range(n) for y in range(n) if T[y][T[x][T[T[y][x]][y]]] != x]
    e255 = [x for x in range(n) if T[T[T[x][x]][x]][x] != x]
    print("VERIFY n=%d E677 violations %d, E255 failures %s" % (n, len(bad), e255), flush=True)
    for row in T:
        print("  ", row)
    if not bad and e255:
        pickle.dump(T, open("E:/oma/dl/e677_COUNTERMODEL_n%d.pkl" % n, "wb"))
        print("!!!! COUNTERMODEL FOUND")
s.delete()
