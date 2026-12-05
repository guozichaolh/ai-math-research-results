"""Is  C1: ba + b^2ab = 1,  C2: a + b^2a^2 + b^3 = 0  ==>  ab = ba  and  a^3 + a^2b + ab + b = 1
a purely algebraic fact (no finiteness, no commutativity)?

Truncated test: in the free associative algebra F_p<letters> (with 1) modulo the relations REL, take every
multiple m * R * n of a relation R with deg(m) + deg(R) + deg(n) <= D, and ask whether the target polynomial
lies in the row space of all these multiples (coefficients read in the basis of monomials of degree <= D).
"yes" is a proof (the row space is inside the ideal); "no" only means: not derivable at this degree.

Two algebras are tested:
   free<a, b>                      (relations C1, C2)
   free<a, b, e> /(be = 1, eb = 1) (relations C1, C2, be - 1, eb - 1)   -- b invertible, e = b^-1
Usage: python noncomm_ideal.py [D]
"""
import sys, itertools
from fractions import Fraction

D = int(sys.argv[1]) if len(sys.argv) > 1 else 7


def monomials(letters, D):
    out = [()]
    cur = [()]
    for _ in range(D):
        cur = [m + (l,) for m in cur for l in letters]
        out += cur
    return out


def poly_mul(p, q):
    r = {}
    for m, c in p.items():
        for n, d in q.items():
            k = m + n
            r[k] = r.get(k, 0) + c * d
    return {m: c for m, c in r.items() if c}


def poly_add(p, q, s=1):
    r = dict(p)
    for m, c in q.items():
        r[m] = r.get(m, 0) + s * c
    return {m: c for m, c in r.items() if c}


def to_vec(p, index):
    return [Fraction(p.get(m, 0)) for m in index]


def in_rowspace(rows, target):
    """exact Gaussian elimination over Q; returns (True/False, pivot row that contains the target's lead)"""
    rows = [r[:] for r in rows]
    target = target[:]
    n = len(target)
    piv = {}
    for r in rows:
        r = r[:]
        # reduce against existing pivots
        changed = True
        while changed:
            changed = False
            for c, pr in piv.items():
                if r[c]:
                    f = r[c]
                    r = [x - f * y for x, y in zip(r, pr)]
                    changed = True
        lead = next((c for c in range(n) if r[c]), None)
        if lead is not None:
            f = r[lead]
            r = [x / f for x in r]
            piv[lead] = r
    t = target[:]
    while True:
        lead = next((c for c in range(n) if t[c]), None)
        if lead is None:
            return True
        if lead not in piv:
            return False
        f = t[lead]
        t = [x - f * y for x, y in zip(t, piv[lead])]


def run(name, letters, rels, targets, D):
    mons = monomials(letters, D)
    index = {m: i for i, m in enumerate(mons)}
    print("== %s: %d monomials of degree <= %d" % (name, len(mons), D), flush=True)
    rows = []
    for R in rels:
        dR = max(len(m) for m in R)
        for m in mons:
            if len(m) + dR > D:
                continue
            rest = D - len(m) - dR
            for n in mons:
                if len(n) > rest:
                    continue
                p = poly_mul({m: 1}, poly_mul(R, {n: 1}))
                rows.append(to_vec(p, index))
    print("   relation multiples: %d rows" % len(rows), flush=True)
    for tname, t in targets:
        ok = in_rowspace(rows, to_vec(t, index))
        print("   %-28s in ideal (deg <= %d): %s" % (tname, D, ok), flush=True)


one = {(): 1}
a, b, e = {("a",): 1}, {("b",): 1}, {("e",): 1}
a2, b2 = poly_mul(a, a), poly_mul(b, b)
ab, ba = poly_mul(a, b), poly_mul(b, a)
C1 = poly_add(poly_add(ba, poly_mul(b2, ab)), one, -1)
C2 = poly_add(poly_add(a, poly_mul(b2, a2)), poly_mul(b2, b))
T = poly_add(poly_add(poly_mul(a2, a), poly_mul(a2, b)), poly_add(ab, b))
targets = [("ab - ba", poly_add(ab, ba, -1)), ("T - 1", poly_add(T, one, -1))]
run("free<a,b> / (C1, C2)", ["a", "b"], [C1, C2], targets, D)
run("free<a,b,e> / (C1, C2, be-1, eb-1)", ["a", "b", "e"],
    [C1, C2, poly_add(poly_mul(b, e), one, -1), poly_add(poly_mul(e, b), one, -1)], targets, D - 1)
