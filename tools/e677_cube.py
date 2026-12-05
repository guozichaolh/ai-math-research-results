"""Cube-and-conquer worker for the direct E677 countermodel search (resumable).

One pointed type (n, k, partition) is split into cubes by fixing a few table cells; the cubes are dealt
round-robin to `workers` workers; this is worker number `windex`.  Every cube's result is appended to its own
results file the moment it is known, so a crash loses at most one cube; on restart finished cubes are skipped.
The summary (cube_summary.py) merges the workers' files: all cubes UNSAT  <=>  the type has no countermodel.

Encoding = e677_order_n2.py with flags H (redundant clauses for H(a,b)); defect at 0; L_0-cycle structure fixed.
Solving is incremental: the clauses are loaded once and every cube is solved under its unit literals as assumptions.

Usage: python e677_cube.py <n> <k> <part|""> <cells "i,j;i,j;i,j"> <workers> <windex> [limit_secs_per_cube] [seed]
"""
import sys, itertools, time, os, threading
sys.path.insert(0, "E:/oma/pylibs")
from pysat.solvers import Solver

n, k = int(sys.argv[1]), int(sys.argv[2])
part = [int(x) for x in sys.argv[3].split(",") if x] if sys.argv[3] else []
cells = [tuple(int(z) for z in c.split(",")) for c in sys.argv[4].split(";")]
workers, windex = int(sys.argv[5]), int(sys.argv[6])
limit = int(sys.argv[7]) if len(sys.argv) > 7 else 600
seed = int(sys.argv[8]) if len(sys.argv) > 8 else 1
SOLVER = sys.argv[9] if len(sys.argv) > 9 else "cadical195"
assert sum(part) == n - k and part == sorted(part, reverse=True)
TAG = "o%d_k%d_%s_%s" % (n, k, "-".join(map(str, part)) if part else "full", "-".join("%d.%d" % c for c in cells))
RESDIR = "E:/oma/jobs/cubes"; os.makedirs(RESDIR, exist_ok=True)
RES = "%s/%s_w%d.txt" % (RESDIR, TAG, windex)

var = {}; c = [0]
def V(i, j, kk):
    key = (i, j, kk)
    if key not in var:
        c[0] += 1; var[key] = c[0]
    return var[key]
cls = []
add = cls.append
for i in range(n):
    for j in range(n):
        add([V(i, j, kk) for kk in range(n)])
        for a, b in itertools.combinations(range(n), 2):
            add([-V(i, j, a), -V(i, j, b)])
    for kk in range(n):
        add([V(i, j, kk) for j in range(n)])
        for j1, j2 in itertools.combinations(range(n), 2):
            add([-V(i, j1, kk), -V(i, j2, kk)])
for x in range(n):
    for y in range(n):
        for a in range(n):
            for b in range(n):
                for d in range(n):
                    add([-V(y, x, a), -V(a, y, b), -V(x, b, d), V(y, d, x)])
for a in range(n):                                   # H(a,b): (a*b)*((a*(a*b))*a) = b
    for b in range(n):
        for p in range(n):
            for q in range(n):
                for r in range(n):
                    add([-V(a, b, p), -V(a, p, q), -V(q, a, r), V(p, r, b)])
cyc = [0] * n                                        # cyc[j] = T[0][j]
for i in range(k):                                   # main cycle 0 -> 1 -> ... -> k-1 -> 0
    cyc[i] = (i + 1) % k
pos = k
for L in part:                                       # each further cycle on its own consecutive block of points
    for i in range(L):
        cyc[pos + i] = pos + (i + 1) % L
    pos += L
for j in range(n):
    add([V(0, j, cyc[j])])
for i in range(n):
    add([-V(i, 0, 0)])                               # defect at 0: no left fixer
for i in range(k):
    add([-V(i, 0, (i - 1) % k)])                     # S2
for y in range(n):
    for a in range(n):
        add([-V(0, y, a), -V(a, 0, y)])              # S3
        add([-V(y, 0, a), -V(0, a, y)])              # S4
for v1, v2 in itertools.combinations(range(n), 2):   # S5: column 0 has >= 3 values
    add([V(i, 0, v) for i in range(n) for v in range(n) if v != v1 and v != v2])

cubes = []
for vals in itertools.product(range(n), repeat=len(cells)):
    ok = True
    for (i, j), v in zip(cells, vals):
        if i == 0 and v != cyc[j]: ok = False
        if j == 0 and v == 0: ok = False
        if j == 0 and i < k and v in ((i + 1) % k, (i - 1) % k): ok = False
    if ok:
        cubes.append(vals)
# --- canonical cubes ---------------------------------------------------------------------------
# Permutations of the points that commute with L_0 (rotations of the other cycles, swaps of equal-length cycles) and
# map the set of cube cells to itself turn a solution of one cube into a solution of another cube.  Only the
# lexicographically smallest cube of each orbit is solved; the others are recorded as SKIP (see cube_summary.py).
def cycles_list():
    cs = []; pos = k
    for L in part:
        cs.append(list(range(pos, pos + L))); pos += L
    return cs
gens = []
cs = cycles_list()
for c in cs:
    if len(c) > 1:
        sg = list(range(n))
        for t in range(len(c)):
            sg[c[t]] = c[(t + 1) % len(c)]
        gens.append(tuple(sg))
for c1, c2 in zip(cs, cs[1:]):
    if len(c1) == len(c2):
        sg = list(range(n))
        for t in range(len(c1)):
            sg[c1[t]] = c2[t]; sg[c2[t]] = c1[t]
        gens.append(tuple(sg))
cellpos = {c: t for t, c in enumerate(cells)}
vg = []                                  # (sigma, sigma^-1) preserving the cell set
for sg in gens:
    inv = [0] * n
    for v in range(n):
        inv[sg[v]] = v
    if all((sg[i], sg[j]) in cellpos for (i, j) in cells):
        vg.append((sg, inv))

def canon(cv):
    best = tuple(cv); frontier = {best}; seen = {best}
    while frontier:
        nf = set()
        for c in frontier:
            for sg, inv in vg:
                c2 = [0] * len(cells)
                for t, (i, j) in enumerate(cells):
                    c2[cellpos[(sg[i], sg[j])]] = inv[c[t]]
                c2 = tuple(c2)
                if c2 not in seen:
                    seen.add(c2); nf.add(c2)
                if c2 < best:
                    best = c2
        frontier = nf
    return best

mine = [cv for idx, cv in enumerate(cubes) if idx % workers == windex]
done = {}
if os.path.exists(RES):
    for line in open(RES):
        z = line.split()
        if len(z) >= 2:
            done[tuple(int(t) for t in z[0].split(","))] = z[1]
todo = []
for cv in mine:
    if cv in done:
        continue
    if vg:
        b = canon(cv)
        if b != cv:
            with open(RES, "a") as f:
                f.write("%s SKIP %s\n" % (",".join(map(str, cv)), ",".join(map(str, b)))); f.flush(); os.fsync(f.fileno())
            continue
    todo.append(cv)
print("CUBE %s cells=%s: %d cubes, worker %d/%d has %d, done %d, todo %d (vars %d clauses %d; %d cell-preserving symmetries)" % (
    TAG, cells, len(cubes), windex, workers, len(mine), len(mine) - len(todo), len(todo), c[0], len(cls), len(vg)), flush=True)

# --- coordination: skip cubes that another worker of the same type has already solved -----------------------
# (lets extra workers be added to a long type at any time; the other workers' result files are re-read every 20 s)
def solved_elsewhere():
    res = {}
    for fn in os.listdir(RESDIR):
        if fn.startswith(TAG + "_w") and fn.endswith(".txt") and fn != os.path.basename(RES):
            try:
                for line in open(os.path.join(RESDIR, fn)):
                    z = line.split()
                    if len(z) >= 2:
                        res[tuple(int(t) for t in z[0].split(","))] = z[1]
            except (OSError, ValueError):
                pass                      # a line another worker is just writing
    return res

t_all = time.time(); stats = {"SAT": 0, "UNSAT": 0, "UNKNOWN": 0}
timer = None
other = solved_elsewhere(); last_scan = time.time(); skipped = 0
for cv in todo:
    if cv in other:
        skipped += 1
        continue
    if time.time() - last_scan > 20:
        other = solved_elsewhere(); last_scan = time.time()
        if cv in other:
            skipped += 1
            continue
    # a FRESH solver per cube: incremental solving under assumptions turned out ~10x slower here.
    # NOTE: the per-cube time limit is INEFFECTIVE on this machine (pysat's solve() holds the GIL, so the
    # Timer thread only runs after solve() returns); every cube runs until it is solved.
    s = Solver(name=SOLVER, bootstrap_with=cls)
    for (i, j), v in zip(cells, cv):
        s.add_clause([V(i, j, v)])
    t0 = time.time()
    if limit > 0:
        timer = threading.Timer(limit, s.interrupt); timer.daemon = True; timer.start()
    r = s.solve()
    if timer: timer.cancel()
    dt = time.time() - t0
    st = "SAT" if r is True else ("UNSAT" if r is False else "UNKNOWN")
    stats[st] += 1
    with open(RES, "a") as f:
        f.write("%s %s %.1f %s\n" % (",".join(map(str, cv)), st, dt, SOLVER)); f.flush(); os.fsync(f.fileno())
    if r is True:
        m = s.get_model(); posv = set(l for l in m if l > 0)
        T = tuple(tuple(next(kk for kk in range(n) if var[(i, j, kk)] in posv) for j in range(n)) for i in range(n))
        bad = [(x, y) for x in range(n) for y in range(n) if T[y][T[x][T[T[y][x]][y]]] != x]
        e255 = [x for x in range(n) if T[T[T[x][x]][x]][x] != x]
        print("!!!! SAT cube %s: VERIFY E677 violations %d, E255 failures %s" % (cv, len(bad), e255), flush=True)
        if not bad and e255:
            import pickle
            pickle.dump(T, open("E:/oma/dl/e677_COUNTERMODEL_n%d.pkl" % n, "wb"))
            for row in T:
                print("  ", row)
            print("!!!! COUNTERMODEL FOUND (order %d) saved to E:/oma/dl/e677_COUNTERMODEL_n%d.pkl" % (n, n), flush=True)
            s.delete()
            break
    s.delete()
print("CUBE DONE %s worker %d: SAT %d UNSAT %d UNKNOWN %d (skipped %d solved elsewhere) in %.0fs" % (TAG, windex, stats["SAT"], stats["UNSAT"], stats["UNKNOWN"], skipped, time.time() - t_all), flush=True)
