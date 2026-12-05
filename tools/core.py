"""Core analysis for Erdos 203 coverings (fast version).

For every prime p <= B (p not 2,3) compute alpha=ord_p(2), beta=ord_p(3),
d_p = lcm(alpha, beta).  Peeling theorem: in any covering, for every prime r | D
(D = lcm d_p) the number of primes attaining the maximal r-adic valuation of d_p
must be >= r; otherwise they can all be avoided.  Iterate to a fixpoint and report
the remaining core and its union bound.

Usage: python core.py <B> [order_limit]
"""
import sys
from math import gcd
from fractions import Fraction
from collections import Counter, defaultdict

sys.path.insert(0, "E:/oma/scratch")
import numtools as nt

B = int(sys.argv[1]) if len(sys.argv) > 1 else 100000
LIM = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 9

data = {}
for p in nt.small_primes(B):
    if p in (2, 3):
        continue
    f = nt.factorize(p - 1, bound=1000)
    a = nt.ord_mod(2, p, f)
    b = nt.ord_mod(3, p, f)
    d = a * b // gcd(a, b)
    if d <= LIM:
        data[p] = (a, b, d, nt.factorize(d, bound=1000))
print("primes with joint order <= %d: %d" % (LIM, len(data)))

alive = set(data)
# count[r][e] = number of alive primes with v_r(d) = e
cnt = defaultdict(Counter)
for p in alive:
    for r, e in data[p][3].items():
        cnt[r][e] += 1
maxv = {r: max(c) for r, c in cnt.items()}

changed = True
peeled = []
while changed:
    changed = False
    for r in sorted(maxv, reverse=True):
        while maxv[r] > 0:
            top = [p for p in alive if data[p][3].get(r, 0) == maxv[r]]
            if len(top) >= r:
                break
            for p in top:
                alive.discard(p)
                peeled.append(p)
                for r2, e2 in data[p][3].items():
                    cnt[r2][e2] -= 1
            if maxv[r] > 1:
                maxv[r] -= 1
            else:
                maxv[r] = 0
            changed = True

core = sorted(alive, key=lambda p: (data[p][2], p))
tot = sum(Fraction(1, data[p][2]) for p in core)
print("peeled:", len(peeled), " core size:", len(core))
for p in core:
    a, b, d, f = data[p]
    print(p, "alpha", a, "beta", b, "d", d, "fac", dict(f))
print("core union bound: %.9f" % float(tot))
print("exact:", tot)
