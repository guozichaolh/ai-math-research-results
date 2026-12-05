"""Multi-line window experiment for Erdos 203.

X = { lines l in LSET } x { k in [0,K) }  (plus optional sparse hole points).
Local search: choose one constant c_p per rule to minimise the number of uncovered points.

Usage: python exp3.py <pool.json> <dlim> "<lines>" <K> <iters> [seed]
"""
import sys
import time
import numpy as np

sys.path.insert(0, "E:/oma/scratch")
from cover203 import Pool

path = sys.argv[1]
dlim = int(sys.argv[2])
lines = [int(x) for x in sys.argv[3].split(",")]
K = int(sys.argv[4])
iters = int(sys.argv[5])
seed = int(sys.argv[6]) if len(sys.argv) > 6 else 0

full = Pool.load(path)
P = full if dlim <= 0 else full.subset(full.d <= dlim)
n = P.n
rng = np.random.default_rng(seed)

# dense points
Ls = np.repeat(np.array(lines, dtype=np.int64), K)
Ks = np.tile(np.arange(K, dtype=np.int64), len(lines))
N = len(Ks)
print("rules", n, "points", N, "union bound %.3f" % (1.0 / P.d).sum(), flush=True)

# per rule constants for dense points: val_i = (u_i k + v_i l) mod d_i  (computed on demand)
U = P.u.astype(np.int64)
V = P.v.astype(np.int64)
D = P.d.astype(np.int64)
base = [(V[i] * Ls) % D[i] for i in range(n)]  # v_i * l mod d_i per point  (memory n*N/8 bytes int64)


def vals(i, idx=None):
    if idx is None:
        return (U[i] * Ks + base[i]) % D[i]
    return (U[i] * Ks[idx] + base[i][idx]) % D[i]


c = np.array([rng.integers(0, int(d)) for d in D], dtype=np.int64)
cov = np.zeros(N, dtype=np.int16)
for i in range(n):
    cov += vals(i) == c[i]
unc_idx = np.where(cov == 0)[0]
t0 = time.time()
best_unc = len(unc_idx)
for it in range(iters):
    if len(unc_idx) == 0:
        print("ALL COVERED at iteration", it, flush=True)
        break
    # gains: for each rule, the best new constant = mode of vals over uncovered points
    gain = np.full(n, -10 ** 9)
    choice = np.zeros(n, dtype=np.int64)
    uk = Ks[unc_idx]
    for i in range(n):
        vv = (U[i] * uk + base[i][unc_idx]) % D[i]
        cnts = np.bincount(vv, minlength=int(D[i]))
        j = int(np.argmax(cnts))
        # points that would lose coverage: currently covered only by rule i and not by the new constant
        cur = vals(i) == c[i]
        lose = np.count_nonzero((cov == 1) & cur & (vals(i) != j))
        gain[i] = cnts[j] - lose
        choice[i] = j
    gmax = gain.max()
    cand = np.where(gain >= gmax - (0 if gmax < 0 else 0))[0]
    i = int(rng.choice(cand))
    if gmax < 0 and rng.random() < 0.7:
        # perturb: random rule to cover a random uncovered point
        x = int(rng.choice(unc_idx))
        i = int(rng.integers(n))
        choice[i] = int(vals(i, np.array([x]))[0])
    old = c[i]
    c[i] = choice[i]
    nv = vals(i) == c[i]
    ov = vals(i) == old
    cov += nv.astype(np.int16) - ov.astype(np.int16)
    unc_idx = np.where(cov == 0)[0]
    if len(unc_idx) < best_unc:
        best_unc = len(unc_idx)
    if it % 50 == 0:
        print(it, "uncovered", len(unc_idx), "best", best_unc, "gain", gmax, "elapsed %.1fs" % (time.time() - t0), flush=True)
print("FINAL uncovered", len(unc_idx), "of", N)
np.save("E:/oma/dl/exp3_c.npy", c)
