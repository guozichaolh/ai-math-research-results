"""Shared clause set of the cube worker (an exact copy of the encoding in e677_cube.py at 2026-12-05 19:40).
build(n, k, part) -> (cls, V)   with V(i, j, t) = variable meaning T[i][j] = t  (T[i][j] = i ◇ j)
Do NOT modify e677_cube.py while workers are pending; new scripts import this instead.
"""
import itertools


def cycle_map(n, k, part):
    cyc = [0] * n
    for i in range(k):
        cyc[i] = (i + 1) % k                    # main cycle 0 -> 1 -> ... -> k-1 -> 0
    pos = k
    for L in part:                              # each further cycle on its own consecutive block
        for i in range(L):
            cyc[pos + i] = pos + (i + 1) % L
        pos += L
    return cyc


def build(n, k, part):
    var = {}; c = [0]
    def V(i, j, t):
        key = (i, j, t)
        if key not in var:
            c[0] += 1; var[key] = c[0]
        return var[key]
    cls = []; add = cls.append
    for i in range(n):
        for j in range(n):
            add([V(i, j, t) for t in range(n)])
            for a, b in itertools.combinations(range(n), 2):
                add([-V(i, j, a), -V(i, j, b)])
        for t in range(n):
            add([V(i, j, t) for j in range(n)])
            for j1, j2 in itertools.combinations(range(n), 2):
                add([-V(i, j1, t), -V(i, j2, t)])
    for x in range(n):
        for y in range(n):
            for a in range(n):
                for b in range(n):
                    for d in range(n):
                        add([-V(y, x, a), -V(a, y, b), -V(x, b, d), V(y, d, x)])
    for a in range(n):
        for b in range(n):
            for p in range(n):
                for q in range(n):
                    for r in range(n):
                        add([-V(a, b, p), -V(a, p, q), -V(q, a, r), V(p, r, b)])
    cyc = cycle_map(n, k, part)
    for j in range(n):
        add([V(0, j, cyc[j])])
    for i in range(n):                          # defect at 0: no left fixer
        add([-V(i, 0, 0)])
    for i in range(k):                          # S2
        add([-V(i, 0, (i - 1) % k)])
    for y in range(n):                          # S3, S4
        for a in range(n):
            add([-V(0, y, a), -V(a, 0, y)])
            add([-V(y, 0, a), -V(0, a, y)])
    for v1, v2 in itertools.combinations(range(n), 2):   # S5: column 0 has >= 3 values
        add([V(i, 0, v) for i in range(n) for v in range(n) if v != v1 and v != v2])
    return cls, V
