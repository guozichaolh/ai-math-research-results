"""Shared encoding for the direct E677 countermodel search (defect at 0, L_0 cycle structure fixed).

build(n, k, part)        -> (cls, var, cyc)        one-hot table variables V(i,j,t) = "T[i][j] = t" (T[y][x] = y*x);
                                                    E677 clauses, left quasigroup, H(a,b) clauses, defect + S2..S5, row 0 fixed
generators(n, k, part)   -> list of permutations sigma commuting with L_0 (rotations of the other cycles, swaps of
                                                    consecutive equal-length cycles);  T -> sigma^-1 T sigma keeps every constraint
add_lex_leader(cls, var, n, sigma)                  Crawford lex-leader clauses for one generator on the table cells (row-major)
"""
import itertools


def build(n, k, part, defect=True):
    assert sum(part) == n - k and part == sorted(part, reverse=True)
    var = {}; c = [0]
    def V(i, j, t):
        key = (i, j, t)
        if key not in var:
            c[0] += 1; var[key] = c[0]
        return var[key]
    cls = []
    add = cls.append
    for i in range(n):
        for j in range(n):
            add([V(i, j, t) for t in range(n)])
            for a, b in itertools.combinations(range(n), 2):
                add([-V(i, j, a), -V(i, j, b)])
        for t in range(n):
            add([V(i, j, t) for j in range(n)])
            for j1, j2 in itertools.combinations(range(n), 2):
                add([-V(i, j1, t), -V(i, j2, t)])
    for x in range(n):                                    # E677: y*(x*((y*x)*y)) = x
        for y in range(n):
            for a in range(n):
                for b in range(n):
                    for d in range(n):
                        add([-V(y, x, a), -V(a, y, b), -V(x, b, d), V(y, d, x)])
    for a in range(n):                                    # H(a,b): (a*b)*((a*(a*b))*a) = b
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
    if defect:                                            # the defect constraints (drop them for satisfiability checks)
        for i in range(n):
            add([-V(i, 0, 0)])                            # defect at 0: no y with y*0 = 0
        for i in range(k):
            add([-V(i, 0, (i - 1) % k)])                  # S2: (x_i * x) != x_{i-1} on the main cycle
        for y in range(n):
            for a in range(n):
                add([-V(0, y, a), -V(a, 0, y)])           # S3: (0*y)*0 != y
                add([-V(y, 0, a), -V(0, a, y)])           # S4: 0*(y*0) != y
        for v1, v2 in itertools.combinations(range(n), 2):   # S5: column 0 has at least 3 values
            add([V(i, 0, v) for i in range(n) for v in range(n) if v != v1 and v != v2])
    return cls, var, cyc


def cycles_of(k, part):
    cycles = []; pos = k
    for L in part:
        cycles.append(list(range(pos, pos + L))); pos += L
    return cycles


def generators(n, k, part):
    """rotations of every non-main cycle, and swaps of consecutive cycles of equal length (they all commute with L_0)."""
    cycles = cycles_of(k, part)
    gens = []
    for c in cycles:
        L = len(c)
        if L > 1:
            s = list(range(n))
            for t in range(L):
                s[c[t]] = c[(t + 1) % L]
            gens.append(tuple(s))
    for c1, c2 in zip(cycles, cycles[1:]):
        if len(c1) == len(c2):
            s = list(range(n))
            for t in range(len(c1)):
                s[c1[t]] = c2[t]; s[c2[t]] = c1[t]
            gens.append(tuple(s))
    return gens


def add_lex_leader(cls, var, n, sigma):
    """T <=_lex A(T) on cells (i,j) in row-major order, where A(T)[i][j] = sigma^-1 (T[sigma i][sigma j])."""
    inv = [0] * n
    for v in range(n):
        inv[sigma[v]] = v
    counter = [max(var.values()) if var else 0]
    def new():
        counter[0] += 1
        return -counter[0]          # negative ids cannot clash with table variables; negated once more below
    newv = lambda: -new()
    prev = None
    for i in range(n):
        for j in range(n):
            i2, j2 = sigma[i], sigma[j]
            if prev is not None:
                for a in range(n):
                    for c in range(a):              # T[i][j] = a  >  c = A(T)[i][j] is forbidden once the prefix agrees
                        cls.append([-prev, -var[(i, j, a)], -var[(i2, j2, sigma[c])]])
            ds = []
            for a in range(n):                      # D_a  <->  T[i][j] = a  and  T[i2][j2] = sigma[a]
                d = newv(); ds.append(d)
                cls.append([-d, var[(i, j, a)]]); cls.append([-d, var[(i2, j2, sigma[a])]])
                cls.append([d, -var[(i, j, a)], -var[(i2, j2, sigma[a])]])
            e = newv()                              # E  <->  prefix equal up to this cell
            if prev is None:
                cls.append([-e] + ds)
                for d in ds:
                    cls.append([e, -d])
            else:
                cls.append([-e, prev]); cls.append([-e] + ds)
                for d in ds:
                    cls.append([e, -prev, -d])
            prev = e
    return cls
