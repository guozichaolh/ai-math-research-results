"""Targeted search among AFFINE magmas  x*y = a(x) + b(y) + c  over a finite abelian group G = Z_{m1} x ... x Z_{mk}
(a, b endomorphisms -- NOT assumed to commute, c a constant).

For such a magma   E677  <=>  C1: ba + b^2ab = id,   C2: a + b^2a^2 + b^3 = 0,   C3: (b^2a + b^2 + b + 1)c = 0,
and                E255  <=>  T = id  and  A c = 0   with  T = a^3 + a^2 b + ab + b,  A = a^2 + a + 1.
The magma is medial  <=>  ab = ba.

All E677 magmas known so far are affine over a CYCLIC group (End commutative, so automatically medial).
Lemma M (see LOG): an affine E677 magma over a commutative MONOID forces the monoid to be a group,
so the only affine place left where a counterexample could hide is a non-commutative End ring.

The script enumerates every endomorphism a, b of G and every c with C3, and reports
  - whether an affine E677 magma exists at all,
  - whether one is non-medial  (ab != ba)   -- would refute "finite E677 => medial",
  - whether one fails E255                    -- would be a counterexample to ETP 8.1.
Usage: python affine_ring_search.py 4 4        (G = Z_4 x Z_4)
"""
import sys, itertools, math, time

ms = [int(t) for t in sys.argv[1:]]
k = len(ms)
W = [1] * k
for i in range(1, k):
    W[i] = W[i - 1] * ms[i - 1]
N = W[-1] * ms[-1]


def digits(x):
    return [(x // W[i]) % ms[i] for i in range(k)]


def enc(d):
    return sum(d[i] * W[i] for i in range(k))


ADD = [[enc([(p + q) % ms[i] for i, (p, q) in enumerate(zip(digits(x), digits(y)))]) for y in range(N)] for x in range(N)]


def order(x):
    o = 1
    for i, d in enumerate(digits(x)):
        if d:
            o = o * (ms[i] // math.gcd(d, ms[i])) // math.gcd(o, ms[i] // math.gcd(d, ms[i]))
    return o


ENDS = [f for f in itertools.product(range(N), repeat=k) if all(ms[i] % order(f[i]) == 0 for i in range(k))]
IDX = {f: i for i, f in enumerate(ENDS)}
E = len(ENDS)
ID = IDX[tuple(W)]
Z0 = IDX[tuple([0] * k)]
ACT = [[enc([sum((x // W[i] % ms[i]) * digits(f[i])[j] for i in range(k)) % ms[j] for j in range(k)])
         for x in range(N)] for f in ENDS]
COMP = [[IDX[tuple(ACT[f][ENDS[g][i]] for i in range(k))] for g in range(E)] for f in range(E)]   # COMP[f][g] = f o g
ADDF = [[IDX[tuple(ADD[ENDS[f][i]][ENDS[g][i]] for i in range(k))] for g in range(E)] for f in range(E)]
A2 = [COMP[f][f] for f in range(E)]
B2 = A2
B3 = [COMP[B2[f]][f] for f in range(E)]


def mat(f):
    return tuple(tuple(digits(ENDS[f][i])[j] for i in range(k)) for j in range(k))


def report(a, b, c_list):
    return "a=%s b=%s c in %s" % (mat(a), mat(b), [digits(c) for c in c_list[:6]] + (["..."] if len(c_list) > 6 else []))


t0 = time.time()
sols = []                                   # (a, b, medial, T_ok, bad_c, good_c)
for a in range(E):
    a2 = A2[a]
    for b in range(E):
        b2, b3 = B2[b], B3[b]
        if ADDF[COMP[b][a]][COMP[b2][COMP[a][b]]] != ID:                    # C1
            continue
        if ADDF[ADDF[a][COMP[b2][a2]]][b3] != Z0:                           # C2
            continue
        ab, ba = COMP[a][b], COMP[b][a]
        T = ADDF[ADDF[COMP[a][ADDF[a2][ab]]][ab]][b]                            # a^3 + a^2 b + ab + b
        A = ADDF[ADDF[a2][a]][ID]
        Q = ADDF[ADDF[COMP[b2][a]][b2]][ADDF[b][ID]]
        good = [c for c in range(N) if ACT[Q][c] == 0]
        bad = [] if T == ID else list(good)
        if T == ID:
            bad = [c for c in good if ACT[A][c] != 0]
        sols.append((a, b, ab == ba, T == ID, bad, good))
dt = time.time() - t0
print("G = Z_%s  (order %d):  |End| = %d,  pairs (a,b) with C1&C2: %d   [%.1fs]" % (" x Z_".join(map(str, ms)), N, E, len(sols), dt), flush=True)
print("   medial (ab = ba): %d   non-medial: %d" % (sum(1 for s in sols if s[2]), sum(1 for s in sols if not s[2])))
print("   T = id: %d   T != id: %d" % (sum(1 for s in sols if s[3]), sum(1 for s in sols if not s[3])))
print("   E255 fails for some admissible c: %d" % sum(1 for s in sols if s[4]))
for s in sols[:12]:
    print("   %s medial=%s T=id:%s  E255 fails at c: %s" % (report(s[0], s[1], s[5]), s[2], s[3], [digits(c) for c in s[4][:4]]))
