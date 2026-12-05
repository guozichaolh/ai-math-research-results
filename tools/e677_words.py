"""Search for E677 magmas of the form  x*y = w(x,y)  (or c*w, w*c) for short words w in x, y, x^-1, y^-1 over finite groups.
Checks: all rows bijective (automatic check), E677 for all pairs, and whether E255 fails somewhere.
Usage: python e677_words.py [maxlen]
"""
import sys, itertools, time, pickle

def group_from_perms(n, gens):
    """Elements = tuples (images of 0..n-1); closure under composition; returns (elems, mul, inv, e)."""
    e = tuple(range(n))
    def comp(a, b):  # (a*b)(i) = a(b(i))
        return tuple(a[b[i]] for i in range(n))
    seen = {e}
    frontier = [e]
    while frontier:
        new = []
        for g in frontier:
            for s in gens:
                h = comp(g, s)
                if h not in seen:
                    seen.add(h); new.append(h)
        frontier = new
    elems = sorted(seen)
    idx = {g: i for i, g in enumerate(elems)}
    mul = [[idx[comp(a, b)] for b in elems] for a in elems]
    inv = [idx[tuple(a.index(i) for i in range(n))] for a in elems]
    return elems, mul, inv, idx[e]

def cyc(n):
    return group_from_perms(n, [tuple((i + 1) % n for i in range(n))])

def direct(A, B):
    ea, ma, ia, e1 = A; eb, mb, ib, e2 = B
    elems = [(a, b) for a in ea for b in eb]
    idx = {g: i for i, g in enumerate(elems)}
    # mul[(a,b)][(x,y)] = (a*x, b*y)
    mul = []
    for a in range(len(ea)):
        for b in range(len(eb)):
            mul.append([idx[(ea[ma[a][x]], eb[mb[b][y]])] for x in range(len(ea)) for y in range(len(eb))])
    inv = [idx[(ea[ia[a]], eb[ib[b]])] for a in range(len(ea)) for b in range(len(eb))]
    return elems, mul, inv, idx[(ea[e1], eb[e2])]

GROUPS = {}
GROUPS["Z3"] = cyc(3); GROUPS["Z4"] = cyc(4); GROUPS["Z5"] = cyc(5); GROUPS["Z7"] = cyc(7); GROUPS["Z8"] = cyc(8); GROUPS["Z9"] = cyc(9); GROUPS["Z11"] = cyc(11)
GROUPS["Z3xZ3"] = direct(GROUPS["Z3"], GROUPS["Z3"])
GROUPS["Z2xZ2xZ2"] = direct(direct(cyc(2), cyc(2)), cyc(2))
GROUPS["Z4xZ2"] = direct(GROUPS["Z4"], cyc(2))
GROUPS["Z5xZ5"] = direct(GROUPS["Z5"], GROUPS["Z5"])
GROUPS["Z2xZ10"] = direct(cyc(2), cyc(10))
# S3 = <(012),(01)>
GROUPS["S3"] = group_from_perms(3, [(1, 2, 0), (1, 0, 2)])
# D4 = <(0123),(13)>
GROUPS["D4"] = group_from_perms(4, [(1, 2, 3, 0), (0, 3, 2, 1)])
# Q8 as permutations of 8 points (left regular rep of quaternions)
def q8():
    # elements 1,-1,i,-i,j,-j,k,-k ; multiplication table
    def m(a, b):
        s = -1 if a >= 4 else 1
        t = -1 if b >= 4 else 1
        a %= 4; b %= 4
        T = [[0, 1, 2, 3], [1, 0, 3, 2], [2, 3, 0, 1], [3, 2, 1, 0]]
        U = [[1, 1, 1, 1], [1, -1, 1, -1], [1, -1, -1, 1], [1, 1, -1, -1]]  # sign factor: i*j=k, j*i=-k, ...
        return (T[a][b] + (4 if s * t * U[a][b] < 0 else 0)) % 8
    n = 8
    # left regular representation as permutations
    perms = [tuple(m(g, i) for i in range(n)) for g in range(n)]
    gens = [perms[1], perms[2]]
    return group_from_perms(n, gens)
GROUPS["Q8"] = q8()
# D5 = <(01234),(14)>
GROUPS["D5"] = group_from_perms(5, [(1, 2, 3, 4, 0), (4, 3, 2, 1, 0)])
# A4 = <(012),(01)(23)>
GROUPS["A4"] = group_from_perms(4, [(1, 2, 0, 3), (1, 0, 3, 2)])
# D7
GROUPS["D7"] = group_from_perms(7, [(1, 2, 3, 4, 5, 6, 0), (6, 5, 4, 3, 2, 1, 0)])
# nonabelian group of order 21 = Z7 >< Z3
GROUPS["F21"] = group_from_perms(7, [(1, 2, 3, 4, 5, 6, 0), tuple((2 * i) % 7 for i in range(7))])
# order 27 exponent 3 nonabelian: Heisenberg over F3 as permutations via regular rep
def heis27():
    els = [(a, b, c) for a in range(3) for b in range(3) for c in range(3)]
    def m(p, q):
        return ((p[0] + q[0]) % 3, (p[1] + q[1]) % 3, (p[2] + q[2] + p[0] * q[1]) % 3)
    n = len(els)
    perms = [tuple(els.index(m(g, i)) for i in els) for g in els]
    return group_from_perms(n, [perms[els.index((1, 0, 0))], perms[els.index((0, 1, 0))]])
GROUPS["Heis27"] = heis27()

ALPHA = "xXyY"
def eval_word(w, x, y, mul, inv):
    g = None
    for ch in w:
        h = x if ch == "x" else (inv[x] if ch == "X" else (y if ch == "y" else inv[y]))
        g = h if g is None else mul[g][h]
    return g

def check(G, w, cmode, c):
    els, mul, inv, e = G
    n = len(els)
    T = []
    for y in range(n):
        row = []
        for x in range(n):
            g = eval_word(w, x, y, mul, inv)
            row.append(mul[c][g] if cmode == "L" else mul[g][c])
        T.append(row)          # T[y][x] = y*x
    for y in range(n):
        if len(set(T[y])) != n:
            return None
    for x in range(n):
        for y in range(n):
            if T[y][T[x][T[T[y][x]][y]]] != x:
                return None
    e255 = [x for x in range(n) if T[T[T[x][x]][x]][x] != x]
    return T, e255

maxlen = int(sys.argv[1]) if len(sys.argv) > 1 else 4
t0 = time.time()
found = {}
for gname, G in GROUPS.items():
    n = len(G[0])
    res = []
    for L in range(1, maxlen + 1):
        for w in itertools.product(ALPHA, repeat=L):
            for cmode in ("N", "L", "R"):
                cs = range(n) if cmode != "N" else [G[3]]
                for c in cs:
                    r = check(G, w, cmode, c)
                    if r:
                        T, e255 = r
                        res.append((w, cmode, c, len(e255)))
                        if e255:
                            print("!!!! COUNTERMODEL", gname, "".join(w), cmode, c, e255, flush=True)
                            pickle.dump((gname, w, cmode, c, T), open("E:/oma/dl/e677_word_counter.pkl", "wb"))
                            for row in T: print("   ", row)
    # classify by isomorphism-lite: count distinct tables
    print("%-12s order %2d: %d word models (maxlen %d)  e255-failing: %d   [%.0fs]" % (gname, n, len(res), maxlen, sum(1 for r in res if r[3]), time.time() - t0), flush=True)
    if res and n <= 12:
        print("      words:", sorted(set(("".join(r[0]), r[1], r[2]) for r in res)), flush=True)
    if sum(1 for r in res if r[3]):
        break
    found[gname] = res
pickle.dump(found, open("E:/oma/dl/e677_word_models.pkl", "wb"))
