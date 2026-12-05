"""Density budget for Erdos 203 coverings.

Sigma_p 1/d_p over primes p with d_p = lcm(ord_p(2), ord_p(3)) <= D.
Small primes (<= B) are handled exactly.  Large prime factors of
g_d = gcd(2^d-1, 3^d-1) are counted through residuals u_d: after removing all
small primes, remove every prime that already divides a residual of d/q.

Usage: python budget.py <D> <small_prime_bound>
"""
import sys
from math import gcd
from collections import defaultdict

sys.path.insert(0, "E:/oma/scratch")
import numtools as nt

D = int(sys.argv[1]) if len(sys.argv) > 1 else 500
B = int(sys.argv[2]) if len(sys.argv) > 2 else 100000

per_d = defaultdict(list)
for p in nt.small_primes(B):
    d = nt.joint_order(p)
    if d is not None and d <= D:
        per_d[d].append(p)

small_total = 0.0
print("primes <= %d with joint order <= %d:" % (B, D))
for d in sorted(per_d):
    small_total += len(per_d[d]) / d
    print(d, per_d[d])
print("sum of 1/d over primes <= B: %.6f" % small_total)

print("\ncomputing g_d ...")
g = [(1 << d) - 1 for d in range(D + 1)]
for d in range(1, D + 1):
    g[d] = gcd(g[d], 3 ** d - 1)
# strip small primes completely
small = nt.small_primes(B)
for d in range(1, D + 1):
    t = g[d]
    for p in small:
        if t == 1:
            break
        while t % p == 0:
            t //= p
    g[d] = t
print("stripped. residuals > 1:", [(d, len(str(g[d]))) for d in range(1, D + 1) if g[d] > 1][:60])

u = list(g)
for d in range(1, D + 1):
    for q in nt.factorize(d):
        if g[d // q] > 1:
            t = u[d]
            s = g[d // q]
            while True:
                h = gcd(t, s)
                if h == 1:
                    break
                while t % h == 0:
                    t //= h
            u[d] = t

extra = 0.0
print("\nexact-order residuals (large primes with joint order exactly d):")
for d in range(1, D + 1):
    t = u[d]
    if t <= 1:
        continue
    if t < B * B:
        fac = nt.factorize(t, bound=1000)
        w = len(fac)
        desc = sorted(fac)
    else:
        desc = None
        w = None
    print(d, "digits", len(str(t)), "factors", desc if desc else "?", "count", w)
    if w is None:
        extra += 0.0  # unknown for now
    else:
        extra += w / d
print("\nextra density from large exact-order primes: %.6f" % extra)
print("TOTAL budget (known part): %.6f" % (small_total + extra))
