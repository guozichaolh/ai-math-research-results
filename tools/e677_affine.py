"""Countermodel search for finite E677 -/-> E255 inside the RIGHT-AFFINE class over a finite field F_q:
        y * x = A(y) * x + B(y)      (A: F_q -> F_q^*, B: F_q -> F_q arbitrary functions; rows are affine maps).
Rows are automatically bijective.  E677:  x = y*(x*((y*x)*y)).  With u = y*x, r = the unique element with y*r = x
(left division), S = u*y, the identity says  x*S = r, i.e.  A(x)*S + B(x) = r.
E255 fails at 0  <=>  B(y) != 0 for all y  (y*0 = B(y)).  Any defect can be moved to 0 by translating coordinates.
Usage: python e677_affine.py <q> <ok|fail> <seconds> <solver>      (q prime, or p^k written as p^k, e.g. 2^4)
"""
import sys, itertools, time, pickle
sys.path.insert(0, "E:/oma/pylibs")
from pysat.solvers import Solver


def build_field(spec):
    p, k = (int(z) for z in spec.split("^")) if "^" in spec else (int(spec), 1)
    q = p ** k
    if k == 1:
        add = lambda a, b: (a + b) % p
        mul = lambda a, b: (a * b) % p
        neg = lambda a: (-a) % p
    else:
        def trim(a):
            a = list(a)
            while a and a[-1] == 0:
                a.pop()
            return a

        def pmod(a, m):
            a = trim(a)
            dm = len(m) - 1
            while len(a) - 1 >= dm:
                c = a[-1] * pow(m[-1], -1, p) % p
                s = len(a) - len(m)
                for i in range(len(m)):
                    a[s + i] = (a[s + i] - c * m[i]) % p
                a = trim(a)
            return a

        def pmul(a, b):
            r = [0] * (len(a) + len(b) - 1)
            for i, c in enumerate(a):
                if c:
                    for j, d in enumerate(b):
                        if d:
                            r[i + j] = (r[i + j] + c * d) % p
            return r

        def padd(a, b):
            r = [0] * max(len(a), len(b))
            for i in range(len(r)):
                r[i] = ((a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)) % p
            return trim(r)

        def pgcd(a, b):
            while b:
                a, b = b, pmod(a, b)
            return a

        def ppow(f, e, m):
            r, b = [1], list(f)
            while e:
                if e & 1:
                    r = pmod(pmul(r, b), m)
                b = pmod(pmul(b, b), m)
                e >>= 1
            return r

        def prime_divisors(n):
            return sorted({r for r in range(2, n + 1) if n % r == 0 and all(r % d for d in range(2, r))})

        MOD = None
        for tail in itertools.product(range(p), repeat=k):      # monic candidates, leading coefficient 1
            m = list(tail) + [1]
            xq = ppow([0, 1], q, m)
            if xq != [0, 1]:
                continue
            if all(len(pgcd(padd(ppow([0, 1], p ** (k // r), m), [0, p - 1]), m)) == 1 for r in prime_divisors(k)):
                MOD = m
                break
        assert MOD is not None

        def enc(v):
            return sum((v[i] if i < len(v) else 0) * p ** i for i in range(k))

        def dec(z):
            return [(z // p ** i) % p for i in range(k)]

        def add(a, b):
            return enc([(x + y) % p for x, y in zip(dec(a), dec(b))])

        def mul(a, b):
            return enc(pmod(pmul(dec(a), dec(b)), MOD))

        def neg(a):
            return enc([(-x) % p for x in dec(a)])
    inv = {}
    for a in range(1, q):
        for b in range(1, q):
            if mul(a, b) == 1:
                inv[a] = b
    assert len(inv) == q - 1
    return q, add, mul, neg, inv


def main():
    spec, mode, secs, name = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    q, add, mul, neg, inv = build_field(spec)
    sub = lambda a, b: add(a, neg(b))
    F = range(q); Fs = range(1, q)
    var = {}; cnt = [0]

    def V(key):
        if key not in var:
            cnt[0] += 1; var[key] = cnt[0]
        return var[key]

    A = lambda y, a: V(("A", y, a)); B = lambda y, b: V(("B", y, b))
    CJ = lambda x, s, r, a: V(("CJ", x, s, r, a))
    OK = lambda x, s, r: V(("OK", x, s, r))
    U = lambda y, x, u: V(("U", y, x, u))
    cls = []
    for y in F:
        cls.append([A(y, a) for a in Fs])
        for a1, a2 in itertools.combinations(Fs, 2):
            cls.append([-A(y, a1), -A(y, a2)])
        cls.append([B(y, b) for b in F])
        for b1, b2 in itertools.combinations(F, 2):
            cls.append([-B(y, b1), -B(y, b2)])
    for x in F:                            # OK(x,s,r) <-> exists a: A(x)=a & B(x)= r - s*a
        for s in F:
            for r in F:
                cjs = []
                for a in Fs:
                    c = CJ(x, s, r, a)
                    cjs.append(c)
                    cls.append([-c, A(x, a)]); cls.append([-c, B(x, sub(r, mul(s, a)))]); cls.append([c, -A(x, a), -B(x, sub(r, mul(s, a)))])
                cls.append([-OK(x, s, r)] + cjs)
                for c in cjs:
                    cls.append([OK(x, s, r), -c])
    for y in F:                            # U[y][x][u] <-> A(y)x + B(y) = u
        for x in F:
            for a in Fs:
                for b in F:
                    cls.append([-A(y, a), -B(y, b), U(y, x, add(mul(a, x), b))])
                for u in F:
                    cls.append([-U(y, x, u), -A(y, a), B(y, sub(u, mul(a, x)))])
                if x != 0:
                    for b in F:
                        cls.append([-U(y, x, add(mul(a, x), b)), -B(y, b), A(y, a)])
    if mode in ("fail", "ncf"):
        for y in F:
            cls.append([-B(y, 0)])
    if mode in ("nc", "ncf"):              # force the slope function A to be NON-constant
        for a in Fs:
            cls.append([-A(y, a) for y in F])

    def main_clauses():                    # x = y*(x*((y*x)*y)):  u = y*x, r = y\x, S = u*y  ==>  A(x)*S + B(x) = r
        for y in F:
            for x in F:
                for u in F:
                    l1 = -U(y, x, u)
                    for r in F:
                        l2 = -U(y, r, x)
                        for s in F:
                            yield [l1, l2, -U(u, y, s), OK(x, s, r)]

    print("q=%d vars %d clauses %d (+%d main) mode %s" % (q, cnt[0], len(cls), q ** 5, mode), flush=True)
    s = Solver(name=name)
    for cl in cls:
        s.add_clause(cl)
    tfeed = time.time()
    for cl in main_clauses():
        s.add_clause(cl)
    print("fed main clauses in %.1fs" % (time.time() - tfeed), flush=True)
    t0 = time.time()
    r = s.solve()
    print("RESULT affine q=%s %s: %s in %.1fs" % (spec, mode, "SAT" if r else "UNSAT", time.time() - t0), flush=True)
    if r:
        m = s.get_model(); posv = set(l for l in m if l > 0)
        Av = [next(a for a in Fs if A(y, a) in posv) for y in F]
        Bv = [next(b for b in F if B(y, b) in posv) for y in F]
        print("A:", Av); print("B:", Bv)
        T = [[add(mul(Av[y], x), Bv[y]) for x in F] for y in F]
        bad = [(x, y) for x in F for y in F if T[y][T[x][T[T[y][x]][y]]] != x]
        e255 = [x for x in F if T[T[T[x][x]][x]][x] != x]
        print("VERIFY n=%d: E677 violations %d, E255 failures %d %s" % (q, len(bad), len(e255), e255[:6]), flush=True)
        if not bad and e255:
            pickle.dump(T, open("E:/oma/dl/e677_COUNTERMODEL_n%d.pkl" % q, "wb"))
    s.delete()


main()
