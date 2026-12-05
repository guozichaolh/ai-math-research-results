"""Benchmark extra redundant clause families on fixed cubes of one pointed type (sequential plain/variant per cube).
Families (all logically implied by the base encoding):
  C   on the main L_0-cycle:  T[x_i][ T[x_{i+1}][0] ] = x_{i-1}   (E677 at (x_i, x), L_x injective): 2-literal clauses
  G   defect-point identities as short clauses via defined variables: g_i := T[x_{i+1}][0] ...
  SB  lex-leader symmetry breaking for the permutations commuting with L_0
Usage: python bench_variants.py <n> <k> <part> <cells> <cubes "a.b.c,..."> <variants "C,SB,...">
"""
import sys, time, threading
sys.path.insert(0, "E:/oma/pylibs"); sys.path.insert(0, "E:/oma/scratch")
from pysat.solvers import Solver
import e677_enc as Enc

n, k = int(sys.argv[1]), int(sys.argv[2])
part = [int(x) for x in sys.argv[3].split(",") if x]
cells = [tuple(int(z) for z in c.split(",")) for c in sys.argv[4].split(";")]
cubes = [tuple(int(z) for z in c.split(".")) for c in sys.argv[5].split(",")]
variants = sys.argv[6].split(",")
base, var, cyc = Enc.build(n, k, part)
cycpt = list(range(k))                       # main cycle points: x_i = i, x_{i+1} = L_0(i) = i+1 mod k

def fam_C():
    cls = []
    for i in range(k):
        xi, xn, xp = i, (i + 1) % k, (i - 1) % k
        for g in range(n):
            cls.append([-var[(xn, 0, g)], var[(xi, g, xp)]])      # T[x_i][g] = x_{i-1} whenever g = T[x_{i+1}][0]
    return cls

def fam_G():
    # H(x_i, 0): T[T[x_i][0]][ T[T[x_i][T[x_i][0]]][x_i] ] = 0     (3 nested): 3-literal clauses
    cls = []
    for i in range(k):
        for g in range(n):
            for h in range(n):
                for m in range(n):
                    cls.append([-var[(i, 0, g)], -var[(i, g, h)], -var[(h, i, m)], var[(g, m, 0)]])
    return cls

def fam_SB():
    cls = []
    for g in Enc.generators(n, k, part):
        Enc.add_lex_leader(cls, var, n, g)
    return cls

FAMS = {"C": fam_C, "G": fam_G, "SB": fam_SB}
cache = {}
def get(name):
    if name not in cache:
        cache[name] = FAMS[name]()
        print("family %s: %d clauses" % (name, len(cache[name])), flush=True)
    return cache[name]

def solve(cls, cv, limit=1800):
    s = Solver(name="cadical195", bootstrap_with=cls)
    for (i, j), v in zip(cells, cv):
        s.add_clause([var[(i, j, v)]])
    t = threading.Timer(limit, s.interrupt); t.daemon = True; t.start()
    t0 = time.time(); r = s.solve(); t.cancel()
    dt = time.time() - t0; s.delete()
    return r, dt

tot = {v: 0.0 for v in variants}
for cv in cubes:
    line = ["cube %s:" % (cv,)]
    for v in variants:
        cls = base
        for f in v.split("+"):
            if f != "base":
                cls = cls + get(f)
        r, dt = solve(cls, cv)
        tot[v] += dt
        line.append(" %s=%s %.0fs" % (v, r, dt))
    print(" ".join(line), flush=True)
print("TOTAL " + "  ".join("%s %.0fs" % (v, tot[v]) for v in variants), flush=True)
