"""Local search (simulated annealing) for a finite E677 magma with a defect at 0.
State: an n x n table whose rows are permutations (left quasigroup).  Move: swap two entries inside one row.
Cost  : #(x,y) with  y*(x*((y*x)*y)) != x   +  W * #{y : y*0 == 0}   (want cost 0).
Usage: python e677_local.py <n> <steps> <seed> [init rand|lin] [W]
"""
import sys, time, pickle
import numpy as np

n = int(sys.argv[1]); steps = int(sys.argv[2]); seed = int(sys.argv[3])
init = sys.argv[4] if len(sys.argv) > 4 else "rand"
W = float(sys.argv[5]) if len(sys.argv) > 5 else 3.0
rng = np.random.default_rng(seed)
X = np.arange(n)[:, None]; Y = np.arange(n)[None, :]

def cost(T):
    B = T[T.T, Y]                 # B[x,y] = (y*x)*y
    C = T[X, B]                   # C[x,y] = x*((y*x)*y)
    D = T[Y, C]                   # D[x,y] = y*(x*((y*x)*y))
    viol = int(np.count_nonzero(D != X))
    fix = int(np.count_nonzero(T[:, 0] == 0))
    return viol + W * fix, viol, fix

def random_table():
    return np.array([rng.permutation(n) for _ in range(n)], dtype=np.int64)

def linear_table():
    # y*x = 2x - y over Z_n when possible (works as a start even if not a model), else random
    return np.array([[(2 * j - i) % n for j in range(n)] for i in range(n)], dtype=np.int64)

if init == "lin":
    T = linear_table()
    for _ in range(3 * n):        # perturb
        i = rng.integers(n); a, b = rng.integers(n, size=2)
        T[i, a], T[i, b] = T[i, b], T[i, a]
else:
    T = random_table()
cur = cost(T)[0]; best = cur; bestT = T.copy()
T0, T1 = 2.0, 0.05
t0 = time.time(); found = False
for s in range(steps):
    temp = T0 * (T1 / T0) ** (s / max(1, steps - 1))
    i = int(rng.integers(n)); a, b = rng.integers(n, size=2)
    if a == b:
        continue
    T[i, a], T[i, b] = T[i, b], T[i, a]
    c, viol, fix = cost(T)
    d = c - cur
    if d <= 0 or rng.random() < np.exp(-d / temp):
        cur = c
        if c < best:
            best = c; bestT = T.copy()
        if c == 0:
            found = True
            break
    else:
        T[i, a], T[i, b] = T[i, b], T[i, a]
dt = time.time() - t0
c, viol, fix = cost(bestT)
print("LOCAL n=%d seed=%d init=%s: %s best=%d (viol %d, fixers of 0: %d) steps=%d %.0fs" % (
    n, seed, init, "FOUND" if found else "none", best, viol, fix, s, dt), flush=True)
if found or (viol == 0 and fix > 0):
    pickle.dump(bestT.tolist(), open("E:/oma/dl/e677_COUNTERMODEL_local_n%d.pkl" % n, "wb"))
    print("!!!! COUNTERMODEL (viol 0, 0 has no fixer)")
    for row in bestT.tolist():
        print("  ", row)
else:
    pickle.dump((bestT.tolist(), best), open("E:/oma/dl/e677_local_best_n%d_seed%d.pkl" % (n, seed), "wb"))
