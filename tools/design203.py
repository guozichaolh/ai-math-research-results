"""Designer for the Erdos 203 covering problem: repair loop against the adversary (v3).

Holes are stored as full residue assignments (per coordinate prime r: k mod r^a, l mod r^a).
"""
import sys
import time
import numpy as np

sys.path.insert(0, "E:/oma/scratch")
from cover203 import Pool, Adversary


class Designer:
    def __init__(self, pool, c=None, rng=None, mem=500, order=None):
        self.P = pool
        self.rng = rng or np.random.default_rng(0)
        self.c = (np.array([self.rng.integers(0, int(d)) for d in pool.d], dtype=np.int64)
                  if c is None else np.asarray(c, dtype=np.int64).copy())
        self.adv = Adversary(pool, self.c, rng=self.rng)
        self.mem = mem
        self.order = order or pool.primes
        self.holes = []
        self.cov = np.zeros((0, pool.n), dtype=bool)
        self.cnt = np.zeros(0, dtype=np.int64)
        self.KR = {r: np.zeros(0, dtype=np.int64) for r in pool.primes}
        self.LR = {r: np.zeros(0, dtype=np.int64) for r in pool.primes}
        self.n_nohole = 0

    def add_hole(self, hole):
        if len(self.holes) >= self.mem:
            self.holes.pop(0)
            for r in self.P.primes:
                self.KR[r] = self.KR[r][1:]
                self.LR[r] = self.LR[r][1:]
            self.cov = self.cov[1:]
            self.cnt = self.cnt[1:]
        self.holes.append(hole)
        for r in self.P.primes:
            self.KR[r] = np.append(self.KR[r], hole[r][0])
            self.LR[r] = np.append(self.LR[r], hole[r][1])
        row = self.adv.covered(hole)
        self.cov = np.vstack([self.cov, row[None, :]])
        self.cnt = np.append(self.cnt, 0)
        return len(self.holes) - 1

    def new_constant(self, i, h):
        """c_i such that rule i covers hole h (index)."""
        P = self.P
        ci = 0
        mod = 1
        for r, e in P.fac[i].items():
            pe = r ** e
            val = (int(P.u[i]) * int(self.KR[r][h]) + int(P.v[i]) * int(self.LR[r][h])) % pe
            mi = mod * pow(mod, -1, pe) % (mod * pe)
            ci = (ci + (val - ci) * mi) % (mod * pe)
            mod *= pe
        return ci

    def col_for_constant(self, i, ci):
        P = self.P
        ok = np.ones(len(self.holes), dtype=bool)
        for r, e in P.fac[i].items():
            pe = r ** e
            ok &= (int(P.u[i]) * self.KR[r] + int(P.v[i]) * self.LR[r] - ci) % pe == 0
        return ok

    def find_hole(self, restarts=6, adaptive=False, noise=0.6):
        self.adv.c = self.c
        bestU = None
        bestS = None
        for t in range(restarts):
            if adaptive and t == restarts - 1:
                bu, bs, S = self.adv.greedy_adaptive()
            else:
                bu, bs, S = self.adv.greedy_order(self.order, noise=0.0 if t == 0 else noise)
            if not S["alive"].any():
                return self.adv.full_state_from(S), 0.0
            if bestU is None or bu < bestU:
                bestU, bestS = bu, bs
        # try to complete the best node if its union bound certifies a hole
        if bestU < 1:
            for tt in range(40):
                bu, bs, S = self.adv.greedy_order(
                    self.order, noise=0.0 if tt == 0 else 1.0, S=self.adv.copy_state(bestS))
                if not S["alive"].any():
                    return self.adv.full_state_from(S), bestU
                if bu < bestU:
                    bestU, bestS = bu, bs
        return None, bestU

    def step(self, adaptive=False, temp=0, noise=0.6):
        hole, Ub = self.find_hole(adaptive=adaptive, noise=noise)
        if hole is None:
            self.n_nohole += 1
            return ("nohole", Ub)
        h = self.add_hole(hole)
        P = self.P
        n = P.n
        delta = np.zeros(n)
        cols = [None] * n
        consts = np.zeros(n, dtype=np.int64)
        for i in range(n):
            ci = self.new_constant(i, h)
            col = self.col_for_constant(i, ci)
            lost = (self.cnt == 1) & self.cov[:, i] & ~col
            gained = (self.cnt == 0) & col
            delta[i] = lost.sum() - gained.sum()
            consts[i] = ci
            cols[i] = col
        mn = delta.min()
        cand = np.where(delta <= mn + temp)[0] if temp > 0 else np.where(delta == mn)[0]
        i = int(self.rng.choice(cand))
        self.c[i] = consts[i]
        self.adv.c = self.c
        self.cov[:, i] = cols[i]
        self.cnt = self.cov.sum(axis=1)
        unc = int((self.cnt == 0).sum())
        return ("fix", int(i), int(mn), unc, len(self.holes), Ub)

    def status(self):
        return "holes %d uncovered %d min-cover %d" % (
            len(self.holes), int((self.cnt == 0).sum()), int(self.cnt.min()) if len(self.holes) else -1)


if __name__ == "__main__":
    path = sys.argv[1]
    dlim = int(sys.argv[2]) if len(sys.argv) > 2 else 720
    iters = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    out = sys.argv[4] if len(sys.argv) > 4 else "E:/oma/dl/design.npy"
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    full = Pool.load(path)
    sub = full if dlim <= 0 else full.subset(full.d <= dlim)
    print("pool size", sub.n, "union bound %.4f" % (1.0 / sub.d).sum(), flush=True)
    D = Designer(sub, rng=np.random.default_rng(seed))
    t0 = time.time()
    for it in range(iters):
        res = D.step(adaptive=(it % 40 == 39))
        if it % 20 == 0 or res[0] == "nohole":
            print(it, res, D.status(), "elapsed %.1fs" % (time.time() - t0), flush=True)
        if res[0] == "nohole" and D.n_nohole >= 3:
            break
    np.save(out, D.c)
