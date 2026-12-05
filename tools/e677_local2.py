"""Min-conflicts local search for finite E677 magmas, with or without a defect at 0, WITH CHECKPOINT/RESUME.

State : n x n table, every row a permutation (rows are left translations).  Move: swap two entries of one row.
Cost  : #{(x,y) : y*(x*((y*x)*y)) != x}  +  3 * #{y : y*0 == 0}   (mode "defect"; in mode "exist" the second term is dropped).
Move selection: pick a violated instance (x,y) and try the swaps in rows y, x, y*x that repair it
(smallest delta wins); with probability PWALK take a random swap in one of those rows instead.
The best table seen is pickled to the checkpoint file whenever it improves; the search resumes from it
if the file exists (same n, mode, seed) -- so a crash loses at most the progress since the last improvement.

Usage: python e677_local2.py <n> <seconds> <seed> [defect|exist] [pwalk]
"""
import sys, time, pickle, os, random
sys.path.insert(0, "E:/oma/pylibs")

n = int(sys.argv[1]); secs = float(sys.argv[2]); seed = int(sys.argv[3])
mode = sys.argv[4] if len(sys.argv) > 4 else "defect"
PWALK = float(sys.argv[5]) if len(sys.argv) > 5 else 0.15
CK = "E:/oma/jobs/ck/local2_n%d_%s_s%d.pkl" % (n, mode, seed)
os.makedirs("E:/oma/jobs/ck", exist_ok=True)
rng = random.Random(seed)
R = range(n)

def instance_ok(T, x, y):
    return T[y][T[x][T[T[y][x]][y]]] == x

def cost(T):
    v = sum(1 for x in R for y in R if not instance_ok(T, x, y))
    f = sum(1 for y in R if T[y][0] == 0) if mode == "defect" else 0
    return v + 3 * f, v, f

def random_table():
    return [rng.sample(range(n), n) for _ in R]

T = None
if os.path.exists(CK):
    T = pickle.load(open(CK, "rb"))
    if len(T) != n:
        T = None
if T is None:
    T = random_table()
pos = [[0] * n for _ in R]            # pos[i][v] = column of value v in row i
for i in R:
    for j in R:
        pos[i][T[i][j]] = j
cur, viol, fix = cost(T)
best = cur; bestT = [r[:] for r in T]
last = None                           # last swap, to avoid immediate undo

def do_swap(i, a, b):
    T[i][a], T[i][b] = T[i][b], T[i][a]
    pos[i][T[i][a]] = a; pos[i][T[i][b]] = b

def delta(i, a, b):
    """cost change of swapping entries a,b in row i (applies the swap, measures, undoes)."""
    v1 = T[i][a]
    touched = set((x, i) for x in R) | set((i, y) for y in R) | set((x, y) for x in R for y in R if T[y][x] == i)
    before = sum(0 if instance_ok(T, x, y) else 1 for x, y in touched)
    fb = 1 if (mode == "defect" and T[i][0] == 0) else 0
    do_swap(i, a, b)
    after = sum(0 if instance_ok(T, x, y) else 1 for x, y in touched)
    fa = 1 if (mode == "defect" and T[i][0] == 0) else 0
    do_swap(i, a, b)
    return (after - before) + 3 * (fa - fb)

def save():
    pickle.dump([r[:] for r in bestT], open(CK + ".tmp", "wb")); os.replace(CK + ".tmp", CK)

t0 = time.time(); lastrep = t0; moves = 0; found = False
while time.time() - t0 < secs:
    for _ in range(2000):
        bad = [(x, y) for x in R for y in R if not instance_ok(T, x, y)]
        fbad = [y for y in R if T[y][0] == 0] if mode == "defect" else []
        if not bad and not fbad:
            bestT = [r[:] for r in T]; best = 0; save(); found = True; break
        if fbad and rng.random() < 0.3:
            # repair a fixer of 0: y*0 == 0 -> move the 0 in row y elsewhere
            y = rng.choice(fbad); a = 0; b = rng.randrange(n)
        else:
            x, y = rng.choice(bad)
            z = T[y][x]; w = T[z][y]; wx = T[x][w]
            rows = {y, x, z}
            if rng.random() < PWALK:
                i = rng.choice(tuple(rows)); a, b = rng.sample(range(n), 2)
            else:
                cands = []
                c1 = pos[y][x]                       # swap in row y so that y*wx = x
                cands.append((y, c1, wx))
                w2 = pos[y][x]                       # swap in row x so that x*w = w2  (then y*w2 = x)
                cands.append((x, pos[x][w2], w))
                if pos[x][w2] != w or True:
                    pass
                w3 = pos[x][w2]                      # swap in row z so that z*y = w3  (then x*w3 = w2)
                cands.append((z, pos[z][w3], y))
                bestc = None
                for (i, a, b) in cands:
                    if a == b or (i, a, b) == last or (i, b, a) == last:
                        continue
                    d = delta(i, a, b)
                    if bestc is None or d < bestc[0] or (d == bestc[0] and rng.random() < 0.5):
                        bestc = (d, i, a, b)
                if bestc is None:
                    i = rng.choice(tuple(rows)); a, b = rng.sample(range(n), 2)
                else:
                    _, i, a, b = bestc
        moves += 1
        d = delta(i, a, b)
        if d <= 0 or rng.random() < 0.02:
            do_swap(i, a, b); last = (i, a, b); cur += d
            if cur < best:
                best = cur; bestT = [r[:] for r in T]; save()
                if best == 0:
                    found = True; break
    if found:
        break
    cur, viol, fix = cost(T)
    if cur < best:
        best = cur; bestT = [r[:] for r in T]; save()
        if best == 0:
            break
    if time.time() - lastrep > 60:
        lastrep = time.time()
        pickle.dump((T, cur), open(CK + ".state", "wb"))
        print("  ... moves %d best %d cur %d  %.0fs" % (moves, best, cur, time.time() - t0), flush=True)
c, v, f = cost(bestT)
print("LOCAL2 n=%d mode=%s seed=%d: %s best=%d (viol %d, fixers %d) moves=%d %.0fs" % (
    n, mode, seed, "FOUND" if (c == 0) else "none", c, v, f, moves, time.time() - t0), flush=True)
if c == 0:
    out = "E:/oma/dl/e677_COUNTERMODEL_local2_n%d.pkl" % n if mode == "defect" else "E:/oma/dl/e677_MODEL_local2_n%d.pkl" % n
    pickle.dump(bestT, open(out, "wb"))
    print("!!!! %s saved to %s" % ("COUNTERMODEL" if mode == "defect" else "E677 MODEL", out))
    for row in bestT:
        print("  ", row)
