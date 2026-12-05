"""Core tools for the Erdos 203 covering problem (numpy), version 3.

A rule is a prime p with lattice coset  C_p = {(k,l) : u k + v l ≡ c (mod d)},
d = lcm(ord_p 2, ord_p 3), 2 = g^u, 3 = g^v in the cyclic group <2,3> mod p.
Coordinates are primes r | d; rule p at coordinate r has exponent e = v_r(d).

State of a search node:
  level[r]  digits of coordinate r already fixed (0..a_r)
  klo[r], llo[r]  the fixed low digits of k and l at coordinate r
  alive[i]  rule i is consistent with every fixed digit of its coordinates
  w[i]      guidance weight = 1/d_i times r^e for each *fully* fixed coordinate r | d_i
True union bound of a node:  U = sum over alive i of w_i * prod_{in-progress r} r^{level[r]}.
U < 1 certifies an uncovered point inside the node.
"""
import json

import numpy as np


def factorize_small(n):
    f = {}
    dd = 2
    while dd * dd <= n:
        while n % dd == 0:
            f[dd] = f.get(dd, 0) + 1
            n //= dd
        dd += 1
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


class Pool:
    def __init__(self, recs):
        self.p = np.array([int(r[0]) for r in recs], dtype=np.int64)
        self.alpha = np.array([int(r[1]) for r in recs], dtype=np.int64)
        self.beta = np.array([int(r[2]) for r in recs], dtype=np.int64)
        self.d = np.array([int(r[3]) for r in recs], dtype=np.int64)
        self.u = np.array([int(r[4]) for r in recs], dtype=np.int64)
        self.v = np.array([int(r[5]) for r in recs], dtype=np.int64)
        self.n = len(self.p)
        self.fac = [factorize_small(int(x)) for x in self.d]
        coords = {}
        for i in range(self.n):
            for r, e in self.fac[i].items():
                coords[r] = max(coords.get(r, 0), e)
        self.coords = coords
        self.primes = sorted(coords)
        self.at = {}
        for r in self.primes:
            idx = [i for i in range(self.n) if r in self.fac[i]]
            es = [self.fac[i][r] for i in idx]
            self.at[r] = (np.array(idx, dtype=np.int64), np.array(es, dtype=np.int64))

    @classmethod
    def load(cls, path):
        with open(path) as fh:
            return cls(json.load(fh))

    def subset(self, mask):
        mask = np.asarray(mask, dtype=bool)
        recs = [[int(self.p[i]), int(self.alpha[i]), int(self.beta[i]), int(self.d[i]),
                 int(self.u[i]), int(self.v[i])] for i in np.where(mask)[0]]
        return Pool(recs)


def best_point_on_lines(r, uu, vv, gg, ww):
    """Minimise sum of ww over lines {u k + v l ≡ g (mod r)} through (k,l) in (Z/r)^2."""
    m = len(uu)
    if m == 0:
        return 0, 0, 0.0
    if r * r <= 4_000_000:
        cost = np.zeros((r, r), dtype=np.float64)
        ks = np.arange(r, dtype=np.int64)
        nz = vv != 0
        if nz.any():
            vinv = np.array([pow(int(x), -1, r) for x in vv[nz]], dtype=np.int64)
            ls = (gg[nz][None, :] - uu[nz][None, :] * ks[:, None]) % r
            ls = ls * vinv[None, :] % r
            for j in range(int(nz.sum())):
                np.add.at(cost[:, ls[:, j]], ks, ww[nz][j])
        for j in np.where(~nz)[0]:
            kc = int(gg[j]) * pow(int(uu[j]), -1, r) % r
            cost[kc, :] += ww[j]
        idx = int(np.argmin(cost))
        return idx // r, idx % r, float(cost.ravel()[idx])
    zero_cols = {}
    for j in range(m):
        if vv[j] == 0:
            kc = int(gg[j]) * pow(int(uu[j]), -1, r) % r
            zero_cols[kc] = zero_cols.get(kc, 0.0) + ww[j]
    cand_k = [k for k in range(min(r, 3 * m + 5)) if k not in zero_cols] or list(zero_cols.keys())
    best = None
    for k in cand_k[:60]:
        forb = {}
        tot = zero_cols.get(k, 0.0)
        for j in range(m):
            if vv[j] != 0:
                l = (int(gg[j]) - int(uu[j]) * k) * pow(int(vv[j]), -1, r) % r
                forb[l] = forb.get(l, 0.0) + ww[j]
        l = next((x for x in range(r) if x not in forb), None)
        if l is None:
            l = min(forb, key=forb.get)
            cost = tot + forb[l]
        else:
            cost = tot
        if best is None or cost < best[2]:
            best = (k, l, cost)
            if cost == 0.0:
                break
    return best


class Adversary:
    def __init__(self, pool, c, rng=None):
        self.P = pool
        self.c = np.asarray(c, dtype=np.int64)
        self.rng = rng or np.random.default_rng(0)

    # ---------- state ----------
    def new_state(self):
        P = self.P
        return {"alive": np.ones(P.n, dtype=bool), "w": 1.0 / P.d.astype(np.float64),
                "level": {r: 0 for r in P.primes}, "klo": {r: 0 for r in P.primes},
                "llo": {r: 0 for r in P.primes}}

    def copy_state(self, S):
        return {"alive": S["alive"].copy(), "w": S["w"].copy(), "level": dict(S["level"]),
                "klo": dict(S["klo"]), "llo": dict(S["llo"])}

    def true_U(self, S):
        P = self.P
        alive = S["alive"]
        if not alive.any():
            return 0.0
        mult = np.ones(P.n, dtype=np.float64)
        for r in P.primes:
            lev = S["level"][r]
            if lev > 0:
                idx, es = P.at[r]
                # in-progress rules only (fully fixed coordinates are already inside w)
                mult[idx] *= np.where(es > lev, np.float64(r) ** np.minimum(lev, es), 1.0)
        return float((S["w"] * mult * alive).sum())

    # ---------- coordinate evaluation (whole coordinate, small domains) ----------
    def eval_coord_full(self, r, S):
        """Enumerate all (k,l) mod r^a; returns (U_heur array, extra)."""
        P = self.P
        a = P.coords[r]
        R = r ** a
        idx, es = P.at[r]
        al = S["alive"][idx]
        w = S["w"]
        base = float(w[S["alive"]].sum() - w[idx][al].sum())
        if not al.any():
            return base, None
        ii = idx[al]
        kk = np.arange(R, dtype=np.int64)
        K, L = np.meshgrid(kk, kk, indexing="ij")
        K = K.ravel()
        L = L.ravel()
        cond = ((K[:, None] * (P.u[ii] % (r ** es[al]))[None, :]
                 + L[:, None] * (P.v[ii] % (r ** es[al]))[None, :]
                 - self.c[ii][None, :]) % (r ** es[al])[None, :]) == 0
        U = base + cond.astype(np.float64) @ (w[ii] * np.float64(r) ** es[al])
        return U, (cond, ii, es[al])

    def apply_coord_value(self, r, j, S, extra=None):
        """Assign whole coordinate r to value index j (row-major over (k,l) mod r^a)."""
        P = self.P
        a = P.coords[r]
        R = r ** a
        if extra is None:
            _, extra = self.eval_coord_full(r, S)
        cond, ii, ee = extra
        alive, w = S["alive"], S["w"]
        surv = cond[j]
        alive[ii[~surv]] = False
        w[ii[surv]] *= np.float64(r) ** ee[surv]
        S["klo"][r] = j // R
        S["llo"][r] = j % R
        S["level"][r] = a
        return float(w[alive].sum())

    # ---------- digit-wise (large domains) ----------
    def apply_digit(self, S, r, k, l):
        P = self.P
        j = S["level"][r]
        idx, es = P.at[r]
        alive, w = S["alive"], S["w"]
        al = alive[idx]
        pend = al & (es > j)
        ii = idx[pend]
        ee = es[pend]
        klo, llo = S["klo"][r], S["llo"][r]
        gam = (-((P.u[ii] * klo + P.v[ii] * llo - self.c[ii]) // (r ** j))) % r
        on = (P.u[ii] * k + P.v[ii] * l - gam) % r == 0
        alive[ii[~on]] = False
        fin = ii[on][ee[on] == j + 1]
        w[fin] *= np.float64(r) ** (j + 1)
        S["klo"][r] = klo + k * (r ** j)
        S["llo"][r] = llo + l * (r ** j)
        S["level"][r] = j + 1
        return float(w[alive].sum())

    def digit_choice(self, r, S, noise=0.0):
        P = self.P
        j = S["level"][r]
        idx, es = P.at[r]
        al = S["alive"][idx]
        pend = al & (es > j)
        ii = idx[pend]
        ee = es[pend]
        klo, llo = S["klo"][r], S["llo"][r]
        gam = (-((P.u[ii] * klo + P.v[ii] * llo - self.c[ii]) // (r ** j))) % r
        wv = np.where(ee == j + 1, S["w"][ii] * np.float64(r) ** (j + 1), S["w"][ii])
        if noise:
            wv = wv * np.exp(noise * self.rng.standard_normal(len(wv)))
        return best_point_on_lines(r, P.u[ii] % r, P.v[ii] % r, gam, wv)

    def step_coordinate(self, r, S, noise=0.0):
        """Fully assign coordinate r (greedy). Returns (best_true_U_seen, node_at_best or None)."""
        P = self.P
        a = P.coords[r]
        idx, es = P.at[r]
        if not S["alive"][idx].any():
            S["level"][r] = a
            return None, None
        if r ** (2 * a) <= 4_000_000:
            U, extra = self.eval_coord_full(r, S)
            if noise:
                U = U + noise * self.rng.random(U.shape) * max(1e-9, float(U.min()))
            j = int(np.argmin(U))
            self.apply_coord_value(r, j, S, extra)
            return self.true_U(S), None
        bestU = None
        bestS = None
        while S["level"][r] < a and S["alive"][idx].any():
            k, l, cost = self.digit_choice(r, S, noise=noise)
            self.apply_digit(S, r, int(k), int(l))
            tu = self.true_U(S)
            if bestU is None or tu < bestU:
                bestU = tu
                bestS = self.copy_state(S)
        return bestU, bestS

    # ---------- greedy drivers ----------
    def greedy_order(self, order=None, noise=0.0, S=None, keep_nodes=True):
        """Fixed coordinate order. Returns (best_true_U, best_node_state, final_state)."""
        P = self.P
        S = S if S is not None else self.new_state()
        order = order or P.primes
        bestU = self.true_U(S)
        bestS = self.copy_state(S) if keep_nodes else None
        for r in order:
            if S["level"][r] >= P.coords[r]:
                continue
            tu, node = self.step_coordinate(r, S, noise=noise)
            if tu is None:
                continue
            if tu < bestU:
                bestU = tu
                bestS = self.copy_state(node) if node is not None else self.copy_state(S)
        return bestU, bestS, S

    def greedy_adaptive(self, noise=0.0, S=None):
        """At each step choose the coordinate whose greedy value minimises the true union bound."""
        P = self.P
        S = S if S is not None else self.new_state()
        bestU = self.true_U(S)
        bestS = self.copy_state(S)
        while True:
            cands = [r for r in P.primes if S["level"][r] < P.coords[r] and S["alive"][P.at[r][0]].any()]
            if not cands:
                break
            best = None
            for r in cands:
                T = self.copy_state(S)
                tu, node = self.step_coordinate(r, T, noise=noise)
                if tu is None:
                    continue
                if best is None or tu < best[0]:
                    best = (tu, T, node)
            if best is None:
                break
            tu, T, node = best
            S = T
            if tu < bestU:
                bestU = tu
                bestS = self.copy_state(node) if node is not None else self.copy_state(S)
        return bestU, bestS, S

    # ---------- helpers ----------
    def full_state_from(self, S):
        P = self.P
        return {r: (S["klo"][r] % (r ** P.coords[r]), S["llo"][r] % (r ** P.coords[r])) for r in P.primes}

    def covered(self, hole, c=None):
        """Boolean row over rules: which rules cover this hole (dict r -> (k,l))."""
        P = self.P
        c = self.c if c is None else c
        ok = np.ones(P.n, dtype=bool)
        for r in P.primes:
            idx, es = P.at[r]
            kr, lr = hole[r]
            val = (P.u[idx] * kr + P.v[idx] * lr - c[idx]) % (r ** es)
            ok[idx] &= val == 0
        return ok
