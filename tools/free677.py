"""The free E677 magma M_{X,677} of the ETP blueprint (chapter 13.2), one generator.
Carrier: all binary trees with one kind of leaf.  Operation:  x <> y = y_L  if  x < y (proper subtree) and
y = (y_L, (x <> y_L) <> x);  otherwise x <> y = (x, y).   Every element is a defect there (x <> y is never y).
This script explores the one-generated free magma for periodic structure that could give a finite quotient.
"""
import sys, itertools, functools
sys.setrecursionlimit(1000000)
LEAF = ''

def subtrees(y):
    """all proper subtrees of y"""
    if y == LEAF:
        return set()
    s = {y[0], y[1]}
    return s | subtrees(y[0]) | subtrees(y[1])

def size(t):
    return 1 if t == LEAF else size(t[0]) + size(t[1])

def show(t):
    return "x" if t == LEAF else "(" + show(t[0]) + "," + show(t[1]) + ")"

@functools.lru_cache(maxsize=None)
def diamond(x, y):
    if y != LEAF and x in subtrees(y) and y[1] == diamond(diamond(x, y[0]), x):
        return y[0]
    return (x, y)

def all_trees(n):
    """all binary trees with n leaves"""
    if n == 1:
        return [LEAF]
    out = []
    for i in range(1, n):
        for l in all_trees(i):
            for r in all_trees(n - i):
                out.append((l, r))
    return out

if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    els = [t for n in range(1, N + 1) for t in all_trees(n)]
    print("elements up to size", N, ":", len(els))
    # check E677
    bad = 0
    for x in els:
        for y in els:
            if diamond(y, diamond(x, diamond(diamond(y, x), y))) != x:
                bad += 1
    print("E677 violations on pairs:", bad)
    # which elements have a left fixer among els?  (should be none at all)
    fix = [(x, y) for x in els for y in els if diamond(x, y) == y]
    print("pairs with x <> y = y:", len(fix))
    # multiplication table, as indices; mark products outside els
    idx = {t: i for i, t in enumerate(els)}
    outside = 0
    for i, x in enumerate(els):
        row = []
        for j, y in enumerate(els):
            z = diamond(x, y)
            row.append(idx[z] if z in idx else "*")
            if z not in idx:
                outside += 1
        print("%3d %-28s | " % (i, show(x)) + " ".join(("%3s" % c) for c in row))
    print("products outside the set:", outside, "of", len(els) ** 2)
    # the left combs
    print("--- left combs c_n and products x <> c_n, c_m <> c_n:")
    c = [LEAF]
    for n in range(1, 12):
        c.append((c[-1], LEAF))
    for n in range(1, 9):
        print("c%d=%s : x<>c = %s" % (n, show(c[n]), show(diamond(LEAF, c[n]))))
