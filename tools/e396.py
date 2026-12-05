"""Erdos 396: for each k find n with n(n-1)...(n-k) | binom(2n,n)."""
import sys
from math import comb, prod

N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
K = int(sys.argv[2]) if len(sys.argv) > 2 else 12
found = {}
counts = {k: 0 for k in range(0, K + 1)}
examples = {k: [] for k in range(0, K + 1)}
for n in range(1, N + 1):
    c = comb(2 * n, n)
    p = 1
    for k in range(0, min(K, n - 1) + 1):
        p *= (n - k)
        if c % p == 0:
            counts[k] += 1
            if len(examples[k]) < 8:
                examples[k].append(n)
        else:
            # divisibility can be restored for larger k? no: if P_k does not divide, P_{k+1} may still divide
            pass
for k in range(0, K + 1):
    print("k=%d (k+1=%d factors): count<=N: %d  examples: %s" % (k, k + 1, counts[k], examples[k]))
