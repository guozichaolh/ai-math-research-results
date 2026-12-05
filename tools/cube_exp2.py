"""Cube efficiency experiment (corrected encoding via e677_enc): sample random cubes of a pointed type and time
fresh solves, optionally with the C / G clause families.  Results are printed as they come in.
Usage: python cube_exp2.py <n> <k> <part|""> <cells "i,j;i,j;i,j"> <nsample> <limit> <workers> <families "base,C,CG"> [seed]
"""
import sys, itertools, time, random, threading, multiprocessing as mp
sys.path.insert(0, "E:/oma/pylibs"); sys.path.insert(0, "E:/oma/scratch")

def build(n, k, part, fam):
    import e677_enc as Enc
    cls, var, cyc = Enc.build(n, k, part)
    if "C" in fam:
        for i in range(k):
            for g in range(n):
                cls.append([-var[((i + 1) % k, 0, g)], var[(i, g, (i - 1) % k)]])
    if "G" in fam:
        for i in range(k):
            for g in range(n):
                for h in range(n):
                    for m in range(n):
                        cls.append([-var[(i, 0, g)], -var[(i, g, h)], -var[(h, i, m)], var[(g, m, 0)]])
    return cls, var, cyc

def solve_cube(args):
    n, k, part, fam, cells, cv, limit = args
    import e677_enc as Enc
    from pysat.solvers import Solver
    cls, var, cyc = build(n, k, part, fam)
    s = Solver(name="cadical195", bootstrap_with=cls)
    for (i, j), v in zip(cells, cv):
        s.add_clause([var[(i, j, v)]])
    t = threading.Timer(limit, s.interrupt); t.daemon = True; t.start()
    t0 = time.time(); r = s.solve(); dt = time.time() - t0
    s.delete()
    return (fam, cv, r, dt)

if __name__ == "__main__":
    n, k = int(sys.argv[1]), int(sys.argv[2])
    part = [int(x) for x in sys.argv[3].split(",") if x]
    cells = [tuple(int(z) for z in c.split(",")) for c in sys.argv[4].split(";")]
    nsample, limit, workers = int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
    fams = sys.argv[8].split(",")
    seed = int(sys.argv[9]) if len(sys.argv) > 9 else 1
    import e677_enc as Enc
    _, var, cyc = build(n, k, part, "base")
    cubes = []
    for vals in itertools.product(range(n), repeat=len(cells)):
        ok = True
        for (i, j), v in zip(cells, vals):
            if v != cyc[j] and False: ok = False
            if i == 0 and v != cyc[j]: ok = False
            if j == 0 and v == 0: ok = False
            if j == 0 and i < k and v in ((i + 1) % k, (i - 1) % k): ok = False
        if ok: cubes.append(vals)
    rng = random.Random(seed)
    sample = rng.sample(cubes, min(nsample, len(cubes)))
    print("n=%d k=%d part=%s cells=%s: %d cubes; sample %d; families %s" % (n, k, part, cells, len(cubes), len(sample), fams), flush=True)
    jobs = [(n, k, part, fam, cells, cv, limit) for fam in fams for cv in sample]
    with mp.Pool(workers) as pool:
        for fam, cv, r, dt in pool.imap_unordered(solve_cube, jobs):
            print("%-5s cube %s: %s in %.1fs" % (fam, cv, r, dt), flush=True)
    print("DONE", flush=True)
