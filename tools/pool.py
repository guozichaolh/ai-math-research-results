"""Build the prime pool for the Erdos 203 covering problem.

For every prime 5 <= p <= B (optionally with joint order d_p <= LIM) compute
  alpha = ord_p(2), beta = ord_p(3), d = lcm(alpha, beta),
  and discrete logs u, v with 2 = g^u, 3 = g^v in the cyclic group <2,3> (order d).
Output: JSON file with records [p, alpha, beta, d, u, v].

Usage: python pool.py <B> <LIM> <outfile>
"""
import sys
import json
from math import gcd

sys.path.insert(0, "E:/oma/scratch")
import numtools as nt

B = int(sys.argv[1]) if len(sys.argv) > 1 else 100000
LIM = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 9
OUT = sys.argv[3] if len(sys.argv) > 3 else "E:/oma/dl/pool.json"


def order_of(x, p, dfac):
    o = p - 1
    for q, e in dfac.items():
        for _ in range(e):
            if pow(x, o // q, p) == 1:
                o //= q
            else:
                break
    return o


recs = []
for p in nt.small_primes(B):
    if p < 5:
        continue
    f = nt.factorize(p - 1, bound=1000)
    a = nt.ord_mod(2, p, f)
    b = nt.ord_mod(3, p, f)
    d = a * b // gcd(a, b)
    if d > LIM:
        continue
    dfac = nt.factorize(d, bound=1000)
    g = None
    for x in range(0, min(a, 60) + 1):
        for y in range(0, min(b, 60) + 1):
            cand = pow(2, x, p) * pow(3, y, p) % p
            if order_of(cand, p, f) == d:
                g = cand
                break
        if g is not None:
            break
    if g is None:
        # exhaustive search
        for x in range(a):
            for y in range(b):
                cand = pow(2, x, p) * pow(3, y, p) % p
                if order_of(cand, p, f) == d:
                    g = cand
                    break
            if g is not None:
                break
    assert g is not None, p
    table = {}
    val = 1
    for e in range(d):
        table[val] = e
        val = val * g % p
    assert len(table) == d
    u = table[2]
    v = table[3]
    recs.append([p, a, b, d, u, v])

with open(OUT, "w") as fh:
    json.dump(recs, fh)
print("wrote", len(recs), "records to", OUT)
