"""Encoding sanity check -- run this after EVERY change of the search encoding before trusting any UNSAT.
Known finite E677 magmas (F7: x*y = 4x+3y ; GF(9): y*x = 8x + B(y)) are relabelled so that the L_0-cycle of 0
has a given length k and the other cycles have given lengths; then the defect-free encoding (plus the optional
clause families) must be satisfied by that model (the solver is given the whole table as assumptions and must say SAT).
Also checks that the defect encoding is UNSAT for n = 5 (known: all E677 magmas of order 5 satisfy E255).
Usage: python enc_sanity.py
"""
import sys, time
sys.path.insert(0, "E:/oma/pylibs"); sys.path.insert(0, "E:/oma/scratch")
from pysat.solvers import Solver
import e677_enc as Enc

src = open("E:/oma/scratch/e677_affine.py", encoding="utf-8").read().replace("\nmain()\n", "\n")
g = {}; exec(src, g); build_field = g["build_field"]

def e677(T):
    n = len(T); return all(T[y][T[x][T[T[y][x]][y]]] == x for x in range(n) for y in range(n))

def relabel(T, start):
    n = len(T)
    cyc = [start]; cur = T[start][start]
    while cur != start: cyc.append(cur); cur = T[start][cur]
    k = len(cyc); rest = [v for v in range(n) if v not in cyc]
    others = []
    while rest:
        c = [rest[0]]; cur = T[start][rest[0]]
        while cur != rest[0]: c.append(cur); cur = T[start][cur]
        others.append(c); rest = [v for v in rest if v not in c]
    others.sort(key=len, reverse=True)
    perm = cyc + [v for c in others for v in c]
    lab = {old: new for new, old in enumerate(perm)}
    return [[lab[T[perm[i]][perm[j]]] for j in range(n)] for i in range(n)], k, sorted([len(c) for c in others], reverse=True)

def add_family(cls, var, n, k, fam):
    if "C" in fam:
        for i in range(k):
            for g in range(n):
                cls.append([-var[((i + 1) % k, 0, g)], var[(i, g, (i - 1) % k)]])
    if "G" in fam:
        for i in range(k):
            for g in range(n):
                for h in range(n):
                    for m in range(n):
                        cls.append([-var[(i, 0, g)], -var[(i, g, h)], -var[(h, i, m)], var[(g, m, 0)]])

def main():
    q, add, mul, neg, inv = build_field("3^2")
    A, Bv = 8, [4, 5, 3, 7, 8, 6, 1, 2, 0]
    models = [("F5 2x-y", [[(2 * i - j) % 5 for j in range(5)] for i in range(5)]),
              ("F7 4x+3y", [[(4 * i + 3 * j) % 7 for j in range(7)] for i in range(7)]),
              ("GF9", [[add(mul(A, x), Bv[y]) for x in range(9)] for y in range(9)])]
    ok_all = True
    for name, T in models:
        n = len(T); assert e677(T), name
        cycs = {}
        for st in range(n):
            S, k, part = relabel(T, st); cycs.setdefault((k, tuple(part)), S)
        for (k, part), S in sorted(cycs.items()):
            for fam in ["", "C", "G", "CG"]:
                cls, var, cyc0 = Enc.build(n, k, list(part), defect=False)
                assert cyc0 == S[0], "cycle structure mismatch"
                add_family(cls, var, n, k, fam)
                s = Solver(name="cadical195", bootstrap_with=cls)
                r = s.solve(assumptions=[var[(i, j, S[i][j])] for i in range(n) for j in range(n)]); s.delete()
                ok_all &= (r is True)
                if r is not True:
                    print("FAIL: %s type (k=%d,%s) family '%s' -> %s" % (name, k, list(part), fam or "base", r))
        print("%s: %d pointed cycle types checked -> OK" % (name, len(cycs)), flush=True)
    # the defect encoding at n = 5 must be UNSAT for every pointed type with k >= 2 (all 6 order-5 E677 magmas satisfy E255)
    for k, part in [(2, [1, 1, 1]), (3, [1, 1]), (4, [1]), (5, [])]:
        cls, var, cyc0 = Enc.build(5, k, part)
        s = Solver(name="cadical195", bootstrap_with=cls); r = s.solve(); s.delete()
        ok_all &= (r is False)
        if r is not False:
            print("FAIL: defect encoding n=5 (k=%d,%s) -> %s" % (k, part, r))
    print("defect encoding n=5: 4 types UNSAT -> OK")
    print("ENCODING SANITY:", "PASS" if ok_all else "FAIL")

main()
