"""Existence of ADDITIVELY LINEAR E677 magmas  x*y = a(x) + b(y) + c  (a, b endomorphisms of a finite abelian group G).
For each abelian group G of order n enumerate all pairs of endomorphisms and all c, using the operator identities
    a*b*(1 + b^2) = id,    a*(1 + a*b^2) + b^3 = 0,    (a*b^2 + b^2 + b + 1)(c) = 0,
which are exactly E677 for such a magma (expand y*(x*((y*x)*y)) with x*y = a x + b y + c).  Rows must be bijective (b bijective).
Usage: python lin_exist.py <n>    (prints, per abelian group of order n, the number of linear E677 magmas)
"""
import sys, itertools


def abelian_groups(n):
    """all abelian groups of order n, as tuples of prime-power cyclic factors (descending)."""
    m = n; fac = []; p = 2
    while p * p <= m:
        while m % p == 0:
            fac.append(p); m //= p
        p += 1
    if m > 1:
        fac.append(m)
    def parts(k, mx=None):
        if k == 0:
            yield []
            return
        if mx is None:
            mx = k
        for L in range(min(k, mx), 0, -1):
            for rest in parts(k - L, L):
                yield [L] + rest
    choices = [[[p ** L for L in pt] for pt in parts(fac.count(p))] for p in sorted(set(fac))]
    out = set()
    for combo in itertools.product(*choices):
        out.add(tuple(sorted([f for part in combo for f in part], reverse=True)))
    return sorted(out)


def main():
    n = int(sys.argv[1])
    for ms in abelian_groups(n):
        r = len(ms)
        els = list(itertools.product(*[range(m) for m in ms])); idx = {e: i for i, e in enumerate(els)}
        N = len(els)
        addidx = [[idx[tuple((els[u][i] + els[v][i]) % ms[i] for i in range(r))] for v in range(N)] for u in range(N)]
        ring = [[t for t in range(ms[i]) if (ms[j] * t) % ms[i] == 0] for i in range(r) for j in range(r)]
        endos = []
        for coeffs in itertools.product(*ring):
            mat = [[coeffs[i * r + j] for j in range(r)] for i in range(r)]
            img = [idx[tuple(sum(mat[i][j] * u[j] for j in range(r)) % ms[i] for i in range(r))] for u in els]
            endos.append(img)                          # function as list: index -> index
        comp = lambda f, g: [f[g[x]] for x in range(N)]
        plus = lambda f, g: [addidx[f[x]][g[x]] for x in range(N)]
        ident = list(range(N))
        count = 0; pairs = 0
        for a in endos:
            for b in endos:
                if len(set(b)) != N:                   # rows x -> a(y) + b(x) must be bijective
                    continue
                b2 = comp(b, b); b3 = comp(b2, b); ab2 = comp(a, b2)
                if comp(comp(a, b), plus(ident, b2)) != ident:
                    continue
                if plus(comp(a, plus(ident, ab2)), b3) != [0] * N:
                    continue
                pairs += 1
                K = plus(plus(ab2, b2), plus(b, ident))
                count += sum(1 for c in range(N) if K[c] == 0)
        print("n=%d  G=%s  (endomorphisms %d): linear E677 magmas = %d  (operator pairs %d)" % (
            n, " x ".join("Z%d" % m for m in ms), len(endos), count, pairs), flush=True)


main()
