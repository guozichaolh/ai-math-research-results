"""Affine E677 magmas over G = F_q^k  (End = M_k(F_q), NOT assumed commutative):  complete search.
   x*y = a(x) + b(y) + c.     E677 <=>  C1: ba + b^2ab = id,  C2: a + b^2a^2 + b^3 = 0,  C3: Q c = 0,  Q = b^2a + b^2 + b + 1.
   E255 <=>  T = id and A c = 0,  T = a^3 + a^2b + ab + b,  A = a^2 + a + 1.     medial <=> ab = ba.
C1 is linear in a for fixed b:  b (a + b a b) = id  =>  a + b a b = b^-1, an affine subspace; C2 is checked on it.
The identity x*y = a x + b y + c is normalised by conjugation only in so far as nothing is fixed -- every b is scanned.
Usage: python matrix_ring_search.py <q> <k>        (q prime)
"""
import sys, itertools, time

q, k = int(sys.argv[1]), int(sys.argv[2])
n2 = k * k
ID = tuple(1 if i == j else 0 for i in range(k) for j in range(k))
Z0 = tuple([0] * n2)


def mul(X, Y):
    return tuple(sum(X[i * k + t] * Y[t * k + j] for t in range(k)) % q for i in range(k) for j in range(k))


def add(X, Y, s=1):
    return tuple((x + s * y) % q for x, y in zip(X, Y))


def inv(X):
    M = [[X[i * k + j] for j in range(k)] + [1 if i == j else 0 for j in range(k)] for i in range(k)]
    r = 0
    for c in range(k):
        p = next((i for i in range(r, k) if M[i][c]), None)
        if p is None:
            return None
        M[r], M[p] = M[p], M[r]
        iv = pow(M[r][c], q - 2, q)
        M[r] = [(v * iv) % q for v in M[r]]
        for i in range(k):
            if i != r and M[i][c]:
                f = M[i][c]
                M[i] = [(v - f * w) % q for v, w in zip(M[i], M[r])]
        r += 1
    return tuple(M[i][k + j] for i in range(k) for j in range(k))


def solve(M, rhs):
    """general solution of the linear system M x = rhs over F_q (M given as rows of length n2):
       returns None if inconsistent, else (particular, kernel basis)"""
    rows = [list(r) + [v] for r, v in zip(M, rhs)]
    piv = []
    r = 0
    for c in range(n2):
        p = next((i for i in range(r, len(rows)) if rows[i][c]), None)
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        iv = pow(rows[r][c], q - 2, q)
        rows[r] = [(v * iv) % q for v in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c]:
                f = rows[i][c]
                rows[i] = [(v - f * w) % q for v, w in zip(rows[i], rows[r])]
        piv.append(c)
        r += 1
    if any(all(v == 0 for v in row[:n2]) and row[n2] for row in rows):
        return None
    part = [0] * n2
    for i, c in enumerate(piv):
        part[c] = rows[i][n2]
    free = [c for c in range(n2) if c not in piv]
    basis = []
    for fc in free:
        v = [0] * n2
        v[fc] = 1
        for i, c in enumerate(piv):
            v[c] = (-rows[i][fc]) % q
        basis.append(tuple(v))
    return tuple(part), basis


def act(X, v):
    return tuple(sum(X[i * k + j] * v[j] for j in range(k)) % q for i in range(k))


t0 = time.time()
vecs = list(itertools.product(range(q), repeat=k))
mats = list(itertools.product(range(q), repeat=n2))
INV = {}
for b in mats:
    ib = inv(b)
    if ib is not None:
        INV[b] = ib
print("M_%d(F_%d): %d matrices, %d invertible  [%.1fs]" % (k, q, len(mats), len(INV), time.time() - t0), flush=True)
# C1 forces b invertible (the image of ba + b^2ab is inside im(b) and must be everything)
sols = 0; nonmed = 0; bad = 0; checked = 0
for b, beta in INV.items():
    b2 = mul(b, b); b3 = mul(b2, b)
    # linear map a -> a + b a b   (matrix rows)
    rows = [[0] * n2 for _ in range(n2)]
    for j in range(n2):
        e = tuple(1 if t == j else 0 for t in range(n2))
        img = add(e, mul(mul(b, e), b))
        for i in range(n2):
            rows[i][j] = img[i]
    s = solve(rows, list(beta))
    if s is None:
        continue
    part, basis = s
    for coeffs in itertools.product(range(q), repeat=len(basis)):
        a = tuple((part[i] + sum(c * bs[i] for c, bs in zip(coeffs, basis))) % q for i in range(n2))
        checked += 1
        a2 = mul(a, a)
        if add(add(a, mul(b2, a2)), b3) != Z0:                  # C2
            continue
        sols += 1
        ab, ba = mul(a, b), mul(b, a)
        medial = (ab == ba)
        T = add(add(mul(a2, a), mul(a2, b)), add(ab, b))
        A = add(a2, add(a, ID))
        Q = add(mul(b2, a), add(b2, add(b, ID)))
        good = [v for v in vecs if act(Q, v) == (0,) * k]
        fails = [] if T == ID else list(good)
        if T == ID:
            fails = [v for v in good if act(A, v) != (0,) * k]
        nonmed += (not medial)
        bad += bool(fails)
        if (not medial or fails) and nonmed + bad <= 10:
            print("   !! a=%s b=%s medial=%s E255 fails at c=%s" % (a, b, medial, fails[:3]), flush=True)
print("M_%d(F_%d) (order %d):  affine E677 magmas: %d   non-medial: %d   E255 fails: %d   (a-candidates checked %d)  [%.1fs]" % (
    k, q, q ** k, sols, nonmed, bad, checked, time.time() - t0), flush=True)
