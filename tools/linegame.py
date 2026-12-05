"""Line game for Erdos 203 (fast): union bound of 1-D k-coverings on horizontal lines.

Rule p on line l is active iff l ≡ a_p (mod n_p), n_p = d_p / alpha_p (alpha = ord_p(2)),
and then contributes 1/alpha_p to the k-union-bound of that line.
We estimate  max_a min_l  sum_p (1/alpha_p) [l ≡ a_p mod n_p]  by local search.

Usage: python linegame.py <pool.json> <dlim|0> <iters> <out>
"""
import sys
import numpy as np

sys.path.insert(0, "E:/oma/scratch")
from cover203 import Pool, factorize_small

path = sys.argv[1]
dlim = int(sys.argv[2]) if len(sys.argv) > 2 else 0
iters = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
out = sys.argv[4] if len(sys.argv) > 4 else "E:/oma/dl/linegame_a.npy"

full = Pool.load(path)
sub = full if dlim <= 0 else full.subset(full.d <= dlim)
n = sub.n
alpha = sub.alpha
n_idx = sub.d // alpha
wgt = 1.0 / alpha
alllines = np.where(n_idx == 1)[0]
partial = [int(i) for i in np.where(n_idx > 1)[0]]
W_all = float(wgt[alllines].sum())
print("pool", n, "all-lines:", len(alllines), "weight %.4f" % W_all)
print("partial:", len(partial), "weight %.4f" % wgt[partial].sum())
top = sorted([(round(float(wgt[i]), 4), int(sub.p[i]), int(alpha[i]), int(n_idx[i])) for i in partial], reverse=True)[:20]
print("top partials (weight, p, alpha, index):", top)

facL = {}
deps = {}  # q -> list of (rule, n_{i,q})
for i in partial:
    for q, e in factorize_small(int(n_idx[i])).items():
        facL[q] = max(facL.get(q, 0), e)
        deps.setdefault(q, []).append((i, q ** e))
qs = sorted(deps)
print("activation primes:", len(qs))
# per-rule weight array index
pw = {i: wgt[i] for i in partial}


def min_over_l(a, orders):
    best = None
    for order in orders:
        possible = dict.fromkeys(partial, True)
        lres = {}
        for q in order:
            m = q ** facL[q]
            cost = np.zeros(m)
            for i, ni in deps[q]:
                if possible[i]:
                    cost[int(a[i]) % ni:: ni] += pw[i]
            j = int(np.argmin(cost))
            lres[q] = j
            for i, ni in deps[q]:
                if possible[i] and j % ni != int(a[i]) % ni:
                    possible[i] = False
        U = W_all + sum(pw[i] for i in possible if possible[i])
        if best is None or U < best[0]:
            best = (U, lres)
    return best


rng = np.random.default_rng(0)
a = np.array([rng.integers(0, int(x)) for x in n_idx], dtype=np.int64)
base_orders = [qs, qs[::-1]]
cur, lres = min_over_l(a, base_orders)
print("initial min U_line %.6f" % cur, flush=True)
for it in range(iters):
    orders = base_orders + [list(rng.permutation(qs)) for _ in range(2)]
    cur, lres = min_over_l(a, orders)
    possible = dict.fromkeys(partial, True)
    for q, j in lres.items():
        for i, ni in deps[q]:
            if possible[i] and j % ni != int(a[i]) % ni:
                possible[i] = False
    inact = [i for i in partial if not possible[i]]
    if not inact:
        break
    i = max(inact, key=lambda t: pw[t] * (0.7 + 0.6 * rng.random()))
    ni = int(n_idx[i])
    newa = 0
    mod = 1
    for q, e in factorize_small(ni).items():
        pe = q ** e
        val = lres[q] % pe
        mi = mod * pow(mod, -1, pe) % (mod * pe)
        newa = (newa + (val - newa) * mi) % (mod * pe)
        mod *= pe
    old = a[i]
    a[i] = newa
    U2, lres2 = min_over_l(a, orders + [list(rng.permutation(qs)) for _ in range(2)])
    if U2 >= cur or rng.random() < 0.02:
        cur, lres = U2, lres2
    else:
        a[i] = old
    if it % 100 == 0:
        print(it, "min U_line %.6f" % cur, flush=True)
print("FINAL estimated max-min line union bound: %.6f" % cur)
np.save(out, a)
