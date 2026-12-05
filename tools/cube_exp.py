"""Cube-and-conquer efficiency experiment for the direct E677 search.
Splits one pointed type into cubes by fixing a few table cells and solves a random sample of cubes in parallel.
Usage: python cube_exp.py <n> <k> <part|""> <flags> <cells e.g. 1,0;2,0;3,0> <nsample> <limit_secs> <workers> [seed]
Prints per-cube times and the sum / max, to compare with the monolithic running time.
"""
import sys, itertools, time, random, multiprocessing as mp
sys.path.insert(0, "E:/oma/pylibs")
from pysat.solvers import Solver

def build(n, k, part, flags):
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
    if "H" in flags:
        for a in range(n):
            for b in range(n):
                for p in range(n):
                    for q in range(n):
                        for r in range(n):
                            add([-V(a, b, p), -V(a, p, q), -V(q, a, r), V(p, r, b)])
    pos = k
    for i in range(k):
        add([V(0, i, (i + 1) % k)])
    pos = k
    for L in part:
        for i in range(L):
            add([V(0, pos + i, pos + (i + 1) % L)])
        pos += L
    for i in range(n):
        add([-V(i, 0, 0)])
    for i in range(k):
        add([-V(i, 0, (i - 1) % k)])
    for y in range(n):
        for a in range(n):
            add([-V(0, y, a), -V(a, 0, y)])
            add([-V(y, 0, a), -V(0, a, y)])
    for v1, v2 in itertools.combinations(range(n), 2):
        add([V(i, 0, v) for i in range(n) for v in range(n) if v != v1 and v != v2])
    return cls, var

def solve_cube(args):
    cls, units, limit, name = args
    s = Solver(name="cadical195")
    for cl in cls:
        s.add_clause(cl)
    for u in units:
        s.add_clause([u])
    import threading
    t = threading.Timer(limit, s.interrupt); t.daemon = True; t.start()
    t0 = time.time(); r = s.solve(); dt = time.time() - t0
    s.delete()
    return name, r, dt

if __name__ == "__main__":
    n, k = int(sys.argv[1]), int(sys.argv[2])
    part = [int(x) for x in sys.argv[3].split(",") if x] if sys.argv[3] else []
    flags = sys.argv[4]
    cells = [tuple(int(z) for z in c.split(",")) for c in sys.argv[5].split(";")]
    nsample, limit, workers = int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8])
    seed = int(sys.argv[9]) if len(sys.argv) > 9 else 1
    cls, var = build(n, k, part, flags)
    cyc = list(range(k)); pos = k
    for L in part:
        cyc += list(range(pos, pos + L)); pos += L
    cyc = [cyc[(idx + 1) % n] for idx in range(n)]      # T[0][j] for j = 0..n-1
    # all value combinations for the cells, skipping those falsified by units / at-most-one of the cell
    cubes = []
    for vals in itertools.product(range(n), repeat=len(cells)):
        units = []
        ok = True
        for (i, j), v in zip(cells, vals):
            cl_pos = [var[(i, j, v)]]
            # a unit clause forbidding this value?
            if [-var[(i, j, v)]] in ():  # placeholder (membership test too slow); rely on solver
                pass
            units.append(var[(i, j, v)])
        # skip cubes contradicting cells that the encoding already fixes: row 0 entirely, and T[i][0] = i+1 for i < k
        for (i, j), v in zip(cells, vals):
            if i == 0 and v != cyc[j]: ok = False
            if j == 0 and i < k and v != (i + 1) % k: ok = False
            if j == 0 and v == 0: ok = False
            if j == 0 and i < k and v == (i - 1) % k: ok = False
        if ok:
            cubes.append((vals, units))
    rng = random.Random(seed)
    sample = rng.sample(cubes, min(nsample, len(cubes)))
    print("n=%d k=%d part=%s flags=%s cells=%s : %d cubes total, sample %d, limit %ds, workers %d" % (
        n, k, part, flags, cells, len(cubes), len(sample), limit, workers), flush=True)
    with mp.Pool(workers) as pool:
        res = pool.map(solve_cube, [(cls, u, limit, str(v)) for v, u in sample], chunksize=1)
    times = sorted(dt for _, _, dt in res)
    sts = {}
    for _, r, _ in res:
        sts[r] = sts.get(r, 0) + 1
    print("cube results:", sts, " time sum %.0fs  median %.1fs  max %.1fs  (all %d cubes => est. total %.0f core-min)" % (
        sum(times), times[len(times) // 2], times[-1], len(cubes), sum(times) / len(times) * len(cubes) / 60), flush=True)
    print("per-cube seconds:", [round(dt) for _, _, dt in sorted(res, key=lambda z: z[2])], flush=True)
